import * as THREE from 'three'; import earcut from 'earcut'; import { U, INK } from './tod.js';
const Q = .25, T0 = 8000, TS = 500, hash = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };

// ---------------------------------------------------------------- materials
const FAC_V = /* glsl */`
attribute vec4 a; attribute vec4 b; varying vec4 vA; varying vec3 vN; varying vec3 vP; varying vec2 vS;
#ifdef FAR
attribute vec2 c; uniform highp sampler2D uMask;
#endif
void main(){ vA=a; vS=floor(b.xy*255.+.5); vec2 n=(b.zw*255.-127.)/127.; vN=vec3(n.x,sqrt(max(0.,1.-dot(n,n))),n.y); if(vN.y<.2)vN.y=0.; vP=position;
#ifdef FAR
 if(texelFetch(uMask,ivec2(c*255.+.5),0).r>.5){gl_Position=vec4(2.,2.,2.,1.);return;}
#endif
 gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FAC_F = /* glsl */`
varying vec4 vA; varying vec3 vN; varying vec3 vP; varying vec2 vS;
${INK}
vec3 pal(float s,float st){ float k=fract(s*.6180339);
  if(st<.5){ if(k<.16)return vec3(.93,.66,.62); if(k<.30)return vec3(.96,.86,.66); if(k<.44)return vec3(.62,.80,.74); if(k<.58)return vec3(.95,.93,.86); if(k<.70)return vec3(.60,.72,.84); if(k<.82)return vec3(.88,.76,.70); if(k<.92)return vec3(.80,.62,.56); return vec3(.74,.70,.82);}
  if(st<1.5){ if(k<.3)return vec3(.36,.52,.64); if(k<.55)return vec3(.46,.62,.66); if(k<.7)return vec3(.62,.60,.62); if(k<.85)return vec3(.30,.40,.58); return vec3(.74,.66,.56);}
  if(st<2.5){ if(k<.2)return vec3(.84,.60,.50); if(k<.4)return vec3(.90,.83,.70); if(k<.55)return vec3(.66,.74,.66); if(k<.75)return vec3(.80,.79,.76); return vec3(.70,.60,.62);}
  return mix(vec3(.62,.64,.64),vec3(.80,.72,.62),k);}
