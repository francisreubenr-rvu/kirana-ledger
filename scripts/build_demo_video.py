"""Build Kirana_Voice_Ledger_Demo.mp4 — Pass 1/2 YouTube-ready (<= 3 min) product film.

Combines:
1. Real Veo/Gemini live-action kirana shop & Nothing-inspired Munshi hardware footage
   from /tmp/veo_clips/ (gen1.mp4, plus optional gen2.mp4 & gen3.mp4 drop-ins)
2. Real 30fps live Playwright screen-capture video of the hosted Vercel + Sarvam AI app
   (https://kirana-ledger-vercel-demo.vercel.app/) showing SARVAM AI LIVE, Saaras v4,
   Sarvam 105B tool calling, UPI Soundbox settlement, and WhatsApp closing
3. Real Sarvam Bulbul v4-flash TTS audio fetched live from /api/tts for box responses
   + lively Kokoro-82M dual hosts (af_heart & am_michael) + warm Rhodes ambient bed
4. Broadcast-grade HTML/SVG architecture, Docker zero-key proof, and launch plan scenes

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
VEO_DIR = Path("/tmp/veo_clips")
OUT_MP4 = ROOT / "Kirana_Voice_Ledger_Demo.mp4"
LIVE_URL = os.environ.get("MUNSHI_DEMO_URL", "https://kirana-ledger-vercel-demo.vercel.app")
KOKORO_MODEL = Path("/tmp/kokoro/kokoro-v1.0.onnx")
KOKORO_VOICES = Path("/tmp/kokoro/voices-v1.0.bin")

_KOKORO = None


def _get_kokoro():
    global _KOKORO
    if _KOKORO is None:
        from kokoro_onnx import Kokoro

        _KOKORO = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    return _KOKORO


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


def _synth_sarvam_tts(text: str, lang: str, out_wav: Path) -> bool:
    """Fetch REAL Sarvam Bulbul v4-flash audio from the live Vercel /api/tts endpoint."""
    try:
        payload = json.dumps({"text": text, "lang": lang}).encode("utf-8")
        req = urllib.request.Request(
            f"{LIVE_URL.rstrip('/')}/api/tts",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "MunshiDemoBuilder/1.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        b64 = data.get("audio_b64")
        if data.get("ok") and b64:
            out_wav.write_bytes(base64.b64decode(b64))
            return True
    except Exception as exc:
        print(f"    [warn] Sarvam TTS fallback ({lang}): {exc}", flush=True)
    return False


def build_audio_track(work: Path, segments: list[tuple[str, str, str, float, float]]) -> Path:
    """Synthesize (engine, voice_or_lang, text, pad_sec, speed) into normalized 48kHz stereo WAV.
    engine: 'kokoro' | 'sarvam' | 'edge'."""
    wav_parts: list[Path] = []
    edge_fallbacks = {
        "hi": "hi-IN-SwaraNeural",
        "kn": "kn-IN-SapnaNeural",
        "ta": "ta-IN-PallaviNeural",
        "en": "en-IN-NeerjaNeural",
    }
    for idx, (engine, voice, text, pad, speed) in enumerate(segments):
        wav = work / f"seg_{idx:02d}.wav"
        src: Path
        if engine == "kokoro":
            k = _get_kokoro()
            raw_wav = work / f"seg_{idx:02d}_raw.wav"
            samples, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
            sf.write(str(raw_wav), samples, sr)
            src = raw_wav
        elif engine == "sarvam":
            raw_wav = work / f"seg_{idx:02d}_bulbul.wav"
            if _synth_sarvam_tts(text, voice, raw_wav):
                src = raw_wav
            else:
                mp3 = work / f"seg_{idx:02d}_fb.mp3"
                asyncio.run(_synth_edge(edge_fallbacks.get(voice, "hi-IN-SwaraNeural"), text, mp3, rate="+4%"))
                src = mp3
        else:
            mp3 = work / f"seg_{idx:02d}.mp3"
            pct = int(round((speed - 1.0) * 100))
            asyncio.run(_synth_edge(voice, text, mp3, rate=f"{pct:+d}%"))
            src = mp3

        af = f"apad=pad_dur={pad:.2f}"
        if engine == "sarvam" and abs(speed - 1.0) > 0.01:
            af = f"atempo={speed:.2f},{af}"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", af, "-ar", "48000", "-ac", "2", str(wav)],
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
    """Warm, subtle Rhodes-like lo-fi chord bed mixed under narration."""
    n = int(math.ceil(duration * sr))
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
        env = np.minimum(1.0, tb / 0.18) * np.exp(-0.22 * tb)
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
            chord_r += tone * pan + 0.12 * np.sin(2.0 * np.pi * f * detune * tb)
        sig_l[start:end] += chord_l * env * pulse * 0.042
        sig_r[start:end] += chord_r * env * pulse * 0.042

    fade_in = min(n, int(1.5 * sr))
    fade_out = min(n, int(2.8 * sr))
    sig_l[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    sig_r[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    sig_l[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    sig_r[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    sf.write(str(out_wav), np.stack([sig_l, sig_r], axis=1), sr, subtype="PCM_16")


def _fit_clip_duration(src: Path, dst: Path, target_dur: float, start: float = 0.0, end: float | None = None, overlay_png: Path | None = None) -> None:
    """Trim/speed-conform a real video clip cleanly to exact target_dur at 1280x720 30fps."""
    src_dur = _probe_duration(src)
    s = max(0.0, start)
    e = min(src_dur, end) if end is not None else src_dur
    span = max(0.25, e - s)
    # Clamp slow-mo to max 2.2x stretch (0.45x speed) so live action stays smooth; loop ping-pong if needed
    ratio = target_dur / span
    inputs = ["-ss", f"{s:.3f}", "-t", f"{span:.3f}", "-i", str(src)]
    if overlay_png:
        inputs += ["-loop", "1", "-t", f"{target_dur:.3f}", "-i", str(overlay_png)]

    if ratio <= 2.3:
        v_chain = (
            f"[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,"
            f"setpts={ratio:.5f}*PTS,fps=30,format=yuv420p[base]"
        )
    else:
        # Hold last clean frame smoothly after 2.0x slow-motion
        slow_span = span * 2.0
        pad_tail = max(0.0, target_dur - slow_span)
        v_chain = (
            f"[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,"
            f"setpts=2.0*PTS,tpad=stop_mode=clone:stop_duration={pad_tail:.3f},fps=30,format=yuv420p[base]"
        )

    if overlay_png:
        fc = f"{v_chain};[base][1:v]overlay=0:0:shortest=1,format=yuv420p[vout]"
        map_v = "[vout]"
    else:
        fc = v_chain
        map_v = "[base]"

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", fc,
            "-map", map_v, "-an",
            "-t", f"{target_dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", "30",
            str(dst),
        ],
        check=True,
    )


def _ken_burns_clip(src_img: Path, dst: Path, dur: float, zoom_start: float = 1.0, zoom_end: float = 1.07, overlay_png: Path | None = None) -> None:
    frames = max(1, int(round(dur * 30)))
    z_step = (zoom_end - zoom_start) / max(1, frames - 1)
    inputs = ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src_img)]
    if overlay_png:
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png)]

    base = (
        f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"zoompan=z='{zoom_start:.4f}+{z_step:.6f}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=1280x720:fps=30,format=yuv420p[base]"
    )
    if overlay_png:
        fc = f"{base};[base][1:v]overlay=0:0:shortest=1,format=yuv420p[vout]"
        map_v = "[vout]"
    else:
        fc = base
        map_v = "[base]"

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", fc,
            "-map", map_v, "-an",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", "30",
            str(dst),
        ],
        check=True,
    )


def _concat_video_clips(clips: list[Path], out_mp4: Path, target_dur: float, xfade_sec: float = 0.35) -> None:
    """Concatenate 1280x720 30fps clips with smooth crossfades, trimmed to exact target_dur."""
    if len(clips) == 1:
        _fit_clip_duration(clips[0], out_mp4, target_dur)
        return
    durs = [_probe_duration(c) for c in clips]
    inputs: list[str] = []
    for c in clips:
        inputs += ["-i", str(c)]
    fc_parts: list[str] = []
    prev = "[0:v]"
    offset = durs[0] - xfade_sec
    for i in range(1, len(clips)):
        out_lbl = "[vout]" if i == len(clips) - 1 else f"[vx{i}]"
        fc_parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={xfade_sec:.2f}:offset={max(0.1, offset):.3f}{out_lbl}")
        prev = out_lbl
        offset += durs[i] - xfade_sec
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", ";".join(fc_parts),
            "-map", "[vout]", "-an",
            "-t", f"{target_dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", "30",
            str(out_mp4),
        ],
        check=True,
    )


def _render_html_png(page, html: str, out_png: Path, transparent: bool = False) -> None:
    page.set_content(html, wait_until="networkidle")
    page.wait_for_timeout(120)
    page.screenshot(path=str(out_png), omit_background=transparent)


def _lower_third_html(tag: str, title: str, pills: list[str]) -> str:
    pill_html = "".join(f'<span class="pill">{p}</span>' for p in pills)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
      *{{box-sizing:border-box;margin:0;padding:0}}
      html,body{{width:1280px;height:720px;background:transparent;font-family:Inter,system-ui,sans-serif;overflow:hidden}}
      .bar{{
        position:absolute;left:42px;right:42px;bottom:34px;
        background:linear-gradient(135deg,rgba(11,24,31,0.92),rgba(19,42,52,0.88));
        border:1px solid rgba(231,164,66,0.45);
        border-left:5px solid #e7a442;
        border-radius:16px;padding:18px 24px;
        display:flex;align-items:center;justify-content:space-between;gap:20px;
        box-shadow:0 16px 40px rgba(0,0,0,0.45);
      }}
      .tag{{font:700 12px/1 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:#e7a442;margin-bottom:6px}}
      .title{{font:700 26px/1.15 'Space Grotesk',sans-serif;color:#fffaf0;letter-spacing:-0.02em}}
      .pills{{display:flex;gap:10px;flex-wrap:wrap;justify-content:flex-end}}
      .pill{{
        font:600 13px/1 Inter,sans-serif;color:#f6f0e4;
        background:rgba(246,240,228,0.1);border:1px solid rgba(246,240,228,0.2);
        padding:8px 13px;border-radius:999px;white-space:nowrap;
      }}
    </style></head><body>
      <div class="bar">
        <div><div class="tag">{tag}</div><div class="title">{title}</div></div>
        <div class="pills">{pill_html}</div>
      </div>
    </body></html>"""


