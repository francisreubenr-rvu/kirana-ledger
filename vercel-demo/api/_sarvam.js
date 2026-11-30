/**
 * Shared Sarvam AI client for Vercel Serverless Functions (Node 20+ native fetch / FormData / Blob).
 * Mirrors the verified API contracts in server/speech.py, server/llm.py, and server/tools.py:
 *   - STT: POST /speech-to-text        (saaras:v4, codemix, keyterms <= 50)
 *   - LLM: POST /v1/chat/completions   (sarvam-105b, OpenAI-format tools + tool_choice: auto)
 *   - TTS: POST /text-to-speech        (bulbul:v4-flash, 16 kHz WAV)
 */

export const BCP47 = {
  hi: "hi-IN",
  kn: "kn-IN",
  ta: "ta-IN",
  en: "en-IN",
};

export const TOOLS = [
  {
    type: "function",
    function: {
      name: "add_credit",
      description: "Customer took goods on credit (udhaar / ಸಾಲ / கடன்). Adds to what they owe.",
      parameters: {
        type: "object",
        properties: {
          customer: { type: "string", description: "Customer name in Latin script, Title Case, e.g. 'Ramesh'" },
          amount: { type: "number", description: "Amount in rupees" },
          note: { type: "string", description: "Optional: what was taken" },
        },
        required: ["customer", "amount"],
      },
    },
  },
  {
    type: "function",
    function: {
      name: "record_payment",
      description: "Customer paid back money they owed (jama / wapas / lautaye / kottru / ಕೊಟ್ಟರು / கொடுத்தார்).",
      parameters: {
        type: "object",
        properties: {
          customer: { type: "string", description: "Customer name in Latin script, Title Case" },
          amount: { type: "number", description: "Amount in rupees" },
        },
        required: ["customer", "amount"],
      },
    },
  },
  {
    type: "function",
    function: {
      name: "record_sale",
      description: "Goods were sold (bik gaye / becha / ಮಾರಾಟ / விற்றது). Decrements stock. Pass customer only if the sale was on credit.",
      parameters: {
        type: "object",
        properties: {
          item: { type: "string", description: "Item name incl. brand and size, e.g. 'Aashirvaad Atta 5kg'" },
          qty: { type: "number", description: "Quantity sold" },
          amount: { type: "number", description: "Total rupees, only if the owner said a price" },
          customer: { type: "string", description: "Only for a credit sale" },
        },
        required: ["item", "qty"],
      },
    },
  },
  {
    type: "function",
    function: {
      name: "update_stock",
      description: "New stock arrived (maal aaya / ಬಂದಿದೆ / வந்தது) — positive qty; or remove damaged/expired stock — negative qty.",
      parameters: {
        type: "object",
        properties: {
          item: { type: "string" },
          qty: { type: "number", description: "Positive to add, negative to remove" },
          price: { type: "number", description: "Optional selling price per unit in rupees" },
        },
        required: ["item", "qty"],
      },
    },
  },
  {
    type: "function",
    function: {
      name: "query_balance",
      description: "How much does a customer owe? (kitna baaki / ಎಷ್ಟು ಬಾಕಿ / எவ்வளவு பாக்கி)",
      parameters: {
        type: "object",
        properties: { customer: { type: "string" } },
        required: ["customer"],
      },
    },
  },
  {
    type: "function",
    function: {
      name: "daily_summary",
      description: "Today's totals: sales, credit given, payments, outstanding dues, low stock (aaj ka hisaab / ಇಂದಿನ ಲೆಕ್ಕ / இன்றைய கணக்கு).",
      parameters: {
        type: "object",
        properties: { day: { type: "string", description: "YYYY-MM-DD; omit for today" } },
      },
    },
  },
];

