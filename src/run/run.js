// First person: puts the street, the pack, her body and her watch together and moves the camera as her head.
import * as THREE from 'three'; import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'; import { A } from '../aerial/look.js'; import { T_IN, T_OUT } from '../aerial/tunnel.js'; import { People, P } from './people.js'; import { Pack, Across } from './pack.js'; import { Eyes, CAD, EYE, ARM } from './eyes.js'; import { Fans } from './fans.js'; import { Street, raise } from './street.js'; import { Way } from './way.js'; import { paceAt } from '../pace.js';
export { CAD }; const BEAT = 120 / CAD, ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export class FirstPerson {
  constructor(scene, R, line, total, asset, top, watch) { this.top = top; this.scene = scene; this.R = R; this.way = new Way(line, total); this.asset = asset; this.g = new THREE.Group(); scene.add(this.g); this.g.visible = false; this.head = 1; this.t = 0; this.lat = -.75; this.beat = 0; this.ARM = ARM; this.watch = watch; }
  async load(onp) { const kt = new KTX2Loader().setTranscoderPath(this.asset('basis/')).detectSupport(this.R), W = this.way; this.street = new Street(W, this.g, this.top); this.people = new People(this.g, this.R, this.asset('people/')); await Promise.all([this.street.load(this.asset('street/'), kt), this.people.load(null, onp)]); this.eyes = new Eyes(this.people, this.g, this.watch); this.fans = new Fans(this.people, W); this.street.onchunk = (c) => this.fans.add(c); this.across = new Across(this.people, W, 6432); this.ready = true; }
  covers() { return !!this.ready; }
  // the street around her has been built
  built(s) { const L = this.street?.live, i = Math.floor((s + 120) / 250); return !!L?.get(i)?.done; }
  prep(s, ms) { return this.street.stream(s, ms || 0, !ms); }
  on(v) { if (this.g.visible === v) return; this.g.visible = v; if (v) this.fresh = true; else this.dark(); }
  // the light down in the street: open shade is cool, sun comes in where the skyline lets it
  light(s) {
    const st = this.street, m = A.min, k = Math.min(1, Math.max(0, (m - 428) / 40)); A.uSetB.value.copy(st.box4); A.uSet.value = st.mt; A.uSunOn.value = k; P.uSunK.value = .95; P.uLit.value = 1 + .14 * k; raise(A.uSunDir.value, A.uSunDir.value); A.uDens.value *= 3.1; const L = (u, a, b, c, w) => { const v = A[u].value; v.r += (a - v.r) * w; v.g += (b - v.g) * w; v.b += (c - v.b) * w; }; L('uTop', .27, .47, .70, .85 * k); L('uMid', .56, .71, .84, .85 * k); L('uHaze', .80, .84, .87, .7 * k); L('uCloud', .95, .95, .95, .8 * k); L('uSunC', 1.0, .86, .66, .8 * k);
    // under the harbour: warm lamps, thick air, no sun
    const q = this.under = ss(T_IN - 4, T_IN + 60, s) * (1 - ss(T_OUT - 60, T_OUT + 2, s)); if (q > 0) { L('uAmb', .60, .555, .47, q); L('uHaze', .15, .122, .088, q); L('uHazeSun', .15, .122, .088, q); L('uMid', .15, .122, .088, q); L('uTop', .13, .105, .08, q); A.uDens.value += (.0056 - A.uDens.value) * q; A.uSunOn.value *= 1 - q; A.uLamp.value += (.30 - A.uLamp.value) * q; A.uNight.value *= 1 - q; }
  }
  dark() { A.uSunOn.value = 0; A.uSetB.value.set(0, 0, 0, 0); A.uShB.value.set(0, 0, 0, 0); P.uLit.value = 1; P.uSunK.value = .12; }
  wrist() { if (this.eyes) this.eyes.tex.needsUpdate = true; }
  // one step. s: course position, v: her real speed, tw: how fast time runs, beats since the first left foot. Returns the camera pose
  step(dt, s, v, o = {}) {
    this.t += dt; const W = this.way; this.light(s); const L = W.room(s); if (this.fresh || o.snap) { if (!this.pk) this.pk = new Pack(this.people, W, { v: v || 2.97, seed: o.seed || 77 }); this.lat = Math.max(L.l + 1.1, Math.min(L.r - 1.1, -.75)); this.pk.seed(s, this.lat); this.fresh = false; this.k0 = null; }
    // she drifts towards open road rather than running into a back
    let f = (Math.max(L.l + 1.2, Math.min(L.r - 1.2, -.75)) - this.lat) * .22; for (const r of this.pk.T) { if (r.on && r.d > .2 && r.d < 9) { const du = this.lat - r.u, a = Math.abs(du); if (a < 1.1) f += (du >= 0 ? 1 : -1) * (1.1 - a) * (1 - r.d / 9) * 1.3; } } f = Math.max(-.32, Math.min(.32, f)); this.lv = (this.lv || 0) + (f - (this.lv || 0)) * (1 - Math.exp(-dt * 1.4)); if (v > .1) this.lat = Math.max(L.l + .9, Math.min(L.r - .9, this.lat + this.lv * dt * (o.tw || 1)));
    const h = W.head(s), ph = this.eyes.strike[0] + (o.beats ?? (this.beat += dt * (o.moving === false ? 0 : 1) / BEAT)); this.pk.update(dt * (o.tw || 1), v || 0, this.lat, s); P.uSlope.value = W.slope(s);
    const b = this.eyes.bob(ph), k = this.hk = (this.hk || 0) + ((o.head ?? 1) * (o.moving === false ? 0 : 1) - (this.hk || 0)) * (1 - Math.exp(-dt * 5)), base = W.at(s, this.lat, 0), rt = [-Math.cos(h), Math.sin(h)]; const x = base[0] + rt[0] * -b[0] * k * .45, y = base[1] + EYE + b[1] * k * .42, z = base[2] + rt[1] * -b[0] * k * .45;
    const e = 15, ahead = W.at(s + e, this.lat * .8, 0), yaw = Math.atan2(ahead[0] - x, ahead[2] - z), look = { x, y, z, yaw: yaw + (o.yaw || 0), pitch: (ahead[1] - base[1]) / e - .075 + (o.pit || 0) + Math.sin(ph * 4 * Math.PI + .6) * .0032 * k, roll: b[0] * k * .20 };
    const F = Math.sin(look.yaw), G = Math.cos(look.yaw); this.people.begin(); this.pk.draw(s, x, z, F, G); if (this.across.near(s)) { this.across.update(dt * (o.tw || 1), v || 0); this.across.draw(s, x, z, F, G); } this.fans.draw(this.t, s, x, z, F, G); this.eyes.place(ph, base[0], base[1], base[2], h, o.shake || 0); this.people.end(); return look;
  }
  pose(cam, q, fov) { cam.position.set(q.x, q.y, q.z); const c = Math.cos(q.pitch); cam.up.set(0, 1, 0); cam.lookAt(q.x + Math.sin(q.yaw) * c, q.y + Math.sin(q.pitch), q.z + Math.cos(q.yaw) * c); cam.rotateZ(q.roll); cam.near = .06; cam.far = 60000; cam.fov = fov; cam.updateProjectionMatrix(); }
}
export { P, paceAt };
