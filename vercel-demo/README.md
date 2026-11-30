# Munshi — Vercel Live Software Demo (Powered by Sarvam AI)

Deploy this folder directly on Vercel as the live interactive software demo for **Munshi (Kirana Voice Ledger)**.

## Deploy on Vercel in 30 Seconds

1. Open [vercel.com/new](https://vercel.com/new) and import `francisreubenr-rvu/kirana-ledger`.
2. Set **Root Directory** to `vercel-demo`.
3. Leave Framework Preset as **Other** (no build step required — zero build failures).
4. Under **Environment Variables**, add:
   - `SARVAM_API_KEY` = your Sarvam subscription key
5. Click **Deploy**.

## How It Works

- **With `SARVAM_API_KEY` set in Vercel:**
  - `POST /api/voice` runs **Sarvam Saaras v4** (`codemix` + live shop customer/item keyterms) → **Sarvam 105B** tool calling.
  - `POST /api/text` runs **Sarvam 105B** tool calling.
  - `POST /api/tts` synthesizes natural Hindi, Kannada, Tamil, and English confirmations via **Sarvam Bulbul v4-flash** (16 kHz WAV).
- **Without `SARVAM_API_KEY` (or if an API call fails):**
  - Automatically falls back to the built-in offline multilingual rule engine (`kirana-core.js`, 219 parity assertions with Python) and browser speech synthesis so the live link never breaks.
- **Per-visitor persistence:** Each visitor's shop ledger is saved in their browser's `localStorage` so multiple judges can test simultaneously without overwriting each other's khata.

## Local Dev & Tests

```bash
cd vercel-demo
npm test       # runs API & Sarvam request-shape tests offline
npm run dev    # http://127.0.0.1:3000
```
