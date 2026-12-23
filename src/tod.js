// Time of day: real sun position for Hong Kong on 17 Jan 2027, and hand-mixed "ink" palettes.
import * as THREE from 'three';
const LAT = 22.3 * Math.PI / 180, LON = 114.17;
export function sunAt(min) {                      // minutes after midnight HKT -> {alt, az} radians (NOAA approximation)
  const g = 2 * Math.PI / 365 * (16 + (min / 60 - 8 - 12) / 24);
  const eq = 229.18 * (.000075 + .001868 * Math.cos(g) - .032077 * Math.sin(g) - .014615 * Math.cos(2 * g) - .040849 * Math.sin(2 * g));
  const d = .006918 - .399912 * Math.cos(g) + .070257 * Math.sin(g) - .006758 * Math.cos(2 * g) + .000907 * Math.sin(2 * g);
  const ha = ((min + eq + 4 * LON - 480) / 4 - 180) * Math.PI / 180;
  const alt = Math.asin(Math.sin(LAT) * Math.sin(d) + Math.cos(LAT) * Math.cos(d) * Math.cos(ha));
  let az = Math.acos((Math.sin(d) - Math.sin(alt) * Math.sin(LAT)) / (Math.cos(alt) * Math.cos(LAT)));
  if (ha > 0) az = 2 * Math.PI - az;
  return { alt, az };
}
const c = (h) => new THREE.Color().setStyle(h, THREE.LinearSRGBColorSpace);
// min, zenith, mid, horizon, sunside glow, ambient low, ambient high, sun colour, sun strength, night(windows/neon), water deep, fog density
const K = [
  [330, '#0a0826', '#1d1147', '#4a1f63', '#6a2a68', '#2a1c58', '#3b2c78', '#5a4bb0', .30, 1.00, '#0c0a30', 1.00],
  [368, '#0c0e38', '#232059', '#6a2f70', '#a2456f', '#2c2262', '#443788', '#6a58b8', .28, 1.00, '#101040', 1.00],
  [392, '#142058', '#3a3c86', '#a84a78', '#ef6f68', '#3a2f74', '#5a55a4', '#e88a8a', .28, .92, '#1b2360', .98],
  [408, '#22407f', '#5a62a6', '#d4708a', '#ff9468', '#4a4386', '#7377b8', '#ff9f86', .36, .72, '#2a3f7c', .95],
  [424, '#3767a4', '#8a8cba', '#ee9a8f', '#ffb46a', '#5f5a98', '#959cc8', '#ffb07c', .66, .42, '#3f6596', .92],
  [440, '#3f86b8', '#97b2c4', '#f7bd9b', '#ffd07e', '#6f73a2', '#a9b8cd', '#ffc689', .86, .20, '#418aa6', .86],
  [460, '#3a97c2', '#9accce', '#fbd9ae', '#ffe09a', '#7485a6', '#b2c7cf', '#ffd79e', .95, .08, '#38a0ae', .80],
  [490, '#2b93c9', '#8fd0d6', '#fbe6c0', '#fff0bb', '#7690ac', '#b7d0d3', '#ffe2ae', .98, .03, '#2ba3ae', .76],
  [545, '#1f8fd0', '#83cfe0', '#f4eccf', '#fff6cf', '#7a9ab4', '#bcd6da', '#ffecc4', 1.0, .0, '#229fb2', .72],
  [612, '#1b86d2', '#7accea', '#edf0da', '#fffbe0', '#7ea2ba', '#c2dde2', '#fff2d4', 1.0, .0, '#1f99b6', .70],
].map((k) => [k[0], ...k.slice(1, 8).map(c), k[8], k[9], c(k[10]), k[11]]);
const N = ['uZen', 'uMid', 'uHor', 'uGlow', 'uAmbLo', 'uAmbHi', 'uSunCol'];
export const U = {                                // shared uniforms, one object used by every material
  uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunI: { value: 1 }, uNight: { value: 1 }, uTime: { value: 0 }, uFogD: { value: 1 }, uWater: { value: new THREE.Color() },
  uPx: { value: 1 }, uGrain: { value: .035 }, uRunner: { value: new THREE.Vector3() }, uGlowC: { value: new THREE.Color('#d9a5ae') }, uDim: { value: 1 },
};
for (const n of N) U[n] = { value: new THREE.Color() };
export function setTime(min) {
  let i = 0; while (i < K.length - 2 && K[i + 1][0] < min) i++;
  const a = K[i], b = K[i + 1], t = Math.min(1, Math.max(0, (min - a[0]) / (b[0] - a[0])));
  N.forEach((n, j) => U[n].value.copy(a[j + 1]).lerp(b[j + 1], t));
  U.uSunI.value = a[8] + (b[8] - a[8]) * t; U.uNight.value = a[9] + (b[9] - a[9]) * t; U.uWater.value.copy(a[10]).lerp(b[10], t); U.uFogD.value = a[11] + (b[11] - a[11]) * t;
  const s = sunAt(min), alt = Math.max(s.alt, -.35), L = Math.max(alt, .16);      // light never comes from below: before sunrise it is sky-glow
  U.uSun.value.set(Math.sin(s.az) * Math.cos(L), Math.sin(L), -Math.cos(s.az) * Math.cos(L)).normalize();
  sunDir.set(Math.sin(s.az) * Math.cos(alt), Math.sin(alt), -Math.cos(s.az) * Math.cos(alt));
  U.uSunDir.value.copy(sunDir); return s;
}
const sunDir = new THREE.Vector3(); U.uSunDir = { value: new THREE.Vector3() };

// ---- GLSL shared by everything -------------------------------------------------------------------
export const INK = /* glsl */`
uniform vec3 uSun,uSunDir,uZen,uMid,uHor,uGlow,uAmbLo,uAmbHi,uSunCol,uWater,uRunner,uGlowC; uniform float uSunI,uNight,uTime,uFogD,uPx,uGrain,uDim;
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 h32(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
float dots(vec2 f){vec2 p=f/uPx; p=mat2(.7071,.7071,-.7071,.7071)*p/4.2; p=fract(p)-.5; return dot(p,p)*2.;}      // halftone screen, 0 centre .. 1 corner
vec3 skyCol(vec3 d){
  float e=max(d.y,0.); float sd=max(dot(normalize(vec3(d.x,0.,d.z)+1e-4),normalize(vec3(uSunDir.x,0.,uSunDir.z))),0.);
  vec3 h=mix(uHor,uGlow,pow(sd,4.)*.9); vec3 c=mix(h,uMid,smoothstep(0.,.26,e)); return mix(c,uZen,smoothstep(.16,.75,e));}
vec3 lit(vec3 a,vec3 n){float s=max(dot(n,uSun),0.); s=mix(s,smoothstep(.05,.55,s),.6); return a*(mix(uAmbLo,uAmbHi,n.y*.5+.5)*1.12+uSunCol*(s*uSunI*.92));}
vec3 ink(vec3 c,vec3 wp){
  vec3 d=wp-cameraPosition; float L=length(d); d/=L;
  float f=1.-exp(-pow(L*uFogD*.00021,1.25)); f*=mix(1.,.55,smoothstep(40.,420.,wp.y));
  c=mix(c,skyCol(vec3(d.x,max(d.y,0.)*.8,d.z)),clamp(f,0.,.96));
  float g=h12(gl_FragCoord.xy+fract(uTime)*7.)-.5; return c*uDim+g*uGrain;}
`;
