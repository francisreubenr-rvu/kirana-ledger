import { getConfig, readJsonBody, sendJson, synthesizeSpeech } from "./_sarvam.js";

export default async function handler(req, res) {
  if (req.method !== "POST") return sendJson(res, 405, { error: "Method not allowed" });
  const cfg = getConfig();
  let body;
  try {
    body = await readJsonBody(req);
  } catch {
    return sendJson(res, 400, { error: "Invalid JSON body" });
  }

  const text = String(body.text || "").trim();
  const lang = String(body.lang || "hi").trim();
  if (!text) return sendJson(res, 400, { error: "text is required" });

  if (!cfg.live) {
    return sendJson(res, 200, { ok: false, fallback: true });
  }

  const t0 = Date.now();
  try {
    const out = await synthesizeSpeech(text, lang, cfg);
    return sendJson(res, 200, {
      ok: true,
      audio_b64: out.audio_b64,
      provider: out.provider,
      ms: Date.now() - t0,
    });
  } catch (err) {
    return sendJson(res, 200, {
      ok: false,
      fallback: true,
      warning: `Sarvam Bulbul TTS failed (${err.message}); used browser speech fallback.`,
    });
  }
}
