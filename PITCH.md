# Kirana Voice Ledger — Pitch

**One line:** A ₹1,000 push-to-talk counter box that lets a kirana shop owner track udhaar (credit), sales, and stock by speaking Hinglish, Kannada, Tamil, or Hindi — and answers back aloud in the same language.

- **Track:** India Runs on Voice 2026 (Scaler × Wispr Flow) — Small Business Track
- **Team:** Francis Reuben R & Varun Devaraj (B.Tech CSE, RV University, Bengaluru)
- **GitHub:** https://github.com/francisreubenr-rvu/kirana-ledger
- **Live Demo:** https://francisreubenr-rvu.github.io/kirana-ledger/

---

## 1. Problem & Solution

### Problem
- **Udhaar leaks quietly:** India's neighbourhood kiranas run on daily informal credit recorded in paper khatas or the owner's memory. During peak hours, entries are missed, totals are added by hand, and reminding regulars to pay feels awkward.
- **Stock tracked by eye:** Fast-moving staples (atta, milk, oil, biscuits) are reordered only after a customer asks for an item that has already run out.
- **Existing apps assume free hands:** Digital khata and POS apps require stopping mid-sale, unlocking a phone, searching a customer, and typing amounts in English. With one hand on the weighing scale and the other handling cash, that step gets skipped.

### Solution
- **One physical button on the counter (~₹1,000 ESP32-S3 box):** Hold, speak one code-mixed sentence (*"Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye"*), release. Zero phone unlock, zero typing, literacy-neutral.
- **Multi-action voice → typed tools pipeline:** Sarvam Saaras v4 (codemix + shop-specific customer/product keyterms) transcribes the utterance; Sarvam 105B emits typed tool calls (`add_credit`, `record_payment`, `record_sale`, `update_stock`, `query_balance`, `daily_summary`) onto a SQLite ledger stored in integer paise.
- **Deterministic read-back:** Fixed language templates confirm exactly what was written (*"Ramesh के खाते में 240 रुपये उधार लिखा। कुल बाकी 240 रुपये।"*) via Sarvam Bulbul v4-flash — building trust without looking at a screen.
- **Closes the cash loop:** At closing time, *"Aaj ka hisaab"* produces a spoken summary plus a WhatsApp-ready daily report and polite, one-tap `wa.me` udhaar reminders in Hindi, Kannada, Tamil, or English.

---

## 2. Who It Is For & Market Size

- **Primary user:** Owners/operators of small kirana and neighbourhood grocery stores (daily revenue ₹5,000–₹35,000) who speak 1–2 regional languages mixed with English product terms, use WhatsApp daily, and rarely type forms.
- **Secondary users:** Family members/helpers covering the counter, and neighbourhood regulars who receive clear, polite WhatsApp reminders instead of awkward verbal follow-ups.

### Market Size (India)
- **TAM (~12–13 million shops):** Independent kirana & neighbourhood general stores account for ~80%+ of India's ~$600B+ grocery retail market; the vast majority still rely on paper credit books.
- **SAM (~3.5 million shops):** Urban and semi-urban kiranas with daily credit customers, an owner smartphone on WhatsApp, and Wi-Fi or 4G hotspot availability.
- **SOM (10,000–25,000 shops in 18 months):** Initial beachhead in Bengaluru, Chennai, and Tier-2 Karnataka / Tamil Nadu / Hindi-belt retail clusters.

---

## 3. Dependencies, Costs & Failure Resilience

Every cloud service sits behind a small, swappable Python interface so the shop counter never goes silent if a vendor becomes costly or goes down:

