export class Course {
  constructor(d) { Object.assign(this, d); this.n = d.x.length; }
  idx(s) { const f = Math.min(Math.max(s, 0), this.total) / this.step, i = Math.min(Math.floor(f), this.n - 2); const end = i === this.n - 2; return [i, end ? (s - i * this.step) / (this.total - i * this.step) : f - i]; }
  at(s, o = {}) { const [i, t] = this.idx(s), u = Math.min(1, Math.max(0, t)); o.x = this.x[i] + (this.x[i + 1] - this.x[i]) * u; o.y = this.y[i] + (this.y[i + 1] - this.y[i]) * u; o.z = this.z[i] + (this.z[i + 1] - this.z[i]) * u; return o; }
  // unit tangent over a window w (metres)
  tan(s, w = 8) { const a = this.at(Math.max(0, s - w)), b = this.at(Math.min(this.total, s + w)); const l = Math.hypot(b.x - a.x, b.y - a.y) || 1; return { x: (b.x - a.x) / l, y: (b.y - a.y) / l, g: (b.z - a.z) / l }; }
  grade(s) { return this.tan(s, 60).g * 100; }
  leg(s) { let r = this.legs[0]; for (const l of this.legs) if (s >= l[1]) r = l; return r; }
}
