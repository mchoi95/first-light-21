// People at the barriers. They stand on the pavement and the median, look towards the runners and clap, cheer or wave.
const TINT = [[1, 1, 1], [.85, .55, .45], [.55, .70, .95], [.60, .85, .65], [.95, .85, .50], [.80, .62, .90], [.50, .52, .58], [.95, .70, .78]], M = ['a1', 'a2', 'a3', 'b1', 'b2', 'b3'];
export class Fans {
  constructor(people, way) { this.P = people; this.w = way; this.L = new Map(); }
  // each stretch of street brings its own crowd
  add(c) {
    let a = 5077 + c.i * 1301; const R = () => (a = (a * 16807) % 2147483647) / 2147483647, cl = this.P.J.anim.clips; let last = '';
    this.L.set(c, c.fans.map(({ s, u, h, v }) => { let n; do { n = M[Math.floor(R() * 6)]; } while (n === last); last = n; const g = n[0].toUpperCase(), k = Math.floor(R() * cl[g].length), t = v ? [.20, .55, .95] : TINT[Math.floor(R() * TINT.length)]; return { fan: 1, n, clip: k, d: cl[g][k].dur * (.92 + R() * .2), o: R(), ph: 0, sc: (g === 'A' ? .93 : .95) + (R() - .5) * .09, lean: 0, s, u, y: .15 + R() * .75, h, side: u < (this.w.lane(s).l + this.w.lane(s).r) / 2 ? -1 : 1, col: { top: [...t, v ? .95 : R() < .3 ? 0 : .8], alt: [0, 0, 0, 0], bot: [0, 0, 0, 0], shoe: [0, 0, 0, 0] } }; }));
  }
  draw(t, s, cx, cz, fx, fz, far = 130, k = 1) { for (const [c, L] of this.L) { if (c.gone) { this.L.delete(c); continue; } if (!L.length) continue; const lo = Math.abs(c.a + 125 - s) < 420; for (const r of L) { const d = r.s - s; if (lo ? d < -3 || d > far : 1) continue; const p = r.p ||= this.w.at(r.s, r.u, r.h), dx = p[0] - cx, dz = p[2] - cz; if (dx * fx + dz * fz < -.6) continue; const D = Math.hypot(dx, dz); r.ph = t / r.d + r.o; r.f ??= this.w.head(r.s) + Math.PI + r.side * (Math.PI / 2 - r.y * .8); this.P.put(r, D < 7.5 * k ? 0 : D < 26 * k ? 1 : 2, p[0], p[1], p[2], r.f); } } }
}
