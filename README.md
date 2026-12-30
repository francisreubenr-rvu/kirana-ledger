<p align="center">
  <a href="https://francisreubenr-rvu.github.io/kirana-ledger/"><img src="docs/assets/readme/banner.webp" alt="Kirana Voice Ledger. Keep the shop's credit book by talking. Say: Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye. Ramesh owes 240 rupees more, and 2 atta are sold for 570 rupees." width="100%"></a>
</p>

<p align="center">
  <a href="https://github.com/francisreubenr-rvu/kirana-ledger/actions/workflows/ci.yml"><img src="https://github.com/francisreubenr-rvu/kirana-ledger/actions/workflows/ci.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-f7b76d?labelColor=0b1a20" alt="MIT licence"></a>
</p>

A kirana owner's hands are always busy, and the credit book is made of paper. This is a voice ledger for the counter: hold a button, say what happened in Hindi, Kannada, Tamil, English or a mix, and it updates who owes what, the day's sales and the stock. Then it says back what it wrote.

**[Try it in your browser](https://francisreubenr-rvu.github.io/kirana-ledger/demo.html)**, no key or sign-up needed. &nbsp; **[Try the live voice demo](https://kirana-ledger-vercel-demo.vercel.app/)** &nbsp; **[Watch the film](Kirana_Voice_Ledger_Demo.mp4)** (2m 44s)

![The browser demo after one sentence. Ramesh's balance is now 240 rupees, atta stock has dropped from 12 to 10, and today's sales are 570 rupees.](docs/assets/readme/demo.webp)

<p align="center"><sub>One sentence, two entries. This is the browser demo, which runs entirely on the page.</sub></p>

## What you can say

| You say | What happens |
|---|---|
| "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye" | Ramesh owes ₹240 more, and two bags of atta are sold |
| "Lakshmi 300 kottru" | Lakshmi paid ₹300, confirmed in Kannada |
| "Murugan ku 200 kadan" | Murugan owes ₹200 more, confirmed in Tamil |
| "Fatima ko 3 Parle-G udhaar pe diye" | A sale on credit: stock down, balance up |
| "Suresh ka kitna baaki hai?" | It tells you what Suresh owes |
| "Aaj ka hisaab" | The day's total, ready to send on WhatsApp, with polite reminders |

If two customers are equally likely, it asks instead of guessing. [How it decides](notes/how-it-decides.md) covers names, payments and stock.

## How it works

```mermaid
flowchart LR
  A["Hold the button<br/>and speak"] --> B["Speech to text<br/>Sarvam Saaras v4"]
  B --> C["What was meant<br/>Sarvam 105B"]
  C --> D["The ledger<br/>SQLite"]
  D --> E["A fixed sentence<br/>of what was written"]
  E --> F["Said aloud<br/>Sarvam Bulbul v4"]
  C -.->|"no key or no internet"| G["Offline rules"] -.-> D
```

The spoken reply is a fixed sentence built from what was saved, not something the AI makes up, so a mistake is heard straight away.

## Run it

With Docker, no key needed:

```bash
git clone https://github.com/francisreubenr-rvu/kirana-ledger.git
cd kirana-ledger
docker compose up --build
```

Or with Python 3.12:

```bash
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
./run.sh
```

Open `http://localhost:8000`. Without a key it uses sample sentences and the offline rules. For real speech, run `cp .env.example .env` and add your `SARVAM_API_KEY`. Run the tests with `pytest -q`; they all work offline.

> [!WARNING]
> There's no sign-in yet. Run it only on a network you trust.

## The box

<img src="docs/assets/readme/box-concept.webp" alt="A picture of the planned counter box: a dark green case with a speaker and one round button, on a shop counter." width="480" align="right">

The plan is a small box for the counter: an ESP32-S3, a microphone, a speaker and one button, for about ₹1,000 in parts.

The picture shows the idea, not a finished product. The firmware is written, but it hasn't been compiled or run on real hardware yet.

[Parts, wiring and flashing](notes/hardware.md)

<br clear="right">

## Where it stands

- Works today: the browser demo, the server, the offline rules in four languages, and day summaries.
- Still to do: test the box, add an undo ("galti, cancel karo"), and have native speakers check the Kannada and Tamil replies.
- Two customers with the same name need a surname or a phone number.
- Browser voices for Kannada and Tamil are often missing, so the demo may stay silent in those.

## Files

```text
server/        the voice pipeline, ledger and offline rules (FastAPI)
web/           the page the server shows
vercel-demo/   the live voice demo
firmware/      code for the box
docs/          the website and browser demo
notes/         server, hardware, parser rules and demo script
samples/       test sentences with the entries they should make
tests/         including a check that the browser demo matches the server
```

More to read: [the server and its API](notes/server.md), [the pitch](PITCH.md), [the pitch deck](Kirana_Voice_Ledger_Pitch_Deck.pdf) and [a two-minute demo script](notes/demo-script.md).

## Team

Built for **India Runs on Voice 2026** (Scaler and Wispr Flow), Small Business track, by [Francis Reuben R](https://github.com/francisreubenr-rvu) and [Varun Devaraj](https://github.com/varundevarajrvu) of RV University, Bengaluru.

[MIT licence](LICENSE)