export function getConfig(env = process.env) {
  const clean = (k, def = "") => {
    const v = env[k];
    return v && String(v).trim() ? String(v).trim() : def;
  };
  const apiKey = clean("SARVAM_API_KEY");
  const forceMock = ["1", "true", "yes"].includes(clean("KIRANA_MOCK").toLowerCase());
  const baseUrl = clean("SARVAM_BASE_URL", "https://api.sarvam.ai").replace(/\/+$/, "");
  return {
    apiKey,
    live: Boolean(apiKey) && !forceMock,
    baseUrl,
    sttModel: clean("STT_MODEL", "saaras:v4"),
    sttMode: clean("STT_MODE", "codemix"),
    sttLanguage: clean("STT_LANGUAGE", "unknown"),
    llmModel: clean("LLM_MODEL", "sarvam-105b"),
    llmUrl: clean("LLM_URL", `${baseUrl}/v1/chat/completions`),
    llmReasoningEffort: clean("LLM_REASONING_EFFORT", "low"),
    ttsModel: clean("TTS_MODEL", "bulbul:v4-flash"),
    ttsSampleRate: Number(clean("TTS_SAMPLE_RATE", "16000")) || 16000,
    speakers: {
      hi: clean("TTS_SPEAKER_HI", "shubh_hi_customer"),
      kn: clean("TTS_SPEAKER_KN", "chaitra_kn_conversation"),
      ta: clean("TTS_SPEAKER_TA", "gokul_ta_narration"),
      en: clean("TTS_SPEAKER_EN", "simran_en_customer"),
    },
    shopName: clean("SHOP_NAME", "Sri Lakshmi Kirana"),
  };
}

export function shortLang(code) {
  if (!code) return "";
  const s = String(code).split("-")[0].toLowerCase();
  return ["hi", "kn", "ta", "en"].includes(s) ? s : "";
}

function todayIST() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
}

function buildSystemPrompt(customers = [], items = []) {
  return `You are Munshi, the bookkeeper inside a voice ledger on an Indian kirana shop counter.
The shop owner speaks Hinglish, Hindi, Kannada or Tamil (often code-mixed). Each message is one speech transcript. Turn it into ledger tool calls.

Rules:
- Call one tool per distinct action; a single sentence can contain several (e.g. a credit AND a sale).
- "X ka 240 udhaar" / "X ge 240 saala" / "X ku 240 kadan" = add_credit(X, 240).
- "X ne 100 diye / jama" / "X 100 kottru / kottidaare / ಕೊಟ್ಟರು" / "X 100 kuduthaar / koduthaar" / "X ne 100 lautaye" = record_payment(X, 100). Amounts may use Indian grouping: "1,20,000" = 120000.
- But "gave" TO a customer is credit: "Xge 60 saala kottru" / "X ko 60 diye" / "Xukku 60 kadan kuduthaar" = add_credit(X, 60).
- "2 Aashirvaad 5kg bik gaye" = record_sale(item="Aashirvaad Atta 5kg", qty=2). Sizes like 5kg are part of the item, not quantities.
- If goods were given to a named customer on credit, use record_sale with customer set (do NOT also call add_credit).
- "20 Maggi aaye / maal aaya" = update_stock(item, +20). Damaged/expired = negative qty.
- "X ka kitna baaki" = query_balance(X). "Aaj ka hisaab" = daily_summary().
- Customer names: Latin script, Title Case (रमेश -> Ramesh). Amounts are rupees as numbers.
- Prefer names from the known lists below when the transcript is close to one (e.g. "Sures" = Suresh). If it is close to two of them, call no tool and ask which one.
- Never invent amounts. If something essential is missing or unclear, call no tool and reply with ONE short question in the owner's language.
Known customers: ${customers.length ? customers.join(", ") : "(none yet)"}
Known items: ${items.length ? items.join(", ") : "(none yet)"}
Today (IST): ${todayIST()}`;
}

