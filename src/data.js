import { gunzipSync } from 'fflate';
const base = import.meta.env.BASE_URL;
const TY = { u8: Uint8Array, uint8: Uint8Array, int8: Int8Array, int16: Int16Array, uint16: Uint16Array, uint32: Uint32Array, float32: Float32Array };
export async function getBin(name, onp) {
  const [meta, buf] = await Promise.all([fetch(`${base}${name}.json`).then((r) => r.json()), fetchP(`${base}${name}.bin.gz`, onp)]);
  let u8 = new Uint8Array(buf); if (u8[0] === 0x1f && u8[1] === 0x8b) u8 = gunzipSync(u8);          // some hosts unzip for us
  const o = {}; for (const k in meta.sec) { const [a, n, t] = meta.sec[k]; o[k] = new TY[t](u8.buffer, u8.byteOffset + a, n); }
  return { meta, ...o };
}
async function fetchP(u, onp) {
  const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status);
  if (!r.body || !onp) return r.arrayBuffer();
  const rd = r.body.getReader(), ch = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; ch.push(value); n += value.length; onp(n); }
  const out = new Uint8Array(n); let p = 0; for (const c of ch) { out.set(c, p); p += c.length; } return out.buffer;
}
export const getJSON = (n) => fetch(base + n).then((r) => r.json());
export const asset = (n) => base + n;
