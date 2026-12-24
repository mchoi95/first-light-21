// The surveyed city: photo-textured packs from the Lands Department's 3D Visualisation Map, regraded, with living water.
// A coarse backdrop is always there; detailed cells along the course stream in and out, so a phone never holds more than a few.
import * as THREE from 'three'; import { MeshoptDecoder } from 'meshoptimizer/decoder'; import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js'; import { A, AIR, LIT, SEA } from './look.js'; import { cut } from '../run/bridge.js';
const VS = 'varying vec2 vU; varying highp vec3 vW; void main(){ vU=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }';
const MX = -7600, MY = -4800, MS = 20, MW = 660, MH = 560;      // where detail has replaced the backdrop: 20 m squares
const FS = AIR + LIT + `uniform sampler2D map; varying vec2 vU; varying highp vec3 vW; uniform sampler2D uSet;
#ifdef BASE
uniform sampler2D uMask; uniform float uDrop;
#endif
#ifdef FADE
uniform float uIn;
#endif
void main(){
 // the hand-built street takes over here in the first-person view
 if(uSetB.z>0.){ vec2 b=(vec2(vW.x,-vW.z)-uSetB.xy)/uSetB.zw; if(b.x>0.&&b.y>0.&&b.x<1.&&b.y<1.&&texture2D(uSet,b).r>.5) discard; }
#ifdef BASE
 vec2 m=vec2((vW.x-(${MX.toFixed(1)}))/${(MS * MW).toFixed(1)},(-vW.z-(${MY.toFixed(1)}))/${(MS * MH).toFixed(1)}); if(m.x>0.&&m.y>0.&&m.x<1.&&m.y<1.&&texture2D(uMask,m).r>.5) discard;
#endif
#ifdef FADE
 if(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>uIn) discard;
#endif
 vec3 t=texture2D(map,vU).rgb; vec3 c=grade(t); float wet=1.-smoothstep(${(SEA + .55).toFixed(2)},${(SEA + 1.0).toFixed(2)},vW.y); wet*=1.-dry(vW); vec3 n=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(n,cameraPosition-vW)<0.) n=-n; if(wet<1.) c=lights(c,vW,n,t);
 if(wet>0.){ vec3 lo=texture2D(map,vU,3.).rgb; float shade=mix(1.,clamp(dot(lo,vec3(.33))/.29,.5,1.05),.42); c=mix(c,sea(vW,cameraPosition,shade),wet*.97); } gl_FragColor=vec4(air(c,vW,cameraPosition),1.); }`;
