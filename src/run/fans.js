// People at the barriers. They stand on the pavement and the median, look towards the runners and clap, cheer or wave.
const TINT = [[1, 1, 1], [.85, .55, .45], [.55, .70, .95], [.60, .85, .65], [.95, .85, .50], [.80, .62, .90], [.50, .52, .58], [.95, .70, .78]];
export class Fans {
  constructor(people, st) {
    this.P = people; const R = st.R, M = ['a1', 'a2', 'a3', 'b1', 'b2', 'b3'], cl = people.J.anim.clips, L = this.L = [], busy = (s) => .22 + .78 * Math.pow(Math.max(0, Math.sin(s * .047 + 1.1) * .5 + Math.sin(s * .019 + .4) * .5), .7) + .9 * Math.exp(-(((s - 1003) / 16) ** 2)); let last = '';
    const add = (s, u) => { let n; do { n = M[Math.floor(R() * 6)]; } while (n === last); last = n; const g = n[0].toUpperCase(), c = Math.floor(R() * cl[g].length), t = TINT[Math.floor(R() * TINT.length)]; L.push({ fan: 1, n, clip: c, d: cl[g][c].dur * (.92 + R() * .2), o: R(), ph: 0, sc: (g === 'A' ? .93 : .95) + (R() - .5) * .09, lean: 0, s, u, y: .15 + R() * .75, h: .14, col: { top: [...t, R() < .3 ? 0 : .8], alt: [0, 0, 0, 0], bot: [0, 0, 0, 0], shoe: [0, 0, 0, 0] } }); };
    for (let s = st.s0 + 3; s < st.s1 - 3; s += .62) { const b = busy(s); if (Math.abs(s - 1000) < 1.1) continue; if (R() < b * .75) add(s + (R() - .5) * .25, -5.98 - R() * .22); if (R() < b * .42) add(s + (R() - .5) * .3, -6.65 - R() * .4); if (R() < b * .34 && Math.abs(((s - 12) % 34 + 34) % 34) > 1) add(s, 5.02 + R() * .2); } L.sort((a, b) => a.s - b.s);
  }
  draw(t, s, at, hd, cx, cz, fx, fz) { for (const r of this.L) { const d = r.s - s; if (d < -3 || d > 130) continue; const p = at(r.s, r.u, r.h), dx = p[0] - cx, dz = p[2] - cz; if (dx * fx + dz * fz < -.6) continue; const D = Math.hypot(dx, dz); r.ph = t / r.d + r.o; const side = r.u < 0 ? -1 : 1, f = hd(r.s) + Math.PI + side * (Math.PI / 2 - r.y * .8); this.P.put(r, D < 7.5 ? 0 : D < 26 ? 1 : 2, p[0], p[1], p[2], f); } }
}