def _architecture_slide_html() -> str:
    return """<!doctype html><html><head><meta charset="utf-8"><style>
      *{box-sizing:border-box;margin:0;padding:0}
      html,body{width:1280px;height:720px;background:radial-gradient(1100px 600px at 18% 0%,#193b47 0%,#0b181f 65%);color:#f6f0e4;font-family:Inter,system-ui,sans-serif;overflow:hidden}
      .wrap{padding:44px 56px;height:100%;display:flex;flex-direction:column;justify-content:space-between}
      .kicker{font:700 13px/1 'JetBrains Mono',monospace;letter-spacing:.15em;text-transform:uppercase;color:#e7a442;margin-bottom:10px}
      h1{font:700 40px/1.1 'Space Grotesk',sans-serif;letter-spacing:-0.03em;color:#fffaf0}
      .sub{color:#9eb7c1;font-size:17px;margin-top:8px}
      .pipe{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin:26px 0 22px}
      .node{
        background:#132a34;border:1px solid rgba(246,240,228,0.15);border-top:4px solid #e7a442;
        border-radius:14px;padding:18px 16px;
      }
      .node.moss{border-top-color:#5fd37a}
      .num{font:700 11px/1 'JetBrains Mono',monospace;color:#e7a442;letter-spacing:.1em;margin-bottom:8px}
      .node.moss .num{color:#5fd37a}
      .node h2{font:700 19px/1.2 'Space Grotesk',sans-serif;color:#fffaf0;margin-bottom:8px}
      .node p{font-size:13.5px;color:#b8cdd4;line-height:1.45}
      .bottom{display:grid;grid-template-columns:1.15fr 1fr;gap:20px}
      .card{background:rgba(19,42,52,0.85);border:1px solid rgba(246,240,228,0.14);border-radius:14px;padding:20px 22px}
      .card h3{font:700 15px/1 'Space Grotesk',sans-serif;text-transform:uppercase;letter-spacing:.06em;color:#e7a442;margin-bottom:12px}
      .term{background:#081318;border:1px solid rgba(95,211,122,0.35);border-radius:10px;padding:14px 16px;font:500 13.5px/1.6 'JetBrains Mono',monospace;color:#d8f3dc}
      .term .dim{color:#7e98a3}
      .stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:10px}
      .st{background:#0d1f26;border:1px solid rgba(246,240,228,0.12);border-radius:10px;padding:14px 12px;text-align:center}
      .st b{display:block;font:700 24px/1 'Space Grotesk',sans-serif;color:#e7a442;margin-bottom:4px}
      .st.moss b{color:#5fd37a}
      .st span{font-size:12px;color:#9eb7c1}
    </style></head><body><div class="wrap">
      <div>
        <div class="kicker">ARCHITECTURE &amp; RESILIENCE · BUILT FOR REAL INDIAN SHOPS</div>
        <h1>Sarvam AI End-to-End, With Zero-Key Offline Resilience</h1>
        <div class="sub">Every model stage is swappable. If APIs fail or get costly, the deterministic rule engine keeps the counter running.</div>
      </div>
      <div class="pipe">
        <div class="node"><div class="num">01 HARDWARE</div><h2>ESP32-S3 Box</h2><p>INMP441 mic, MAX98357A speaker, 1 amber button. Total BOM ≈ ₹1,000.</p></div>
        <div class="node"><div class="num">02 STT</div><h2>Saaras v4</h2><p>Code-mixed Hinglish, Kannada, Tamil &amp; English + shop keyterms.</p></div>
        <div class="node"><div class="num">03 PLANNER</div><h2>Sarvam 105B</h2><p>Strict typed JSON tool calling. Swappable to any OpenAI-compat LLM.</p></div>
        <div class="node moss"><div class="num">04 LEDGER</div><h2>Integer-Paise</h2><p>SQLite / localStorage. Exact rupees, zero LLM math hallucinations.</p></div>
        <div class="node moss"><div class="num">05 VOICE</div><h2>Bulbul v4-flash</h2><p>16 kHz natural spoken confirmations in HI, KN, TA, EN + offline fallback.</p></div>
      </div>
      <div class="bottom">
        <div class="card">
          <h3>One-Command Docker Launch (Zero API Keys Required)</h3>
          <div class="term">
            <span class="dim">$</span> docker compose up --build<br>
            <span class="dim">→</span> Munshi running at http://localhost:8000 (offline mock + rule parser)<br>
            <span class="dim">→</span> Add SARVAM_API_KEY anytime to unlock Saaras v4 + 105B + Bulbul v4
          </div>
        </div>
        <div class="card">
          <h3>Verified Engineering Proof</h3>
          <div class="stats">
            <div class="st moss"><b>388</b><span>Automated tests passing</span></div>
            <div class="st"><b>₹0.45</b><span>Est. cost / 100 turns</span></div>
            <div class="st moss"><b>100%</b><span>Offline fallback parity</span></div>
          </div>
        </div>
      </div>
    </div></body></html>"""


