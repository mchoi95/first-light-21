// Her watch. Everything about time, distance and pace is read from the pacing plan at the exact spot she is at, so the numbers
// always agree. Heart rate and cadence are examples. In the tunnel only the current pace wanders, as satellite pace does.
import { timeAt, paceAt } from '../pace.js'; import { T_IN, T_OUT } from '../aerial/tunnel.js';
const ms = (t) => { t = Math.round(t); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; }, cl = (v, a, b) => Math.min(b, Math.max(a, v));
// heart rate: five zones, and a steady hard effort in zone 4 that creeps up a little towards the end. EXAMPLE
const ZN = [123, 135, 154, 163, 179, 196]; export const zone = (h) => { let i = 0; while (i < 4 && h >= ZN[i + 1]) i++; return (i + cl((h - ZN[i]) / (ZN[i + 1] - ZN[i]), 0, .999)) / 5; };
export const hrAt = (T, f, hill = 0) => 122 + 41 * (1 - Math.exp(-T / 55)) + 7.4 * (1 - Math.exp(-T / 260)) + 4.6 * f + hill + 3.4 * cl((f - .955) / .045, 0, 1) + (Math.sin(T / 19) * .7 + Math.sin(T / 47 + 1) * .8) * Math.min(1, T / 90);
const Z = ['#8f9bd0', '#22a7e8', '#35c25a', '#ff9a2e', '#f0457f'], C5 = ['#e63b34', '#ff9a2e', '#46c35e', '#2f8df0', '#9a5cf0'], INK = '#dfe8ff';
export class Watch {
  constructor(px = 480) { const c = this.c = document.createElement('canvas'); c.width = c.height = px; this.g = c.getContext('2d'); this.k = px / 480; this.buzz = null; this.last = null; }
  // what the watch knows at course position s. cad = steps a minute she is really taking
  read(plan, spl, s, cad, on = true, t = 0, rest = 0) {
    const T = timeAt(plan, s), k = Math.min(21, Math.floor(s / 1000)), a = k * 1000, Ta = timeAt(plan, a), pc = paceAt(plan, cl(s, 25, plan.total - 25)), tun = s > T_IN + 25 && s < T_OUT - 5; let cur = pc; if (tun) { const n = Math.sin(t * .31) * .6 + Math.sin(t * .83 + 2) * .4; cur = pc * (1 + .34 * n + .08 * Math.sin(t * 2.1)); if (n > .86) cur = 0; }
    // hills: a little more on the way up, a little less on the way down, always some seconds late
    const even = plan.goal / plan.total * 1000, hill = cl((paceAt(plan, cl(s - 60, 25, plan.total - 25)) / even - 1) * 30, -3.5, 3); let hr = hrAt(T, s / plan.total, hill * Math.min(1, T / 240)); if (rest) hr = 104 + (hr - 104) * Math.exp(-rest / 70); hr = Math.round(hr);
    return { T, lap: s - a > 12 ? (T - Ta) / (s - a) * 1000 : pc, cur: on ? cur : 0, on, avg: s > 5 ? T / s * 1000 : pc, km: s / 1000, hr, cad: on ? cad : 0, tun, k, split: k > 0 ? spl[k - 1].split : 0 };
  }
  // a place with its own clock (the bridge flight): time L(s) in seconds
  other(s, L, cad, on) { const T = L(s), k = Math.floor(s / 1000), a = k * 1000, p = (L(s + 40) - L(Math.max(0, s - 40))) / (40 + Math.min(40, s)) * 1000; return { T, lap: s - a > 12 ? (T - L(a)) / (s - a) * 1000 : p, cur: p, avg: s > 5 ? T / s * 1000 : p, km: s / 1000, hr: Math.round(hrAt(T + 2700, .5, cl((p / 337 - 1) * 14, -3, 3))), cad: on ? cad : 0, tun: false, k, split: k ? L(a) - L(a - 1000) : 0 }; }
  // call every step: true when a kilometre has just been completed
  tick(r, s, dt, jumped) { let hit = false; if (this.last != null && !jumped && r.k === this.last + 1 && r.k <= 21) { this.buzz = { t: 0, k: r.k, split: r.split }; hit = true; } if (jumped) this.buzz = null; this.last = r.k; if (this.buzz && (this.buzz.t += dt) > 6) this.buzz = null; return hit; }
  get shake() { const b = this.buzz; if (!b) return 0; const t = b.t; return (t < .42 || (t > .62 && t < 1.04)) ? Math.sin(t * 190) : 0; }
  draw(r) {
    const g = this.g, k = this.k, W = 480; g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, W, W); const f = (w, p) => { g.font = `${w} ${p}px Ins,system-ui,sans-serif`; }, tx = (t, x, y, w, p, c = INK, al = 'center') => { f(w, p); g.fillStyle = c; g.textAlign = al; g.fillText(t, x, y); return g.measureText(t).width; }; g.textBaseline = 'alphabetic';
    // case: thin black rim with a fine edge of light
    g.fillStyle = '#050608'; g.beginPath(); g.arc(240, 240, 239, 0, 7); g.fill(); let q = g.createLinearGradient(80, 40, 400, 440); q.addColorStop(0, '#5a5f66'); q.addColorStop(.5, '#15171a'); q.addColorStop(1, '#3a3e44'); g.strokeStyle = q; g.lineWidth = 5; g.beginPath(); g.arc(240, 240, 235.5, 0, 7); g.stroke(); g.fillStyle = '#000'; g.beginPath(); g.arc(240, 240, 226, 0, 7); g.fill();
    if (this.buzz) return this.lap(this.buzz, tx, g);
    // elapsed: minutes and seconds, small hundredths; hours and minutes with small seconds once past the hour
    const T = Math.max(0, r.T), H = Math.floor(T / 3600), big = H ? `${H}:${String(Math.floor(T / 60) % 60).padStart(2, '0')}` : `${Math.floor(T / 60)}:${String(Math.floor(T) % 60).padStart(2, '0')}`, sm = String(H ? Math.floor(T) % 60 : Math.floor(T * 100) % 100).padStart(2, '0'); f(700, 66); const w1 = g.measureText(big).width; f(700, 30); const w2 = g.measureText('00').width, x0 = 240 - (w1 + w2 + 5) / 2; tx(big, x0, 82, 700, 66, INK, 'left'); tx(sm, x0 + w1 + 5, 58, 700, 30, INK, 'left');
    // lap pace | current pace
    tx('LAP PACE', 132, 118, 600, 23); tx(ms(r.lap), 130, 178, 700, 62); g.fillStyle = '#e0302c'; g.fillRect(238, 100, 3, 84); this.gauge(g, 350, 113); tx(r.cur ? ms(r.cur) : '--:--', 350, 178, 700, 62, r.tun ? '#ffcf5a' : INK);
    // five heart rate zones with a moving marker
    const zf = zone(r.hr), bx = 34, bw = 412, y = 198, h = 23, z = Math.floor(zf * 5); for (let i = 0; i < 5; i++) { g.globalAlpha = i === z ? 1 : .62; g.fillStyle = Z[i]; g.beginPath(); g.roundRect(bx + i * bw / 5 + 1.5, y, bw / 5 - 3, h, i === 0 ? [11, 2, 2, 11] : i === 4 ? [2, 11, 11, 2] : 2); g.fill(); } g.globalAlpha = 1; const mx = bx + zf * bw; g.fillStyle = '#000'; g.fillRect(mx - 6.5, y - 5, 13, h + 10); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(mx - 4, y - 4, 8, h + 8, 3); g.fill();
    // heart rate
    f(700, 58); const hw = g.measureText(r.hr).width; const hx = 240 - (hw + 50) / 2; g.fillStyle = '#2f9bff'; g.save(); g.translate(hx + 19, 258); g.scale(1.25, 1.25); g.beginPath(); g.moveTo(0, 12); g.bezierCurveTo(-20, -3, -12, -17, 0, -7); g.bezierCurveTo(12, -17, 20, -3, 0, 12); g.fill(); g.restore(); tx(r.hr, hx + 48, 278, 700, 58, INK, 'left');
    // averages
    tx('AVG. PACE', 128, 312, 600, 22); tx(ms(r.avg), 134, 366, 700, 56); g.fillStyle = '#e0302c'; g.fillRect(238, 294, 3, 78); tx('DISTANCE', 350, 312, 600, 22); tx(r.km > 21.0974 ? '21.10' : (Math.floor(r.km * 100 + 1e-6) / 100).toFixed(2), 346, 366, 700, 56);
    // cadence and its curved gauge
    f(700, 46); const cw = g.measureText(r.cad).width, cx = 240 - (cw + 50) / 2; this.shoe(g, cx, 395); tx(r.cad, cx + 50, 418, 700, 46, INK, 'left'); g.lineWidth = 11; const a0 = 2.42, a1 = .72; for (let i = 0; i < 5; i++) { const u = a0 - (a0 - a1) * i / 5 - .012, v = a0 - (a0 - a1) * (i + 1) / 5 + .012; g.strokeStyle = C5[i]; g.beginPath(); g.arc(240, 240, 211, u, v, true); g.stroke(); } const cf = cl((r.cad - 140) / 50, 0, 1), a = a0 - (a0 - a1) * cf; g.save(); g.translate(240 + Math.cos(a) * 211, 240 + Math.sin(a) * 211); g.rotate(a - Math.PI / 2); g.fillStyle = '#000'; g.fillRect(-7.5, -12, 15, 24); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-4.5, -10, 9, 20, 3); g.fill(); g.restore(); this.shine(g);
  }
  lap(b, tx, g) { const on = b.t < .22 || b.t > .34; const q = g.createRadialGradient(240, 240, 40, 240, 240, 226); q.addColorStop(0, '#12406e'); q.addColorStop(1, '#04101e'); g.fillStyle = on ? q : '#1c6fc0'; g.beginPath(); g.arc(240, 240, 226, 0, 7); g.fill(); g.strokeStyle = '#35b6ff'; g.lineWidth = 9; g.beginPath(); g.arc(240, 240, 214, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, b.t / .7)); g.stroke(); tx(`KM ${b.k}`, 240, 128, 700, 52, '#8fd4ff'); tx(ms(b.split), 240, 282, 700, 148, '#fff'); tx('KM SPLIT', 240, 338, 600, 30, '#bfe3ff'); this.shine(g); }
  shine(g) { const s = g.createLinearGradient(90, 30, 300, 330); s.addColorStop(0, 'rgba(255,255,255,.10)'); s.addColorStop(.42, 'rgba(255,255,255,.02)'); s.addColorStop(.43, 'rgba(255,255,255,0)'); g.fillStyle = s; g.beginPath(); g.arc(240, 240, 226, 0, 7); g.fill(); }
  gauge(g, x, y) { g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = '#27c6ea'; g.beginPath(); g.arc(x, y, 14, Math.PI * .95, Math.PI * 2.05); g.stroke(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + 8, y - 8); g.stroke(); g.lineCap = 'butt'; }
  shoe(g, x, y) { g.fillStyle = '#ef4a3f'; g.beginPath(); g.moveTo(x, y - 11); g.lineTo(x + 9, y - 11); g.quadraticCurveTo(x + 13, y - 4, x + 20, y - 7); g.quadraticCurveTo(x + 26, y + 5, x + 39, y + 8); g.quadraticCurveTo(x + 43, y + 11, x + 42, y + 16); g.lineTo(x, y + 16); g.closePath(); g.fill(); g.fillStyle = '#000'; g.fillRect(x - 1, y + 11, 44, 2.4); }
}
