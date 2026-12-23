// Camera direction. Everything is keyed to distance, so every play-through is the same film.
import { BR } from './landmarks.js';
const ICC = [23, 374, 330], IFC = [-74, -1636, 240], ISL = [250, -1950, 150], BRG = [BR.M[0], BR.M[1], 165], SUN = [6000, -4300, 260], WHEEL = [176, -1612, 50], PARK = [3700, -1530, 60];
// s, back, up, side, lookUp, fov, target, weight
const K = [
  [0, 9.5, 1.5, -1.6, 4.4, 58, null, 0], [60, 6.2, 2.0, 0, 3.6, 62, null, 0], [420, 5.2, 1.7, .5, 4.2, 64, null, 0], [900, 8, 4.8, -1.2, 4.6, 62, null, 0], [1500, 5, 1.35, .7, 4.4, 66, null, 0], [2060, 9, 6.5, 0, 3.4, 60, null, 0], [2300, 6, 2.2, 0, 3.2, 62, null, 0], [3050, 7, 3, 0, 3, 62, null, 0],
  [3800, 6, 1.7, -.8, 3.2, 64, null, 0], [5000, 8, 3.6, 0, 3, 60, null, 0], [5560, 8, 3.2, 0, 4, 58, null, 0], [5800, 17, 2.7, 0, 3.7, 31, BRG, .90], [6040, 20, 2.6, 0, 3.7, 27, BRG, .94], [6150, 11, 3.4, 0, 3.4, 48, BRG, .30], [6250, 7.5, 3, 0, 3.4, 60, null, 0], [6470, 8, 6, 0, 2.6, 58, null, 0], [6640, 7, 3.4, 0, 3, 62, null, 0], [7600, 6, 1.6, .9, 3.4, 64, null, 0],
  [8500, 9, 4.0, 0, 4.8, 54, IFC, .30], [9100, 12, 4.4, 0, 5.8, 46, IFC, .62], [9600, 9, 3.2, 0, 4.8, 56, ICC, .3], [10400, 6.6, 2.4, 0, 3.6, 62, null, 0], [10900, 9, 1.9, 0, 7.2, 66, ICC, .35], [11330, 7, 2.2, 0, 3.4, 60, null, 0], [11500, 5, 1.7, 0, 1.9, 66, null, 0], [12200, 4.4, 1.45, .3, 1.75, 72, null, 0], [13000, 3.5, 1.2, 0, 1.6, 60, null, 0], [13500, 4.0, 1.35, 0, 1.8, 58, null, 0], [13960, 5.4, 1.5, 0, 2.2, 54, null, 0], [14048, 6.6, 1.9, 0, 3.6, 60, null, 0],
  [14150, 13, 8, 0, 6, 66, ISL, .55], [14330, 25, 17, 0, 12, 60, IFC, .94], [14560, 20, 12, 0, 9.5, 56, IFC, .86], [14900, 11, 5.4, 0, 8, 56, IFC, .3], [15500, 6.4, 2.2, .8, 5, 64, null, 0], [16050, 9, 3.4, 0, 6, 62, IFC, .35], [16500, 7, 3, 0, 4.4, 62, null, 0], [16860, 9, 5, 0, 3.4, 60, null, 0], [17050, 8.5, 2.2, 0, 4.8, 56, SUN, .35], [17400, 7.4, 1.9, 0, 5.2, 58, WHEEL, .35], [17620, 8, 3, 0, 5, 60, null, 0],
  [18000, 7, 2, -.8, 5.6, 58, SUN, .30], [18520, 8, 3.4, 0, 4.4, 60, null, 0], [18900, 6.4, 1.7, .6, 4.2, 66, null, 0], [19150, 8, 3, 0, 4, 62, null, 0], [19700, 7, 2.4, 0, 3.4, 62, null, 0], [20120, 9, 5.4, 0, 4, 60, null, 0], [20400, 5.6, 1.6, .7, 4.4, 66, null, 0], [20700, 8, 4, 0, 4, 60, null, 0], [20900, 6, 1.9, 0, 3.6, 60, null, 0], [20990, 7, 2.4, 0, 3.2, 56, null, 0], [21060, 6, 1.45, 0, 3.4, 54, null, 0], [21097.5, 8.4, 2.6, 0, 3.4, 56, null, 0],
];
const sm = (t) => t * t * (3 - 2 * t);
export class Rig {
  constructor(course, route, world) { this.c = course; this.r = route; this.w = world; this.q = null; this.o = {}; }
  want(s) {
    let i = 0; while (i < K.length - 2 && K[i + 1][0] <= s) i++; const a = K[i], b = K[i + 1], t = sm(Math.min(1, Math.max(0, (s - a[0]) / (b[0] - a[0])))), m = (k) => a[k] + (b[k] - a[k]) * t;
    const p = this.c.at(s), w = s > 14200 && s < 14700 ? 60 : s > 6400 && s < 6560 ? 34 : 16, tn = this.c.tan(Math.min(this.c.total - 1, s + 5), w); let yaw = Math.atan2(tn.y, tn.x); const base = yaw;
    for (const [k, wt] of [[a, 1 - t], [b, t]]) if (k[6] && k[7]) { let d = Math.atan2(k[6][1] - p.y, k[6][0] - p.x) - base; d = Math.atan2(Math.sin(d), Math.cos(d)); yaw += d * k[7] * wt; }
    return { yaw, back: m(1), up: m(2), side: m(3), look: m(4), fov: m(5), x: p.x, y: p.y, z: p.z };
  }
  // returns camera placement in map coordinates; dt smooths, snap jumps
  step(s, dt, snap, aspect) {
    const w = this.want(s); if (!this.q || snap) this.q = { ...w }; const q = this.q, k = 1 - Math.exp(-dt * 3.2), kz = 1 - Math.exp(-dt * 6); let d = w.yaw - q.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); q.yaw += d * k; for (const n of ['back', 'up', 'side', 'look', 'fov']) q[n] += (w[n] - q[n]) * k; q.z += (w.z - q.z) * kz; q.x = w.x; q.y = w.y;
    const cx = Math.cos(q.yaw), cy = Math.sin(q.yaw); let x = q.x - cx * q.back - cy * q.side, y = q.y - cy * q.back + cx * q.side, z = q.z + q.up; const inT = s > 11480 && s < 14046;
    if (inT) { const g = this.r.frame(Math.max(11440, s - q.back)); let lat = (x - g.x) * g.nx + (y - g.y) * g.ny; const cl = Math.max(-3.6, Math.min(3.6, lat)); x += (cl - lat) * g.nx; y += (cl - lat) * g.ny; z = Math.min(Math.max(z, g.z + .9), g.z + 4.2); } else z = Math.max(z, this.w.ground(x, y) + .6);
    const o = this.o; o.x = x; o.y = y; o.z = z; o.yaw = q.yaw; const D = 13; o.lx = q.x + cx * D * .55; o.ly = q.y + cy * D * .55; o.lz = q.z + q.look; o.fov = aspect > 1 ? q.fov * .78 : q.fov; return o;
  }
}
// Journey pace: how fast the film moves (m/s of course per second), slower where it matters.
const V = [[0, 7], [70, 13], [400, 25], [1900, 27], [2150, 21], [2400, 36], [3150, 48], [5300, 56], [5800, 30], [6440, 26], [6620, 34], [7000, 70], [8600, 60], [9050, 44], [9500, 66], [10380, 56], [10600, 48], [11250, 42], [11480, 30], [11800, 46], [12800, 40], [13050, 34], [13700, 44], [13960, 26], [14060, 15], [14480, 17], [14800, 40], [15900, 46], [16100, 40], [16900, 36], [17100, 24], [17480, 26], [17800, 40], [18600, 40], [18900, 26], [19150, 27], [19400, 40], [20050, 32], [20200, 26], [20700, 24], [20900, 17], [20990, 13], [21060, 8], [21097.5, 4.2]];
export function journeyV(s) { let i = 0; while (i < V.length - 2 && V[i + 1][0] <= s) i++; const a = V[i], b = V[i + 1], t = Math.min(1, Math.max(0, (s - a[0]) / (b[0] - a[0]))); const v = a[1] + (b[1] - a[1]) * sm(t), u = Math.min(1, Math.max(0, (v - 14) / 26)); return v * (1 + .5 * sm(u)); }
export function journeySeconds() { let t = 0; for (let s = 0; s < 21097.5; s += 2) t += 2 / journeyV(s); return t; }
