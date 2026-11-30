"""Build Kirana_Voice_Ledger_Demo.mp4 — lively YouTube-ready (<= 3 min) product film with Kokoro-82M voices.

Features:
- Nothing-inspired sleek industrial Munshi hardware renders & realistic Bengaluru kirana counter scenario
  with smooth Ken Burns camera motion
- Live Playwright screen captures of the running Kirana Voice Ledger FastAPI app in zero-key offline mode
- Lively, studio-natural Kokoro-82M neural narration (af_heart) + authentic Hindi / Kannada / Tamil
  voice utterances & box confirmations
- Subtle warm ambient lo-fi synth music bed mixed cleanly at -23 dB under narration
- YouTube-compliant 1280x720 30fps H.264 + 48 kHz AAC stereo MP4 (< 3 minutes)

Usage:
    .venv/bin/python scripts/build_demo_video.py
"""
from __future__ import annotations

import asyncio
import base64
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
OUT_MP4 = ROOT / "Kirana_Voice_Ledger_Demo.mp4"
KOKORO_MODEL = Path("/tmp/kokoro/kokoro-v1.0.onnx")
KOKORO_VOICES = Path("/tmp/kokoro/voices-v1.0.bin")

_KOKORO = None


def _get_kokoro():
    global _KOKORO
    if _KOKORO is None:
        from kokoro_onnx import Kokoro

        _KOKORO = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    return _KOKORO


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def _probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        text=True,
    )
    return float(json.loads(out)["format"]["duration"])


async def _synth_edge(voice: str, text: str, out_mp3: Path, rate: str = "+4%") -> None:
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def build_audio_track(work: Path, segments: list[tuple[str, str, str, float, float]]) -> Path:
    """Synthesize list of (engine, voice, text, pad_sec, speed) into a normalized 48 kHz stereo WAV.
    engine is 'kokoro' (for lively English narration) or 'edge' (for native HI/KN/TA utterances)."""
    wav_parts: list[Path] = []
    for idx, (engine, voice, text, pad, speed) in enumerate(segments):
        wav = work / f"seg_{idx:02d}.wav"
        if engine == "kokoro":
            k = _get_kokoro()
            raw_wav = work / f"seg_{idx:02d}_raw.wav"
            samples, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
            sf.write(str(raw_wav), samples, sr)
            src = raw_wav
        else:
            mp3 = work / f"seg_{idx:02d}.mp3"
            pct = int(round((speed - 1.0) * 100))
            rate = f"{pct:+d}%"
            asyncio.run(_synth_edge(voice, text, mp3, rate=rate))
            src = mp3

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src),
                "-af", f"apad=pad_dur={pad:.2f}",
                "-ar", "48000", "-ac", "2",
                str(wav),
            ],
            check=True,
        )
        wav_parts.append(wav)

    concat_list = work / "audio_concat.txt"
    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in wav_parts), encoding="utf-8")
    merged = work / "merged_audio.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
            "-ar", "48000", "-ac", "2",
            str(merged),
        ],
        check=True,
    )
    return merged


