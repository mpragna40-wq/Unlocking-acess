"""Speech in (Whisper) and speech out (Google TTS or Coqui).

Both are loaded lazily so the text API and tests run without them.
"""
from __future__ import annotations

import logging
import os
import uuid

log = logging.getLogger(__name__)

SUPPORTED = {"en", "hi", "kn", "te"}


class SpeechToText:
    def __init__(self, model_name: str = "base"):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            import whisper  # openai-whisper; needs ffmpeg on PATH
            self._model = whisper.load_model(self.model_name)
        return self._model

    def transcribe(self, audio_path: str, lang_hint: str | None = None) -> dict:
        """Returns {"text", "lang", "english"}.

        `english` is Whisper's translation to English, which makes the
        rule-based extractor work even for Kannada/Telugu speech.
        """
        model = self._load()
        opts = {"language": lang_hint} if lang_hint in SUPPORTED else {}
        result = model.transcribe(audio_path, fp16=False, **opts)
        lang = result.get("language") or lang_hint or "en"
        text = result.get("text", "").strip()
        english = text
        if lang != "en":
            try:
                english = model.transcribe(audio_path, task="translate", fp16=False,
                                           language=lang).get("text", "").strip()
            except Exception as exc:
                log.warning("Whisper translate failed: %s", exc)
        return {"text": text, "lang": lang if lang in SUPPORTED else "en", "english": english}


class TextToSpeech:
    def __init__(self, engine: str = "gtts", out_dir: str = "instance/audio",
                 coqui_model: str | None = None):
        self.engine = (engine or "none").lower()
        self.out_dir = out_dir
        self.coqui_model = coqui_model or "tts_models/multilingual/multi-dataset/xtts_v2"
        self._coqui = None
        os.makedirs(out_dir, exist_ok=True)

    @property
    def available(self) -> bool:
        return self.engine in {"gtts", "coqui"}

    def synthesize(self, text: str, lang: str) -> str | None:
        """Write an audio file and return its file name (or None)."""
        if not self.available or not text.strip():
            return None
        try:
            if self.engine == "gtts":
                from gtts import gTTS
                name = f"{uuid.uuid4().hex}.mp3"
                gTTS(text=text, lang=lang if lang in SUPPORTED else "en", tld="co.in").save(
                    os.path.join(self.out_dir, name))
                return name
            if self.engine == "coqui":
                if self._coqui is None:
                    from TTS.api import TTS
                    self._coqui = TTS(self.coqui_model)
                name = f"{uuid.uuid4().hex}.wav"
                self._coqui.tts_to_file(text=text, language=lang,
                                        file_path=os.path.join(self.out_dir, name))
                return name
        except Exception as exc:  # network down, model missing, etc.
            log.warning("TTS failed (%s): %s", self.engine, exc)
        return None
