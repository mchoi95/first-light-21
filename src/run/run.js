// First person: puts the street, the pack, her body and her watch together and moves the camera as her head.
import * as THREE from 'three'; import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'; import { A } from '../aerial/look.js'; import { People, P } from './people.js'; import { Pack } from './pack.js'; import { Eyes, CAD, EYE, ARM } from './eyes.js'; import { Fans } from './fans.js'; import { Street, LANE } from './street.js'; import { paceAt } from '../pace.js';
export { CAD }; const BEAT = 60 / 88;
export class FirstPerson {
  constructor(scene, R, path, asset, top, watch) { this.top = top; this.scene = scene; this.R = R; this.path = path; this.asset = asset; this.g = new THREE.Group(); scene.add(this.g); this.g.visible = false; this.head = 1; this.t = 0; this.lat = -.75; this.beat = 0; this.ARM = ARM; this.watch = watch; }
  async load(s0, s1, onp) { this.s0 = s0; this.s1 = s1; const kt = new KTX2Loader().setTranscoderPath(this.asset('basis/')).detectSupport(this.R); this.street = new Street(this.path, this.g, s0, s1, this.top); this.people = new People(this.g, this.R, this.asset('people/')); await Promise.all([this.street.load(this.asset('street/'), kt), this.people.load(null, onp)]); this.eyes = new Eyes(this.people, this.g, this.watch); this.street.km(1, 1000); this.fans = new Fans(this.people, this.street); this.ready = true; }
  covers(s) { return this.ready && s > this.s0 + 12 && s < this.s1 - 60; }
  on(v) { if (this.g.visible === v) return; this.g.visible = v; A.uSetB.value.copy(v ? this.street.box4 : new THREE.Vector4()); A.uSet.value = v ? this.street.mt : A.uSet.value; if (v) this.fresh = true; else this.dark(); }
  // one step. s: course position, v: her real speed, tw: how fast time runs, ph: beats since the first left foot. Returns the camera pose
  // the light down in the street: open shade is cool, sun comes in where the skyline lets it
  light() { const m = A.min, k = Math.min(1, Math.max(0, (m - 428) / 40)); A.uSunOn.value = k; P.uSunK.value = .95; P.uLit.value = 1 + .14 * k; { const d = A.uSunDir.value, h = Math.asin(d.y) * 1.4, l = Math.hypot(d.x, d.z); d.set(d.x / l * Math.cos(h), Math.sin(h), d.z / l * Math.cos(h)); } A.uDens.value *= 3.1; const L = (u, a, b, c, w) => { const v = A[u].value; v.r += (a - v.r) * w; v.g += (b - v.g) * w; v.b += (c - v.b) * w; }; L('uTop', .27, .47, .70, .85 * k); L('uMid', .56, .71, .84, .85 * k); L('uHaze', .80, .84, .87, .7 * k); L('uCloud', .95, .95, .95, .8 * k); L('uSunC', 1.0, .86, .66, .8 * k); this.street.sun(); }
  dark() { A.uSunOn.value = 0; P.uLit.value = 1; P.uSunK.value = .12; }
  wrist() { if (this.eyes) this.eyes.tex.needsUpdate = true; }
  step(dt, s, v, o = {}) {
    this.t += dt; this.light(); const L = LANE, at = (a, u, h) => this.street.at(a, u, h), hd = (a) => { const t = this.path.tan(a, 8); return Math.atan2(t.x, -t.y); }; if (this.fresh || o.snap) { if (!this.pk) this.pk = new Pack(this.people, { v: v || 2.97, seed: o.seed || 77 }); this.pk.seed(L, this.lat); this.fresh = false; }
    // she drifts towards open road rather than running into a back
    let f = (-.75 - this.lat) * .22; for (const r of this.pk.T) { if (r.d > .2 && r.d < 9) { const du = this.lat - r.u, a = Math.abs(du); if (a < 1.1) f += (du >= 0 ? 1 : -1) * (1.1 - a) * (1 - r.d / 9) * 1.3; } } f = Math.max(-.32, Math.min(.32, f)); this.lv = (this.lv || 0) + (f - (this.lv || 0)) * (1 - Math.exp(-dt * 1.4)); if (v > .1) this.lat = Math.max(L.l + 1, Math.min(L.r - 1, this.lat + this.lv * dt));
    const h = hd(s), ph = this.eyes.strike[0] + (o.beats ?? (this.beat += dt * (o.moving === false ? 0 : 1) / BEAT)); this.pk.update(dt * (o.tw || 1), v || 0, this.lat, L); P.uSlope.value = this.path.tan(s, 8).g;
    const b = this.eyes.bob(ph), k = this.hk = (this.hk || 0) + ((o.head ?? 1) * (o.moving === false ? 0 : 1) - (this.hk || 0)) * (1 - Math.exp(-dt * 5)), base = at(s, this.lat, 0), fw = [Math.sin(h), Math.cos(h)], rt = [-Math.cos(h), Math.sin(h)]; const x = base[0] + rt[0] * -b[0] * k * .45, y = base[1] + EYE + b[1] * k * .42, z = base[2] + rt[1] * -b[0] * k * .45;
    const ahead = at(s + 16, this.lat * .8, 0), yaw = Math.atan2(ahead[0] - x, ahead[2] - z), look = { x, y, z, yaw: yaw + (o.yaw || 0), pitch: (ahead[1] - base[1]) / 16 - .075 + (o.pit || 0) + Math.sin(ph * 4 * Math.PI + .6) * .0032 * k, roll: b[0] * k * .20 };
    this.people.begin(); this.pk.draw(s, at, hd, x, z, Math.sin(look.yaw), Math.cos(look.yaw)); this.fans.draw(this.t, s, at, hd, x, z, Math.sin(look.yaw), Math.cos(look.yaw)); this.eyes.place(ph, base[0], base[1], base[2], h + (o.yaw || 0) * .0, o.shake || 0); this.people.end(); return look;
  }
  pose(cam, q, fov) { cam.position.set(q.x, q.y, q.z); const c = Math.cos(q.pitch); cam.up.set(0, 1, 0); cam.lookAt(q.x + Math.sin(q.yaw) * c, q.y + Math.sin(q.pitch), q.z + Math.cos(q.yaw) * c); cam.rotateZ(q.roll); cam.near = .06; cam.far = 60000; cam.fov = fov; cam.updateProjectionMatrix(); }
}
export { P, paceAt };
