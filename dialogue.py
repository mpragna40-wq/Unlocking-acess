"""Multi-turn dialogue manager.

Hybrid pipeline per turn:
  1. Understand   - rule-based slot extraction (+ LLaMA 3 extraction when available)
  2. Retrieve     - BM25 over scheme text to focus on what the user asked about
  3. Decide       - eligibility engine finds which facts are still unknown, and the
                    next question is the one that resolves the most candidate schemes
  4. Respond      - localized question, results, or a grounded answer about a scheme
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from dataclasses import asdict, dataclass, field

from .eligibility import evaluate
from .i18n import detect_script, t
from .llm import LLM
from .profile import FIELD_ORDER, FIELD_TYPES, extract_rule_based, normalize_text
from .retriever import BM25Retriever
from .session import Session

MAX_QUESTIONS = 8
MAX_RETRIES = 2
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "schemes.json")

_RESTART = re.compile(r"^\s*(restart|start over|reset|फिर से|ಮತ್ತೆ|మళ్లీ)\b", re.IGNORECASE)
_MORE = re.compile(r"\b(more|other|all) schemes?\b|aur yojana|और योजना|ಇತರ ಯೋಜನೆ|ఇతర పథకాలు",
                   re.IGNORECASE)


def load_schemes(path: str = DATA_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@dataclass
class Reply:
    text: str
    lang: str
    done: bool = False
    expecting: str | None = None
    expecting_type: str | None = None
    schemes: list = field(default_factory=list)
    profile: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class DialogueManager:
    def __init__(self, schemes: list[dict] | None = None, llm: LLM | None = None):
        self.schemes = schemes if schemes is not None else load_schemes()
        self.by_id = {s["id"]: s for s in self.schemes}
        self.retriever = BM25Retriever(self.schemes)
        self.llm = llm or LLM("none")

    # ------------------------------------------------------------------ public
    def start(self, session: Session) -> Reply:
        return self._reply(session, t("greeting", session.lang))

    def handle(self, session: Session, text: str, english: str | None = None,
               channel: str = "web") -> Reply:
        text = normalize_text(text)
        english = normalize_text(english) if english else None
        script_lang = detect_script(text)
        if script_lang:
            session.lang = script_lang
        lang = session.lang
        session.history.append({"role": "user", "text": text})

        if not text:
            return self._reprompt(session, channel)
        if _RESTART.search(text):
            session.reset()
            return self._reply(session, t("greeting", lang))

        updates = self._understand(text, english, session.pending_field)
        session.profile.update(updates)

        if not session.query:
            self._set_focus(session, " ".join(filter(None, [text, english])))

        mentioned = (self.retriever.match_by_alias(text)
                     or (english and self.retriever.match_by_alias(english)))
        details = self._describe(mentioned, text, lang, channel) if mentioned else None

        if session.stage == "done":
            if _MORE.search(" ".join(filter(None, [text, english]))):
                session.candidates = [s["id"] for s in self.schemes]
                session.stage = "collecting"
                session.questions_asked = 0
                return self._next_step(session, channel)
            if updates:
                return self._results(session, channel)
            if details:
                return self._reply(session, details, done=True)
            return self._reply(session, self._answer_freeform(text, english, lang), done=True)

        # Collecting: did the user answer what we asked?
        pending = session.pending_field
        if pending and pending not in updates and not details:
            session.retries += 1
            if session.retries < MAX_RETRIES:
                return self._ask(session, pending, channel, prefix=t("didnt_catch", lang))
            session.skipped.add(pending)  # don't get stuck; move on
        session.retries = 0
        reply = self._next_step(session, channel)
        if details:
            reply.text = f"{details}\n\n{reply.text}"
        return reply

    # ----------------------------------------------------------------- helpers
    def _understand(self, text: str, english: str | None, expected: str | None) -> dict:
        updates: dict = {}
        updates.update(self.llm.extract_profile(english or text, expected))
        if english and english != text:
            updates.update(extract_rule_based(english, expected))
        updates.update(extract_rule_based(text, expected))
        return {k: v for k, v in updates.items() if v is not None}

    def _set_focus(self, session: Session, query: str):
        hits = self.retriever.search(query, k=6, min_score=0.5)
        session.query = query
        session.candidates = [s["id"] for s, _ in hits] or [s["id"] for s in self.schemes]

    def _candidates(self, session: Session) -> list[dict]:
        ids = session.candidates or [s["id"] for s in self.schemes]
        return [self.by_id[i] for i in ids if i in self.by_id]

    def next_field(self, session: Session) -> str | None:
        counts: Counter = Counter()
        for scheme in self._candidates(session):
            result = evaluate(scheme, session.profile)
            if result.status == "unknown":
                counts.update(f for f in result.missing if f not in session.skipped)
        if not counts:
            return None
        return max(counts, key=lambda f: (counts[f], -FIELD_ORDER.index(f)))

    def _next_step(self, session: Session, channel: str) -> Reply:
        nxt = self.next_field(session)
        all_ids = [s["id"] for s in self.schemes]
        if nxt is None and session.candidates != all_ids and not any(
                st == "eligible" for _, st in self.rank(session)):
            # The schemes the user asked about didn't work out: widen the search.
            session.candidates = all_ids
            nxt = self.next_field(session)
        if nxt is None or session.questions_asked >= MAX_QUESTIONS:
            return self._results(session, channel)
        session.questions_asked += 1
        return self._ask(session, nxt, channel)

    def _ask(self, session: Session, fld: str, channel: str, prefix: str = "") -> Reply:
        session.pending_field = fld
        text = t(fld, session.lang)
        if channel == "voice":
            if FIELD_TYPES[fld] == "bool":
                text += " " + t("dtmf_hint", session.lang)
            elif FIELD_TYPES[fld] == "int":
                text += " " + t("dtmf_number_hint", session.lang)
        if prefix:
            text = f"{prefix} {text}"
        return self._reply(session, text, expecting=fld)

    def rank(self, session: Session) -> list[tuple[dict, str]]:
        order = {sid: i for i, sid in enumerate(session.candidates)}
        rows = []
        for scheme in self.schemes:
            status = evaluate(scheme, session.profile).status
            if status == "eligible" or (status == "unknown" and scheme["id"] in order):
                rows.append((scheme, status))
        rows.sort(key=lambda r: (r[1] != "eligible", order.get(r[0]["id"], 99)))
        return rows

    def _results(self, session: Session, channel: str) -> Reply:
        session.stage = "done"
        session.pending_field = None
        lang = session.lang
        rows = self.rank(session)
        eligible = [s for s, st in rows if st == "eligible"]
        maybe = [s for s, st in rows if st == "unknown"]
        limit = 3 if channel == "voice" else 10

        if not eligible and not maybe:
            return self._reply(session, t("none_found", lang), done=True)

        lines = []
        if eligible:
            lines.append(t("results_header", lang))
            lines += [self._line(i, s, channel) for i, s in enumerate(eligible[:limit], 1)]
        if maybe and channel != "voice":
            lines.append(t("possibly_header", lang))
            lines += [self._line(i, s, channel) for i, s in enumerate(maybe[:limit], 1)]
        body = "\n".join(lines)
        if lang != "en" and self.llm.available:
            body = self.llm.translate(body, lang)
        text = f"{body}\n{t('disclaimer', lang)} {t('follow_up', lang)}"
        payload = [self._card(s, st) for s, st in rows]
        return self._reply(session, text, done=True, schemes=payload)

    @staticmethod
    def _line(i: int, s: dict, channel: str) -> str:
        if channel == "voice":
            return f"{i}. {s['name']}: {s['benefit']}"
        return f"{i}. {s['name']} - {s['benefit']} ({s['url']})"

    @staticmethod
    def _card(s: dict, status: str) -> dict:
        return {k: s.get(k) for k in ("id", "name", "benefit", "url", "how_to_apply")} | {
            "status": status}

    def _describe(self, scheme: dict, question: str, lang: str, channel: str) -> str:
        if "?" in question or re.search(r"\b(how|what|which|when|where|kaise|kya)\b", question,
                                         re.IGNORECASE):
            answer = self.llm.answer(question, [scheme], lang)
            if answer:
                return answer
        parts = [f"{scheme['name']}: {scheme['description']} {scheme['benefit']}",
                 f"{t('apply', lang)}: {scheme['how_to_apply']}"]
        if channel != "voice":
            parts.append(f"{t('documents', lang)}: {', '.join(scheme['documents'])}. {scheme['url']}")
        text = "\n".join(parts)
        return self.llm.translate(text, lang) if lang != "en" else text

    def _answer_freeform(self, text: str, english: str | None, lang: str) -> str:
        hits = [s for s, _ in self.retriever.search(english or text, k=3, min_score=0.5)]
        if hits:
            answer = self.llm.answer(text, hits, lang)
            if answer:
                return answer
        return t("follow_up", lang)

    def _reprompt(self, session: Session, channel: str) -> Reply:
        if session.pending_field:
            return self._ask(session, session.pending_field, channel,
                             prefix=t("didnt_catch", session.lang))
        return self._reply(session, t("greeting", session.lang))

    def _reply(self, session: Session, text: str, done: bool = False,
               expecting: str | None = None, schemes: list | None = None) -> Reply:
        session.history.append({"role": "assistant", "text": text})
        return Reply(text=text, lang=session.lang, done=done, expecting=expecting,
                     expecting_type=FIELD_TYPES.get(expecting) if expecting else None,
                     schemes=schemes or [], profile=dict(session.profile))
