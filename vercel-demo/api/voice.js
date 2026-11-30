import { getConfig, planTools, readJsonBody, sendJson, transcribeAudio } from "./_sarvam.js";

const MAX_B64_CHARS = 3_200_000; // ~2.4 MB binary WAV limit

export default async function handler(req, res) {
  if (req.method !== "POST") return sendJson(res, 405, { error: "Method not allowed" });
  const cfg = getConfig();
  let body;
  try {
    body = await readJsonBody(req);
  } catch {
    return sendJson(res, 400, { error: "Invalid JSON body" });
  }

  const audioB64 = String(body.audio_b64 || "");
  const mimeType = String(body.mime_type || "audio/wav");
  const customers = Array.isArray(body.customers) ? body.customers : [];
  const items = Array.isArray(body.items) ? body.items : [];

  if (!cfg.live) {
    return sendJson(res, 200, {
      ok: false,
      fallback: true,
      warning: "SARVAM_API_KEY is not set in Vercel env; using built-in offline rule engine.",
    });
  }
  if (!audioB64) return sendJson(res, 400, { error: "audio_b64 is required" });
  if (audioB64.length > MAX_B64_CHARS) return sendJson(res, 413, { error: "Audio clip too long; keep under ~25 seconds" });

  const t0 = Date.now();
  let stt;
  try {
    const buf = Buffer.from(audioB64, "base64");
    stt = await transcribeAudio(buf, mimeType, [...customers, ...items], cfg);
  } catch (err) {
    return sendJson(res, 200, {
      ok: false,
      fallback: true,
      warning: `Sarvam STT unavailable (${err.message}); fell back to offline mode.`,
    });
  }
  const sttMs = Date.now() - t0;

  if (!stt.transcript) {
    return sendJson(res, 200, {
      ok: true,
      transcript: "",
      lang: stt.lang || "hi",
      calls: [],
      say: null,
      provider: "sarvam",
      stt_ms: sttMs,
      ms: sttMs,
      warnings: ["No speech detected in recording."],
    });
  }

  const t1 = Date.now();
  try {
    const plan = await planTools(stt.transcript, customers, items, cfg);
    const llmMs = Date.now() - t1;
    return sendJson(res, 200, {
      ok: true,
      transcript: stt.transcript,
      lang: stt.lang || "",
      calls: plan.calls,
      say: plan.say,
      provider: plan.provider,
      stt_ms: sttMs,
      llm_ms: llmMs,
      ms: Date.now() - t0,
      warnings: [],
    });
  } catch (err) {
    return sendJson(res, 200, {
      ok: true,
      transcript: stt.transcript,
      lang: stt.lang || "",
      fallback_planner: true,
      stt_ms: sttMs,
      ms: Date.now() - t0,
      warnings: [`Sarvam 105B planner failed (${err.message}); used offline rule parser.`],
    });
  }
}
