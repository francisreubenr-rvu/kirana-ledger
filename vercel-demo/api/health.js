import { getConfig, sendJson } from "./_sarvam.js";

export default function handler(req, res) {
  const cfg = getConfig();
  sendJson(res, 200, {
    ok: true,
    live: cfg.live,
    shop: cfg.shopName,
    modes: cfg.live
      ? { stt: cfg.sttModel, llm: cfg.llmModel, tts: cfg.ttsModel }
      : { stt: "browser/mock", llm: "rules", tts: "browser" },
  });
}