export class City {
  constructor(base, R, dir) { this.base = base; this.R = R; this.group = new THREE.Group(); this.an = Math.min(6, R.capabilities.getMaxAnisotropy()); this.K = new KTX2Loader().setTranscoderPath(dir).setWorkerLimit(2).detectSupport(R); this.mask = new Uint8Array(MW * MH); const t = this.mt = new THREE.DataTexture(this.mask, MW, MH, THREE.RedFormat); t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; this.cells = []; this.live = new Set(); this.up = []; this.busy = 0; this.mem = 0; this.got = 0; this.R0 = 1150; this.max = 4; this.dirty = false; this.land = new THREE.DataTexture(new Uint8Array(4), 1, 1); this.land.needsUpdate = true; this.box = new THREE.Vector4(0, 0, 1, 1); }
  // top.bin: how tall things are on a 25 m grid; low everywhere means open water
  tops(b) { const d = new DataView(b), [x, y, c, nx, ny] = [0, 4, 8, 12, 16].map((o) => d.getInt32(o, true)), t = this.land = new THREE.DataTexture(new Uint8Array(b, 20, nx * ny), nx, ny, THREE.RedFormat); t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; this.box = new THREE.Vector4(x, y, nx * c, ny * c); }
  async load(progress) {
    await MeshoptDecoder.ready; const [b, f] = await Promise.all(['b', 'f'].map((n) => fetch(this.base + n + '.json').then((r) => r.json()))); this.ver = 1; this.cells = f.map((c) => { let [x0, y0, x1, y1] = [1e9, 1e9, -1e9, -1e9]; for (const r of c.r) { x0 = Math.min(x0, r[0]); y0 = Math.min(y0, r[1]); x1 = Math.max(x1, r[2]); y1 = Math.max(y1, r[3]); } return { ...c, x0, y0, x1, y1, st: 0, m: [], in: 0 }; });
    const P = b.flatMap((c) => c.p); let i = 0, n = 0; await Promise.all(Array.from({ length: 5 }, async () => { while (i < P.length) { const m = await this.pack(P[i++], true); this.R.initTexture(m.material.uniforms.map.value); this.group.add(m); progress?.(++n / P.length); } }));
    const pl = new THREE.PlaneGeometry(120000, 120000, 1, 1); pl.rotateX(-Math.PI / 2); const sm = this.sea = new THREE.Mesh(pl, new THREE.ShaderMaterial({ uniforms: { ...A, uLand: { value: this.land }, uBox: { value: this.box } }, vertexShader: VS,
      // hairline gaps between survey tiles look through to this plane: inland they show ground, not water
      fragmentShader: AIR + LIT + 'uniform sampler2D uLand; uniform vec4 uBox; varying highp vec3 vW; uniform sampler2D uSet; void main(){ if(uSetB.z>0.){ vec2 b=(vec2(vW.x,-vW.z)-uSetB.xy)/uSetB.zw; if(b.x>0.&&b.y>0.&&b.x<1.&&b.y<1.&&texture2D(uSet,b).r>.5) discard; } if(dry(vW)>.5) discard; vec2 g=(vec2(vW.x,-vW.z)-uBox.xy)/uBox.zw; bool in1=g.x>0.&&g.y>0.&&g.x<1.&&g.y<1.; vec3 k=vec3(.33,.325,.32); vec3 c=in1&&texture2D(uLand,g).r*255.>3.5?lights(grade(k),vW,vec3(0.,1.,0.),k):sea(vW,cameraPosition,1.); gl_FragColor=vec4(air(c,vW,cameraPosition),1.); }' })); sm.position.y = SEA - 3.5; sm.renderOrder = 2; this.group.add(sm);
    const k = this.sky = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), new THREE.ShaderMaterial({ uniforms: A, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position*100.,1.); gl_Position=p.xyww; gl_Position.z=gl_Position.w*.999999; }', fragmentShader: AIR + 'varying vec3 vD; void main(){ gl_FragColor=vec4(sky(normalize(vD)),1.); }' })); k.frustumCulled = false; k.renderOrder = 3; this.group.add(k);
  }
  async pack([id, nv, ni, lx, ly, lz, q, hx, hy, hz], base) {
    const [b, x] = await Promise.all([fetch(this.base + id + '.bin').then((r) => { if (!r.ok) throw new Error(id); return r.arrayBuffer(); }), this.K.loadAsync(this.base + id + '.ktx2')]); const h = new DataView(b), ev = h.getUint32(0, true), ei = h.getUint32(4, true), V = new Uint8Array(nv * 12), I = new Uint8Array(ni * 4); MeshoptDecoder.decodeVertexBuffer(V, nv, 12, new Uint8Array(b, 8, ev)); MeshoptDecoder.decodeIndexBuffer(I, ni, 4, new Uint8Array(b, 8 + ev, ei));
    const s = new Uint16Array(V.buffer), P = new Uint16Array(nv * 6), my = 65535; for (let i = 0, a = 0; i < nv; i++, a += 6) { P[a] = s[a]; P[a + 1] = s[a + 2]; P[a + 2] = my - s[a + 1]; P[a + 4] = s[a + 3]; P[a + 5] = s[a + 4]; } const g = new THREE.BufferGeometry(), ib = new THREE.InterleavedBuffer(P, 6), J = new Uint32Array(I.buffer); if (lx < -2300 && hy > 2600 && ly < 4800) { const c = new Uint8Array(nv); let any = 0; for (let i = 0; i < nv; i++) if (cut(lx + s[i * 6] * q, ly + s[i * 6 + 1] * q, lz + s[i * 6 + 2] * q)) any = c[i] = 1; if (any) for (let i = 0; i < ni; i += 3) if (c[J[i]] || c[J[i + 1]] || c[J[i + 2]]) J[i] = J[i + 1] = J[i + 2]; } g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0, false)); g.setAttribute('uv', new THREE.InterleavedBufferAttribute(ib, 2, 4, true)); g.setIndex(new THREE.BufferAttribute(nv < 65536 ? new Uint16Array(J) : J, 1)); ib.onUpload(function () { this.array = null; }); g.index.onUpload(function () { this.array = null; });
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3((hx - lx) / 2 / q, (hz - lz) / 2 / q, my - (hy - ly) / 2 / q), Math.hypot(hx - lx, hy - ly, hz - lz) / 2 / q); x.anisotropy = this.an; x.colorSpace = THREE.NoColorSpace; x.minFilter = THREE.LinearMipmapLinearFilter; const u = { ...A, map: { value: x } }; if (base) u.uMask = { value: this.mt }; else u.uIn = { value: 0 }; const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, defines: base ? { BASE: 1 } : { FADE: 1 }, side: THREE.DoubleSide })); m.scale.setScalar(q); m.position.set(lx, lz, -ly - my * q); m.updateMatrix(); m.matrixAutoUpdate = false; m.matrixWorldNeedsUpdate = true; m.renderOrder = base ? 1 : 0; m.by = x.mipmaps.reduce((a, l) => a + l.data.byteLength, 0) + nv * 12 + ni * (nv < 65536 ? 2 : 4); return m;
  }
  // keep = [[x, y, reach], ...]: the points she passes in the next while
  want(keep, dt, instant) {
    const D = (c) => { let d = 1e9; for (const [x, y, k] of keep) d = Math.min(d, Math.hypot(Math.max(0, c.x0 - x, x - c.x1), Math.max(0, c.y0 - y, y - c.y1)) + k); return d; }; let best = null, bd = 1e9, need = 0; for (const c of this.cells) { const d = c.dist = D(c); if (d < this.R0) { if (c.st === 0) { need++; if (d < bd) { bd = d; best = c; } } else if (c.st < 3) need++; } else if (c.st === 3 && d > (this.near ? this.R0 * 1.15 + 60 : this.R0 * 1.35 + 150)) this.drop(c); }
    if (best && this.busy < this.max) this.fetch(best); if (this.up.length) { const [c, m] = this.up.shift(); if (c.st === 1) { this.R.initTexture(m.material.uniforms.map.value); m.visible = false; this.group.add(m); c.m.push(m); this.mem += m.by; if (c.m.length === c.p.length) { c.st = 2; } } else this.kill(m); }
    for (const c of this.cells) if (c.st === 2) { if (!c.in) for (const m of c.m) m.visible = true; c.in = instant ? 1 : Math.min(1, c.in + dt / .45); for (const m of c.m) m.material.uniforms.uIn.value = c.in * 1.01; if (c.in === 1) { c.st = 3; for (const m of c.m) { m.material.defines = {}; m.material.needsUpdate = true; } this.paint(); } }
    return need;
  }
  async fetch(c) { c.st = 1; this.busy++; try { await Promise.all(c.p.map(async (p) => { const m = await this.pack(p); this.got += p[10]; this.up.push([c, m]); })); } catch (e) { for (const m of c.m) this.kill(m); c.m = []; c.st = -1; setTimeout(() => { if (c.st < 0) c.st = 0; }, 4000); } this.busy--; }
  kill(m) { this.group.remove(m); m.geometry.dispose(); m.material.uniforms.map.value.dispose(); m.material.dispose(); }
  drop(c) { for (const m of c.m) { this.mem -= m.by; this.kill(m); } c.m = []; c.st = 0; c.in = 0; this.paint(); }
  paint() { this.mask.fill(0); for (const c of this.cells) if (c.st === 3) for (const [x0, y0, x1, y1] of c.r) { const a = Math.max(0, Math.round((x0 - MX) / MS)), b = Math.min(MW, Math.round((x1 - MX) / MS)), e = Math.max(0, Math.round((y0 - MY) / MS)), f = Math.min(MH, Math.round((y1 - MY) / MS)); for (let y = e; y < f; y++) this.mask.fill(255, y * MW + a, y * MW + b); } this.mt.needsUpdate = true; }
  // down in the street the first rows of buildings hide the rest of the city: leave out what cannot be seen
  canyon(x, y, dx, dy) { const on = dx != null; if (!on && !this.cy) return; this.cy = on; for (const c of this.cells) if (c.st === 3) { let v = true; if (on) { const cx = Math.max(c.x0, Math.min(c.x1, x)) - x, cy = Math.max(c.y0, Math.min(c.y1, y)) - y, d = Math.hypot(cx, cy); if (d > 130) { let a = 1e9, b = -1e9, f = -1e9; for (const px of [c.x0, c.x1]) for (const py of [c.y0, c.y1]) { const l = (px - x) * dy - (py - y) * dx; a = Math.min(a, l); b = Math.max(b, l); f = Math.max(f, (px - x) * dx + (py - y) * dy); } const w = 42 + Math.max(0, f) * .065; v = f > 0 && a < w && b > -w; } } for (const m of c.m) m.visible = v; } }
  async settle(keep) { for (let i = 0; i < 4000; i++) { if (this.want(keep, 1, true) === 0 && !this.up.length && !this.cells.some((c) => c.st === 1 || c.st === 2)) return true; await new Promise((r) => setTimeout(r, 8)); } return false; }
}
