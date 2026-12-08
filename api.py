"""JSON API used by the web UI (and any mobile client)."""
import os
import tempfile

from flask import Blueprint, current_app, jsonify, request, send_from_directory

from ..core.i18n import LANGS

bp = Blueprint("api", __name__)


def services():
    return current_app.extensions["ua"]


def _lang(value):
    return value if value in LANGS else "en"


@bp.get("/health")
def health():
    svc = services()
    return jsonify(status="ok", llm=svc.dialogue.llm.available, tts=svc.tts.engine,
                   schemes=len(svc.dialogue.schemes))


@bp.get("/schemes")
def schemes():
    return jsonify(services().dialogue.schemes)


@bp.post("/session")
def new_session():
    svc = services()
    body = request.get_json(silent=True) or {}
    session = svc.sessions.get_or_create(lang=_lang(body.get("lang")))
    reply = svc.dialogue.start(session)
    return jsonify(session_id=session.id, **reply.to_dict())


@bp.post("/chat")
def chat():
    svc = services()
    body = request.get_json(silent=True) or {}
    message = (body.get("message") or "").strip()
    if not message:
        return jsonify(error="message is required"), 400
    session = svc.sessions.get_or_create(body.get("session_id"), _lang(body.get("lang")))
    if body.get("lang") in LANGS:
        session.lang = body["lang"]
    reply = svc.dialogue.handle(session, message)
    out = reply.to_dict()
    if body.get("speak"):
        out["audio_url"] = _speak(reply.text, reply.lang)
    return jsonify(session_id=session.id, **out)


@bp.post("/voice")
def voice():
    """Multipart upload: `audio` file (+ optional `session_id`, `lang`)."""
    svc = services()
    file = request.files.get("audio")
    if not file:
        return jsonify(error="audio file is required"), 400
    session = svc.sessions.get_or_create(request.form.get("session_id"),
                                         _lang(request.form.get("lang")))
    suffix = os.path.splitext(file.filename or "")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        file.save(tmp.name)
        path = tmp.name
    try:
        heard = svc.stt.transcribe(path, lang_hint=request.form.get("lang"))
    except Exception as exc:
        current_app.logger.exception("transcription failed")
        return jsonify(error=f"speech recognition unavailable: {exc}"), 503
    finally:
        os.unlink(path)

    session.lang = heard["lang"]
    reply = svc.dialogue.handle(session, heard["text"], english=heard["english"])
    return jsonify(session_id=session.id, transcript=heard["text"],
                   audio_url=_speak(reply.text, reply.lang), **reply.to_dict())


@bp.get("/audio/<path:name>")
def audio(name):
    return send_from_directory(services().tts.out_dir, name)


def _speak(text: str, lang: str):
    name = services().tts.synthesize(text, lang)
    return f"/api/audio/{name}" if name else None
