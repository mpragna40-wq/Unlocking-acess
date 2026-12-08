import pytest

from app import create_app
from app.config import TestConfig


@pytest.fixture()
def client():
    return create_app(TestConfig).test_client()


def test_health(client):
    data = client.get("/api/health").get_json()
    assert data["status"] == "ok" and data["schemes"] >= 10


def test_chat_flow(client):
    start = client.post("/api/session", json={"lang": "en"}).get_json()
    sid = start["session_id"]
    r = client.post("/api/chat", json={"session_id": sid, "message": "I am a street vendor"}).get_json()
    assert r["session_id"] == sid
    assert r["done"] or r["expecting"]


def test_chat_requires_message(client):
    assert client.post("/api/chat", json={}).status_code == 400


def test_voice_requires_audio(client):
    assert client.post("/api/voice").status_code == 400


def test_ivr_flow(client):
    menu = client.post("/ivr/incoming").data.decode()
    assert "<Gather" in menu and "hi-IN" in menu
    greet = client.post("/ivr/language", data={"CallSid": "CA1", "Digits": "3"}).data.decode()
    assert 'language="kn-IN"' in greet
    turn = client.post("/ivr/turn", data={"CallSid": "CA1", "SpeechResult": "ನಾನು ರೈತ"}).data.decode()
    assert "<Gather" in turn


def test_ivr_hangs_up_after_silence(client):
    client.post("/ivr/language", data={"CallSid": "CA2", "Digits": "1"})
    for _ in range(2):
        assert "<Hangup/>" not in client.post("/ivr/turn", data={"CallSid": "CA2"}).data.decode()
    assert "<Hangup/>" in client.post("/ivr/turn", data={"CallSid": "CA2"}).data.decode()