vec3 neon(float k){ k=fract(k)*6.; if(k<1.)return vec3(1.,.36,.62); if(k<2.)return vec3(.30,.90,1.); if(k<3.)return vec3(1.,.80,.32); if(k<4.)return vec3(.28,1.,.68); if(k<5.)return vec3(1.,.30,.28); return vec3(.66,.52,1.);}
void main(){
  float st=mod(floor(vS.x+.5),8.), seed=floor(vS.y+.5); vec3 n=vN; vec3 al=pal(seed+st*3.,st); vec3 vd=normalize(vP-cameraPosition); vec3 col; float dist=length(vP-cameraPosition);
  if(n.y>.5){ al=mix(al,vec3(.60,.60,.62),.55); float r=h12(floor(vP.xz/3.)); col=lit(al*(.86+.16*r*smoothstep(500.,60.,dist)),n); col*=.9; }
  else if(st>3.5){
    float u=vA.x,v=vA.y,L=vA.z,H=vA.w,nt=smoothstep(.0,.85,uNight);
    if(st<4.5){ vec2 g=vec2(u/3.3,v/3.4); float r=length((fract(g)-.5)*vec2(3.3,3.4)); float aa=clamp(length(vec2(length(fwidth(g)),0.))*3.,.05,3.); float w=smoothstep(1.12+aa*.5,1.12-aa*.5,r); w=mix(w,.35,smoothstep(.4,1.,aa/3.)); vec3 rf=reflect(vd,n); rf.y=abs(rf.y); vec3 gl=mix(vec3(.20,.26,.36)*uAmbHi*1.6,skyCol(rf),.35); float on=step(h12(floor(g)+3.),.36); col=mix(lit(vec3(.90,.89,.86),n)*mix(.74,1.,smoothstep(0.,60.,v)),mix(gl,vec3(1.,.86,.60),on*nt),w); }
    else if(st<5.5){ vec3 c2=seed<9.5?vec3(.96,.86,.70):seed<20.5?vec3(.82,.88,.94):seed<30.5?vec3(.90,.74,.62):seed<34.5?vec3(.90,.91,.93):vec3(.74,.72,.73); col=lit(c2,n)*mix(.86,1.,smoothstep(0.,40.,v)); vec3 up=seed>32.5?vec3(.50,.66,1.):vec3(1.,.80,.56); col+=c2*up*nt*(seed>32.5?.30:.42)*(seed>33.5?mix(.45,1.35,smoothstep(120.,300.,v)):1.); }
    else if(st<6.5){ vec2 g=floor(vec2(u,v)/vec2(1.6,1.4)); float w=sin(g.x*.16+uTime*.7+sin(g.y*.21-uTime*.5)*2.)*.5+.5; vec3 a1=mix(vec3(1.,.42,.55),vec3(.30,.55,1.),w); a1=mix(a1,vec3(1.,.80,.42),step(.82,h12(g+floor(uTime*1.5)))*.7); float gr=step(.18,fract(u/1.6))*step(.2,fract(v/1.4)); col=mix(lit(vec3(.60,.62,.66),n),a1*(.35+.65*gr),.12+.8*nt); if(seed<13.)col=mix(lit(vec3(.92,.76,.44),n),vec3(1.,.70,.36),nt*(.55+.3*sin(uTime*.6))); }
    else { vec3 c3=neon(floor(seed/42.)/6.+.02); c3=mix(c3,vec3(dot(c3,vec3(.33))),.35)*.72; col=lit(c3,n)*(.9+.1*step(.5,fract(u/1.2)))*(1.-.2*step(fract(v/2.6),.06)); col+=c3*vec3(1.,.8,.5)*nt*.35; }
  }
  else {
    float u=vA.x,v=vA.y,L=vA.z,H=vA.w; vec2 cs=st<.5?vec2(3.2,3.05):st<1.5?vec2(1.75,3.9):st<2.5?vec2(2.9,3.4):vec2(5.2,4.6);
    cs.x=L/max(1.,floor(L/cs.x+.5)); vec2 g=vec2(u,v)/cs,id=floor(g),f=fract(g); vec2 fw=max(vec2(1e-4),vec2(length(vec2(dFdx(u),dFdy(u))),length(vec2(dFdx(v),dFdy(v))))/cs);
    float det=1.-smoothstep(.30,.75,max(fw.x,fw.y)); vec2 lo,hi; float bal=0.;
    if(st<.5){ float k=mod(id.x+seed,4.); lo=vec2(k<1.?.12:.2,.30); hi=vec2(k<1.?.88:.72,.80); bal=step(k,.5);} else if(st<1.5){lo=vec2(.05,.22);hi=vec2(.95,.97);} else if(st<2.5){lo=vec2(.14,.28);hi=vec2(.86,.82);} else {lo=vec2(.1,.5);hi=vec2(.9,.8);}
    vec2 w2=smoothstep(lo-fw,lo+fw,f)*smoothstep(hi+fw,hi-fw,f); float win=w2.x*w2.y; float area=(hi.x-lo.x)*(hi.y-lo.y); float wm=mix(area,win,det);
    // wall
    vec3 wall=lit(al,n); wall*=mix(.70,1.,smoothstep(0.,34.,v)); 
    if(det>.02){ wall*=1.-.13*det*smoothstep(.06,.0,abs(f.y-.02)); if(st<.5){ float ac=smoothstep(.74,.76,f.x)*smoothstep(.98,.96,f.x)*smoothstep(.12,.15,f.y)*smoothstep(.42,.39,f.y)*step(h12(id+seed),.6); wall=mix(wall,lit(vec3(.86,.88,.88),n)*.92,ac*det); wall*=1.-bal*.16*det*smoothstep(.30,.27,f.y);} }
    float ed=min(u,L-u); wall*=1.-.22*smoothstep(.5,.1,ed)*smoothstep(260.,40.,dist); wall=mix(wall,wall*1.18,smoothstep(H-1.6,H-1.2,v));
    // glass
    vec3 rf=reflect(vd,n); rf.y=abs(rf.y); vec3 gl=skyCol(rf); vec3 glass=st>.5&&st<1.5?mix(al*gl*1.25,gl,.34):mix(vec3(.16,.20,.30)*(uAmbHi+.35*uSunCol*uSunI),gl,.26);
    float dn=st<.5?.24:st<1.5?.34:.30; dn*=.55+.9*fract(seed*.37); float rr=h12(id+seed*7.13); float row=h12(vec2(id.y,seed)); if(st>.5&&st<1.5)dn*=.35+1.5*step(.55,row);
    float on=step(rr,dn); float big=h12(floor(g/vec2(3.,4.))+seed); float lum=mix(dn*(.45+1.3*big),on*(.55+.6*fract(rr*91.)),det);
    vec3 wc=mix(vec3(1.,.74,.42),vec3(1.,.92,.74),fract(rr*37.)); if(st>.5&&st<1.5)wc=mix(vec3(.80,.92,1.),vec3(1.,.90,.70),step(.5,fract(seed*.71))); if(fract(rr*53.)>.93)wc=neon(rr*17.);
    float nt=smoothstep(.0,.85,uNight); glass=mix(glass,wc*(.72+.35*f.y),clamp(lum*nt*1.05,0.,1.)); col=mix(wall,glass,wm);
    // street level
    if(st<2.5&&v<5.2){ float sx=floor(u/5.2),sf=fract(u/5.2); float sh=smoothstep(.04,.07,sf)*smoothstep(.96,.93,sf)*smoothstep(3.7,3.5,v)*smoothstep(.1,.3,v); float r=h12(vec2(sx,seed)); vec3 nc=neon(r*7.); float open=step(.30,r);
      vec3 shop=mix(lit(mix(vec3(.55,.56,.58),nc*.7+.2,.35),n)*(.75+.2*step(.5,fract(v*3.))),mix(nc,vec3(1.,.86,.62),.66)*(.70+.35*h12(floor(vec2(u,v)*vec2(1.6,2.2))+seed)),open*nt); col=mix(col,shop,sh); float bd=smoothstep(3.7,3.8,v)*smoothstep(5.1,5.,v); col=mix(col,mix(lit(nc*.75+.12,n),nc*1.0,nt*.9),bd*step(.2,r)); }
    // tower light: LED edges and crowns, slowly breathing
    if(H>115.){ float hh=fract(seed*.137); vec3 nc=neon(hh*5.+floor(uTime*.12+hh*9.)*.17); float pul=.55+.45*sin(uTime*.8-v*.045+seed); float e=smoothstep(1.5,.5,ed)*step(.45,hh)+smoothstep(H-7.,H-6.,v)*step(hh,.6); col+=nc*e*pul*nt*.85; }
    col+=vec3(1.,.36,.46)*exp(-v/11.)*nt*.16*al; 
  }
  float rd=length(vP-uRunner); col+=al*uGlowC*(.9*exp(-rd*rd/70.))*(.25+.6*uNight);
  gl_FragColor=vec4(ink(col,vP),1.);
}`;
export function facadeMat(far) { return new THREE.ShaderMaterial({ uniforms: { ...U, ...(far ? { uMask: { value: far } } : {}) }, vertexShader: FAC_V, fragmentShader: FAC_F, defines: far ? { FAR: 1 } : {} }); }

// ---------------------------------------------------------------- mesh builder used by city + landmarks
export class Prisms {
  constructor() { this.p = []; this.a = []; this.b = []; this.c = []; this.i = []; }
  vert(x, y, z, u, v, L, H, st, sd, nx, nz, tx, ty) { this.p.push(x, y, z); this.a.push(u, v, L, H); this.b.push(st, sd, 127 + Math.round(nx * 127), 127 + Math.round(nz * 127)); if (tx !== undefined) this.c.push(tx, ty); return this.p.length / 3 - 1; }
  // pts: flat [x,north,...] CCW. top may be scaled (taper) about its centre
  prism(pts, y0, y1, st, sd, o = {}) {
    const n = pts.length / 2, H = y1 - (o.ground ?? y0), g = o.ground ?? y0, tp = o.top || pts, tx = o.tx, ty = o.ty; const u0 = [0]; 
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, ax = pts[2 * i], ay = pts[2 * i + 1], bx = pts[2 * j], by = pts[2 * j + 1], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy); if (L < .05) continue;
      const nx = dy / L, nz = dx / L, k = this.vert(ax, y0, -ay, 0, y0 - g, L, H, st, sd, nx, nz, tx, ty);
      this.vert(bx, y0, -by, L, y0 - g, L, H, st, sd, nx, nz, tx, ty); this.vert(tp[2 * j], y1, -tp[2 * j + 1], L, y1 - g, L, H, st, sd, nx, nz, tx, ty); this.vert(tp[2 * i], y1, -tp[2 * i + 1], 0, y1 - g, L, H, st, sd, nx, nz, tx, ty);
      this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
    }
    if (o.noroof) return; const k = this.p.length / 3; for (let i = 0; i < n; i++) this.vert(tp[2 * i], y1, -tp[2 * i + 1], 0, H, 1, H, st, sd, 0, 0, tx, ty);
    if (n === 4) this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); else for (const t of (n < 4 ? [0, 1, 2] : earcut(tp))) this.i.push(k + t);
  }
  geo() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('a', new THREE.BufferAttribute(new Float32Array(this.a), 4)); g.setAttribute('b', new THREE.BufferAttribute(new Uint8Array(this.b), 4, true));
    if (this.c.length) g.setAttribute('c', new THREE.BufferAttribute(new Uint8Array(this.c), 2, true));
    g.setIndex(this.p.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return g;
  }
}
function obb(p) { // oriented box along the longest edge
  let bl = 0, ux = 1, uy = 0; const n = p.length / 2; for (let i = 0; i < n; i++) { const j = (i + 1) % n, dx = p[2 * j] - p[2 * i], dy = p[2 * j + 1] - p[2 * i + 1], l = dx * dx + dy * dy; if (l > bl) { bl = l; const q = Math.sqrt(l); ux = dx / q; uy = dy / q; } }
  let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (let i = 0; i < n; i++) { const s = p[2 * i] * ux + p[2 * i + 1] * uy, t = -p[2 * i] * uy + p[2 * i + 1] * ux; a = Math.min(a, s); b = Math.max(b, s); c = Math.min(c, t); d = Math.max(d, t); }
  const k = (b - a) * .04, m = (d - c) * .04, f = (s, t) => [s * ux - t * uy, s * uy + t * ux]; return [...f(a + k, c + m), ...f(b - k, c + m), ...f(b - k, d - m), ...f(a + k, d - m)];
}

// ---------------------------------------------------------------- world
export class World {
  constructor(D, scene) {
    this.D = D; this.scene = scene; this.group = new THREE.Group(); scene.add(this.group); const M = D.meta; this.dv = new DataView(D.bld.buffer, D.bld.byteOffset, D.bld.length);
    this.near = new Map(); this.R = 620; this.queue = [];
    const mk = new Uint8Array(32 * 32); this.mask = new THREE.DataTexture(mk, 32, 32, THREE.RedFormat); this.mask.needsUpdate = true;
    this.mNear = facadeMat(); this.mFar = facadeMat(this.mask); this.tiles = M.tiles.map((t) => ({ x: t[0], y: t[1], o: t[2], n: t[3], top: t[4], cx: t[0] * TS - T0 + TS / 2, cy: t[1] * TS - T0 + TS / 2, key: t[0] + '_' + t[1] }));
    this.gh = D.gh; this.g = M.gh;
  }
  ground(x, y) { const g = this.g, u = Math.min(g.nx - 1.001, Math.max(0, (x - g.x0) / g.s)), v = Math.min(g.ny - 1.001, Math.max(0, (y - g.y0) / g.s)), i = u | 0, j = v | 0, a = u - i, b = v - j, G = this.gh, k = j * g.nx + i; return ((G[k] * (1 - a) + G[k + 1] * a) * (1 - b) + (G[k + g.nx] * (1 - a) + G[k + g.nx + 1] * a) * b) * Q; }
  *blds(t) { const d = this.dv; let o = t.o; for (let k = 0; k < t.n; k++) { const n = d.getUint8(o), f = d.getUint8(o + 1), sd = d.getUint8(o + 2), z0 = d.getInt16(o + 4, true) * Q, z1 = d.getInt16(o + 6, true) * Q; o += 8; const p = new Array(n * 2); for (let i = 0; i < n * 2; i++) { p[i] = d.getInt16(o, true) * Q; o += 2; } yield { p, st: f & 7, lod: f >> 4, sd, z0, z1 }; } }
  buildFar() {                                         // everything as simple blocks, merged by 1 km
    const big = new Map(); for (const t of this.tiles) { const k = (t.x >> 1) + '_' + (t.y >> 1); if (!big.has(k)) big.set(k, []); big.get(k).push(t); }
    this.far = []; this.farJobs = [...big.values()];
  }
  farStep() {
    const L = this.farJobs.pop(); if (!L) return false; const P = new Prisms(); let top = 0;
    for (const t of L) for (const b of this.blds(t)) { const h = b.z1 - Math.max(b.z0, 3); if (h < 11 && b.lod < 2) continue; if (b.z1 < 8) continue; const p = b.p.length > 12 || b.lod === 2 ? obb(b.p) : b.p; P.prism(p, b.z0, b.z1, b.st, b.sd, { ground: Math.min(b.z0 + 6, b.z1 - 3), tx: t.x, ty: t.y }); top = Math.max(top, b.z1); }
    if (P.p.length) { const m = new THREE.Mesh(P.geo(), this.mFar); m.matrixAutoUpdate = false; m.userData.top = top; this.group.add(m); this.far.push(m); } return true;
  }
  nearTile(t) { const P = new Prisms(); for (const b of this.blds(t)) P.prism(b.p, b.z0, b.z1, b.st, b.sd, { ground: b.z0 + 6 > b.z1 ? b.z0 : b.z0 + 6 }); const m = new THREE.Mesh(P.geo(), this.mNear); m.matrixAutoUpdate = false; return m; }
  update(x, y, budget = 1) {                          // stream detailed tiles around the camera
    const want = []; for (const t of this.tiles) { const dx = Math.max(0, Math.abs(t.cx - x) - TS / 2), dy = Math.max(0, Math.abs(t.cy - y) - TS / 2), d = Math.hypot(dx, dy), has = this.near.get(t.key); if (d < this.R) { if (!has) want.push([d, t]); } else if (has && d > this.R + 160) { this.group.remove(has); has.geometry.dispose(); this.near.delete(t.key); this.mask.image.data[t.y * 32 + t.x] = 0; this.mask.needsUpdate = true; } }
    want.sort((a, b) => a[0] - b[0]); for (const [, t] of want.slice(0, budget)) { const m = this.nearTile(t); this.group.add(m); this.near.set(t.key, m); this.mask.image.data[t.y * 32 + t.x] = 255; this.mask.needsUpdate = true; } return want.length;
  }
  // ------------------------------------------------------------ ground, water, roads, quays
  buildGround() {
    const D = this.D, n = D.landv.length / 3, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p[3 * i] = D.landv[3 * i] * Q; p[3 * i + 1] = D.landv[3 * i + 2] * Q; p[3 * i + 2] = -D.landv[3 * i + 1] * Q; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(D.landf), 1)); g.computeVertexNormals();
    this.mLand = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 vP,vN; void main(){vP=position;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 vP,vN;${INK}
      void main(){ vec3 n=normalize(vN); float hill=smoothstep(16.,46.,vP.y); float q=h12(floor(vP.xz/26.)); float r=h12(floor(vP.xz/9.)); vec3 g=mix(vec3(.30,.47,.38),vec3(.42,.58,.36),q); g*=.82+.3*r*smoothstep(1500.,200.,length(vP-cameraPosition)); vec3 a=mix(vec3(.50,.50,.55)*(.94+.1*q),g,hill);
      vec3 c=lit(a,normalize(vec3(n.x*1.7,n.y,n.z*1.7))); float tw=step(.985,h12(floor(vP.xz/14.)+3.))*smoothstep(260.,40.,vP.y); c+=vec3(1.,.72,.4)*tw*uNight*.5*hill; c+=vec3(1.,.4,.5)*.05*uNight*(1.-hill); gl_FragColor=vec4(ink(c,vP),1.);}` });
    const m = new THREE.Mesh(g, this.mLand); m.matrixAutoUpdate = false; this.group.add(m);
    // quay walls + pier decks
    const P = new Prisms(); let o = 0; const dv = new DataView(D.quay.buffer, D.quay.byteOffset, D.quay.length); const vs = [], is = [];
    for (let k = 0; k < D.meta.quayN; k++) { const c = dv.getUint8(o); o += 2; for (let i = 0; i < c; i++) { const x = dv.getInt16(o, true) * Q, y = dv.getInt16(o + 2, true) * Q; o += 4; const z = this.ground(x, y) + .1; vs.push(x, -2, -y, x, Math.min(z, 9), -y); if (i) { const b = vs.length / 3 - 4; is.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } } }
    o = 0; const pv = new DataView(D.pier.buffer, D.pier.byteOffset, D.pier.length); for (let k = 0; k < D.meta.pierN; k++) { const c = pv.getUint8(o); o += 2; const q = []; for (let i = 0; i < c; i++) { q.push(pv.getInt16(o, true) * Q, pv.getInt16(o + 2, true) * Q); o += 4; } if (c < 3) continue; const b = vs.length / 3; for (let i = 0; i < c; i++) vs.push(q[2 * i], 4.2, -q[2 * i + 1]); for (const t of earcut(q)) is.push(b + t); }
    const qg = new THREE.BufferGeometry(); qg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(vs), 3)); qg.setIndex(is); const qm = new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide, vertexShader: 'varying vec3 vP; void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 vP;${INK} void main(){vec3 a=vec3(.56,.53,.54)*mix(.45,1.,smoothstep(-.5,3.5,vP.y)); gl_FragColor=vec4(ink(lit(a,vec3(0.,.7,.7)),vP),1.);}` });
    const qmsh = new THREE.Mesh(qg, qm); qmsh.matrixAutoUpdate = false; this.group.add(qmsh);
    // water
    const wg = new THREE.PlaneGeometry(60000, 60000).rotateX(-Math.PI / 2); this.mWater = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 vP; void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 vP;${INK}
      float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
      void main(){ vec3 d=vP-cameraPosition; float L=length(d); d/=L; vec2 p=vP.xz; float far=smoothstep(3000.,150.,L); float a=ns(p*.045+uTime*.12)+.5*ns(p*vec2(.13,.09)-uTime*.22); float w=ns(p*vec2(.30,.42)+vec2(uTime*.5,a*2.))*far;
      vec3 r=vec3(d.x+(a-.75)*.10,abs(d.y)+.02+.05*w,d.z); float fr=pow(1.-abs(d.y),4.); vec3 c=mix(uWater,skyCol(normalize(r)),.30+.62*fr); c*=.93+.13*smoothstep(.62,.72,a); c+=.05*smoothstep(.70,.78,w)*(uSunCol+.4);
      vec3 hs=normalize(uSunDir-d); float gl=pow(max(hs.y,0.),220.+300.*far)*(.5+w); c+=uSunCol*gl*1.4*smoothstep(-.02,.06,uSunDir.y);
      // city light combed down the water
      float an=atan(d.x,-d.z)*95.; float k=h12(vec2(floor(an),3.)); float col=smoothstep(.5,.0,abs(fract(an)-.5+.32*(w-.5)))*step(.52,k); vec3 nc=k<.62?vec3(1.,.42,.62):k<.72?vec3(.35,.85,1.):k<.88?vec3(1.,.78,.42):vec3(.5,.55,1.); c+=nc*col*uNight*(.16+.5*smoothstep(.55,.8,w+.2*a))*smoothstep(.30,.02,abs(d.y))*smoothstep(80.,500.,L);
      gl_FragColor=vec4(ink(c,vP),1.);}` });
    const w = new THREE.Mesh(wg, this.mWater); w.frustumCulled = false; w.matrixAutoUpdate = false; this.group.add(w); this.water = w;
  }
  buildRoads() {
    const D = this.D, dv = new DataView(D.road.buffer, D.road.byteOffset, D.road.length); this.roads = [];
    this.mRoad = new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide, vertexShader: 'attribute vec4 a; varying vec4 vA; varying vec3 vP; void main(){vA=a;vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `varying vec4 vA; varying vec3 vP;${INK}
      void main(){ float x=vA.x,s=vA.y,w=vA.z,ty=mod(vA.w,4.),sd=floor(vA.w/4.); vec3 c; float L=length(vP-cameraPosition); float aa=max(fwidth(x*w),.02);
      if(abs(x)>1.01){ c=lit(vec3(.60,.58,.62)*mix(.6,1.,vA.x>3.?.4:1.),vec3(.3,.1,.6)); }
      else { c=lit(vec3(.30,.29,.35)*(.96+.08*h12(floor(vP.xz*.7))),vec3(0,1,0)); float X=x*w; float ln=max(smoothstep(.10+aa,.10,abs(abs(X)-w+.5)),smoothstep(.09+aa,.09,abs(mod(X+w,3.4)-1.7))*step(.5,fract(s/8.))*step(ty,2.5)); c=mix(c,lit(vec3(.86,.84,.80),vec3(0,1,0)),ln*smoothstep(260.,60.,L)*.8); }
      // other people's journeys: moving headlights
      if(abs(x)<1.&&ty<2.5){ float X=x*w,la=floor((X+w)/3.4),lx=mod(X+w,3.4)-1.7; float sp=ty<1.5?21.:11.,gap=ty<1.5?46.:58.; float q=(s-uTime*sp*(.85+.3*h12(vec2(la,sd))))/gap; float id=floor(q),fr=(fract(q)-.5)*gap; float on=step(h12(vec2(id,la+sd*3.)),.42); float hd=exp(-(pow(fr/ (1.2+L*.004),2.)+pow((abs(lx)-.62)/(.28+L*.002),2.))); float beam=smoothstep(14.,0.,-fr)*step(fr,0.)*exp(-lx*lx*.8); vec3 lc=mod(sd,2.)<.5?vec3(1.,.93,.78):vec3(1.,.22,.24); c+=on*lc*(hd*1.3+(mod(sd,2.)<.5?beam*.22:0.))*(.18+.95*uNight); 
        float car=on*step(abs(fr-(-2.0)),2.0)*step(abs(lx),.95); c=mix(c,lit(mix(vec3(.85,.2,.22),vec3(.9),step(.4,h12(vec2(id,la)))),vec3(0,1,0)),car*(1.-uNight)*.9); }
      gl_FragColor=vec4(ink(c,vP),1.);}` });
    for (const [tx, ty, off, n] of D.meta.roads) {
      let o = off; const p = [], a = [], ix = []; for (let k = 0; k < n; k++) {
        const c = dv.getUint8(o), w = dv.getUint8(o + 1) / 20, t = dv.getUint8(o + 2), sd = dv.getUint8(o + 3); o += 4; const X = [], Y = [], Z = []; for (let i = 0; i < c; i++) { X.push(dv.getInt16(o, true) * Q); Y.push(dv.getInt16(o + 2, true) * Q); Z.push(dv.getInt16(o + 4, true) * Q); o += 6; }
        let s = 0; for (let i = 0; i < c; i++) {
          const i0 = Math.max(0, i - 1), i1 = Math.min(c - 1, i + 1); let dx = X[i1] - X[i0], dy = Y[i1] - Y[i0]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; if (i) s += Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]); const nx = -dy, ny = dx, gz = this.ground(X[i], Y[i]), up = Z[i] - gz > 2.2; const h = up ? 1.5 : .3, b = p.length / 3, W = t + 4 * (sd % 16);
          p.push(X[i] + nx * w, Z[i] + .02, -(Y[i] + ny * w), X[i] - nx * w, Z[i] + .02, -(Y[i] - ny * w)); a.push(1, s, w, W, -1, s, w, W);
          const q = w + .25, pt = up ? .9 : .02; for (const sg of [1, -1]) { p.push(X[i] + nx * q * sg, Z[i] + pt, -(Y[i] + ny * q * sg), X[i] + nx * q * sg, Z[i] - h, -(Y[i] + ny * q * sg)); a.push(2, s, w, W, 2, s, w, W); }
          p.push(X[i] + nx * w * .7, Z[i] - h, -(Y[i] + ny * w * .7), X[i] - nx * w * .7, Z[i] - h, -(Y[i] - ny * w * .7)); a.push(4, s, w, W, 4, s, w, W);
          if (i) { const e = b - 8; ix.push(e, b + 1, e + 1, e, b, b + 1); for (const j of [2, 4]) ix.push(e + j, b + j, e + j + 1, b + j, b + j + 1, e + j + 1); if (up) ix.push(e + 6, e + 7, b + 6, b + 6, e + 7, b + 7); }
          if (Z[i] - gz > 4 && i % 2 === 1 && Math.hypot(X[i] + 4263, Y[i] - 2861) > 840) { const r = 1.1, k0 = p.length / 3; for (const [u, v] of [[r, r], [-r, r], [-r, -r], [r, -r]]) { p.push(X[i] + u, gz - 2, -(Y[i] + v), X[i] + u, Z[i] - h, -(Y[i] + v)); a.push(3.5, s, w, W, 3.5, s, w, W); } for (let j = 0; j < 4; j++) { const A = k0 + 2 * j, B = k0 + 2 * ((j + 1) % 4); ix.push(A, B, A + 1, B, B + 1, A + 1); } 
            // keep the "8 verts per station" rule for the next strip
            p.push(...p.slice(b * 3, b * 3 + 24)); a.push(...a.slice(b * 4, b * 4 + 32)); }
        }
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.setAttribute('a', new THREE.BufferAttribute(new Float32Array(a), 4)); g.setIndex(ix); g.computeBoundingSphere(); const m = new THREE.Mesh(g, this.mRoad); m.matrixAutoUpdate = false; this.group.add(m); this.roads.push(m);
    }
  }
  buildTrees() {
    const D = this.D, n = D.tree.length / 3, g0 = new THREE.IcosahedronGeometry(1, 0), p = [], nn = [], parts = [[0, 3.6, 0, 2.0, 1.7], [1.1, 4.7, .5, 1.5, 1.25], [-.9, 4.9, -.6, 1.4, 1.2]]; const P = g0.attributes.position; for (const [x, y, z, r, h] of parts) for (let i = 0; i < P.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(P, i); p.push(x + v.x * r, y + v.y * h, z + v.z * r); }
    for (const a of [0, 2.1, 4.2]) { const b = a + 2.1; p.push(Math.cos(a) * .22, 0, Math.sin(a) * .22, Math.cos(a) * .16, 3, Math.sin(a) * .16, Math.cos(b) * .22, 0, Math.sin(b) * .22); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.computeVertexNormals();
    const by = new Map(); for (let i = 0; i < n; i++) { const x = D.tree[3 * i] * Q, y = D.tree[3 * i + 1] * Q, k = ((x + T0) / 300 | 0) + '_' + ((y + T0) / 300 | 0); if (!by.has(k)) by.set(k, []); by.get(k).push(x, y, D.tree[3 * i + 2] * Q); }
    const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'attribute vec4 iP; varying vec3 vP,vN; varying float vK; void main(){ float c=cos(iP.w*6.28),s=sin(iP.w*6.28); vec3 q=position*(.8+.75*fract(iP.w*7.3)); q.y*=.95; q.xz=mat2(c,-s,s,c)*q.xz; vN=normal; vN.xz=mat2(c,-s,s,c)*vN.xz; vK=position.y<3.01&&abs(position.x)<.3&&abs(position.z)<.3?-1.:iP.w; vP=q+iP.xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}', fragmentShader: `varying vec3 vP,vN; varying float vK;${INK} void main(){ vec3 a=vK<0.?vec3(.36,.28,.27):mix(vec3(.24,.44,.36),vec3(.46,.60,.34),fract(vK*3.7)); vec3 n=normalize(vN); vec3 c=lit(a,n); float d=distance(vP,uRunner); c+=a*uGlowC*exp(-d*d/60.)*(.2+.6*uNight); c+=a*vec3(1.,.6,.4)*uNight*.28*max(-n.y+.3,0.); gl_FragColor=vec4(ink(c,vP),1.);}` });
    this.trees = []; for (const L of by.values()) { const ig = new THREE.InstancedBufferGeometry(); ig.setAttribute('position', g.attributes.position); ig.setAttribute('normal', g.attributes.normal); const c = L.length / 3, a = new Float32Array(c * 4); let cx = 0, cy = 0; for (let i = 0; i < c; i++) { a[4 * i] = L[3 * i]; a[4 * i + 1] = L[3 * i + 2] - .2; a[4 * i + 2] = -L[3 * i + 1]; a[4 * i + 3] = hash(L[3 * i] + L[3 * i + 1]); cx += L[3 * i] / c; cy += L[3 * i + 1] / c; } ig.setAttribute('iP', new THREE.InstancedBufferAttribute(a, 4)); ig.instanceCount = c; ig.boundingSphere = new THREE.Sphere(new THREE.Vector3(cx, 8, -cy), 230); const m = new THREE.Mesh(ig, mat); m.matrixAutoUpdate = false; m.visible = false; m.userData = { cx, cy }; this.group.add(m); this.trees.push(m); }
  }
  cull(x, y, farR, treeR) { for (const t of this.trees) t.visible = Math.hypot(t.userData.cx - x, t.userData.cy - y) < treeR + 150; for (const f of this.far) { const s = f.geometry.boundingSphere, d = Math.hypot(s.center.x - x, -s.center.z - y) - 700; f.visible = d < farR * (f.userData.top > 150 ? 1.5 : 1); } for (const r of this.roads) { const s = r.geometry.boundingSphere, d = Math.hypot(s.center.x - x, -s.center.z - y) - s.radius; r.visible = d < farR * .55; } }
}