def build_ambient_bed(out_wav: Path, duration: float, sr: int = 48000) -> None:
    """Synthesize a clean, warm, subtle Rhodes-like ambient lo-fi chord bed with soft pulse."""
    n = int(math.ceil(duration * sr))
    t = np.arange(n, dtype=np.float32) / sr
    # Warm major-7 / add9 progression (4s per chord): Cmaj7 -> Am9 -> Fmaj7 -> G6
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 493.88],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 329.63, 392.00],
    ]
    bar_sec = 4.0
    sig_l = np.zeros(n, dtype=np.float32)
    sig_r = np.zeros(n, dtype=np.float32)

    bars = int(math.ceil(duration / bar_sec))
    for b in range(bars):
        start = int(b * bar_sec * sr)
        end = min(n, int((b + 1) * bar_sec * sr))
        if start >= end:
            break
        tb = np.arange(end - start, dtype=np.float32) / sr
        # Smooth attack + gentle decay envelope per chord
        env = np.minimum(1.0, tb / 0.18) * np.exp(-0.22 * tb)
        # Subtle warm rhythmic shimmer (2 Hz gentle pulse)
        pulse = 0.88 + 0.12 * np.sin(2.0 * np.pi * 1.5 * tb)
        freqs = chords[b % len(chords)]
        chord_l = np.zeros_like(tb)
        chord_r = np.zeros_like(tb)
        for i, f in enumerate(freqs):
            detune = 1.0 + (i - 1.5) * 0.0012
            tone = (
                0.65 * np.sin(2.0 * np.pi * f * tb)
                + 0.22 * np.sin(2.0 * np.pi * (f * 2.0) * tb) * np.exp(-0.9 * tb)
                + 0.13 * np.sin(2.0 * np.pi * (f * 0.5) * tb)
            )
            pan = 0.35 + 0.1 * i
            chord_l += tone * (1.0 - pan)
            chord_r += tone * pan
            # slight stereo warmth
            chord_r += 0.12 * np.sin(2.0 * np.pi * f * detune * tb)
        sig_l[start:end] += chord_l * env * pulse * 0.045
        sig_r[start:end] += chord_r * env * pulse * 0.045

    # Gentle master fade in (1.5s) and fade out (2.5s)
    fade_in = min(n, int(1.5 * sr))
    fade_out = min(n, int(2.5 * sr))
    sig_l[:fade_in] *= np.linspace(0, 1, fade_in, dtype=np.float32)
    sig_r[:fade_in] *= np.linspace(0, 1, fade_in, dtype=np.float32)
    sig_l[-fade_out:] *= np.linspace(1, 0, fade_out, dtype=np.float32)
    sig_r[-fade_out:] *= np.linspace(1, 0, fade_out, dtype=np.float32)

    stereo = np.stack([sig_l, sig_r], axis=1)
    sf.write(str(out_wav), stereo, sr, subtype="PCM_16")


