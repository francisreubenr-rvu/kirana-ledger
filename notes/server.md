# The server

## With Sarvam (real voice)

```bash
cp .env.example .env      # set SARVAM_API_KEY=sk_...   (never commit .env; it's git-ignored)
./run.sh
```

`/health` shows what's live, e.g. `{"stt":"sarvam","llm":"sarvam","tts":"sarvam"}`.

API details used (checked against docs.sarvam.ai on 18 Nov 2026):

| Stage | Endpoint | Model / key params |
|---|---|---|
| STT | `POST https://api.sarvam.ai/speech-to-text` (multipart) | `model=saaras:v4`, `mode=codemix`, `language_code=unknown` (auto-detect), `keyterms=[...]` (v4 only, ≤50) |
| LLM | `POST https://api.sarvam.ai/v1/chat/completions` | `model=sarvam-105b`, OpenAI-style `tools` + `tool_choice:"auto"`, `reasoning_effort=low` |
| TTS | `POST https://api.sarvam.ai/text-to-speech` | `model=bulbul:v4-flash`, `speaker` per language, `speech_sample_rate=16000`, response `audios[0]` base64 WAV |

Auth on all three: header `api-subscription-key: <SARVAM_API_KEY>`.

Notes from the docs:
- The STT page lists `mode` as "only applicable when using saaras:v3" in one place, but describes v4 as supporting
  all modes including codemix. The client sends `mode=codemix` and, if the API rejects it with 400/422, retries once
  without it.
- "Bulbul V4" is `bulbul:v4-flash`. Its voices are persona ids (`shubh_hi_customer`, `chaitra_kn_conversation`,
  `gokul_ta_narration`, `simran_en_customer` are the defaults here). Override with `TTS_SPEAKER_HI/KN/TA/EN`.
- Sarvam also has `/v2/chat/completions` (same shape, more models). Point `LLM_URL` at it to use it.

### Swapping the language model

```bash
LLM_PROVIDER=sarvam   LLM_MODEL=sarvam-105b-conversations                 # lower-latency Sarvam variant
LLM_PROVIDER=openai   LLM_URL=https://openrouter.ai/api/v1/chat/completions LLM_MODEL=<id> OPENAI_API_KEY=<key>
LLM_PROVIDER=rules                                                          # offline parser even with a key
```

If the LLM call fails (timeout, 5xx, quota), the agent falls back to the rule parser for that utterance and
reports it under `warnings`, so the counter never goes silent.

## HTTP API

| Method | Path | In | Out |
|---|---|---|---|
| POST | `/voice` | raw WAV body (`Content-Type: audio/wav`) or multipart `file` | `audio/wav` + headers `X-Transcript`, `X-Reply` (URL-encoded), `X-Lang`, `X-Actions` |
| POST | `/voice/json` | same | JSON: transcript, lang, actions (tool, args, result), reply, `audio_b64`, timings |
| POST | `/text` | `{"text": "...", "lang": "kn"?, "speak": true}` | same JSON as above |
| GET | `/ledger` | | customers + balances, items + stock, recent sales and credit entries |
| GET | `/summary?day=YYYY-MM-DD` | | day totals + `whatsapp_text` |
| GET | `/reminders?lang=hi\|kn\|ta\|en` | | one reminder per customer who owes, with a `wa.me` share link |
| GET | `/health`, `/samples` · POST `/reset` | | modes · sample utterances · wipe and re-seed demo data |

v0 has no auth. Run it on a trusted LAN only.

## The GitHub Pages demo

`docs/` is served by GitHub Pages from `main`. `docs/js/kirana-core.js` is a line-by-line JavaScript port of
`rule_parser.py`, `ledger.py` (state in `localStorage`), `messages.py` and `tools.py`, including difflib's
fuzzy matching. To keep it honest:

```bash
python scripts/make_js_golden.py   # records what the Python code does for 88 utterances (37 samples + variants)
node tests/js_parity.mjs           # the JS port must match: tool calls, language, spoken replies, final ledger
python scripts/check_site.py       # no broken local links, anchors or assets
```

`pytest` runs the parity check too when `node` is installed. If you change the parser, ledger or templates,
regenerate the golden file and port the change to `kirana-core.js`; CI fails otherwise. After editing
`samples/utterances.json`, copy it to `docs/data/utterances.json`.

**Connecting the demo to a server.** The page calls `<backend>/health`, `/text`, `/ledger`, `/summary`,
`/reminders` and `/reset`. The server allows the Pages origin by default (`CORS_ORIGINS`, comma-separated, default
`https://francisreubenr-rvu.github.io,http://localhost:8000,http://127.0.0.1:8000`) and answers Chrome's
Private Network Access preflight, so `http://localhost:8000` works from the HTTPS page on the same machine.
A server on another machine must be reached over HTTPS (for example a cloudflared or ngrok tunnel); browsers block
plain-http calls from an HTTPS page.
