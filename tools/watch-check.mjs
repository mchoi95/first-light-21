// The watch against the pacing plan, worked out a second way: at the start, on the bridge ramps, in the tunnel and at the finish,
// for three goals, plus a run in real time, skips and double speed. Splits are differences of whole-second clock times, as in the
// pace table, so they may sit up to 1 s from the raw plan.
import fs from 'node:fs'; globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };
const { buildPlan, timeAt, paceAt, splits } = await import('../src/pace.js'), { Watch, zone } = await import('../src/run/watch.js'), { T_IN, T_OUT } = await import('../src/aerial/tunnel.js'), { CAD } = await import('../src/run/eyes.js');
const c = JSON.parse(fs.readFileSync(new URL('../public/course.json', import.meta.url))); let bad = 0, n = 0; const ok = (b, m) => { n++; if (!b) { bad++; console.log('BAD', m); } }, ms = (t) => `${Math.floor(Math.round(t) / 60)}:${String(Math.round(t) % 60).padStart(2, '0')}`;
const AT = { start: [0, 3, 500, 999.9, 1000.1], ramps: [4600, 5560, 5930, 6000.5, 6432], tunnel: [T_IN - 10, T_IN + 40, 12500, 13500, T_OUT - 20, T_OUT + 5], finish: [19900, 20999, 21000.5, 21090, 21097.5] };
for (const goal of [7110, 6300, 9000]) {
  const P = buildPlan(c, goal), S = splits(P), w = new Watch(480);
  for (const [place, L] of Object.entries(AT)) for (const s of L) {
    const r = w.read(P, S, s, CAD, true, 3), T = timeAt(P, s), k = Math.floor(s / 1000), cum = k ? S[k - 1].cum : 0; ok(r.T === T, `time ${s}`); ok(Math.abs(r.km * r.avg - T) < .01 || s <= 5, `average x distance ${s}`);
    ok(s - k * 1000 <= 12 || Math.abs(cum + r.lap * (s - k * 1000) / 1000 - T) < .51, `lap ${s}`); if (k && k <= 21) ok(Math.abs(r.split - (timeAt(P, k * 1000) - timeAt(P, k * 1000 - 1000))) < 1, `split ${k}`);
    const tun = s > T_IN + 25 && s < T_OUT - 5; ok(r.tun === tun, `tunnel flag ${s}`); if (!tun) ok(Math.abs(r.cur - paceAt(P, Math.min(Math.max(s, 25), 21072.5))) < .01, `current pace ${s}`); ok(r.cad === CAD, 'cadence');
    if (goal === 7110) console.log(place.padEnd(7), String(s).padStart(7), 'time', ms(T).padStart(6), 'lap', ms(r.lap), 'now', r.cur ? ms(r.cur) : '--:--', 'avg', ms(r.avg), 'km', r.km.toFixed(2), 'hr', r.hr, 'zone', Math.floor(zone(r.hr) * 5) + 1);
  }
  // in the tunnel the pace on the watch really wanders, while time and distance do not
  let lo = 1e9, hi = 0; for (let t = 0; t < 60; t += .5) { const r = w.read(P, S, 12600, CAD, true, t); if (r.cur) { lo = Math.min(lo, r.cur); hi = Math.max(hi, r.cur); } } ok(hi - lo > 60, 'wander');
  // running it in real time ends on the goal
  let s = 0, t = 0; while (s < 21097.5) { s += 1000 / paceAt(P, Math.min(Math.max(s, 25), 21072.5)) / 30; t += 1 / 30; } ok(Math.abs(t - goal) < 6, `real time ${t.toFixed(1)} for ${goal}`); if (goal === 7110) console.log('run in real time:', t.toFixed(1), 's, plan', goal, 's');
  // every km buzzes exactly once at 1x, 2x, 4x; never after a skip
  for (const v of [3, 6, 12]) { let b = 0; w.last = null; w.buzz = null; for (let s = 0; s < 21097.5; s += v / 30 * 4) b += w.tick(w.read(P, S, s, CAD), s, .1, false); ok(b === 21, `buzz ${b}`); } w.last = null; w.tick(w.read(P, S, 900, CAD), 900, .1, false); ok(!w.tick(w.read(P, S, 5200, CAD), 5200, .1, true), 'skip');
}
// share of the run in each heart rate zone
{ const P = buildPlan(c, 7110), S = splits(P), w = new Watch(480), Z = [0, 0, 0, 0, 0]; for (let s = 5; s < 21097; s += 5) Z[Math.floor(zone(w.read(P, S, s, CAD).hr) * 5)] += timeAt(P, s) - timeAt(P, s - 5); console.log('zones %', Z.map((v) => (v / 71.1).toFixed(1)).join(' ')); }
console.log(n, 'checks', bad, 'bad'); process.exit(bad ? 1 : 0);