def render_html_card(page, html: str, out_png: Path) -> None:
    tmp = out_png.with_suffix(".html")
    tmp.write_text(html, encoding="utf-8")
    try:
        page.goto(tmp.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(150)
        page.screenshot(path=str(out_png))
    finally:
        tmp.unlink(missing_ok=True)


def overlay_frame_html(
    bg_b64: str,
    bg_mime: str,
    kicker: str,
    title: str,
    subtitle: str,
    chips: list[str] | None = None,
    bottom_bar: str = "MUNSHI / KIRANA VOICE LEDGER  ·  INDIA RUNS ON VOICE 2026",
) -> str:
    f_silk = _b64(ASSETS / "fonts" / "silkscreen-latin.woff2")
    chip_html = ""
    if chips:
        chip_html = '<div class="chips">' + "".join(f"<span>{c}</span>" for c in chips) + "</div>"
    grad = "linear-gradient(96deg, rgba(9,22,28,0.94) 0%, rgba(9,22,28,0.82) 45%, rgba(9,22,28,0.18) 76%, rgba(9,22,28,0.06) 100%)"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family: "Silkscreen"; src: url("data:font/woff2;base64,{f_silk}") format("woff2"); }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; width: 1280px; height: 720px; overflow: hidden; font-family: "Inter", "Liberation Sans", sans-serif; color: #fffaf0; }}
    .frame {{
      width: 1280px; height: 720px; position: relative; display: flex; flex-direction: column; padding: 42px 58px 34px;
      background: {grad}, url("data:{bg_mime};base64,{bg_b64}") center center / cover no-repeat;
    }}
    .kicker {{ font-family: "Silkscreen", monospace; font-size: 13px; letter-spacing: 0.1em; color: #e7a442; text-transform: uppercase; margin-bottom: 12px; }}
    .bar {{ width: 52px; height: 5px; background: #e7a442; margin-bottom: 14px; }}
    .content {{ margin: auto 0; max-width: 630px; }}
    h1 {{ font-family: "Space Grotesk", "Inter", sans-serif; font-size: 50px; font-weight: 700; line-height: 1.06; letter-spacing: -0.03em; margin: 0 0 16px; color: #fffaf0; }}
    h1 span {{ color: #e7a442; }}
    p.sub {{ font-size: 18.5px; line-height: 1.5; color: #dfecee; margin: 0 0 22px; max-width: 590px; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .chips span {{ background: rgba(15,35,43,0.9); border: 1.5px solid rgba(231,164,66,0.55); color: #fffaf0; padding: 7px 14px; font-size: 14px; font-weight: 600; }}
    .foot {{ margin-top: auto; padding-top: 12px; border-top: 1.5px solid rgba(247,241,229,0.18); font-family: "Silkscreen", monospace; font-size: 11.5px; color: #c7dbe0; display: flex; justify-content: space-between; }}
    .horizon {{ position: absolute; left: 0; right: 0; bottom: 0; height: 7px; background: linear-gradient(90deg, #1b4352 0%, #1b4352 56%, #e7a442 56%, #e7a442 82%, #2d6a3e 82%, #2d6a3e 100%); }}
    </style></head><body>
    <div class="frame">
      <div class="content">
        <div class="bar"></div>
        <div class="kicker">{kicker}</div>
        <h1>{title}</h1>
        <p class="sub">{subtitle}</p>
        {chip_html}
      </div>
      <div class="foot"><span>{bottom_bar}</span><span>THEME: LIVELIHOODS &amp; SMALL BUSINESS</span></div>
      <div class="horizon"></div>
    </div></body></html>"""


def app_overlay_html(screenshot_b64: str, step_tag: str, caption_title: str, caption_sub: str, badge_color: str = "#e7a442") -> str:
    f_silk = _b64(ASSETS / "fonts" / "silkscreen-latin.woff2")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family: "Silkscreen"; src: url("data:font/woff2;base64,{f_silk}") format("woff2"); }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; width: 1280px; height: 720px; overflow: hidden; background: #0f232b; font-family: "Inter", sans-serif; color: #fffaf0; }}
    .wrap {{ width: 1280px; height: 720px; display: flex; flex-direction: column; padding: 16px 26px 18px; position: relative; }}
    .top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
    .tag {{ font-family: "Silkscreen", monospace; font-size: 12px; background: {badge_color}; color: #0f222a; padding: 5px 12px; letter-spacing: 0.06em; }}
    .cap {{ font-family: "Space Grotesk", sans-serif; font-size: 19px; font-weight: 700; color: #fffaf0; }}
    .cap small {{ font-family: "Inter", sans-serif; font-size: 13.5px; font-weight: 500; color: #c4d7dd; margin-left: 10px; }}
    .shot {{ flex: 1; border: 2px solid rgba(231,164,66,0.45); background: #081318; overflow: hidden; display: flex; align-items: flex-start; }}
    .shot img {{ width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; }}
    .horizon {{ position: absolute; left: 0; right: 0; bottom: 0; height: 6px; background: linear-gradient(90deg, #1b4352 0%, #1b4352 56%, #e7a442 56%, #e7a442 82%, #2d6a3e 82%, #2d6a3e 100%); }}
    </style></head><body>
    <div class="wrap">
      <div class="top">
        <span class="tag">{step_tag}</span>
        <div class="cap">{caption_title}<small>{caption_sub}</small></div>
      </div>
      <div class="shot"><img src="data:image/png;base64,{screenshot_b64}"></div>
      <div class="horizon"></div>
    </div></body></html>"""


def architecture_card_html() -> str:
    f_silk = _b64(ASSETS / "fonts" / "silkscreen-latin.woff2")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family: "Silkscreen"; src: url("data:font/woff2;base64,{f_silk}") format("woff2"); }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; width: 1280px; height: 720px; overflow: hidden; background: linear-gradient(150deg, #0f232b 0%, #173540 100%); font-family: "Inter", sans-serif; color: #fffaf0; }}
    .wrap {{ width: 1280px; height: 720px; padding: 44px 58px 36px; display: flex; flex-direction: column; position: relative; }}
    .kicker {{ font-family: "Silkscreen", monospace; font-size: 12.5px; color: #e7a442; letter-spacing: 0.08em; margin-bottom: 10px; }}
    h1 {{ font-family: "Space Grotesk", sans-serif; font-size: 38px; font-weight: 700; margin: 0 0 24px; letter-spacing: -0.025em; }}
    h1 span {{ color: #e7a442; }}
    .pipe {{ display: grid; grid-template-columns: 1fr 24px 1fr 24px 1fr 24px 1fr 24px 1fr; align-items: stretch; margin-bottom: 24px; }}
    .node {{ background: #f7f0e1; color: #0f222a; padding: 15px; border-top: 5px solid #e7a442; }}
    .node .n {{ font-family: "Silkscreen", monospace; font-size: 11px; color: #b86c14; margin-bottom: 6px; }}
    .node strong {{ display: block; font-family: "Space Grotesk", sans-serif; font-size: 17px; margin-bottom: 4px; }}
    .node span {{ font-size: 13px; color: #243b45; line-height: 1.4; }}
    .arr {{ display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 700; color: #e7a442; }}
    .g2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; flex: 1; }}
    .box {{ background: rgba(11,26,32,0.75); border: 1.5px solid rgba(231,164,66,0.25); border-top: 4px solid #74be82; padding: 20px 24px; }}
    .box.amber {{ border-top-color: #e7a442; }}
    .box h2 {{ font-family: "Space Grotesk", sans-serif; font-size: 19px; margin: 0 0 12px; color: #fffaf0; }}
    .box ul {{ margin: 0; padding-left: 18px; font-size: 15px; line-height: 1.58; color: #d6e4e8; }}
    .box li {{ margin-bottom: 6px; }}
    .box li strong {{ color: #fffaf0; }}
    .cta {{ margin-top: 16px; background: #f7f0e1; color: #0f222a; padding: 14px 22px; border-left: 6px solid #e7a442; display: flex; justify-content: space-between; font-family: "DejaVu Sans Mono", monospace; font-size: 13.5px; font-weight: 700; }}
    .horizon {{ position: absolute; left: 0; right: 0; bottom: 0; height: 7px; background: linear-gradient(90deg, #1b4352 0%, #1b4352 56%, #e7a442 56%, #e7a442 82%, #2d6a3e 82%, #2d6a3e 100%); }}
    </style></head><body>
    <div class="wrap">
      <div class="kicker">ARCHITECTURE, RESILIENCE &amp; FINALE PLAN</div>
      <h1>Swappable voice pipeline. <span>Ready to ship.</span></h1>
      <div class="pipe">
        <div class="node"><div class="n">01 / CAPTURE</div><strong>ESP32 / Web</strong><span>16 kHz WAV on button hold</span></div>
        <div class="arr">→</div>
        <div class="node"><div class="n">02 / STT</div><strong>Saaras v4</strong><span>Codemix + shop keyterms</span></div>
        <div class="arr">→</div>
        <div class="node"><div class="n">03 / PLAN</div><strong>Sarvam 105B</strong><span>Typed tools + offline rules</span></div>
        <div class="arr">→</div>
        <div class="node"><div class="n">04 / STORE</div><strong>SQLite DB</strong><span>Integer paise, stock ≥ 0</span></div>
        <div class="arr">→</div>
        <div class="node"><div class="n">05 / REPLY</div><strong>Bulbul + WA</strong><span>Voice confirm + wa.me</span></div>
      </div>
      <div class="g2">
        <div class="box amber">
          <h2>Working Today (Round 2)</h2>
          <ul>
            <li><strong>docker compose up --build</strong> launches on port 8000 with 0 API keys</li>
            <li><strong>164 pytest tests</strong> + <strong>219 JS-Python parity checks</strong> passing</li>
            <li><strong>Offline rule parser</strong> keeps the counter working if cloud APIs fail</li>
            <li><strong>Live static demo</strong> on GitHub Pages (zero login, always up)</li>
          </ul>
        </div>
        <div class="box">
          <h2>Shipping at the 13 Dec Finale</h2>
          <ul>
            <li><strong>Sleek ₹1,000 ESP32-S3 box</strong> running live press-and-speak demos</li>
            <li><strong>UPI Soundbox + Udhaar Settlement</strong> on spoken "yes"</li>
            <li><strong>Voice GST Invoices &amp; Accountant Books</strong> (HSN codes + monthly summary)</li>
            <li><strong>5-shop RVU Bengaluru Pilot</strong> measuring real udhaar recovery</li>
          </ul>
        </div>
      </div>
      <div class="cta">
        <span>GitHub: github.com/francisreubenr-rvu/kirana-ledger</span>
        <span>Live Demo: francisreubenr-rvu.github.io/kirana-ledger/</span>
        <span>docker compose up --build</span>
      </div>
      <div class="horizon"></div>
    </div></body></html>"""


def make_scene_video(img_path: Path, duration: float, out_mp4: Path, ken_burns: str = "none") -> None:
    fps = 30
    frames = max(1, int(round(duration * fps)))
    if ken_burns == "in":
        vf = f"scale=1600:-1,zoompan=z='min(zoom+0.00055,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps={fps}"
    elif ken_burns == "pan":
        vf = f"scale=1600:-1,zoompan=z='1.08':x='(iw-iw/zoom)*on/{frames}':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps={fps}"
    else:
        vf = f"scale=1280:720,fps={fps}"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-i", str(img_path),
            "-vf", vf,
            "-t", f"{duration:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
            str(out_mp4),
        ],
        check=True,
    )


def main() -> int:
    from playwright.sync_api import sync_playwright

    work = Path(tempfile.mkdtemp(prefix="kirana_kokoro_video_"))
    db_path = work / "video_demo.db"
    env = os.environ.copy()
    env["KIRANA_DB"] = str(db_path)
    env["KIRANA_MOCK"] = "1"
    env.pop("SARVAM_API_KEY", None)

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server.main:app", "--host", "127.0.0.1", "--port", "8094"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen("http://127.0.0.1:8094/health", timeout=1)
                break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("Local FastAPI server failed to start for video capture")

        frames: dict[str, Path] = {}
        img_counter_b64 = _b64(ASSETS / "kirana_counter.jpg")
        img_box_b64 = _b64(ASSETS / "munshi_box.jpg")

        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})

            # Scene 1: Realistic Kirana Counter Scenario with Nothing-style box
            frames["s1_counter"] = work / "s1_counter.png"
            render_html_card(
                page,
                overlay_frame_html(
                    img_counter_b64, "image/jpeg",
                    "MUNSHI / KIRANA VOICE LEDGER",
                    "The talking counter<br><span>for India's kiranas.</span>",
                    "Every kirana already trusts a UPI soundbox. Munshi replaces it with a sleek ₹1,000 counter box that listens, books, and speaks back.",
                    chips=["Hands-Free Bookkeeping", "Hinglish · Kannada · Tamil · Hindi", "WhatsApp Udhaar Recovery"],
                ),
                frames["s1_counter"],
            )

            # Scene 2: Nothing-inspired Sleek Industrial Hardware Reveal
            frames["s2_box"] = work / "s2_box.png"
            render_html_card(
                page,
                overlay_frame_html(
                    img_box_b64, "image/jpeg",
                    "SLEEK ₹1,000 INDUSTRIAL DESIGN",
                    "One tactile button.<br><span>Zero typing.</span>",
                    "Smoked translucent polycarbonate, dot-matrix speaker, subtle glyph LED, and one amber push-to-talk button powered by an ESP32-S3.",
                    chips=["ESP32-S3 ~₹620", "Mic + Amp + Speaker ~₹380", "USB-C Counter Powered"],
                ),
                frames["s2_box"],
            )

            # Live Web App Walkthrough
            page.goto("http://127.0.0.1:8094/", wait_until="networkidle")
            page.wait_for_timeout(350)

            raw_3a = work / "raw_3a.png"
            page.screenshot(path=str(raw_3a))
            frames["s3a_boot"] = work / "s3a_boot.png"

            page.fill("#txt", "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye")
            page.click("#send")
            page.wait_for_timeout(450)
            raw_3b = work / "raw_3b.png"
            page.screenshot(path=str(raw_3b))
            frames["s3b_hinglish"] = work / "s3b_hinglish.png"

            page.fill("#txt", "Lakshmi 300 kottru")
            page.click("#send")
            page.wait_for_timeout(450)
            raw_4a = work / "raw_4a.png"
            page.screenshot(path=str(raw_4a))
            frames["s4a_kannada"] = work / "s4a_kannada.png"

            page.fill("#txt", "Murugan ku 200 kadan")
            page.click("#send")
            page.wait_for_timeout(450)
            raw_4b = work / "raw_4b.png"
            page.screenshot(path=str(raw_4b))
            frames["s4b_tamil"] = work / "s4b_tamil.png"

            page.fill("#txt", "Fatima ko 3 Parle-G udhaar pe diye")
            page.click("#send")
            page.wait_for_timeout(350)
            page.fill("#txt", "Suresh ka kitna baaki hai")
            page.click("#send")
            page.wait_for_timeout(350)
            page.fill("#txt", "aaj ka hisaab batao")
            page.click("#send")
            page.wait_for_timeout(450)
            page.evaluate("window.scrollTo(0, 320)")
            page.wait_for_timeout(200)
            raw_5 = work / "raw_5.png"
            page.screenshot(path=str(raw_5))
            frames["s5_closing"] = work / "s5_closing.png"

            render_html_card(
                page,
                app_overlay_html(
                    _b64(raw_3a),
                    "LIVE DEMO / ZERO-KEY START",
                    "docker compose up --build",
                    "Boots instantly on port 8000 with offline rule parser active",
                ),
                frames["s3a_boot"],
            )
            render_html_card(
                page,
                app_overlay_html(
                    _b64(raw_3b),
                    "HINGLISH MULTI-ACTION",
                    "\"Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye\"",
                    "Sales ₹570 · Ramesh ₹240 · Atta stock 12 → 10",
                    badge_color="#74be82",
                ),
                frames["s3b_hinglish"],
            )
            render_html_card(
                page,
                app_overlay_html(
                    _b64(raw_4a),
                    "KANNADA PAYMENT",
                    "\"Lakshmi 300 kottru\"",
                    "Lakshmi balance ₹1,200 → ₹900 · Kannada voice confirmation",
                    badge_color="#e7a442",
                ),
                frames["s4a_kannada"],
            )
            render_html_card(
                page,
                app_overlay_html(
                    _b64(raw_4b),
                    "TAMIL UDHAAR",
                    "\"Murugan ku 200 kadan\"",
                    "Murugan balance ₹0 → ₹200 · Zero language menus",
                    badge_color="#74be82",
                ),
                frames["s4b_tamil"],
            )
            render_html_card(
                page,
                app_overlay_html(
                    _b64(raw_5),
                    "CLOSING TIME / WHATSAPP",
                    "\"Aaj ka hisaab batao\"",
                    "Day summary + polite 1-tap WhatsApp reminders in HI / KN / TA / EN",
                    badge_color="#e7a442",
                ),
                frames["s5_closing"],
            )

            frames["s6_arch"] = work / "s6_arch.png"
            render_html_card(page, architecture_card_html(), frames["s6_arch"])

            browser.close()

        # 2. Lively Kokoro-82M narration (af_heart & am_michael) + native multilingual demo replies
        scene_plan = [
            (
                "s1_counter",
                "in",
                [
                    (
                        "kokoro", "af_heart",
                        "Walk into any neighbourhood kirana in India, and you will hear a UPI soundbox shouting, "
                        "two hundred and forty rupees received! And five seconds later? That payment is forgotten. "
                        "Credit still lives in a paper notebook, stock is tracked by eye, and during evening rush, "
                        "nobody has a free hand to unlock a phone and type.",
                        0.35, 1.07,
                    ),
                ],
            ),
            (
                "s2_box",
                "pan",
                [
                    (
                        "kokoro", "am_michael",
                        "Meet Munshi, the talking counter for India's kiranas. "
                        "Inspired by sleek, transparent industrial design, it packs an ESP32 S3, mic, and speaker "
                        "into a compact one-thousand-rupee box right next to the QR stand. "
                        "Hold one golden button, speak naturally in Hinglish, Kannada, Tamil, or Hindi, "
                        "and Munshi updates udhaar, stock, and sales in three seconds flat.",
                        0.35, 1.06,
                    ),
                ],
            ),
            (
                "s3a_boot",
                "none",
                [
                    (
                        "kokoro", "af_heart",
                        "Here is our live prototype running right now. One command, docker compose up, "
                        "starts the entire app on port eight thousand with zero API keys required.",
                        0.3, 1.08,
                    ),
                ],
            ),
            (
                "s3b_hinglish",
                "none",
                [
                    (
                        "kokoro", "af_heart",
                        "Watch a real counter rush in action. The shopkeeper presses the button and speaks:",
                        0.18, 1.08,
                    ),
                    (
                        "edge", "hi-IN-MadhurNeural",
                        "Ramesh का 240 उधार, 2 आशीर्वाद 5 किलो बिक गए।",
                        0.22, 1.05,
                    ),
                    (
                        "edge", "hi-IN-SwaraNeural",
                        "Ramesh के खाते में 240 रुपये उधार लिखा। कुल बाकी 240 रुपये। 2 Aashirvaad Atta 5kg की बिक्री दर्ज, 570 रुपये।",
                        0.28, 1.06,
                    ),
                    (
                        "kokoro", "am_michael",
                        "Boom! One single sentence logs two hundred forty rupees of credit, records five hundred seventy in sales, "
                        "and drops atta stock from twelve to ten, all confirmed aloud.",
                        0.3, 1.08,
                    ),
                ],
            ),
            (
                "s4a_kannada",
                "none",
                [
                    (
                        "kokoro", "af_heart",
                        "Next customer pays in Kannada: Lakshmi three hundred kottru. Munshi switches language automatically:",
                        0.18, 1.08,
                    ),
                    (
                        "edge", "kn-IN-SapnaNeural",
                        "Lakshmi ಅವರಿಂದ 300 ರೂಪಾಯಿ ಬಂದಿದೆ. ಈಗ ಬಾಕಿ 900 ರೂಪಾಯಿ.",
                        0.3, 1.04,
                    ),
                ],
            ),
            (
                "s4b_tamil",
                "none",
                [
                    (
                        "kokoro", "am_michael",
                        "Switch straight to Tamil with zero menus: Murugan ku two hundred kadan.",
                        0.18, 1.08,
                    ),
                    (
                        "edge", "ta-IN-ValluvarNeural",
                        "Murugan கணக்கில் 200 ரூபாய் கடன் எழுதப்பட்டது. மொத்த பாக்கி 200 ரூபாய்.",
                        0.3, 1.04,
                    ),
                ],
            ),
            (
                "s5_closing",
                "none",
                [
                    (
                        "kokoro", "af_heart",
                        "You can book credit sales, check any customer's balance hands-free, "
                        "and at closing time just say Aaj ka hisaab! Munshi builds a complete WhatsApp day summary "
                        "plus polite, one-tap udhaar reminders in Hindi, Kannada, Tamil, or English, turning forgotten credit into recovered cash.",
                        0.35, 1.08,
                    ),
                ],
            ),
            (
                "s6_arch",
                "none",
                [
                    (
                        "kokoro", "am_michael",
                        "Under the hood, Sarvam Saaras v4, Sarvam 105B, and Bulbul drive typed SQLite accounting tools, "
                        "backed by an automatic offline rule parser and one hundred sixty four passing tests. "
                        "Next up: our five-shop pilot near RV University, and at the December thirteenth finale, "
                        "we ship the wired ESP32 box with live UPI soundbox settlement and voice GST invoicing. Try the live demo today!",
                        0.5, 1.07,
                    ),
                ],
            ),
        ]

        video_clips: list[Path] = []
        audio_clips: list[Path] = []

        for idx, (key, kb, segs) in enumerate(scene_plan):
            sc_dir = work / f"sc_{idx:02d}"
            sc_dir.mkdir()
            sc_audio = build_audio_track(sc_dir, segs)
            dur = _probe_duration(sc_audio)
            sc_video = sc_dir / "video.mp4"
            make_scene_video(frames[key], dur, sc_video, ken_burns=kb)
            video_clips.append(sc_video)
            audio_clips.append(sc_audio)
            print(f"scene {idx+1:02d} ({key}): {dur:.2f}s")

        # Concat video stream & full voiceover stream
        v_concat = work / "v_concat.txt"
        v_concat.write_text("\n".join(f"file '{p.as_posix()}'" for p in video_clips), encoding="utf-8")
        full_video = work / "full_video.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(v_concat), "-c", "copy", str(full_video)],
            check=True,
        )

        a_concat = work / "a_concat.txt"
        a_concat.write_text("\n".join(f"file '{p.as_posix()}'" for p in audio_clips), encoding="utf-8")
        full_voice = work / "full_voice.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(a_concat), "-c", "copy", str(full_voice)],
            check=True,
        )

        total_dur = _probe_duration(full_voice)
        bed_wav = work / "ambient_bed.wav"
        build_ambient_bed(bed_wav, total_dur + 0.5)

        # Mix voiceover + warm subtle background bed cleanly into final YouTube MP4
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(full_video),
                "-i", str(full_voice),
                "-i", str(bed_wav),
                "-filter_complex", "[1:a]volume=1.0[v];[2:a]volume=0.35[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-15:TP=-1.5:LRA=9[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
                str(OUT_MP4),
            ],
            check=True,
        )
        final_dur = _probe_duration(OUT_MP4)
        print(f"DONE: {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes, {final_dur:.1f}s)")
        assert final_dur < 180.0, f"Video exceeds 3-minute YouTube limit ({final_dur:.1f}s)"
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
        shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