| Layer | Primary Service (v0) | Est. Cost / Shop / Month (~80 short utterances/day) | If It Gets Costly or Stops Working |
|---|---|---|---|
| **STT** | Sarvam Saaras v4 (`codemix` + keyterms) | ~₹15–25 | Swappable `STT` class drops in **AI4Bharat IndicConformer / Bhashini API / Whisper large-v3-turbo (Groq or self-hosted)**, or local quantized Whisper/Vosk for offline continuity. |
| **LLM Planner** | Sarvam 105B (`tool_choice: auto`) | ~₹8–15 | Swappable `ChatToolPlanner` switches to **any OpenAI-compatible model** (Gemini Flash, Llama, Qwen, self-hosted vLLM/Ollama) via 1 env var (`LLM_PROVIDER=openai`), **plus automatic zero-cost fallback to our built-in offline rule parser (`server/rule_parser.py`)** already live today. |
| **TTS** | Sarvam Bulbul v4-flash (16 kHz WAV) | ~₹8–15 | Swappable `TTS` class falls back to **Bhashini / AI4Bharat Indic-TTS / self-hosted Piper / pre-cached phrase+number audio clips**, plus browser SpeechSynthesis & safe chime fallback on failure. |
| **WhatsApp** | Free `wa.me` deep links | ₹0 | No WhatsApp Business API dependency or per-message fee; owner taps once to send from their own WhatsApp. |
| **Hardware** | Commodity ESP32-S3 + INMP441 + MAX98357A | ~₹1,000 one-time | Multi-source off-the-shelf components (no custom ASIC); the web UI also works directly on any spare phone/tablet with zero hardware. |

**Unit economics:** Combined cloud API cost is roughly **₹30–55/shop/month** (and drops further as routine utterances hit the offline rule parser first). At **₹99–149/month** SaaS (with hardware at cost or bundled), recovering a single forgotten ₹200 udhaar pays for the product every month with **>60% gross margin**.

---

## 4. Launch Plan & Growth

1. **Phase 1 — Hyperlocal Pilot (First 25–50 shops, Months 1–2):**
   - Door-to-door onboarding around RV University and South Bengaluru residential wards.
   - Free 30-day pilot with pre-flashed counter boxes (and zero-hardware browser/phone mode for immediate trial).
   - Track weekly active utterances, udhaar entries captured, cash collected via reminders, and real-world vernacular STT edge cases.
2. **Phase 2 — Distributor & Association Channel (500 shops, Months 3–6):**
   - Partner with FMCG sub-distributors, wholesale mandi sales reps (Yeshwanthpur / KR Market), and local Kirana Vyapar Mandals who already visit 50+ shops weekly.
   - Offer a distributor referral incentive + low-friction ₹999 counter box + ₹99/month subscription.
3. **Phase 3 — WhatsApp Viral Loop & Pan-India Languages (10,000+ shops, Months 6–18):**
   - Built-in organic distribution: polite udhaar reminders and closing summaries include a subtle *"Sent via Kirana Voice Ledger"* line seen by customers and neighbouring store owners.
   - Expand language templates from Hindi, Kannada, Tamil, and English to Telugu, Marathi, Gujarati, and Bengali on the same pipeline.

---

## 5. What Exists in the Working Prototype Today

- **One-command Docker setup:** `docker compose up --build` serves the full app on `http://localhost:8000` with **zero `.env` or API keys required**.
- **Backend (`server/`):** FastAPI app (`/voice`, `/voice/json`, `/text`, `/ledger`, `/summary`, `/reminders`, `/health`), SQLite ledger in integer paise, 6 typed tools, Sarvam STT/LLM/TTS clients, OpenAI-compatible swap, offline Hinglish/Kannada/Tamil/English rule parser, and graceful LLM/STT/TTS fallbacks.
- **Web & Live Demo (`web/`, `docs/`):** Push-to-talk counter UI + static GitHub Pages in-browser demo with a verified JS port of the parser and ledger.
- **Firmware (`firmware/kirana_box/`):** ESP32-S3 Arduino 3.x (`ESP_I2S`) push-to-talk WAV client (ready to flash for the finale).
- **Automated Verification:** **164 passing pytest tests** (37 sample utterances + provider/API/resilience tests) + **219 JS-vs-Python parity assertions** + static site link checks in GitHub Actions CI.
