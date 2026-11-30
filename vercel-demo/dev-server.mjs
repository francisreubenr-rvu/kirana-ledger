/**
 * Local dev server mirroring Vercel routing (public/ static + api/*.js serverless handlers).
 * Usage: node dev-server.mjs   (or npm run dev)
 */
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import healthHandler from "./api/health.js";
import voiceHandler from "./api/voice.js";
import textHandler from "./api/text.js";
import ttsHandler from "./api/tts.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PUBLIC = path.join(__dirname, "public");
const PORT = Number(process.env.PORT || 3000);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".webp": "image/webp",
};

const API = {
  "/api/health": healthHandler,
  "/api/voice": voiceHandler,
  "/api/text": textHandler,
  "/api/tts": ttsHandler,
};

const server = http.createServer(async (req, res) => {
  const urlPath = (req.url || "/").split("?")[0];
  if (API[urlPath]) {
    try {
      await API[urlPath](req, res);
    } catch (err) {
      res.statusCode = 500;
      res.setHeader("Content-Type", "application/json");
      res.end(JSON.stringify({ error: err.message }));
    }
    return;
  }

  let rel = urlPath === "/" ? "/index.html" : urlPath;
  const full = path.normalize(path.join(PUBLIC, rel));
  if (!full.startsWith(PUBLIC) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
    res.statusCode = 404;
    res.end("Not Found");
    return;
  }
  const ext = path.extname(full).toLowerCase();
  res.statusCode = 200;
  res.setHeader("Content-Type", MIME[ext] || "application/octet-stream");
  fs.createReadStream(full).pipe(res);
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Munshi Vercel demo running at http://127.0.0.1:${PORT}`);
});
