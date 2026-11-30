import test from "node:test";
import assert from "node:assert/strict";

import { getConfig, planTools, synthesizeSpeech, transcribeAudio } from "../api/_sarvam.js";
import healthHandler from "../api/health.js";
import textHandler from "../api/text.js";
import voiceHandler from "../api/voice.js";
import ttsHandler from "../api/tts.js";

function mockRes() {
  const res = {
    statusCode: 200,
    headers: {},
    body: "",
    setHeader(k, v) { this.headers[k.toLowerCase()] = v; },
    end(chunk) { this.body = String(chunk || ""); },
    json() { return JSON.parse(this.body); },
  };
  return res;
}

test("getConfig detects live vs offline modes", () => {
  assert.equal(getConfig({}).live, false);
  assert.equal(getConfig({ SARVAM_API_KEY: "sk_test" }).live, true);
  assert.equal(getConfig({ SARVAM_API_KEY: "sk_test", KIRANA_MOCK: "1" }).live, false);
});

test("transcribeAudio sends Saaras v4 codemix + keyterms and retries on 422 without mode", async () => {
  const calls = [];
  const fakeFetch = async (url, init) => {
    calls.push({ url, headers: init.headers, hasMode: init.body.has("mode"), keyterms: init.body.get("keyterms") });
    if (calls.length === 1) return new Response(JSON.stringify({ error: "bad mode" }), { status: 422 });
    return new Response(JSON.stringify({ transcript: "Ramesh ka 240 udhaar", language_code: "hi-IN" }), { status: 200 });
  };

  const cfg = getConfig({ SARVAM_API_KEY: "sk_dummy" });
  const out = await transcribeAudio(Buffer.from("RIFFfake"), "audio/wav", ["Ramesh", "Parle-G"], cfg, fakeFetch);
  assert.equal(calls.length, 2);
  assert.equal(calls[0].url, "https://api.sarvam.ai/speech-to-text");
  assert.equal(calls[0].headers["api-subscription-key"], "sk_dummy");
  assert.equal(calls[0].hasMode, true);
  assert.equal(calls[1].hasMode, false);
  assert.ok(calls[0].keyterms.includes("Ramesh"));
  assert.equal(out.transcript, "Ramesh ka 240 udhaar");
  assert.equal(out.lang, "hi");
});

test("planTools calls Sarvam 105B with typed ledger tools and parses tool_calls", async () => {
  let seen;
  const fakeFetch = async (url, init) => {
    seen = { url, headers: init.headers, body: JSON.parse(init.body) };
    return new Response(
      JSON.stringify({
        choices: [
          {
            message: {
              content: null,
              tool_calls: [
                { id: "c1", function: { name: "add_credit", arguments: JSON.stringify({ customer: "Ramesh", amount: 240 }) } },
              ],
            },
          },
        ],
      }),
      { status: 200 }
    );
  };

  const cfg = getConfig({ SARVAM_API_KEY: "sk_dummy" });
  const plan = await planTools("Ramesh ka 240 udhaar", ["Ramesh"], ["Parle-G"], cfg, fakeFetch);
  assert.equal(seen.url, "https://api.sarvam.ai/v1/chat/completions");
  assert.equal(seen.body.model, "sarvam-105b");
  assert.equal(seen.body.tool_choice, "auto");
  assert.equal(plan.calls[0].tool, "add_credit");
  assert.deepEqual(plan.calls[0].args, { customer: "Ramesh", amount: 240 });
});

test("synthesizeSpeech calls Bulbul v4-flash with per-language speaker", async () => {
  let seen;
  const fakeFetch = async (url, init) => {
    seen = { url, body: JSON.parse(init.body) };
    return new Response(JSON.stringify({ audios: ["UklGRg=="] }), { status: 200 });
  };
  const cfg = getConfig({ SARVAM_API_KEY: "sk_dummy" });
  const out = await synthesizeSpeech("ನಮಸ್ಕಾರ", "kn", cfg, fakeFetch);
  assert.equal(seen.url, "https://api.sarvam.ai/text-to-speech");
  assert.equal(seen.body.model, "bulbul:v4-flash");
  assert.equal(seen.body.language_code, "kn-IN");
  assert.equal(seen.body.speaker, "chaitra_kn_conversation");
  assert.equal(out.audio_b64, "UklGRg==");
});

test("serverless handlers degrade gracefully when SARVAM_API_KEY is unset", async () => {
  const prev = process.env.SARVAM_API_KEY;
  delete process.env.SARVAM_API_KEY;
  try {
    const rHealth = mockRes();
    healthHandler({ method: "GET" }, rHealth);
    assert.equal(rHealth.json().live, false);

    const rText = mockRes();
    await textHandler({ method: "POST", body: { text: "Ramesh ka 240 udhaar" } }, rText);
    assert.equal(rText.json().fallback, true);

    const rVoice = mockRes();
    await voiceHandler({ method: "POST", body: { audio_b64: "UklGRg==" } }, rVoice);
    assert.equal(rVoice.json().fallback, true);

    const rTts = mockRes();
    await ttsHandler({ method: "POST", body: { text: "Hello", lang: "en" } }, rTts);
    assert.equal(rTts.json().fallback, true);
  } finally {
    if (prev !== undefined) process.env.SARVAM_API_KEY = prev;
  }
});