def _launch_slide_html() -> str:
    return """<!doctype html><html><head><meta charset="utf-8"><style>
      *{box-sizing:border-box;margin:0;padding:0}
      html,body{width:1280px;height:720px;background:radial-gradient(1100px 620px at 82% 10%,#193b47 0%,#0b181f 66%);color:#f6f0e4;font-family:Inter,system-ui,sans-serif;overflow:hidden}
      .wrap{padding:46px 58px;height:100%;display:flex;flex-direction:column;justify-content:space-between}
      .kicker{font:700 13px/1 'JetBrains Mono',monospace;letter-spacing:.15em;text-transform:uppercase;color:#e7a442;margin-bottom:10px}
      h1{font:700 42px/1.1 'Space Grotesk',sans-serif;letter-spacing:-0.03em;color:#fffaf0}
      .sub{color:#9eb7c1;font-size:18px;margin-top:8px}
      .phases{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin:28px 0}
      .ph{
        background:#132a34;border:1px solid rgba(246,240,228,0.16);border-top:4px solid #e7a442;
        border-radius:16px;padding:24px 22px;
      }
      .ph.p3{border-top-color:#5fd37a;background:linear-gradient(160deg,rgba(24,55,67,0.95),rgba(16,42,36,0.95))}
      .step{font:700 12px/1 'JetBrains Mono',monospace;color:#e7a442;letter-spacing:.1em;margin-bottom:10px}
      .ph.p3 .step{color:#5fd37a}
      .num{font:700 38px/1 'Space Grotesk',sans-serif;color:#fffaf0;margin-bottom:10px}
      .ph h2{font:700 19px/1.2 'Space Grotesk',sans-serif;color:#f6f0e4;margin-bottom:8px}
      .ph p{font-size:14.5px;color:#b8cdd4;line-height:1.5}
      .cta{
        background:linear-gradient(135deg,#132a34,#0e222b);
        border:1.5px solid rgba(231,164,66,0.5);border-radius:16px;padding:22px 28px;
        display:flex;align-items:center;justify-content:space-between;gap:24px;
      }
      .cta-title{font:700 24px/1.2 'Space Grotesk',sans-serif;color:#fffaf0;margin-bottom:6px}
      .cta-links{font:600 14.5px/1.6 'JetBrains Mono',monospace;color:#e7a442}
      .team{text-align:right;font-size:14px;color:#b8cdd4;line-height:1.6}
      .team strong{color:#fffaf0;font-size:16px;display:block}
    </style></head><body><div class="wrap">
      <div>
        <div class="kicker">LAUNCH PLAN · INDIA RUNS ON VOICE 2026</div>
        <h1>From 50 Bengaluru Kiranas to 10,000+ Talking Counters</h1>
        <div class="sub">Zero app-store friction: swap the existing ₹100/mo one-way soundbox for Munshi.</div>
      </div>
      <div class="phases">
        <div class="ph"><div class="step">MONTHS 1–2 · PILOT</div><div class="num">50 Shops</div><h2>Bengaluru Neighborhoods</h2><p>Direct counter installs in Jayanagar, Koramangala &amp; Indiranagar. Tune Kannada/Hinglish accuracy on real noise.</p></div>
        <div class="ph"><div class="step">MONTHS 3–5 · CHANNEL</div><div class="num">200+ Shops</div><h2>UPI Soundbox Distributors</h2><p>Partner with local FMCG &amp; payment box agents already visiting shops weekly. ₹999 box + ₹149/mo cloud voice.</p></div>
        <div class="ph p3"><div class="step">MONTHS 6–12 · SCALE</div><div class="num">10,000+</div><h2>Full Voice Munshi</h2><p>Live UPI webhook auto-settlement, voice GST invoices on WhatsApp, nightly khata backups &amp; CA-ready books.</p></div>
      </div>
      <div class="cta">
        <div>
          <div class="cta-title">Try Munshi Live Right Now — Powered by Sarvam AI</div>
          <div class="cta-links">Live Demo: kirana-ledger-vercel-demo.vercel.app &nbsp;·&nbsp; GitHub: francisreubenr-rvu/kirana-ledger</div>
        </div>
        <div class="team">
          <strong>Francis Reuben R &amp; Varun Devaraj</strong>
          RV University, Bengaluru · Small Business Track
        </div>
      </div>
    </div></body></html>"""


