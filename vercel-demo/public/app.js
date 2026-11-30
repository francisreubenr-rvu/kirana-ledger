/* Munshi Vercel Software Demo controller
 * Combines client-persisted deterministic accounting (Kirana.Ledger, 219-assertion parity with Python)
 * with live Sarvam AI Serverless Functions (/api/voice -> Saaras v4 + 105B, /api/text -> 105B, /api/tts -> Bulbul v4).
 * Automatically falls back to the built-in offline rule parser + Web SpeechSynthesis if SARVAM_API_KEY is not set.
 */
(function () {
  "use strict";
  const K = window.Kirana;
  const $ = (id) => document.getElementById(id);
  const STORE_KEY = "munshi-vercel-ledger-v1";
  const BCP47 = { hi: "hi-IN", kn: "kn-IN", ta: "ta-IN", en: "en-IN" };
  const esc = (s) =>
    String(s === null || s === undefined ? "" : s).replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
    );
  const money = (n) =>
    n === null || n === undefined
      ? "—"
      : "₹" + Number(n).toLocaleString("en-IN", { maximumFractionDigits: 2 });
  const fmtQty = (n) => Number(n).toLocaleString("en-IN", { maximumFractionDigits: 2 });

  // ---------------------------------------------------------------- state
  let ledger = loadLedger();
  let offlineAgent = new K.Agent(ledger);
  let sarvamLive = false;
  let lastReply = null; // { text, lang, audio_b64 }
  let activeAudio = null;
  let pendingUpi = null;

  function loadLedger() {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (raw) return new K.Ledger(JSON.parse(raw));
    } catch (_) {}
    const L = new K.Ledger();
    L.seedDemo(true);
    return L;
  }
  function saveLedger() {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(ledger.toJSON()));
    } catch (_) {}
  }

  function knownLists() {
    const snap = ledger.snapshot(1);
    return {
      customers: snap.customers.map((c) => c.name),
      items: snap.items.map((i) => i.name),
    };
  }

  // ----------------------------------------------------------- hardware UI
  function setHwState(mode, label) {
    const box = $("hwBox");
    box.classList.remove("listening", "thinking", "speaking", "upi");
    if (mode) box.classList.add(mode);
    $("ledText").textContent = label;
  }

  function setTelemetry(stage, state, label) {
    const map = { stt: "stStt", llm: "stLlm", act: "stAct", tts: "stTts" };
    const el = $(map[stage]);
    if (!el) return;
    el.classList.remove("active", "done");
    if (state) el.classList.add(state);
    if (label) el.querySelector("span").textContent = label;
  }

  function resetTelemetry() {
    ["stt", "llm", "act", "tts"].forEach((s) => setTelemetry(s, ""));
  }

  // --------------------------------------------------------------- health
  async function checkHealth() {
    try {
      const r = await fetch("/api/health");
      const h = await r.json();
      sarvamLive = Boolean(h.live);
      if (h.shop) $("shopSub").textContent = `${h.shop} · Voice-First Counter Bookkeeper`;
      const pill = $("enginePill");
      if (sarvamLive) {
        pill.classList.add("live");
        $("engineText").textContent = `SARVAM LIVE · ${h.modes.stt} + ${h.modes.llm} + ${h.modes.tts}`;
        $("keyNotice").style.display = "none";
      } else {
        pill.classList.remove("live");
        $("engineText").textContent = "OFFLINE ENGINE · ADD SARVAM_API_KEY IN VERCEL";
        $("keyNotice").style.display = "";
        $("stSttVal").textContent = "Web Speech";
        $("stLlmVal").textContent = "Rule Engine";
        $("stTtsVal").textContent = "Browser TTS";
      }
    } catch (_) {
      $("engineText").textContent = "OFFLINE ENGINE (LOCAL)";
      $("keyNotice").style.display = "";
    }
  }

  // ------------------------------------------------------------------ tabs
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      document.querySelectorAll(".tab-pane").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      $("pane-" + btn.dataset.tab).classList.add("active");
    });
  });

  // --------------------------------------------------------------- samples
  async function loadSamples() {
    let samples = [
      { lang: "hi", text: "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye" },
      { lang: "kn", text: "Lakshmi 300 kottru" },
      { lang: "ta", text: "Murugan ku 200 kadan" },
      { lang: "hi", text: "Fatima ko 3 Parle-G udhaar pe diye" },
      { lang: "hi", text: "Suresh ka kitna baaki hai" },
      { lang: "hi", text: "aaj ka hisaab batao" },
    ];
    try {
      const r = await fetch("/utterances.json");
      if (r.ok) {
        const all = await r.json();
        const byLang = { hi: [], kn: [], ta: [], en: [] };
        all.forEach((s) => (byLang[s.lang] || byLang.hi).push(s));
        const mixed = [];
        for (let i = 0; mixed.length < 10; i++) {
          let added = false;
          for (const l of ["hi", "kn", "ta", "en"]) {
            if (byLang[l][i]) {
              mixed.push(byLang[l][i]);
              added = true;
            }
          }
          if (!added) break;
        }
        if (mixed.length) samples = mixed;
      }
    } catch (_) {}

    $("chips").innerHTML = samples
      .map(
        (s, i) =>
          `<button type="button" class="chip" data-i="${i}"><span class="tag">${esc(s.lang).toUpperCase()}</span>${esc(s.text)}</button>`
      )
      .join("");
    $("chips")
      .querySelectorAll(".chip")
      .forEach((b) =>
        b.addEventListener("click", () => {
          $("cmdInput").value = samples[+b.dataset.i].text;
          runTextCommand();
        })
      );
  }

  // ------------------------------------------------------- voice playback
  async function speakReply(text, lang) {
    lastReply = { text, lang, audio_b64: null };
    $("replayBtn").disabled = !text;
    if ($("voiceToggle").value !== "1" || !text) return;

    setTelemetry("tts", "active");
    setHwState("speaking", "SPEAKING");

    if (sarvamLive) {
      try {
        const r = await fetch("/api/tts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text, lang }),
        });
        const j = await r.json();
        if (j.ok && j.audio_b64) {
          lastReply.audio_b64 = j.audio_b64;
          setTelemetry("tts", "done", `Bulbul ${j.ms}ms`);
          playAudioB64(j.audio_b64);
          return;
        }
      } catch (_) {}
    }
    setTelemetry("tts", "done", "Browser TTS");
    playBrowserSpeech(text, lang);
  }

  function playAudioB64(b64) {
    if (activeAudio) activeAudio.pause();
    activeAudio = new Audio("data:audio/wav;base64," + b64);
    setHwState("speaking", "BULBUL AUDIO");
    activeAudio.onended = () => setHwState("", "READY");
    activeAudio.onerror = () => setHwState("", "READY");
    activeAudio.play().catch(() => setHwState("", "READY"));
  }

  function playBrowserSpeech(text, lang) {
    if (!("speechSynthesis" in window)) {
      setHwState("", "READY");
      return;
    }
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = BCP47[lang] || "hi-IN";
    u.onend = () => setHwState("", "READY");
    u.onerror = () => setHwState("", "READY");
    window.speechSynthesis.speak(u);
  }

  $("replayBtn").addEventListener("click", () => {
    if (!lastReply) return;
    if (lastReply.audio_b64) playAudioB64(lastReply.audio_b64);
    else playBrowserSpeech(lastReply.text, lastReply.lang);
  });

  // ------------------------------------------------ execute planned calls
  function executePlan(transcript, calls, say, langHint, provider, ms, warnings = []) {
    setTelemetry("act", "active");
    const forced = $("replyLang").value;
    const lang = forced !== "auto" ? forced : langHint || K.detectLang(transcript);
    const actions = [];
    for (const c of calls || []) {
      const result = K.runTool(ledger, c.tool, c.args || {});
      actions.push({ tool: c.tool, args: c.args || {}, result });
    }
    saveLedger();
    setTelemetry("act", "done", `${actions.length} tool${actions.length === 1 ? "" : "s"}`);

    let reply;
    if (actions.length) {
      reply = actions.map((a) => K.confirm(a.result, lang)).join(" ");
    } else if (say) {
      reply = say;
    } else {
      reply = K.notUnderstood(lang);
    }

    renderResponse({ transcript, lang, actions, reply, provider, ms, warnings });
    refreshLedger(actions);
    speakReply(reply, lang);
  }

  function renderResponse({ transcript, lang, actions, reply, provider, ms, warnings }) {
    $("replyMeta").textContent = `Planner: ${provider} · Language: ${lang.toUpperCase()}${ms != null ? ` · ${ms} ms` : ""}`;
    $("replyHeard").style.display = "";
    $("replyHeard").innerHTML = `Heard: <strong>"${esc(transcript)}"</strong>`;
    $("replyText").textContent = reply;
    $("replyText").lang = BCP47[lang] || "en-IN";
    $("toolPills").innerHTML = actions.length
      ? actions
          .map(
            (a) =>
              `<span class="${a.result && a.result.ok ? "" : "err"}">${esc(a.tool)}(${esc(
                Object.entries(a.args || {})
                  .map(([k, v]) => `${k}=${v}`)
                  .join(", ")
              )})</span>`
          )
          .join("")
      : `<span class="err">no ledger mutation</span>`;
    $("warnLine").textContent = (warnings || []).join(" · ");
    $("rawBox").style.display = "";
    $("rawJson").textContent = JSON.stringify(actions, null, 2);
  }

  // -------------------------------------------------------- text pipeline
  async function runTextCommand() {
    const text = $("cmdInput").value.trim();
    if (!text) return;

    // Allow spoken/typed "yes" to confirm pending UPI settlement!
    if (pendingUpi && /^(yes|haan|ha|ok|kar do|settle|clear|ಹೌದು|ஆம்)\b/i.test(text)) {
      $("cmdInput").value = "";
      confirmPendingUpi();
      return;
    }

    $("sendBtn").disabled = true;
    resetTelemetry();
    setHwState("thinking", "PLANNING");
    setTelemetry("stt", "done", "Text Input");
    setTelemetry("llm", "active");
    const t0 = performance.now();

    try {
      const { customers, items } = knownLists();
      let handledBySarvam = false;
      let warnings = [];

      if (sarvamLive) {
        const r = await fetch("/api/text", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text, customers, items }),
        });
        const j = await r.json();
        if (j.ok && !j.fallback) {
          handledBySarvam = true;
          setTelemetry("llm", "done", `105B ${j.ms}ms`);
          executePlan(text, j.calls, j.say, "", "sarvam-105b", j.ms, j.warnings);
        } else if (j.warning) {
          warnings.push(j.warning);
        }
      }

      if (!handledBySarvam) {
        const out = offlineAgent.handleText(text, $("replyLang").value === "auto" ? "" : $("replyLang").value);
        saveLedger();
        const ms = Math.round(performance.now() - t0);
        setTelemetry("llm", "done", "Rules 1ms");
        setTelemetry("act", "done", `${out.actions.length} tool${out.actions.length === 1 ? "" : "s"}`);
        renderResponse({
          transcript: out.transcript,
          lang: out.lang,
          actions: out.actions,
          reply: out.reply,
          provider: "offline-rules",
          ms,
          warnings,
        });
        refreshLedger(out.actions);
        speakReply(out.reply, out.lang);
      }
      $("cmdInput").value = "";
    } catch (e) {
      setHwState("", "READY");
      $("warnLine").textContent = "Command failed: " + e.message;
    } finally {
      $("sendBtn").disabled = false;
    }
  }

  $("sendBtn").addEventListener("click", runTextCommand);
  $("cmdInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") runTextCommand();
  });

  // ------------------------------------------------ UPI soundbox simulator
  function triggerUpi(customer, amount) {
    const balRes = ledger.query_balance({ customer });
    const owes = balRes.known && balRes.balance > 0 ? balRes.balance : 0;
    setHwState("upi", `UPI ₹${amount}`);

    if (owes > 0) {
      pendingUpi = { customer, amount };
      const msg = `₹${amount} received via UPI from ${customer}. ${customer} owes ₹${owes} udhaar. Settle their credit balance?`;
      $("upiMsg").textContent = msg;
      $("upiPrompt").style.display = "";
      renderResponse({
        transcript: `[UPI Webhook] ₹${amount} received from ${customer}`,
        lang: "en",
        actions: [],
        reply: `${customer} sent ₹${amount} on UPI. They owe ₹${owes} udhaar. Say "yes" or tap Settle to clear it.`,
        provider: "munshi-soundbox",
        ms: 4,
        warnings: [],
      });
      speakReply(`${customer} ने ${amount} रुपये UPI से भेजे। उनका ${owes} रुपये उधार बाकी है, क्या उधार क्लियर कर दूँ?`, "hi");
    } else {
      pendingUpi = null;
      $("upiPrompt").style.display = "none";
      const reply = `₹${amount} UPI payment received from ${customer}. No pending udhaar to settle.`;
      renderResponse({
        transcript: `[UPI Webhook] ₹${amount} received from ${customer}`,
        lang: "en",
        actions: [],
        reply,
        provider: "munshi-soundbox",
        ms: 3,
        warnings: [],
      });
      speakReply(reply, "en");
    }
  }

  function confirmPendingUpi() {
    if (!pendingUpi) return;
    const { customer, amount } = pendingUpi;
    pendingUpi = null;
    $("upiPrompt").style.display = "none";
    executePlan(
      `[UPI Settled] ${customer} paid ₹${amount}`,
      [{ tool: "record_payment", args: { customer, amount } }],
      null,
      $("replyLang").value === "auto" ? "hi" : $("replyLang").value,
      "munshi-soundbox",
      5,
      []
    );
  }

  document.querySelectorAll("[data-upi-name]").forEach((btn) => {
    btn.addEventListener("click", () => {
      triggerUpi(btn.dataset.upiName, Number(btn.dataset.upiAmt));
    });
  });
  $("upiSettle").addEventListener("click", confirmPendingUpi);
  $("upiDismiss").addEventListener("click", () => {
    pendingUpi = null;
    $("upiPrompt").style.display = "none";
    setHwState("", "READY");
  });

  // ------------------------------ push-to-talk recorder (16 kHz mono WAV)
  let rec = null;
  let chunks = [];
  let stream = null;
  let isHolding = false;
  let pressSeq = 0;

  function stopTracks(s) {
    if (s) s.getTracks().forEach((t) => { try { t.stop(); } catch (_) {} });
  }

  async function toWav16kBase64(blob) {
    const buf = await blob.arrayBuffer();
    const ctx = new AudioContext();
    let audio;
    try {
      audio = await ctx.decodeAudioData(buf);
    } finally {
      ctx.close();
    }
    const off = new OfflineAudioContext(1, Math.max(1, Math.ceil(audio.duration * 16000)), 16000);
    const src = off.createBufferSource();
    src.buffer = audio;
    src.connect(off.destination);
    src.start();
    const pcm = (await off.startRendering()).getChannelData(0);
    const view = new DataView(new ArrayBuffer(44 + pcm.length * 2));
    const w = (o, s) => [...s].forEach((c, i) => view.setUint8(o + i, c.charCodeAt(0)));
    w(0, "RIFF");
    view.setUint32(4, 36 + pcm.length * 2, true);
    w(8, "WAVE");
    w(12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, 16000, true);
    view.setUint32(28, 32000, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    w(36, "data");
    view.setUint32(40, pcm.length * 2, true);
    pcm.forEach((v, i) => view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, v)) * 0x7fff, true));
    const bytes = new Uint8Array(view.buffer);
    let bin = "";
    for (let i = 0; i < bytes.length; i += 0x8000) {
      bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    }
    return btoa(bin);
  }

  function runBrowserSpeechFallback() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      $("cmdInput").value = "Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye";
      runTextCommand();
      return;
    }
    const sr = new SR();
    const l = $("replyLang").value;
    sr.lang = BCP47[l === "auto" ? "hi" : l];
    sr.interimResults = false;
    setHwState("listening", "WEB SPEECH");
    sr.onresult = (e) => {
      const txt = e.results[0][0].transcript;
      $("cmdInput").value = txt;
      runTextCommand();
    };
    sr.onerror = () => {
      setHwState("", "READY");
      $("warnLine").textContent = "Browser speech recognition unavailable; type a command or tap a sample chip below.";
    };
    sr.onend = () => {
      if ($("hwBox").classList.contains("listening")) setHwState("", "READY");
    };
    sr.start();
  }

  async function startPtt() {
    if (isHolding || $("ptt").disabled) return;
    if (!sarvamLive) {
      runBrowserSpeechFallback();
      return;
    }
    isHolding = true;
    const seq = ++pressSeq;

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      isHolding = false;
      runBrowserSpeechFallback();
      return;
    }

    let acquired;
    try {
      acquired = await navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true },
      });
    } catch (e) {
      isHolding = false;
      setHwState("", "READY");
      $("warnLine").textContent = "Microphone denied (" + e.message + "). Type a command or click a sample below.";
      return;
    }

    if (!isHolding || seq !== pressSeq) {
      stopTracks(acquired);
      setHwState("", "READY");
      return;
    }

    stream = acquired;
    chunks = [];
    rec = new MediaRecorder(stream);
    rec.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data); };
    rec.onstop = () => {
      const active = stream;
      stream = null;
      stopTracks(active);
      const mime = rec ? rec.mimeType : "audio/webm";
      rec = null;
      sendVoiceBlob(new Blob(chunks, { type: mime }));
    };
    rec.start();
    $("ptt").classList.add("rec");
    $("pttLabel").textContent = "LIVE";
    setHwState("listening", "LISTENING");
  }

  function stopPtt() {
    if (!isHolding && (!rec || rec.state !== "recording")) return;
    isHolding = false;
    $("ptt").classList.remove("rec");
    $("pttLabel").textContent = "HOLD";
    if (rec && rec.state === "recording") {
      try { rec.stop(); } catch (_) { stopTracks(stream); stream = null; rec = null; }
    }
  }

  async function sendVoiceBlob(blob) {
    if (!blob || blob.size < 200) {
      setHwState("", "READY");
      return;
    }
    $("ptt").disabled = true;
    resetTelemetry();
    setHwState("thinking", "SAARAS STT");
    setTelemetry("stt", "active");

    try {
      let audioB64;
      let mimeType = "audio/wav";
      try {
        audioB64 = await toWav16kBase64(blob);
      } catch (_) {
        const arr = new Uint8Array(await blob.arrayBuffer());
        let bin = "";
        for (let i = 0; i < arr.length; i += 0x8000) bin += String.fromCharCode(...arr.subarray(i, i + 0x8000));
        audioB64 = btoa(bin);
        mimeType = blob.type || "audio/webm";
      }

      const { customers, items } = knownLists();
      const r = await fetch("/api/voice", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ audio_b64: audioB64, mime_type: mimeType, customers, items }),
      });
      const j = await r.json();

      if (j.fallback) {
        $("warnLine").textContent = j.warning || "Sarvam unavailable; try typing or clicking a sample.";
        setHwState("", "READY");
        return;
      }

      setTelemetry("stt", "done", `Saaras ${j.stt_ms ?? 0}ms`);
      if (j.fallback_planner && j.transcript) {
        const out = offlineAgent.handleText(j.transcript, j.lang || "");
        saveLedger();
        setTelemetry("llm", "done", "Rules fallback");
        setTelemetry("act", "done", `${out.actions.length} tools`);
        renderResponse({
          transcript: out.transcript,
          lang: out.lang,
          actions: out.actions,
          reply: out.reply,
          provider: "saaras+rules",
          ms: j.ms,
          warnings: j.warnings,
        });
        refreshLedger(out.actions);
        speakReply(out.reply, out.lang);
      } else {
        setTelemetry("llm", "done", `105B ${j.llm_ms ?? 0}ms`);
        executePlan(j.transcript || "", j.calls || [], j.say, j.lang, "sarvam-105b", j.ms, j.warnings);
      }
    } catch (e) {
      $("warnLine").textContent = "Voice pipeline error: " + e.message;
      setHwState("", "READY");
    } finally {
      $("ptt").disabled = false;
    }
  }

  const ptt = $("ptt");
  ptt.addEventListener("pointerdown", (e) => { e.preventDefault(); startPtt(); });
  ptt.addEventListener("pointerup", stopPtt);
  ptt.addEventListener("pointercancel", stopPtt);
  ptt.addEventListener("pointerleave", stopPtt);
  document.addEventListener("keydown", (e) => {
    if (e.code === "Space" && e.target === document.body && !e.repeat) {
      e.preventDefault();
      startPtt();
    }
  });
  document.addEventListener("keyup", (e) => {
    if (e.code === "Space" && e.target === document.body) stopPtt();
  });

  // ------------------------------------------------------- render tables
  function istTime(ts) {
    const d = new Date(ts);
    return isNaN(d)
      ? ""
      : d.toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
  }

  function refreshLedger(actions = []) {
    const snap = ledger.snapshot(18);
    const sum = ledger.daily_summary({});
    const rl = $("remLang").value || "hi";
    const rems = ledger.reminders(rl);
    const remMap = Object.fromEntries(rems.map((r) => [r.customer, r.whatsapp_url]));
    const touched = new Set(
      (actions || []).flatMap((a) => [a.result && a.result.customer, a.result && a.result.item]).filter(Boolean)
    );

    $("kSales").textContent = money(sum.sales_total || 0);
    $("kCredit").textContent = money(sum.credit_given || 0);
    $("kPaid").textContent = money(sum.payments_received || 0);
    $("kDue").textContent = money(sum.outstanding_total || 0);

    $("tbCust").innerHTML = snap.customers
      .map((c) => {
        const cls = c.balance > 0 ? "owes" : c.balance < 0 ? "adv" : "";
        const lbl = c.balance < 0 ? `${money(-c.balance)} adv` : money(c.balance);
        const wa = remMap[c.name]
          ? `<a class="wa-link" href="${esc(remMap[c.name])}" target="_blank" rel="noopener">WhatsApp ↗</a>`
          : `<span style="color:var(--muted);font-size:12px">Clear</span>`;
        return `<tr class="${touched.has(c.name) ? "flash" : ""}"><td><strong>${esc(c.name)}</strong></td><td class="num ${cls}">${lbl}</td><td class="num">${wa}</td></tr>`;
      })
      .join("");

    $("tbStock").innerHTML = snap.items
      .map((i) => {
        const badge = i.stock <= 0 ? `<span class="badge-low">OUT</span>` : i.low ? `<span class="badge-low">LOW</span>` : "";
        return `<tr class="${touched.has(i.name) ? "flash" : ""}"><td><strong>${esc(i.name)}</strong>${badge}</td><td class="num">${money(i.price)}</td><td class="num">${fmtQty(i.stock)}</td></tr>`;
      })
      .join("");

    const feed = [
      ...snap.credit_txns.map((t) => ({
        ts: t.ts,
        text: `${t.kind === "credit" ? "Udhaar" : "Payment"}: ${t.customer}${t.note ? ` (${t.note})` : ""}`,
        amt: (t.kind === "payment" ? "−" : "+") + money(t.amount),
      })),
      ...snap.sales.map((s) => ({
        ts: s.ts,
        text: `Sale: ${fmtQty(s.qty)} × ${s.item}${s.customer ? ` (credit: ${s.customer})` : ""}`,
        amt: money(s.amount),
      })),
    ]
      .sort((a, b) => (a.ts < b.ts ? 1 : a.ts > b.ts ? -1 : 0))
      .slice(0, 18);

    $("tbLog").innerHTML = feed.length
      ? feed.map((f) => `<tr><td>${esc(istTime(f.ts))}</td><td>${esc(f.text)}</td><td class="num"><strong>${esc(f.amt)}</strong></td></tr>`).join("")
      : `<tr><td colspan="3" style="color:var(--muted)">No entries yet.</td></tr>`;

    $("waSummary").textContent = sum.whatsapp_text;
    $("waShare").href = "https://wa.me/?text=" + encodeURIComponent(sum.whatsapp_text);
    $("tbRem").innerHTML = rems.length
      ? rems
          .map(
            (r) =>
              `<tr><td><strong>${esc(r.customer)}</strong> · ${money(r.balance)}<br><span style="font-size:12.5px;color:var(--muted)">${esc(r.text)}</span></td><td class="num"><a class="wa-link" href="${esc(r.whatsapp_url)}" target="_blank" rel="noopener">Remind ↗</a></td></tr>`
          )
          .join("")
      : `<tr><td style="color:var(--muted)">No outstanding balances right now.</td></tr>`;
  }

  $("remLang").addEventListener("change", () => refreshLedger());
  $("copyWa").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("waSummary").textContent);
      $("copyWa").textContent = "Copied!";
      setTimeout(() => { $("copyWa").textContent = "Copy Summary"; }, 1600);
    } catch (_) {}
  });
  $("resetBtn").addEventListener("click", () => {
    ledger.reset(true, true);
    offlineAgent = new K.Agent(ledger);
    saveLedger();
    pendingUpi = null;
    $("upiPrompt").style.display = "none";
    $("replyHeard").style.display = "none";
    $("replyText").textContent = "Demo ledger reset. Ready for your next voice command!";
    $("toolPills").innerHTML = "";
    $("warnLine").textContent = "";
    $("rawBox").style.display = "none";
    resetTelemetry();
    setHwState("", "READY");
    refreshLedger();
  });

  // init
  checkHealth();
  loadSamples();
  refreshLedger();
})();
