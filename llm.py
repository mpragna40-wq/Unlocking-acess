"""LLaMA 3 via LangChain (Ollama locally, or Groq in the cloud).

Used for two things:
  1. Understanding free-form speech -> structured profile fields (JSON).
  2. Answering follow-up questions, grounded only in the scheme data we pass in.

If no provider is configured or the packages aren't installed, `available`
is False and the app falls back to the rule-based pipeline.
"""
from __future__ import annotations

import json
import logging
import re

from .i18n import LANGS
from .profile import CHOICES, FIELD_TYPES, coerce

log = logging.getLogger(__name__)

EXTRACT_PROMPT = """You extract facts about a person from what they said to a welfare-scheme helpline.
Return ONLY a JSON object. Include a key only if the person clearly stated it.
Allowed keys and values:
- age: integer
- gender: one of {gender}
- state: two-letter Indian state code (e.g. KA, TG, AP, TN, MH)
- area: one of {area}
- occupation: one of {occupation}
- annual_income: integer rupees per year (convert monthly to yearly, lakh = 100000)
- social_category: one of {social_category}
- has_bank_account, is_income_tax_payer, owns_farmland, has_lpg_connection,
  has_pucca_house, has_girl_child_under_10, is_household_head: true/false
The assistant just asked about: {expected}
The person said: "{text}"
JSON:"""

ANSWER_PROMPT = """You are a helpful government-scheme assistant for rural Indian citizens.
Answer the question using ONLY the scheme information below. If the answer isn't there,
say you are not sure and suggest the official website. Keep it under 80 words, simple words,
and reply in {language}.

Scheme information:
{context}

Question: {question}
Answer:"""


class LLM:
    def __init__(self, provider: str = "none", model: str = "llama3", temperature: float = 0.0):
        self.provider = (provider or "none").lower()
        self.model_name = model
        self.chat = None
        try:
            if self.provider == "ollama":
                from langchain_ollama import ChatOllama
                self.chat = ChatOllama(model=model, temperature=temperature)
            elif self.provider == "groq":
                from langchain_groq import ChatGroq
                self.chat = ChatGroq(model=model, temperature=temperature)
        except Exception as exc:  # missing package / bad config
            log.warning("LLM disabled (%s): %s", self.provider, exc)
            self.chat = None

    @property
    def available(self) -> bool:
        return self.chat is not None

    def _invoke(self, prompt: str) -> str:
        from langchain_core.messages import HumanMessage
        return self.chat.invoke([HumanMessage(content=prompt)]).content

    def extract_profile(self, text: str, expected: str | None) -> dict:
        if not self.available or not text.strip():
            return {}
        prompt = EXTRACT_PROMPT.format(
            expected=expected or "nothing specific", text=text.replace('"', "'"),
            **{k: sorted(v) for k, v in CHOICES.items()},
        )
        try:
            raw = self._invoke(prompt)
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            data = json.loads(match.group(0)) if match else {}
        except Exception as exc:
            log.warning("LLM extraction failed: %s", exc)
            return {}
        out = {}
        for key, value in data.items():
            if key in FIELD_TYPES:
                v = coerce(key, value)
                if v is not None:
                    out[key] = v
        return out

    def answer(self, question: str, schemes: list[dict], lang: str) -> str | None:
        if not self.available:
            return None
        context = json.dumps(
            [{k: s.get(k) for k in ("name", "description", "benefit", "documents",
                                    "how_to_apply", "url", "note")} for s in schemes],
            ensure_ascii=False, indent=1,
        )
        try:
            return self._invoke(ANSWER_PROMPT.format(
                language=LANGS.get(lang, "English"), context=context, question=question)).strip()
        except Exception as exc:
            log.warning("LLM answer failed: %s", exc)
            return None

    def translate(self, text: str, lang: str) -> str:
        if not self.available or lang == "en":
            return text
        try:
            return self._invoke(
                f"Translate into simple {LANGS[lang]}. Keep scheme names and numbers as they are. "
                f"Return only the translation.\n\n{text}").strip()
        except Exception:
            return text
