"""Phone (IVR) channel: TwiML webhooks, compatible with Twilio and Exotel-style gateways.

Call flow:
  /ivr/incoming  -> language menu (DTMF 1-4)
  /ivr/language  -> greeting, then <Gather> speech + keypad
  /ivr/turn      -> each caller turn goes through the same DialogueManager
Low-bandwidth / noisy-line fallbacks: keypad input for yes/no and numbers,
re-prompts on silence, and a polite hang-up after repeated no-input.
"""
from xml.sax.saxutils import escape

from flask import Blueprint, Response, current_app, request

from ..core.i18n import LANGUAGE_MENU, LOCALES, t

bp = Blueprint("ivr", __name__)
MAX_SILENCE = 3
DIGIT_LANG = {str(i): code for i, (code, _) in enumerate(LANGUAGE_MENU, 1)}
_silence: dict[str, int] = {}


def _twiml(body: str) -> Response:
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><Response>{body}</Response>',
                    mimetype="text/xml")


def _say(text: str, lang: str) -> str:
    """Prefer our own TTS audio (better Indic voices); fall back to <Say>."""
    svc = current_app.extensions["ua"]
    base = current_app.config["PUBLIC_BASE_URL"]
    if base and svc.tts.available:
        name = svc.tts.synthesize(text, lang)
        if name:
            return f"<Play>{escape(base)}/api/audio/{escape(name)}</Play>"
    return f'<Say language="{LOCALES.get(lang, "en-IN")}">{escape(text)}</Say>'


def _gather(prompt: str, lang: str, expecting_type: str | None = None) -> str:
    attrs = (f'input="speech dtmf" action="/ivr/turn" method="POST" speechTimeout="auto" '
             f'language="{LOCALES.get(lang, "en-IN")}" timeout="6"')
    attrs += ' finishOnKey="#"' if expecting_type == "int" else ' numDigits="1"'
    return (f"<Gather {attrs}>{_say(prompt, lang)}</Gather>"
            f'<Redirect method="POST">/ivr/turn?silent=1</Redirect>')


@bp.post("/incoming")
def incoming():
    menu = "".join(f'<Say language="{LOCALES[code]}">{escape(text)}</Say>'
                   for code, text in LANGUAGE_MENU)
    return _twiml(f'<Gather input="dtmf" numDigits="1" action="/ivr/language" method="POST" '
                  f'timeout="8">{menu}</Gather><Redirect method="POST">/ivr/incoming</Redirect>')


@bp.post("/language")
def language():
    svc = current_app.extensions["ua"]
    lang = DIGIT_LANG.get(request.form.get("Digits", ""), "en")
    session = svc.sessions.get_or_create(request.form.get("CallSid"), lang)
    session.lang = lang
    reply = svc.dialogue.start(session)
    return _twiml(_gather(reply.text, lang))


@bp.post("/turn")
def turn():
    svc = current_app.extensions["ua"]
    call_sid = request.form.get("CallSid", "")
    session = svc.sessions.get_or_create(call_sid)
    lang = session.lang
    speech = (request.form.get("SpeechResult") or "").strip()
    digits = (request.form.get("Digits") or "").strip().rstrip("#")
    said = speech or digits

    if not said or request.args.get("silent"):
        _silence[call_sid] = _silence.get(call_sid, 0) + 1
        if _silence[call_sid] >= MAX_SILENCE:
            _silence.pop(call_sid, None)
            return _twiml(_say(t("goodbye", lang), lang) + "<Hangup/>")
        reply = svc.dialogue.handle(session, "", channel="voice")
        return _twiml(_gather(reply.text, lang, reply.expecting_type))

    _silence.pop(call_sid, None)
    if digits == "0" and session.stage == "done":
        return _twiml(_say(t("goodbye", lang), lang) + "<Hangup/>")
    reply = svc.dialogue.handle(session, said, channel="voice")
    return _twiml(_gather(reply.text, reply.lang, reply.expecting_type))