def record_live_vercel_clips(work: Path) -> dict[str, Path]:
    """Record 4 REAL 30fps live browser video clips directly from https://kirana-ledger-vercel-demo.vercel.app/."""
    from playwright.sync_api import sync_playwright

    clips: dict[str, Path] = {}
    vid_dir = work / "pw_videos"
    vid_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def open_ctx(name: str):
            sub = vid_dir / name
            sub.mkdir(exist_ok=True)
            ctx = browser.new_context(
                viewport={"width": 1280, "height": 720},
                record_video_dir=str(sub),
                record_video_size={"width": 1280, "height": 720},
            )
            page = ctx.new_page()
            # Mute browser WebAudio/SpeechSynthesis during recording since we mix clean mastered audio
            page.goto(LIVE_URL, wait_until="networkidle", timeout=30000)
            page.wait_for_function("document.querySelector('#engineText').textContent.includes('SARVAM') || document.querySelector('#engineText').textContent.includes('OFFLINE')", timeout=10000)
            # Silence browser voice dropdown so headless Chrome doesn't stall audio
            page.select_option("#voiceToggle", "0")
            # Dismiss any existing state cleanly
            page.click("#resetBtn")
            page.wait_for_timeout(450)
            return ctx, page

        def wait_reply_done(page, prev_text: str, timeout_ms: int = 18000):
            page.wait_for_function(
                "(prev) => document.querySelector('#replyText').textContent !== prev && !document.querySelector('#sendBtn').disabled",
                arg=prev_text,
                timeout=timeout_ms,
            )

        # ---- LIVE CLIP 1: Compound Hinglish with real Sarvam 105B ----
        print("  -> Recording Live Clip 1: Compound Hinglish (Sarvam 105B)...", flush=True)
        ctx, page = open_ctx("live_hinglish")
        page.wait_for_timeout(900)
        # Type realistically into the command bar so the viewer sees it happen
        prev = page.locator("#replyText").inner_text()
        page.click("#cmdInput")
        page.type("#cmdInput", "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye", delay=38)
        page.wait_for_timeout(400)
        page.click("#sendBtn")
        wait_reply_done(page, prev)
        page.wait_for_timeout(2400)
        # Expand tool JSON briefly to show real Sarvam 105B tool calls
        if page.locator("#rawBox").is_visible():
            page.locator("#rawBox summary").click()
            page.wait_for_timeout(2000)
            page.locator("#rawBox summary").click()
        page.wait_for_timeout(900)
        vid_path = Path(page.video.path())
        ctx.close()
        clips["live_hinglish"] = vid_path

        # ---- LIVE CLIP 2: Multilingual Kannada + Tamil + Credit Sale ----
        print("  -> Recording Live Clip 2: Kannada, Tamil & Credit Sale...", flush=True)
        ctx, page = open_ctx("live_multi")
        page.wait_for_timeout(600)
        for cmd in [
            "Lakshmi 300 kottru",
            "Murugan ku 200 kadan",
            "Fatima ko 3 Parle-G udhaar pe diye",
        ]:
            prev = page.locator("#replyText").inner_text()
            page.fill("#cmdInput", "")
            page.type("#cmdInput", cmd, delay=32)
            page.wait_for_timeout(250)
            page.click("#sendBtn")
            wait_reply_done(page, prev)
            page.wait_for_timeout(2000)
        vid_path = Path(page.video.path())
        ctx.close()
        clips["live_multi"] = vid_path

        # ---- LIVE CLIP 3: UPI Soundbox Live Settlement ----
        print("  -> Recording Live Clip 3: UPI Soundbox Settlement...", flush=True)
        ctx, page = open_ctx("live_upi")
        page.wait_for_timeout(900)
        page.locator('button[data-upi-name="Suresh"]').click()
        page.wait_for_timeout(2600)
        page.click("#upiSettle")
        page.wait_for_timeout(2600)
        vid_path = Path(page.video.path())
        ctx.close()
        clips["live_upi"] = vid_path

        # ---- LIVE CLIP 4: Closing Desk (Stock, Activity, WhatsApp) ----
        print("  -> Recording Live Clip 4: Stock, Activity & WhatsApp Closing...", flush=True)
        ctx, page = open_ctx("live_closing")
        # Seed a quick transaction so Activity & Closing look rich
        prev = page.locator("#replyText").inner_text()
        page.fill("#cmdInput", "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye")
        page.click("#sendBtn")
        wait_reply_done(page, prev)
        page.wait_for_timeout(700)
        page.locator('button[data-tab="stock"]').click()
        page.wait_for_timeout(1600)
        page.locator('button[data-tab="activity"]').click()
        page.wait_for_timeout(1500)
        page.locator('button[data-tab="closing"]').click()
        page.wait_for_timeout(4400)
        vid_path = Path(page.video.path())
        ctx.close()
        clips["live_closing"] = vid_path

        # Also render overlays & graphic slides using a clean page
        sl_ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        sl_page = sl_ctx.new_page()
        overlays = {
            "ov_hook": _lower_third_html(
                "THE KIRANA COUNTER PROBLEM",
                "Munshi — The Talking Counter for India's Kiranas",
                ["13M+ Kirana Shops", "Paper Khatas Leak Credit", "Soundboxes Only Shout"],
            ),
            "ov_box": _lower_third_html(
                "MEET MUNSHI · INDUSTRIAL VOICE HARDWARE",
                "Hold One Button. Speak Naturally. Book Everything.",
                ["₹1,000 ESP32-S3 BOM", "HI · KN · TA · EN", "Sarvam AI Voice Stack"],
            ),
            "ov_closing": _lower_third_html(
                "CLOSING TIME, SOLVED",
                "Zero Late-Night Tallying. Books Closed On Time.",
                ["WhatsApp Day Book", "Polite Udhaar Reminders", "Integer-Paise Exact"],
            ),
        }
        for key, html in overlays.items():
            out_png = work / f"{key}.png"
            _render_html_png(sl_page, html, out_png, transparent=True)
            clips[key] = out_png

        arch_png = work / "slide_arch.png"
        _render_html_png(sl_page, _architecture_slide_html(), arch_png, transparent=False)
        clips["slide_arch"] = arch_png

        launch_png = work / "slide_launch.png"
        _render_html_png(sl_page, _launch_slide_html(), launch_png, transparent=False)
        clips["slide_launch"] = launch_png

        sl_ctx.close()
        browser.close()

    return clips


