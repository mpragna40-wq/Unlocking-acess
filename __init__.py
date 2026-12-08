import logging
from dataclasses import dataclass

from flask import Flask

from .config import Config
from .core.dialogue import DialogueManager
from .core.llm import LLM
from .core.session import SessionStore
from .core.speech import SpeechToText, TextToSpeech


@dataclass
class Services:
    dialogue: DialogueManager
    sessions: SessionStore
    stt: SpeechToText
    tts: TextToSpeech


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    logging.basicConfig(level=logging.INFO)

    cfg = app.config
    llm = LLM(cfg["LLM_PROVIDER"], cfg["LLM_MODEL"])
    app.extensions["ua"] = Services(
        dialogue=DialogueManager(llm=llm),
        sessions=SessionStore(cfg["SESSION_TTL_SECONDS"]),
        stt=SpeechToText(cfg["WHISPER_MODEL"]),
        tts=TextToSpeech(cfg["TTS_ENGINE"], cfg["AUDIO_DIR"], cfg["COQUI_MODEL"]),
    )
    app.logger.info("LLM: %s (%s)", "on" if llm.available else "off (rule-based mode)",
                    cfg["LLM_PROVIDER"])

    from .routes.api import bp as api_bp
    from .routes.ivr import bp as ivr_bp
    from .routes.web import bp as web_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(ivr_bp, url_prefix="/ivr")
    return app
