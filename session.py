"""In-memory conversation state with expiry.

Swap for Redis in production; the interface is deliberately tiny.
"""
from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field


@dataclass
class Session:
    id: str
    lang: str = "en"
    profile: dict = field(default_factory=dict)
    stage: str = "collecting"  # collecting | done
    pending_field: str | None = None
    skipped: set = field(default_factory=set)
    retries: int = 0
    questions_asked: int = 0
    query: str = ""  # what the user said they need help with (for ranking)
    candidates: list = field(default_factory=list)  # scheme ids in focus
    history: list = field(default_factory=list)
    updated_at: float = field(default_factory=time.time)

    def reset(self):
        lang = self.lang
        self.__init__(id=self.id, lang=lang)


class SessionStore:
    def __init__(self, ttl_seconds: int = 1800):
        self.ttl = ttl_seconds
        self._data: dict[str, Session] = {}
        self._lock = threading.Lock()

    def get_or_create(self, session_id: str | None = None, lang: str = "en") -> Session:
        with self._lock:
            self._evict()
            if session_id and session_id in self._data:
                s = self._data[session_id]
            else:
                s = Session(id=session_id or uuid.uuid4().hex, lang=lang)
                self._data[s.id] = s
            s.updated_at = time.time()
            return s

    def get(self, session_id: str) -> Session | None:
        with self._lock:
            return self._data.get(session_id)

    def _evict(self):
        cutoff = time.time() - self.ttl
        for sid in [k for k, v in self._data.items() if v.updated_at < cutoff]:
            del self._data[sid]
