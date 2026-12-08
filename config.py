import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")  # ollama | groq | none
    LLM_MODEL = os.getenv("LLM_MODEL", "llama3")
    WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
    TTS_ENGINE = os.getenv("TTS_ENGINE", "gtts")  # gtts | coqui | none
    COQUI_MODEL = os.getenv("COQUI_MODEL")
    SESSION_TTL_SECONDS = int(os.getenv("SESSION_TTL_SECONDS", "1800"))
    AUDIO_DIR = os.path.abspath(os.getenv("AUDIO_DIR", "instance/audio"))
    PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")  # for IVR <Play>
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB audio uploads


class TestConfig(Config):
    TESTING = True
    LLM_PROVIDER = "none"
    TTS_ENGINE = "none"
    AUDIO_DIR = os.path.abspath("instance/test-audio")
