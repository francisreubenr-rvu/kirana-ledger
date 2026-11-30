import { getConfig, planTools, readJsonBody, sendJson } from "./_sarvam.js";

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
  const customers = Array.isArray(body.customers) ? body.customers : [];
  const items = Array.isArray(body.items) ? body.items : [];
  if (!text) return sendJson(res, 400, { error: "text is required" });

  if (!cfg.live) {
    return sendJson(res, 200, {
      ok: false,
      fallback: true,
      warning: "SARVAM_API_KEY not set; executed locally via offline rule parser.",
    });
  }

  const t0 = Date.now();
  try {
    const plan = await planTools(text, customers, items, cfg);
    return sendJson(res, 200, {
      ok: true,
      transcript: text,
      calls: plan.calls,
      say: plan.say,
      provider: plan.provider,
      ms: Date.now() - t0,
      warnings: [],
    });
  } catch (err) {
    return sendJson(res, 200, {
      ok: false,
      fallback: true,
      warning: `Sarvam 105B failed (${err.message}); fell back to offline rule parser.`,
    });
  }
}
