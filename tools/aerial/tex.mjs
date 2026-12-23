// KTX2 (Basis) -> WebP at a chosen size. node tex.mjs dir list.json   list: [[in, out, maxSide, quality], ...]
import fs from 'node:fs'; import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads'; import { createRequire } from 'node:module'; import os from 'node:os';
const require = createRequire(import.meta.url);
if (isMainThread) { const L = JSON.parse(fs.readFileSync(process.argv[2])), n = os.cpus().length; const t = Date.now(); let ok = 0; await Promise.all(Array.from({ length: n }, (_, i) => new Promise((r) => { const w = new Worker(new URL(import.meta.url), { workerData: L.filter((_, k) => k % n === i) }); w.on('message', (m) => ok += m); w.on('error', (e) => { console.log(e); r(); }); w.on('exit', r); }))); console.log('textures', ok, '/', L.length, ((Date.now() - t) / 1000).toFixed(1) + 's'); }
else {
  const sharp = require('sharp'); sharp.concurrency(1); const B = await require('../../public/basis/basis_transcoder.cjs')({ wasmBinary: fs.readFileSync(new URL('../../public/basis/basis_transcoder.wasm', import.meta.url)) }); B.initializeBasis(); let ok = 0;
  for (const [i, o, mx, q] of workerData) { const f = new B.KTX2File(new Uint8Array(fs.readFileSync(i))); if (!f.isValid() || !f.startTranscoding()) { console.log('bad', i); continue; } const w = f.getWidth(), h = f.getHeight(), d = new Uint8Array(f.getImageTranscodedSizeInBytes(0, 0, 0, 13)); f.transcodeImage(d, 0, 0, 0, 13, 0, -1, -1); f.close(); f.delete(); const s = Math.min(1, mx / Math.max(w, h)); await sharp(Buffer.from(d.buffer), { raw: { width: w, height: h, channels: 4 } }).removeAlpha().resize(Math.max(4, Math.round(w * s)), Math.max(4, Math.round(h * s)), { kernel: 'lanczos3' }).webp({ quality: q, effort: 3 }).toFile(o); ok++; }
  parentPort.postMessage(ok);
}