def main() -> None:
    if not KOKORO_MODEL.exists() or not KOKORO_VOICES.exists():
        raise SystemExit("Kokoro model missing at /tmp/kokoro/ — please ensure kokoro-v1.0.onnx is present.")

    gen1 = VEO_DIR / "gen1.mp4"
    gen2 = VEO_DIR / "gen2.mp4"
    gen3 = VEO_DIR / "gen3.mp4"
    print(f"Found Veo clips: gen1={gen1.exists()}, gen2={gen2.exists()}, gen3={gen3.exists()}", flush=True)

    with tempfile.TemporaryDirectory(prefix="munshi_video_v2_") as tmp:
        work = Path(tmp)

        print("1/4 Recording live 30fps browser demos from Vercel + Sarvam AI...", flush=True)
        assets = record_live_vercel_clips(work)

        # 8 tight beats timed cleanly to ~162-168s (~2m 45s, strictly under 3:00 cap)
        scenes_spec = [
            (
                "s1_hook",
                [
                    ("kokoro", "af_heart", "Walk into any Indian kirana store at 7 PM. Every counter already has a UPI soundbox shouting payments, while credit hides in a paper khata.", 0.22, 1.14),
                    ("kokoro", "am_michael", "Owners cannot stop and type while serving a queue. So payments are announced, and immediately forgotten.", 0.30, 1.14),
                ],
            ),
            (
                "s2_meet_munshi",
                [
                    ("kokoro", "af_heart", "Meet Munshi, the talking counter for India's kiranas. A sleek, one-thousand-rupee ESP32 push-to-talk box built for busy hands.", 0.22, 1.14),
                    ("kokoro", "am_michael", "Hold one button while handing groceries. Munshi listens, books sales, stock, and credit, and speaks back in Hindi, Kannada, Tamil, or English.", 0.30, 1.14),
                ],
            ),
            (
                "s3_live_hinglish",
                [
                    ("kokoro", "af_heart", "Watch our live Vercel demo running end-to-end on Sarvam AI. The owner holds the button and speaks one compound Hinglish sentence:", 0.18, 1.15),
                    ("edge", "hi-IN-MadhurNeural", "Ramesh ka do sau chaalis udhaar, do Aashirvaad paanch kilo bik gaye.", 0.18, 1.10),
                    ("kokoro", "am_michael", "Sarvam 105B emits two typed tools at once, updates Ramesh's khata and atta stock in integer paise, and Bulbul V4 confirms live:", 0.16, 1.15),
                    ("sarvam", "hi", "Ramesh के खाते में 240 रुपये उधार लिखा। 2 Aashirvaad Atta 5kg की बिक्री दर्ज, 570 रुपये।", 0.30, 1.08),
                ],
            ),
            (
                "s4_live_multi",
                [
                    ("kokoro", "af_heart", "No language menus. Switch straight to Kannada for a payment, Tamil for credit, or Hinglish for a credit sale:", 0.16, 1.15),
                    ("edge", "kn-IN-GaganNeural", "Lakshmi munooru kottru.", 0.12, 1.08),
                    ("sarvam", "kn", "Lakshmi ಅವರ 300 ರೂಪಾಯಿ ಜಮಾ ಆಯಿತು. ಬಾಕಿ 900 ರೂಪಾಯಿ.", 0.16, 1.08),
                    ("edge", "ta-IN-ValluvarNeural", "Murugan ku irunooru kadan.", 0.12, 1.08),
                    ("sarvam", "ta", "Murugan கணக்கில் 200 ரூபாய் கடன் பதிவானது.", 0.16, 1.08),
                    ("kokoro", "am_michael", "And Fatima ko 3 Parle-G udhaar pe diye drops stock and books udhaar in a single sentence.", 0.28, 1.15),
                ],
            ),
            (
                "s5_live_upi",
                [
                    ("kokoro", "af_heart", "Here is where Munshi beats one-way soundboxes. When Suresh pays 350 rupees on UPI, Munshi checks his khata and asks:", 0.16, 1.15),
                    ("sarvam", "hi", "Suresh ने 350 रुपये UPI से भेजे। उनका 350 रुपये उधार बाकी है, क्या उधार क्लियर कर दूँ?", 0.18, 1.09),
                    ("kokoro", "am_michael", "One spoken yes or tap clears Suresh to zero, reconciling UPI cash flow with credit automatically.", 0.28, 1.15),
                ],
            ),
            (
                "s6_live_closing",
                [
                    ("kokoro", "af_heart", "At closing time, low stock is flagged, every entry sits in an IST audit log, and Munshi drafts a one-tap WhatsApp summary with polite multilingual reminders.", 0.24, 1.14),
                    ("kokoro", "am_michael", "No shoebox of paper slips. The shopkeeper locks up on time with books already closed.", 0.30, 1.14),
                ],
            ),
            (
                "s7_arch_resilience",
                [
                    ("kokoro", "af_heart", "Under the hood: Saaras V4 hears code-mixed Indian speech, Sarvam 105B plans strict tools, and deterministic code owns every rupee.", 0.20, 1.15),
                    ("kokoro", "am_michael", "If cloud APIs slow down or get costly, our offline rule parser takes over automatically, and Docker Compose starts it with zero secret keys.", 0.28, 1.15),
                ],
            ),
            (
                "s8_launch",
                [
                    ("kokoro", "af_heart", "We launch with 50 Bengaluru kiranas, scale past 200 via UPI soundbox distributors, and grow to 10,000 talking counters with voice GST billing.", 0.20, 1.14),
                    ("kokoro", "am_michael", "Try our live Sarvam AI demo now at kirana-ledger-vercel-demo.vercel.app. Munshi: voice-first bookkeeping for India's kiranas.", 0.55, 1.12),
                ],
            ),
        ]

        print("2/4 Synthesizing Kokoro hosts + LIVE Sarvam Bulbul v4-flash voices...", flush=True)
        scene_audio: dict[str, Path] = {}
        scene_dur: dict[str, float] = {}
        for name, segs in scenes_spec:
            s_work = work / f"aud_{name}"
            s_work.mkdir()
            wav = build_audio_track(s_work, segs)
            dur = _probe_duration(wav)
            scene_audio[name] = wav
            scene_dur[name] = dur
            print(f"    {name}: {dur:.2f}s", flush=True)

        total_dur = sum(scene_dur.values())
        print(f"    Total planned runtime: {total_dur:.2f}s ({total_dur/60:.2f} min)", flush=True)

        print("3/4 Cutting Veo live-action clips + live 30fps Vercel recordings + slides...", flush=True)
        scene_videos: list[Path] = []

        # Scene 1: Hook — Use gen3.mp4 (if uploaded) else gen1.mp4 Shot A (0.0–1.95s) + kirana_counter.jpg fallback blend
        s1_mp4 = work / "v_s1.mp4"
        d1 = scene_dur["s1_hook"]
        if gen3.exists():
            _fit_clip_duration(gen3, s1_mp4, d1, overlay_png=assets["ov_hook"])
        elif gen1.exists():
            c1a = work / "s1_a.mp4"
            c1b = work / "s1_b.mp4"
            _fit_clip_duration(gen1, c1a, d1 * 0.42, start=0.0, end=1.95, overlay_png=assets["ov_hook"])
            _ken_burns_clip(ASSETS / "kirana_counter.jpg", c1b, d1 * 0.62, 1.0, 1.08, overlay_png=assets["ov_hook"])
            _concat_video_clips([c1a, c1b], s1_mp4, d1, xfade_sec=0.45)
        else:
            _ken_burns_clip(ASSETS / "kirana_counter.jpg", s1_mp4, d1, 1.0, 1.08, overlay_png=assets["ov_hook"])
        scene_videos.append(s1_mp4)

        # Scene 2: Meet Munshi — gen1 Shot B (hero box macro 2.05–3.95s) + gen2 (if uploaded) or gen1 Shot C (5.90–7.85s) + munshi_box.jpg
        s2_mp4 = work / "v_s2.mp4"
        d2 = scene_dur["s2_meet_munshi"]
        if gen1.exists():
            c2a = work / "s2_a.mp4"
            c2b = work / "s2_b.mp4"
            if gen2.exists():
                _fit_clip_duration(gen1, c2a, d2 * 0.26, start=2.05, end=3.95, overlay_png=assets["ov_box"])
                _fit_clip_duration(gen2, c2b, d2 * 0.78, overlay_png=assets["ov_box"])
            else:
                _fit_clip_duration(gen1, c2a, d2 * 0.48, start=2.05, end=3.95, overlay_png=assets["ov_box"])
                c2b1 = work / "s2_b1.mp4"
                c2b2 = work / "s2_b2.mp4"
                _fit_clip_duration(gen1, c2b1, d2 * 0.30, start=5.90, end=7.85, overlay_png=assets["ov_box"])
                _ken_burns_clip(ASSETS / "munshi_box.jpg", c2b2, d2 * 0.30, 1.0, 1.07, overlay_png=assets["ov_box"])
                _concat_video_clips([c2b1, c2b2], c2b, d2 * 0.56, xfade_sec=0.35)
            _concat_video_clips([c2a, c2b], s2_mp4, d2, xfade_sec=0.40)
        else:
            _ken_burns_clip(ASSETS / "munshi_box.jpg", s2_mp4, d2, 1.0, 1.08, overlay_png=assets["ov_box"])
        scene_videos.append(s2_mp4)

        # Scene 3: Live Hinglish on Vercel + Sarvam 105B
        s3_mp4 = work / "v_s3.mp4"
        _fit_clip_duration(assets["live_hinglish"], s3_mp4, scene_dur["s3_live_hinglish"], start=0.3)
        scene_videos.append(s3_mp4)

        # Scene 4: Live Multilingual (Kannada + Tamil + Credit Sale)
        s4_mp4 = work / "v_s4.mp4"
        _fit_clip_duration(assets["live_multi"], s4_mp4, scene_dur["s4_live_multi"], start=0.3)
        scene_videos.append(s4_mp4)

        # Scene 5: Live UPI Soundbox Settlement
        s5_mp4 = work / "v_s5.mp4"
        _fit_clip_duration(assets["live_upi"], s5_mp4, scene_dur["s5_live_upi"], start=0.3)
        scene_videos.append(s5_mp4)

        # Scene 6: Live Closing Desk + Veo Shot D (calm closing-time shopkeeper)
        s6_mp4 = work / "v_s6.mp4"
        d6 = scene_dur["s6_live_closing"]
        if gen1.exists():
            c6a = work / "s6_a.mp4"
            c6b = work / "s6_b.mp4"
            _fit_clip_duration(assets["live_closing"], c6a, d6 * 0.68, start=2.2)
            _fit_clip_duration(gen1, c6b, d6 * 0.36, start=8.00, end=10.00, overlay_png=assets["ov_closing"])
            _concat_video_clips([c6a, c6b], s6_mp4, d6, xfade_sec=0.40)
        else:
            _fit_clip_duration(assets["live_closing"], s6_mp4, d6, start=2.0)
        scene_videos.append(s6_mp4)

        # Scene 7: Architecture & Zero-Key Docker Resilience
        s7_mp4 = work / "v_s7.mp4"
        _ken_burns_clip(assets["slide_arch"], s7_mp4, scene_dur["s7_arch_resilience"], 1.0, 1.03)
        scene_videos.append(s7_mp4)

        # Scene 8: Launch Plan & Closing CTA
        s8_mp4 = work / "v_s8.mp4"
        _ken_burns_clip(assets["slide_launch"], s8_mp4, scene_dur["s8_launch"], 1.0, 1.03)
        scene_videos.append(s8_mp4)

        print("4/4 Mastering final H.264 + AAC MP4 with ambient music bed...", flush=True)
        # Concatenate per-scene video + audio cleanly (exact sync per scene, no drift!)
        muxed_scenes: list[Path] = []
        for idx, ((name, _), v_clip) in enumerate(zip(scenes_spec, scene_videos)):
            m_mp4 = work / f"mux_{idx:02d}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(v_clip),
                    "-i", str(scene_audio[name]),
                    "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest",
                    str(m_mp4),
                ],
                check=True,
            )
            muxed_scenes.append(m_mp4)

        v_list = work / "final_concat.txt"
        v_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in muxed_scenes), encoding="utf-8")
        raw_full = work / "raw_full.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(v_list),
                "-c", "copy",
                str(raw_full),
            ],
            check=True,
        )

        final_dur = _probe_duration(raw_full)
        bed_wav = work / "ambient_bed.wav"
        build_ambient_bed(bed_wav, final_dur + 0.5)

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_full),
                "-i", str(bed_wav),
                "-filter_complex",
                "[0:a]volume=1.0[vo];[1:a]volume=0.22[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart",
                str(OUT_MP4),
            ],
            check=True,
        )

        out_dur = _probe_duration(OUT_MP4)
        out_mb = OUT_MP4.stat().st_size / (1024 * 1024)
        print(f"DONE: {OUT_MP4} ({out_dur:.1f}s / {out_dur/60:.2f} min, {out_mb:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
