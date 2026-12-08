"""Lightweight BM25 retriever over scheme text (multilingual keywords included).

Pure Python, no vector DB: fast to start, works offline and on small servers.
"""
from __future__ import annotations

import math
import re
from collections import Counter

# \w alone misses Indic vowel signs/viramas, which would split words apart.
_TOKEN = re.compile(r"[\w\u0900-\u0DFF]+", re.UNICODE)


STOPWORDS = set("""a an the i am is are was were be to of in on for and or my me we our you your it
this that with from at by as do does did have has had i'm im want need tell about can could
please some any what how which who per year years rs own lakh crore""".split())


def tokenize(text: str) -> list[str]:
    return [t for t in (w.lower() for w in _TOKEN.findall(text or "")) if t not in STOPWORDS and not t.isdigit()]


def scheme_text(s: dict) -> str:
    return " ".join([
        s["name"], " ".join(s.get("aliases", [])), " ".join(s.get("tags", [])),
        s.get("keywords", ""), s.get("description", ""), s.get("benefit", ""),
    ])


class BM25Retriever:
    def __init__(self, schemes: list[dict], k1: float = 1.5, b: float = 0.75):
        self.schemes = schemes
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(scheme_text(s))) for s in schemes]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avgdl = sum(self.lengths) / max(len(self.docs), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query: str) -> list[tuple[dict, float]]:
        terms = tokenize(query)
        results = []
        for scheme, doc, length in zip(self.schemes, self.docs, self.lengths):
            s = 0.0
            for t in terms:
                tf = doc.get(t, 0)
                if tf:
                    s += self.idf[t] * tf * (self.k1 + 1) / (
                        tf + self.k1 * (1 - self.b + self.b * length / self.avgdl))
            results.append((scheme, s))
        return sorted(results, key=lambda x: x[1], reverse=True)

    def search(self, query: str, k: int = 5, min_score: float = 0.0) -> list[tuple[dict, float]]:
        return [(s, sc) for s, sc in self.score(query)[:k] if sc > min_score]

    def match_by_alias(self, text: str) -> dict | None:
        """Exact scheme mention, e.g. 'what is PM Kisan?'"""
        low = (text or "").lower()
        for s in self.schemes:
            for alias in [s["name"].lower(), *[a.lower() for a in s.get("aliases", [])]]:
                if alias.isascii():
                    if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", low):
                        return s
                elif alias in low:
                    return s
        return None
