import { test } from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { buildPlan, splits, HALF, timeAt, distAt, paceAt, hms } from '../src/pace.js';
const c = JSON.parse(fs.readFileSync(new URL('../public/course.json', import.meta.url)));
test('route is exactly a half marathon', () => {
  let d = 0; for (let i = 1; i < c.x.length; i++) d += Math.hypot(c.x[i] - c.x[i - 1], c.y[i] - c.y[i - 1]);
  assert.equal(c.total, HALF); assert.ok(Math.abs(d - HALF) < 12, `polyline ${d}`);
});
test('splits add up exactly for every goal 1:30-3:00', () => {
  for (let g = 5400; g <= 10800; g += 1) { const s = splits(buildPlan(c, g)); assert.equal(s.length, 22); assert.equal(s.reduce((a, b) => a + b.split, 0), g); assert.equal(s.at(-1).cum, g); }
});
test('uphill is slower, downhill is quicker', () => {
  const p = buildPlan(c, 7110), avg = 7110 / 21.0975;
  assert.ok(paceAt(p, 13600) > avg + 15); assert.ok(paceAt(p, 12400) < avg - 5);
  assert.ok(Math.abs(avg - 337) < .1);
});
test('time and distance are inverses', () => { const p = buildPlan(c, 7110); for (let s = 0; s <= HALF; s += 500) assert.ok(Math.abs(distAt(p, timeAt(p, s)) - s) < .01); });
if (process.argv.includes('--show')) for (const r of splits(buildPlan(c, 7110))) console.log((r.to / 1000).toFixed(4).padStart(8), hms(r.split), hms(r.cum));
