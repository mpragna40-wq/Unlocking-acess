# Unlocking Access — Voice AI for Welfare Scheme Discovery

Many people who qualify for government welfare schemes never claim them, because the
information is scattered, in English, and hidden behind websites. **Unlocking Access** is a
multilingual voice assistant that people can **talk to** (web or a normal phone call) in
**English, Hindi, Kannada or Telugu**. It asks a few simple questions, works out
which schemes they may be eligible for, and explains how to apply.

```
 Caller / browser ──► Whisper (speech → text, + English translation)
                          │
                          ▼
        ┌──────── Dialogue Manager (multi-turn, per-session context) ────────┐
        │  1. Understand : rule-based slot extraction  +  LLaMA 3 (LangChain)│
        │  2. Retrieve   : BM25 over scheme data (multilingual keywords)     │
        │  3. Decide     : 3-valued eligibility engine → next best question  │
        │  4. Respond    : localized question / results / grounded answer    │
        └────────────────────────────────────────────────────────────────────┘
                          │
                          ▼
             Google TTS / Coqui (text → speech) ──► browser audio or IVR <Play>
```

## Features

- **Voice in, voice out**: Whisper speech recognition, gTTS or Coqui speech output.
- **4 languages**: questions and answers in English, हिंदी, ಕನ್ನಡ, తెలుగు. The language is picked up
  automatically from the script the user speaks or types in.
- **Hybrid rule-based + LLM engine**
  - Eligibility is **deterministic**: rules in `schemes.json`, evaluated as *eligible / ineligible /
    unknown*. The LLM never decides eligibility, so it can't make up benefits.
  - **Smart questioning**: it asks the question that settles the most candidate schemes first,
    so most users finish in 3 to 6 questions instead of filling in a 14-field form.
  - **LLaMA 3 via LangChain** (Ollama locally or Groq in the cloud) turns free-form speech into
    profile facts and answers follow-up questions using only the scheme data.
  - **Works without an LLM**: set `LLM_PROVIDER=none` and the rule-based pipeline still works, which
    suits low-cost or offline deployments.
- **Phone / IVR channel** (`/ivr/*`): TwiML webhooks with a language menu, speech plus keypad input,
  "press 1 for yes / 2 for no" and typed numbers for noisy, low-bandwidth lines, re-prompts on
  silence, and hang-up after repeated no-input.
- **Context retention**: per-session memory of answers, retries, and corrections ("actually I'm 45").
- **15 central and Karnataka schemes**: PM-KISAN, Ayushman Bharat, Ujjwala, PMAY-G/U, old-age pension,
  Sukanya Samriddhi, Atal Pension, PMJJBY, PMSBY, PM SVANidhi, Stand-Up India, Post-Matric
  Scholarship (SC), Gruha Lakshmi, MGNREGA. To add a scheme, add a JSON entry; no code changes are needed.

## Quick start

```bash
git clone https://github.com/mpragna40-wq/unlocking-access.git
cd unlocking-access
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                         # needs ffmpeg for Whisper
cp .env.example .env

# Optional: local LLaMA 3
ollama pull llama3

python run.py
# open http://localhost:5000
```

Text-only mode (no GPU, no downloads): `pip install flask python-dotenv pytest`,
set `LLM_PROVIDER=none` and `TTS_ENGINE=none`.

## API

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/session` | Start a conversation `{lang}` → greeting + `session_id` |
| POST | `/api/chat` | `{session_id, message, lang?, speak?}` → reply, next question, matched schemes |
| POST | `/api/voice` | multipart `audio` (+`session_id`) → transcript, reply, `audio_url` |
| GET | `/api/schemes` | All scheme data |
| GET | `/api/health` | Status (LLM on/off, TTS engine) |
| POST | `/ivr/incoming` | Phone gateway webhook (Twilio-compatible TwiML) |

```bash
curl -X POST localhost:5000/api/chat -H "Content-Type: application/json" \
  -d '{"message": "I am a 45 year old farmer from a village in Mandya and I own land"}'
```

### Connecting a phone number (IVR)

1. Expose the server: `ngrok http 5000`, then set `PUBLIC_BASE_URL` to the ngrok URL.
2. In Twilio (or another TwiML-compatible gateway), set the number's *Voice webhook* to
   `POST https://<your-url>/ivr/incoming`.

## Project structure

```
app/
  core/
    profile.py      # profile fields + multilingual rule-based extraction
    eligibility.py  # 3-valued rule engine (supports AND + "any of" rules)
    retriever.py    # BM25 retrieval + scheme name matching
    dialogue.py     # multi-turn dialogue manager (the brain)
    llm.py          # LLaMA 3 via LangChain: extraction + grounded answers
    speech.py       # Whisper STT, gTTS / Coqui TTS
    i18n.py         # prompts in en / hi / kn / te
    session.py      # session store with expiry
  routes/           # api.py (JSON), ivr.py (phone), web.py (UI)
  data/schemes.json
  templates/, static/  # push-to-talk web UI
tests/              # pytest: extraction, eligibility, retrieval, dialogue, API, IVR
```

## Tests

```bash
pytest -q
```

## Limitations and next steps

- Scheme rules are **simplified**. For example, Ayushman Bharat really uses SECC / ration-card lists, and
  income is only a proxy here. Always confirm on the official portal.
- Sessions live in memory; use Redis for multi-instance deployments.
- Next steps: more state schemes, Aadhaar-free document checklists by SMS, and an offline Vosk/IndicWhisper model.

## License

MIT