export async function transcribeAudio(audioBuffer, mimeType = "audio/wav", keyterms = [], cfg = getConfig(), fetchImpl = fetch) {
  const ext = mimeType.includes("webm") ? "webm" : mimeType.includes("ogg") ? "ogg" : mimeType.includes("mp4") ? "m4a" : "wav";
  const url = `${cfg.baseUrl}/speech-to-text`;
  const headers = { "api-subscription-key": cfg.apiKey };

  const makeForm = (includeMode) => {
    const fd = new FormData();
    fd.append("file", new Blob([audioBuffer], { type: mimeType || "audio/wav" }), `speech.${ext}`);
    fd.append("model", cfg.sttModel);
    fd.append("language_code", cfg.sttLanguage);
    if (includeMode && cfg.sttMode) fd.append("mode", cfg.sttMode);
    if (keyterms.length && cfg.sttModel === "saaras:v4") {
      fd.append("keyterms", JSON.stringify(keyterms.slice(0, 50).map((k) => String(k).slice(0, 64))));
    }
    return fd;
  };

  let resp = await fetchImpl(url, { method: "POST", headers, body: makeForm(true) });
  if ((resp.status === 400 || resp.status === 422) && cfg.sttMode) {
    resp = await fetchImpl(url, { method: "POST", headers, body: makeForm(false) });
  }
  if (!resp.ok) {
    const txt = await resp.text().catch(() => "");
    throw new Error(`Sarvam STT HTTP ${resp.status}: ${txt.slice(0, 160)}`);
  }
  const j = await resp.json();
  return {
    transcript: String(j.transcript || "").trim(),
    lang: shortLang(j.language_code),
    raw: j,
  };
}

export async function planTools(transcript, customers = [], items = [], cfg = getConfig(), fetchImpl = fetch) {
  const body = {
    model: cfg.llmModel,
    messages: [
      { role: "system", content: buildSystemPrompt(customers, items) },
      { role: "user", content: transcript },
    ],
    tools: TOOLS,
    tool_choice: "auto",
    temperature: 0.1,
    max_tokens: 1024,
  };
  if (cfg.llmReasoningEffort) body.reasoning_effort = cfg.llmReasoningEffort;

  const resp = await fetchImpl(cfg.llmUrl, {
    method: "POST",
    headers: {
      "api-subscription-key": cfg.apiKey,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!resp.ok) {
    const txt = await resp.text().catch(() => "");
    throw new Error(`Sarvam LLM HTTP ${resp.status}: ${txt.slice(0, 160)}`);
  }
  const j = await resp.json();
  const msg = (j.choices && j.choices[0] && j.choices[0].message) || {};
  const calls = [];
  for (const tc of msg.tool_calls || []) {
    const fn = tc.function || {};
    let args = fn.arguments || "{}";
    if (typeof args === "string") {
      try {
        args = JSON.parse(args);
      } catch {
        continue;
      }
    }
    if (fn.name) calls.push({ tool: fn.name, args, id: tc.id });
  }
  return {
    calls,
    say: !calls.length && msg.content ? String(msg.content).trim() : null,
    provider: "sarvam",
  };
}

export async function synthesizeSpeech(text, lang = "hi", cfg = getConfig(), fetchImpl = fetch) {
  const cleanLang = BCP47[lang] ? lang : "hi";
  const body = {
    text: String(text || "").slice(0, 2500),
    language_code: BCP47[cleanLang],
    speaker: cfg.speakers[cleanLang] || cfg.speakers.hi,
    model: cfg.ttsModel,
    speech_sample_rate: cfg.ttsSampleRate,
    output_audio_codec: "wav",
  };
  const resp = await fetchImpl(`${cfg.baseUrl}/text-to-speech`, {
    method: "POST",
    headers: {
      "api-subscription-key": cfg.apiKey,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!resp.ok) {
    const txt = await resp.text().catch(() => "");
    throw new Error(`Sarvam TTS HTTP ${resp.status}: ${txt.slice(0, 160)}`);
  }
  const j = await resp.json();
  const audioB64 = j.audios && j.audios[0];
  if (!audioB64) throw new Error("Sarvam TTS returned no audio");
  return { audio_b64: audioB64, provider: "sarvam" };
}

export async function readJsonBody(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") return JSON.parse(req.body || "{}");
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const raw = Buffer.concat(chunks).toString("utf8");
  return raw ? JSON.parse(raw) : {};
}

export function sendJson(res, status, data) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify(data));
}
