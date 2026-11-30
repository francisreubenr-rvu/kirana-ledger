"""Build Kirana_Voice_Ledger_Pitch_Deck.pdf: Munshi (Kirana Voice Ledger) Round 2 Idea Deck.

Design principles:
- Strict website colour scheme without pink: nocturnal teal (#10242c / #1b3c48), warm cream (#f7f0e1 / #fffdf8),
  warm amber-gold (#e7a442 / #c47a18), and forest moss green (#2d6a3e / #72ba7e).
- Zero em dashes anywhere (asserted programmatically).
- Concise bullet points (no walls of prose) paired with real photography, live UI capture,
  inline SVG charts, scales, and proportional diagrams.
- 100% clean selectable vector PDF text.

Usage:
    python3 scripts/build_pitch_deck.py
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
OUT_PDF = ROOT / "Kirana_Voice_Ledger_Pitch_Deck.pdf"


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def build_html() -> str:
    f_silk = _b64(ASSETS / "fonts" / "silkscreen-latin.woff2")
    img_box = _b64(ASSETS / "munshi_box.jpg")
    img_counter = _b64(ASSETS / "kirana_counter.jpg")
    img_app = _b64(ASSETS / "app_screenshot.png")
    img_device = _b64(ASSETS / "device.png")

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Munshi (Kirana Voice Ledger) | Round 2 Idea Deck</title>
<style>
@font-face {{
  font-family: "Silkscreen";
  font-style: normal;
  font-weight: 400;
  src: url("data:font/woff2;base64,{f_silk}") format("woff2");
}}

@page {{
  size: 1280px 720px;
  margin: 0;
}}

:root {{
  --bg-dark: #0f232b;
  --bg-dark-2: #173540;
  --bg-cream: #f7f0e1;
  --bg-paper: #fffdf8;
  --bg-tint: #eee2ca;
  --teal: #1b4352;
  --teal-soft: #2e6478;
  --amber: #e7a442;
  --amber-deep: #b86c14;
  --moss: #2d6a3e;
  --moss-bright: #74be82;
  --ink: #0f222a;
  --body: #243b45;
  --muted: #4f6772;
  --light-text: #f7f1e5;
  --light-muted: #b8cdd4;
  --hairline-dark: rgba(247, 241, 229, 0.14);
  --hairline-light: rgba(15, 34, 42, 0.13);
  --display: "Space Grotesk", "Inter", "Liberation Sans", sans-serif;
  --sans: "Inter", "Liberation Sans", "FreeSans", sans-serif;
  --brand-px: "Silkscreen", monospace;
  --mono: "DejaVu Sans Mono", "Liberation Mono", monospace;
}}

* {{
  box-sizing: border-box;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
html, body {{
  margin: 0;
  padding: 0;
  font-family: var(--sans);
  background: var(--bg-dark);
  color: var(--ink);
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
}}

.slide {{
  width: 1280px;
  height: 720px;
  position: relative;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
  display: flex;
  flex-direction: column;
  padding: 36px 56px 32px;
}}
.slide:last-child {{ page-break-after: auto; break-after: auto; }}
.slide.light {{ background: var(--bg-cream); color: var(--ink); }}
.slide.dark {{ background: linear-gradient(150deg, #0f232b 0%, #173540 100%); color: var(--light-text); }}

/* clean teal / amber / moss bottom bar (zero pink) */
.horizon {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 7px;
  background: linear-gradient(90deg, var(--teal) 0%, var(--teal) 56%, var(--amber) 56%, var(--amber) 82%, var(--moss) 82%, var(--moss) 100%);
}}

.rail {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 10px; margin-bottom: 18px; border-bottom: 1.5px solid var(--hairline-light);
}}
.slide.dark .rail {{ border-bottom-color: var(--hairline-dark); }}
.rail-kicker {{
  font-family: var(--brand-px); font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--amber-deep);
}}
.slide.dark .rail-kicker {{ color: var(--amber); }}
.rail-meta {{
  font-size: 12px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted);
}}
.slide.dark .rail-meta {{ color: var(--light-muted); }}

h1.h {{
  font-family: var(--display); font-weight: 700; font-size: 34px; line-height: 1.14;
  letter-spacing: -0.025em; margin: 0 0 18px; color: var(--ink);
}}
.slide.dark h1.h {{ color: #fffaf0; }}
h1.h .accent {{ color: var(--amber-deep); }}
.slide.dark h1.h .accent {{ color: var(--amber); }}

.foot {{
  margin-top: auto; padding-top: 12px; display: flex; justify-content: space-between; align-items: center;
  border-top: 1.5px solid var(--hairline-light); font-size: 12px; font-weight: 600; color: var(--muted);
}}
.slide.dark .foot {{ border-top-color: var(--hairline-dark); color: var(--light-muted); }}
.foot .pg {{ font-family: var(--brand-px); font-size: 12px; letter-spacing: 0.06em; }}

.card {{
  background: var(--bg-paper); border: 1.5px solid var(--hairline-light); border-top: 4px solid var(--teal);
  padding: 18px 20px; box-shadow: 0 6px 18px rgba(15, 34, 42, 0.05);
}}
.card.amber {{ border-top-color: var(--amber); }}
.card.moss {{ border-top-color: var(--moss); }}

.card-dark {{
  background: rgba(11, 26, 32, 0.74); border: 1.5px solid rgba(231, 164, 66, 0.22);
  border-top: 4px solid var(--amber); padding: 18px 20px;
}}
.card-dark.moss {{ border-top-color: var(--moss-bright); }}
.card-dark.teal {{ border-top-color: var(--teal-soft); }}

.card h2, .card-dark h2 {{
  font-family: var(--display); font-weight: 700; font-size: 17px; letter-spacing: -0.015em; margin: 0 0 10px; color: var(--ink);
}}
.card-dark h2 {{ color: #fffaf0; }}
.card h3 {{
  font-family: var(--brand-px); font-weight: 400; font-size: 10.5px; letter-spacing: 0.07em;
  text-transform: uppercase; color: var(--amber-deep); margin: 0 0 5px;
}}
.card ul, .card-dark ul {{ margin: 0; padding-left: 18px; font-size: 14px; line-height: 1.5; }}
.card ul {{ color: var(--body); }}
.card-dark ul {{ color: #d6e4e8; }}
.card li, .card-dark li {{ margin-bottom: 7px; }}
.card li:last-child, .card-dark li:last-child {{ margin-bottom: 0; }}
.card li strong {{ color: var(--ink); }}
.card-dark li strong {{ color: #fffaf0; }}

code {{
  font-family: var(--mono); font-size: 0.88em; background: rgba(15, 34, 42, 0.08); padding: 1px 5px; border-radius: 3px;
}}
.slide.dark code {{ background: rgba(231, 164, 66, 0.16); color: var(--amber); }}

.g2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
.g3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
.g4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }}

/* ==================== SLIDE 1: COVER ==================== */
.slide.cover {{ padding: 0; background: #0d1f26; color: #fffaf0; }}
.cover-bg {{
  position: absolute; inset: 0;
  background:
    linear-gradient(96deg, #0b1c23 0%, #0d2129 44%, rgba(13, 33, 41, 0.84) 56%, rgba(13, 33, 41, 0.18) 76%, rgba(13, 33, 41, 0.05) 100%),
    linear-gradient(180deg, rgba(10, 23, 29, 0.62) 0%, rgba(10, 23, 29, 0.0) 24%, rgba(10, 23, 29, 0.0) 76%, rgba(10, 23, 29, 0.90) 100%),
    url("data:image/jpeg;base64,{img_box}") right center / cover no-repeat;
}}
.cover-wrap {{
  position: relative; z-index: 2; display: flex; flex-direction: column; height: 100%; padding: 38px 60px 34px;
}}
.cover-top {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 14px; border-bottom: 1.5px solid rgba(247, 241, 229, 0.16);
}}
.cover-event {{ font-family: var(--brand-px); font-size: 12px; letter-spacing: 0.1em; color: var(--amber); }}
.cover-theme {{
  font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  background: rgba(11, 28, 35, 0.88); color: #fffaf0; padding: 6px 14px;
  border: 1.5px solid rgba(231, 164, 66, 0.6);
}}
.cover-body {{ margin: auto 0; max-width: 640px; padding: 8px 0; }}
.cover-bar {{ width: 56px; height: 5px; background: var(--amber); margin-bottom: 16px; }}
.cover-brand {{ font-family: var(--brand-px); font-size: 13.5px; letter-spacing: 0.12em; color: var(--amber); margin-bottom: 12px; }}
.cover-title {{
  font-family: var(--display); font-weight: 700; font-size: 56px; line-height: 1.04;
  letter-spacing: -0.035em; margin: 0 0 20px; color: #fffaf0;
}}
.cover-title .hl {{ color: var(--amber); }}
.cover-points {{
  list-style: none; padding: 0; margin: 0 0 28px; display: flex; flex-direction: column; gap: 9px;
}}
.cover-points li {{
  font-size: 17px; color: #e4eff2; padding-left: 18px; position: relative; line-height: 1.4;
}}
.cover-points li::before {{
  content: ""; position: absolute; left: 0; top: 9px; width: 7px; height: 7px; background: var(--moss-bright);
}}
.cover-metrics {{
  display: flex; max-width: 560px; border-top: 1.5px solid rgba(247, 241, 229, 0.22); padding-top: 18px;
}}
.cover-metric {{
  flex: 1; padding-right: 18px; margin-right: 18px; border-right: 1.5px solid rgba(247, 241, 229, 0.18);
}}
.cover-metric:last-child {{ border-right: 0; margin-right: 0; padding-right: 0; }}
.cover-metric strong {{
  display: block; font-family: var(--display); font-size: 24px; font-weight: 700; color: #fffaf0; letter-spacing: -0.02em; margin-bottom: 2px;
}}
.cover-metric span {{ display: block; font-size: 12.5px; color: #bdd0d6; }}
.cover-bottom {{
  display: flex; justify-content: space-between; align-items: flex-end;
  padding-top: 14px; border-top: 1.5px solid rgba(247, 241, 229, 0.18); font-size: 13.5px; color: #d7e5e9;
}}
.cover-bottom strong {{ color: var(--amber); font-weight: 600; }}
.cover-links {{ text-align: right; font-family: var(--mono); font-size: 12.5px; line-height: 1.55; color: #fffaf0; }}

/* photo frames */
.photo-box {{
  background: var(--bg-dark); border: 1.5px solid var(--hairline-light); overflow: hidden;
  display: flex; flex-direction: column;
}}
.photo-box img {{ width: 100%; height: 225px; object-fit: cover; display: block; }}
.photo-cap {{ padding: 11px 16px; font-size: 12.8px; color: #d5e4e8; background: var(--bg-dark); }}
.photo-cap strong {{ color: var(--amber); }}

/* chart card */
.chart-box {{
  background: var(--bg-paper); border: 1.5px solid var(--hairline-light); border-top: 4px solid var(--amber);
  padding: 16px 20px;
}}
.chart-title {{
  font-family: var(--display); font-size: 15.5px; font-weight: 700; color: var(--ink); margin: 0 0 10px;
}}
.chart-sub {{ font-size: 12px; color: var(--muted); font-weight: 500; margin-left: 8px; }}

/* tables */
table.clean {{
  width: 100%; border-collapse: collapse; background: var(--bg-paper);
  border: 1.5px solid var(--hairline-light); font-size: 13px;
}}
table.clean th {{
  background: var(--bg-dark); color: #fffaf0; font-family: var(--display); font-weight: 700;
  font-size: 12.5px; text-align: left; padding: 9px 12px;
}}
table.clean td {{
  padding: 8.5px 12px; border-bottom: 1px solid var(--hairline-light); vertical-align: top; line-height: 1.38; color: var(--body);
}}
table.clean tbody tr:nth-child(even) {{ background: #faf5ea; }}
table.clean td:first-child {{ font-family: var(--display); font-weight: 700; color: var(--ink); white-space: nowrap; }}
.chip {{
  display: inline-block; font-family: var(--mono); font-size: 11px; font-weight: 700;
  background: var(--bg-tint); color: var(--teal); padding: 2px 6px; border: 1px solid rgba(27, 67, 82, 0.25);
}}

/* solution utterance bar */
.utter-bar {{
  background: var(--bg-cream); color: var(--ink); padding: 12px 20px; border-left: 6px solid var(--amber);
  margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; gap: 18px;
}}
.utter-bar .u-say {{ font-family: var(--display); font-size: 19px; font-weight: 700; color: var(--ink); }}
.utter-bar .u-out {{ font-size: 13.2px; font-weight: 700; color: var(--moss); text-align: right; }}

/* pipeline */
.pipe {{ display: grid; grid-template-columns: 1fr 18px 1fr 18px 1fr 18px 1fr 18px 1fr; align-items: stretch; margin-bottom: 16px; }}
.p-box {{ background: var(--bg-cream); color: var(--ink); padding: 12px 13px; border-top: 4px solid var(--amber); }}
.p-box .p-n {{ font-family: var(--brand-px); font-size: 10.5px; color: var(--amber-deep); margin-bottom: 4px; }}
.p-box strong {{ display: block; font-family: var(--display); font-size: 15px; color: var(--ink); margin-bottom: 3px; }}
.p-box span {{ display: block; font-size: 12.2px; line-height: 1.35; color: var(--body); }}
.p-arr {{ display: flex; align-items: center; justify-content: center; font-family: var(--display); font-size: 18px; font-weight: 700; color: var(--amber); }}

.cta-strip {{
  margin-top: 14px; background: var(--bg-cream); color: var(--ink); padding: 14px 20px; border-left: 6px solid var(--amber);
  display: grid; grid-template-columns: 1.2fr 1.2fr 1fr; gap: 16px; align-items: center;
}}
.cta-strip .ct-lbl {{ display: block; font-family: var(--brand-px); font-size: 10.5px; color: var(--amber-deep); margin-bottom: 3px; }}
.cta-strip .ct-val {{ font-family: var(--mono); font-size: 12.8px; font-weight: 700; color: var(--ink); }}
</style>
</head>
<body>

<!-- ==================== SLIDE 1: COVER ==================== -->
<section class="slide cover">
  <div class="cover-bg"></div>
  <div class="cover-wrap">
    <div class="cover-top">
      <span class="cover-event">INDIA RUNS ON VOICE 2026 / ROUND 2</span>
      <span class="cover-theme">Theme: Livelihoods &amp; Small Business</span>
    </div>

    <div class="cover-body">
      <div class="cover-bar"></div>
      <div class="cover-brand">MUNSHI / KIRANA VOICE LEDGER</div>
      <h1 class="cover-title">The talking counter<br><span class="hl">for India's kiranas.</span></h1>
      <ul class="cover-points">
        <li>Replaces the one-way UPI soundbox with a box that listens and books</li>
        <li>Records udhaar, sales, and stock by voice in 4 Indian languages</li>
        <li>Sends WhatsApp closing summaries and polite customer reminders</li>
      </ul>

      <div class="cover-metrics">
        <div class="cover-metric">
          <strong>~₹1,000</strong>
          <span>ESP32-S3 counter box BOM</span>
        </div>
        <div class="cover-metric">
          <strong>4 Languages</strong>
          <span>Hinglish / KN / TA / EN</span>
        </div>
        <div class="cover-metric">
          <strong>0 API Keys</strong>
          <span>Docker 1-command offline run</span>
        </div>
      </div>
    </div>

    <div class="cover-bottom">
      <div>
        <strong>Team:</strong> Francis Reuben R &amp; Varun Devaraj<br>
        B.Tech CSE, RV University, Bengaluru
      </div>
      <div class="cover-links">
        github.com/francisreubenr-rvu/kirana-ledger<br>
        francisreubenr-rvu.github.io/kirana-ledger/
      </div>
    </div>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 2: THE PROBLEM (PHOTO + TIME SCALE CHART) ==================== -->
<section class="slide light">
  <div class="rail">
    <span class="rail-kicker">01 / The Problem</span>
    <span class="rail-meta">Munshi (Kirana Voice Ledger) / Livelihoods &amp; Small Business</span>
  </div>
  <h1 class="h">Soundboxes shout payments, <span class="accent">then the book stays manual.</span></h1>

  <div class="g2" style="flex:1;align-items:stretch;">
    <div style="display:flex;flex-direction:column;gap:16px;">
      <div class="photo-box">
        <img src="data:image/jpeg;base64,{img_counter}" alt="Busy Bengaluru kirana shop counter">
        <div class="photo-cap"><strong>Real counter friction:</strong> One hand weighs goods, the other hands change. Nobody unlocks a phone to type.</div>
      </div>

      <div class="card amber" style="flex:1;">
        <h3>Core Pain Points</h3>
        <ul>
          <li><strong>Silent udhaar loss:</strong> Mid-rush credit entries are forgotten; ₹1,500 to ₹4,000/month leaks quietly.</li>
          <li><strong>Stock by eye:</strong> Fast-moving staples run out before anyone notices.</li>
          <li><strong>Typing barrier:</strong> Counter helpers speak Kannada, Tamil, or Hinglish, not English forms.</li>
          <li><strong>Shoebox books:</strong> Accountants rebuild monthly GST and yearly accounts from loose paper slips.</li>
        </ul>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:16px;">
      <div class="chart-box" style="flex:1;">
        <div class="chart-title">Counter Entry Friction Scale <span class="chart-sub">(Average seconds per credit + sale entry)</span></div>
        <svg viewBox="0 0 520 250" width="100%" height="235" role="img" aria-label="Entry time comparison chart">
          <!-- grid lines -->
          <line x1="145" y1="22" x2="145" y2="210" stroke="#0f222a" stroke-opacity="0.2" stroke-width="1.5"/>
          <line x1="235" y1="22" x2="235" y2="210" stroke="#0f222a" stroke-opacity="0.08" stroke-dasharray="4 4"/>
          <line x1="325" y1="22" x2="325" y2="210" stroke="#0f222a" stroke-opacity="0.08" stroke-dasharray="4 4"/>
          <line x1="415" y1="22" x2="415" y2="210" stroke="#0f222a" stroke-opacity="0.08" stroke-dasharray="4 4"/>
          <line x1="505" y1="22" x2="505" y2="210" stroke="#0f222a" stroke-opacity="0.08" stroke-dasharray="4 4"/>

          <!-- Bar 1: Mobile Khata App -->
          <text x="135" y="56" text-anchor="end" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#0f222a">Khata / POS App</text>
          <text x="135" y="72" text-anchor="end" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">Unlock, search, type</text>
          <rect x="145" y="38" width="335" height="36" fill="#1b4352" rx="2"/>
          <text x="488" y="61" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#0f222a">~38s</text>

          <!-- Bar 2: Paper Khata -->
          <text x="135" y="124" text-anchor="end" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#0f222a">Paper Khata</text>
          <text x="135" y="140" text-anchor="end" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">Find page, write, sum</text>
          <rect x="145" y="106" width="225" height="36" fill="#e7a442" rx="2"/>
          <text x="378" y="129" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#0f222a">~25s</text>

          <!-- Bar 3: Munshi Voice -->
          <text x="135" y="192" text-anchor="end" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#2d6a3e">Munshi Voice</text>
          <text x="135" y="208" text-anchor="end" font-family="Inter, sans-serif" font-size="11" fill="#2d6a3e">Hold button &amp; speak</text>
          <rect x="145" y="174" width="32" height="36" fill="#2d6a3e" rx="2"/>
          <text x="186" y="197" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#2d6a3e">~3s (12x faster)</text>

          <!-- X axis labels -->
          <text x="145" y="232" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">0s</text>
          <text x="235" y="232" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">10s</text>
          <text x="325" y="232" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">20s</text>
          <text x="415" y="232" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">30s</text>
          <text x="505" y="232" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#4f6772">40s</text>
        </svg>
      </div>

      <div class="card moss">
        <h3>Why Voice Comes First</h3>
        <ul>
          <li><strong>Zero screen needed:</strong> Owner keeps eyes on customer and scale.</li>
          <li><strong>Instant spoken trust:</strong> Box reads back the updated balance aloud.</li>
          <li><strong>Proven counter habit:</strong> Shops already rely on talking UPI soundboxes.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="foot">
    <span>Problem: 38s typing friction causes week-two abandonment back to paper khatas</span>
    <span class="pg">02 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 3: THE SOLUTION (LIVE APP SCREENSHOT + BOX) ==================== -->
<section class="slide dark">
  <div class="rail">
    <span class="rail-kicker">02 / The Solution</span>
    <span class="rail-meta">Munshi / Voice-First Counter Bookkeeper</span>
  </div>
  <h1 class="h">Hold one button. Speak naturally. <span class="accent">Books update live.</span></h1>

  <div class="utter-bar">
    <div class="u-say">"Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye."</div>
    <div class="u-out">add_credit(Ramesh, ₹240) + record_sale(Atta 5kg, qty=2, stock 12→10)</div>
  </div>

  <div class="g2" style="flex:1;grid-template-columns:1.28fr 0.92fr;align-items:stretch;">
    <div style="background:#0a181e;border:1.5px solid rgba(231,164,66,0.35);padding:10px;display:flex;flex-direction:column;">
      <img src="data:image/png;base64,{img_app}" alt="Working Kirana Voice Ledger web interface" style="width:100%;height:372px;object-fit:cover;object-position:top;border:1px solid rgba(255,255,255,0.12);">
      <div style="padding-top:9px;display:flex;justify-content:space-between;font-size:12px;color:#c9dce1;">
        <span><strong style="color:var(--amber);">Live Docker UI:</strong> Real-time KPIs, udhaar table, stock alerts &amp; WhatsApp links</span>
        <span>localhost:8000</span>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:14px;">
      <div class="card-dark" style="display:flex;gap:14px;align-items:center;padding:12px 14px;">
        <img src="data:image/jpeg;base64,{img_box}" alt="Nothing-inspired sleek Munshi counter box" style="width:124px;height:86px;object-fit:cover;border:1.5px solid rgba(231,164,66,0.45);flex:none;">
        <div>
          <h2 style="margin-bottom:4px;">₹1,000 Sleek Counter Box</h2>
          <ul>
            <li>Translucent polycarbonate shell, ESP32-S3, dot-matrix speaker &amp; amber button</li>
            <li>Same cost tier as existing rented UPI soundboxes</li>
          </ul>
        </div>
      </div>

      <div class="card-dark moss" style="flex:1;">
        <h2>4 Core Counter Capabilities</h2>
        <ul>
          <li><strong>Code-mixed speech:</strong> Hinglish, Hindi, Kannada (<em>"Lakshmi 300 kottru"</em>), Tamil (<em>"Murugan ku 200 kadan"</em>).</li>
          <li><strong>Typed SQLite tools:</strong> Integer paise storage, fuzzy name safety, non-negative stock.</li>
          <li><strong>Hands-free queries:</strong> <em>"Suresh ka kitna baaki hai?"</em> speaks exact balance aloud.</li>
          <li><strong>Closing cash loop:</strong> <em>"Aaj ka hisaab"</em> builds WhatsApp summary + polite <code>wa.me</code> reminders.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="foot">
    <span>Solution: Dedicated counter hardware + typed SQLite accounting + 1-tap WhatsApp reminders</span>
    <span class="pg">03 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 4: USERS & MARKET SIZE (PROPORTIONAL FUNNEL SVG) ==================== -->
<section class="slide light">
  <div class="rail">
    <span class="rail-kicker">03 / Users &amp; Market Size</span>
    <span class="rail-meta">Munshi / Livelihoods &amp; Small Business</span>
  </div>
  <h1 class="h">Built for India's <span class="accent">12.5M neighbourhood kiranas</span></h1>

  <div class="g2" style="flex:1;grid-template-columns:1.05fr 1fr;align-items:stretch;">
    <div class="chart-box" style="display:flex;flex-direction:column;justify-content:space-between;">
      <div>
        <div class="chart-title">India Kirana Market Scale <span class="chart-sub">(TAM / SAM / SOM)</span></div>
        <svg viewBox="0 0 540 315" width="100%" height="300" role="img" aria-label="TAM SAM SOM market scale chart">
          <!-- Concentric / nested proportional rectangles for crisp readability -->
          <rect x="14" y="14" width="512" height="288" fill="#10242c" rx="4"/>
          <text x="34" y="46" font-family="Silkscreen, monospace" font-size="12" fill="#e7a442">TAM : 12.5 MILLION SHOPS</text>
          <text x="34" y="68" font-family="Inter, sans-serif" font-size="13" fill="#d6e4e8">All Indian kiranas (~80% of $600B+ grocery retail)</text>

          <rect x="34" y="90" width="472" height="194" fill="#1b4352" rx="4" stroke="#e7a442" stroke-width="2"/>
          <text x="54" y="122" font-family="Silkscreen, monospace" font-size="12" fill="#fffaf0">SAM : 3.5 MILLION SHOPS</text>
          <text x="54" y="144" font-family="Inter, sans-serif" font-size="13" fill="#d6e4e8">Urban &amp; semi-urban kiranas with UPI QR + WhatsApp + 4G/Wi-Fi</text>

          <rect x="54" y="166" width="432" height="100" fill="#2d6a3e" rx="4" stroke="#f7f0e1" stroke-width="2"/>
          <text x="74" y="198" font-family="Silkscreen, monospace" font-size="12" fill="#fffaf0">SOM (18 MONTHS) : 25,000 SHOPS</text>
          <text x="74" y="222" font-family="Space Grotesk, sans-serif" font-size="22" font-weight="700" fill="#fffaf0">₹3.0 Cr+ Annual Recurring Revenue</text>
          <text x="74" y="246" font-family="Inter, sans-serif" font-size="12.5" fill="#e8f5eb">At ₹99 to ₹149/month SaaS across South &amp; Hindi-belt retail wards</text>
        </svg>
      </div>
      <div style="font-size:12.5px;color:var(--muted);padding-top:6px;">
        <strong>Adjacent verticals:</strong> Same voice-to-tools core adapts directly to clinics, ration shops, bakeries, and street vendors.
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:14px;">
      <div class="card">
        <h3>Primary User</h3>
        <h2>Kirana Owners &amp; Family Helpers</h2>
        <ul>
          <li>1 to 3 person stores doing ₹5,000 to ₹35,000 daily turnover.</li>
          <li>80 to 250 walk-in cash and credit transactions every day.</li>
          <li>Daily WhatsApp and UPI users who prefer speaking over typing.</li>
        </ul>
      </div>
      <div class="card amber">
        <h3>Secondary User</h3>
        <h2>Neighbourhood Regular Customers</h2>
        <ul>
          <li>Receive clear spoken totals and polite WhatsApp reminders.</li>
          <li>No awkward counter disputes over forgotten notebook entries.</li>
        </ul>
      </div>
      <div class="card moss">
        <h3>Downstream Beneficiary</h3>
        <h2>Shop Accountants &amp; Lenders</h2>
        <ul>
          <li>Clean monthly GST and day-book exports instead of paper slips.</li>
          <li>Verified digital earnings history unlocks working-capital credit.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="foot">
    <span>Market: 12.5M TAM / 3.5M SAM / 25,000 SOM / 15x monthly owner payback at ₹99/month</span>
    <span class="pg">04 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 5: WORKING PROTOTYPE (PIPELINE + PROOF METRICS BAR) ==================== -->
<section class="slide dark">
  <div class="rail">
    <span class="rail-kicker">04 / Working Prototype</span>
    <span class="rail-meta">Munshi / End-to-End Architecture &amp; Verification</span>
  </div>
  <h1 class="h">Built, tested &amp; <span class="accent">runnable in one Docker command</span></h1>

  <div class="pipe">
    <div class="p-box">
      <div class="p-n">01 / CAPTURE</div>
      <strong>ESP32 / Browser</strong>
      <span>16 kHz mono WAV while button held</span>
    </div>
    <div class="p-arr">→</div>
    <div class="p-box">
      <div class="p-n">02 / STT</div>
      <strong>Saaras v4</strong>
      <span>Codemix + 50 shop keyterms</span>
    </div>
    <div class="p-arr">→</div>
    <div class="p-box">
      <div class="p-n">03 / PLAN</div>
      <strong>Sarvam 105B</strong>
      <span>Typed tools + offline rule fallback</span>
    </div>
    <div class="p-arr">→</div>
    <div class="p-box">
      <div class="p-n">04 / WRITE</div>
      <strong>SQLite Ledger</strong>
      <span>6 tools, integer paise, stock ≥ 0</span>
    </div>
    <div class="p-arr">→</div>
    <div class="p-box">
      <div class="p-n">05 / REPLY</div>
      <strong>Bulbul v4 + WA</strong>
      <span>Regional voice + wa.me links</span>
    </div>
  </div>

  <div class="g2" style="flex:1;align-items:stretch;">
    <div class="card-dark">
      <h2>Engineering Proof Scale (Verified in CI)</h2>
      <svg viewBox="0 0 500 225" width="100%" height="215" role="img" aria-label="Automated test and verification metrics">
        <text x="0" y="26" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#f7f1e5">JS-vs-Python Parity Assertions</text>
        <rect x="0" y="34" width="430" height="22" fill="#2d6a3e" rx="2"/>
        <text x="440" y="50" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#74be82">219</text>

        <text x="0" y="84" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#f7f1e5">Passing Pytest Automated Tests</text>
        <rect x="0" y="92" width="322" height="22" fill="#e7a442" rx="2"/>
        <text x="332" y="108" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#e7a442">164</text>

        <text x="0" y="142" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#f7f1e5">Multilingual Golden Utterances (HI / KN / TA / EN)</text>
        <rect x="0" y="150" width="174" height="22" fill="#2e6478" rx="2"/>
        <text x="184" y="166" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#9cd3e6">88</text>

        <text x="0" y="200" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#f7f1e5">Original Codebase (Python, JS, HTML, ESP32-S3)</text>
        <rect x="0" y="206" width="465" height="16" fill="#f7f0e1" fill-opacity="0.22" rx="2"/>
        <text x="8" y="218" font-family="Space Grotesk, sans-serif" font-size="11.5" font-weight="700" fill="#fffaf0">4,700+ LOC (MIT License)</text>
      </svg>
    </div>

    <div class="card-dark moss">
      <h2>Ready for Evaluation Today</h2>
      <ul>
        <li><strong>One-command Docker:</strong> <code>docker compose up --build</code> starts on port <code>8000</code> with zero <code>.env</code> or API keys.</li>
        <li><strong>Clear no-key UX:</strong> Displays <em>Offline Mode (API key not set)</em> banner while full ledger flow runs locally.</li>
        <li><strong>Live GitHub Pages demo:</strong> Static in-browser JS port requires zero login and stays live past 2 Dec.</li>
        <li><strong>Hardware ready:</strong> Complete Arduino 3.x (<code>ESP_I2S</code>) firmware written for ESP32-S3 flashing.</li>
        <li><strong>Resilient fallbacks:</strong> Automatic offline rule parser + chime fallback on STT/LLM/TTS failure.</li>
      </ul>
    </div>
  </div>

  <div class="foot">
    <span>Prototype: 1-command Docker / 164 pytest tests / 219 JS parity checks / Live static demo</span>
    <span class="pg">05 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 6: DEPENDENCIES & COST CHART ==================== -->
<section class="slide light">
  <div class="rail">
    <span class="rail-kicker">05 / Dependencies &amp; Risk Mitigation</span>
    <span class="rail-meta">Munshi / Cost &amp; Outage Resilience</span>
  </div>
  <h1 class="h">Zero vendor lock-in. <span class="accent">Counter stays live if APIs fail.</span></h1>

  <!-- Stacked Monthly Cost Breakdown Bar -->
  <div class="chart-box" style="margin-bottom:16px;padding:14px 20px;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;">
      <div class="chart-title" style="margin:0;">Monthly Cloud Cost per Shop vs. Subscription <span class="chart-sub">(~80 short utterances/day, hybrid rule-first routing)</span></div>
      <div style="font-family:var(--display);font-weight:700;font-size:15px;color:var(--moss);">Total AI COGS: ~₹40/mo vs ₹99 to ₹149/mo SaaS</div>
    </div>
    <svg viewBox="0 0 1120 72" width="100%" height="68" role="img" aria-label="Monthly cloud cost breakdown bar">
      <!-- full subscription scale bar (₹149 = 1120px) -->
      <rect x="0" y="8" width="1120" height="32" fill="#eee2ca" rx="3"/>
      <!-- STT ₹20 (~150px) -->
      <rect x="0" y="8" width="152" height="32" fill="#10242c" rx="2"/>
      <text x="76" y="29" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="#fffaf0">STT ₹20</text>
      <!-- LLM ₹10 (~76px) -->
      <rect x="154" y="8" width="84" height="32" fill="#1b4352"/>
      <text x="196" y="29" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="#fffaf0">LLM ₹10</text>
      <!-- TTS ₹10 (~76px) -->
      <rect x="240" y="8" width="84" height="32" fill="#e7a442"/>
      <text x="282" y="29" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="#0f222a">TTS ₹10</text>
      <!-- Gross Margin ₹109 -->
      <rect x="328" y="8" width="792" height="32" fill="#2d6a3e" fill-opacity="0.16" stroke="#2d6a3e" stroke-dasharray="5 4"/>
      <text x="724" y="29" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#2d6a3e">Software Gross Margin: ₹59 to ₹109 / shop / month (60% to 73%)</text>
      <!-- labels below -->
      <text x="0" y="60" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">₹0</text>
      <text x="324" y="60" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#0f222a">₹40 AI COGS</text>
      <text x="745" y="60" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">₹99 Starter Plan</text>
      <text x="1120" y="60" text-anchor="end" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#2d6a3e">₹149 Pro Plan</text>
    </svg>
  </div>

  <table class="clean" style="flex:1;">
    <thead>
      <tr>
        <th style="width:16%">Dependency</th>
        <th style="width:20%">Primary Tool</th>
        <th style="width:32%">If It Gets Too Costly</th>
        <th style="width:32%">If It Goes Down (Outage)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Speech-to-Text</td>
        <td><span class="chip">Sarvam Saaras v4</span></td>
        <td>Swap to <strong>AI4Bharat IndicConformer</strong>, <strong>Bhashini</strong>, or <strong>Whisper turbo</strong> via 1 class.</td>
        <td>Server catches STT errors cleanly; browser text &amp; Web Speech continue booking.</td>
      </tr>
      <tr>
        <td>Tool Planner</td>
        <td><span class="chip">Sarvam 105B</span></td>
        <td>Route ~70% routine entries to <strong>₹0 local rule parser</strong>; swap any OpenAI LLM via 1 env var.</td>
        <td><strong>Automatic fallback</strong> to built-in <code>rule_parser.py</code> already live on timeout/5xx/quota.</td>
      </tr>
      <tr>
        <td>Text-to-Speech</td>
        <td><span class="chip">Sarvam Bulbul v4</span></td>
        <td>Swap to <strong>Bhashini / Indic-TTS</strong>, self-hosted <strong>Piper</strong>, or cached number/phrase clips.</td>
        <td>Auto-fallback to browser SpeechSynthesis or confirmation chime; writes still commit.</td>
      </tr>
      <tr>
        <td>WhatsApp &amp; Box</td>
        <td><span class="chip">wa.me</span> + <span class="chip">ESP32-S3</span></td>
        <td><strong>₹0 WhatsApp API fee</strong> (deep links); commodity parts available from 10+ Indian vendors.</td>
        <td>Web counter UI runs on any spare Android phone with zero custom hardware.</td>
      </tr>
    </tbody>
  </table>

  <div class="foot">
    <span>Resilience: Swappable provider classes / ₹0 rule-parser fallback / ₹0 WhatsApp API fee</span>
    <span class="pg">06 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 7: LAUNCH PLAN & GROWTH TRAJECTORY CHART ==================== -->
<section class="slide light">
  <div class="rail">
    <span class="rail-kicker">06 / Launch Plan &amp; Growth</span>
    <span class="rail-meta">Munshi / Pilot Metrics to Pan-India Scale</span>
  </div>
  <h1 class="h">5-shop Bengaluru pilot to <span class="accent">10,000+ kiranas in 18 months</span></h1>

  <!-- Visual Growth Curve Chart -->
  <div class="chart-box" style="margin-bottom:16px;padding:14px 20px;">
    <div class="chart-title" style="margin-bottom:6px;">Active Shop Rollout Scale <span class="chart-sub">(Log-scaled milestone curve: ground pilot → distributor channel → WhatsApp viral loop)</span></div>
    <svg viewBox="0 0 1120 148" width="100%" height="138" role="img" aria-label="18 month shop growth trajectory">
      <!-- baseline -->
      <line x1="60" y1="120" x2="1060" y2="120" stroke="#0f222a" stroke-opacity="0.2" stroke-width="1.5"/>
      <!-- stepped / smooth growth path -->
      <path d="M 100 112 C 250 110, 320 98, 420 92 C 560 82, 650 64, 740 54 C 860 42, 960 30, 1020 24" fill="none" stroke="#1b4352" stroke-width="4"/>
      <path d="M 100 112 C 250 110, 320 98, 420 92 C 560 82, 650 64, 740 54 C 860 42, 960 30, 1020 24 L 1020 120 L 100 120 Z" fill="#2d6a3e" fill-opacity="0.12"/>

      <!-- Milestone 1 -->
      <circle cx="100" cy="112" r="7" fill="#e7a442" stroke="#0f222a" stroke-width="2"/>
      <text x="100" y="96" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#0f222a">5 Shops</text>
      <text x="100" y="138" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">Weeks 1–2 (RVU Pilot)</text>

      <!-- Milestone 2 -->
      <circle cx="420" cy="92" r="7" fill="#e7a442" stroke="#0f222a" stroke-width="2"/>
      <text x="420" y="75" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="14" font-weight="700" fill="#0f222a">50 Shops</text>
      <text x="420" y="138" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">Month 2 (South Bengaluru)</text>

      <!-- Milestone 3 -->
      <circle cx="740" cy="54" r="8" fill="#1b4352" stroke="#0f222a" stroke-width="2"/>
      <text x="740" y="37" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#1b4352">500 Shops</text>
      <text x="740" y="138" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">Month 6 (FMCG Distributors)</text>

      <!-- Milestone 4 -->
      <circle cx="1020" cy="24" r="9" fill="#2d6a3e" stroke="#0f222a" stroke-width="2"/>
      <text x="1020" y="12" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#2d6a3e">10,000+ Shops</text>
      <text x="1020" y="138" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" fill="#4f6772">Month 18 (WhatsApp Loop)</text>
    </svg>
  </div>

  <div class="g3" style="flex:1;">
    <div class="card amber">
      <h3>Phase 1 / Weeks 1 to 8</h3>
      <h2>Measured RVU Pilot (5 → 50)</h2>
      <ul>
        <li>5 shops near RV University for 2 weeks.</li>
        <li>Track % udhaar &amp; UPI captured vs. paper khata.</li>
        <li>Measure 30-day recovery &amp; entry speed vs. typing.</li>
        <li>Expand to 50 South Bengaluru ward shops.</li>
      </ul>
    </div>
    <div class="card">
      <h3>Phase 2 / Months 3 to 6</h3>
      <h2>Distributor Channel (500)</h2>
      <ul>
        <li>Partner with Yeshwanthpur &amp; KR Market FMCG reps.</li>
        <li>5-minute live demos at local Vyapar Mandals.</li>
        <li>₹999 box at cost + ₹99/month SaaS plan.</li>
        <li>₹150 activation commission per onboarded shop.</li>
      </ul>
    </div>
    <div class="card moss">
      <h3>Phase 3 / Months 6 to 18</h3>
      <h2>Organic WhatsApp Scale (10K+)</h2>
      <ul>
        <li>Polite reminders carry subtle <em>Sent via Munshi</em> footer.</li>
        <li>Add Telugu, Marathi, Gujarati &amp; Bengali templates.</li>
        <li>1-tap UPI links in reminders speed up cash recovery.</li>
        <li>High retention moat once active khata lives in Munshi.</li>
      </ul>
    </div>
  </div>

  <div class="foot">
    <span>GTM: 5-shop measured pilot / FMCG distributor incentives / Built-in WhatsApp referral loop</span>
    <span class="pg">07 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

<!-- ==================== SLIDE 8: UNIT ECONOMICS WATERFALL & FINALE ==================== -->
<section class="slide dark">
  <div class="rail">
    <span class="rail-kicker">07 / Unit Economics &amp; Finale Plan</span>
    <span class="rail-meta">Munshi / Full Version for 13 Dec Finale</span>
  </div>
  <h1 class="h">73% software margin. <span class="accent">Full Munshi ships at the finale.</span></h1>

  <div class="g2" style="flex:1;align-items:stretch;">
    <div class="card-dark moss" style="display:flex;flex-direction:column;justify-content:space-between;">
      <div>
        <h2>Per-Shop Monthly Unit Economics</h2>
        <svg viewBox="0 0 500 220" width="100%" height="210" role="img" aria-label="Unit economics margin waterfall">
          <!-- baseline -->
          <line x1="20" y1="185" x2="480" y2="185" stroke="#f7f1e5" stroke-opacity="0.2" stroke-width="1.5"/>

          <!-- Bar 1: Subscription ₹149 -->
          <rect x="40" y="35" width="95" height="150" fill="#e7a442" rx="2"/>
          <text x="87" y="25" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="16" font-weight="700" fill="#e7a442">₹149</text>
          <text x="87" y="206" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" fill="#d6e4e8">Pro SaaS</text>

          <!-- Bar 2: AI COGS -₹40 -->
          <rect x="195" y="35" width="95" height="40" fill="#2e6478" stroke="#f7f1e5" stroke-opacity="0.4" rx="2"/>
          <text x="242" y="25" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#9cd3e6">-₹40</text>
          <text x="242" y="206" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" fill="#d6e4e8">AI COGS</text>

          <!-- Connector -->
          <line x1="135" y1="35" x2="195" y2="35" stroke="#f7f1e5" stroke-opacity="0.3" stroke-dasharray="4 3"/>
          <line x1="290" y1="75" x2="350" y2="75" stroke="#f7f1e5" stroke-opacity="0.3" stroke-dasharray="4 3"/>

          <!-- Bar 3: Net Margin ₹109 -->
          <rect x="350" y="75" width="95" height="110" fill="#2d6a3e" stroke="#74be82" stroke-width="2" rx="2"/>
          <text x="397" y="65" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="16" font-weight="700" fill="#74be82">₹109 (73%)</text>
          <text x="397" y="206" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" fill="#74be82" font-weight="700">Gross Profit</text>
        </svg>
      </div>
      <ul style="margin-top:6px;">
        <li><strong>Hardware BOM:</strong> ~₹1,000 sold at ₹999 (zero hardware burn).</li>
        <li><strong>Owner ROI:</strong> 15x+ payback from recovered monthly udhaar.</li>
      </ul>
    </div>

    <div class="card-dark">
      <h2>What We Ship at the 13 Dec Finale</h2>
      <ul>
        <li><strong>Live ESP32-S3 counter box:</strong> Wired ~₹1,000 hardware running live press-and-speak demos on stage.</li>
        <li><strong>UPI Soundbox + Udhaar Settlement:</strong> Announces incoming UPI payments and settles dues on spoken <em>"yes"</em>.</li>
        <li><strong>Merchant fee &amp; QR limit alerts:</strong> Tracks UPI fee GST ITC and warns at 80% of the ₹1L zero-fee QR cap.</li>
        <li><strong>Voice GST Bills &amp; Accountant Books:</strong> <em>"Bill bana do"</em> generates HSN GST invoices, monthly summaries &amp; yearly P&amp;L.</li>
        <li><strong>Never-lose-khata backups + Undo:</strong> Nightly Drive/WhatsApp backup, box restore, and <em>"galti, cancel karo"</em> undo.</li>
      </ul>
    </div>
  </div>

  <div class="cta-strip">
    <div>
      <span class="ct-lbl">PUBLIC GITHUB REPO</span>
      <span class="ct-val">github.com/francisreubenr-rvu/kirana-ledger</span>
    </div>
    <div>
      <span class="ct-lbl">LIVE BROWSER DEMO (NO LOGIN)</span>
      <span class="ct-val">francisreubenr-rvu.github.io/kirana-ledger/</span>
    </div>
    <div>
      <span class="ct-lbl">ONE-COMMAND DOCKER START</span>
      <span class="ct-val">docker compose up --build</span>
    </div>
  </div>

  <div class="foot">
    <span>Team: Francis Reuben R &amp; Varun Devaraj / RV University, Bengaluru / India Runs on Voice 2026</span>
    <span class="pg">08 / 08</span>
  </div>
  <div class="horizon"></div>
</section>

</body>
</html>
"""
    assert "—" not in html, "Em dash found in pitch deck HTML!"
    return html


def main() -> int:
    from playwright.sync_api import sync_playwright

    html = build_html()
    tmp_html = ROOT / ".pitch_deck_build.html"
    tmp_html.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.goto(tmp_html.as_uri(), wait_until="networkidle")
            page.emulate_media(media="print")
            page.pdf(
                path=str(OUT_PDF),
                width="1280px",
                height="720px",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                prefer_css_page_size=True,
            )
            browser.close()
    finally:
        tmp_html.unlink(missing_ok=True)

    print(f"wrote {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
