// Shared light and haze for the aerial world. Colours are authored as seen on screen (no colour management).
// The morning is the base look; dawn is only colour and light laid over the same city.
import * as THREE from 'three';
export const SEA = 2.15; const V = (v) => ({ value: v }), C = (...a) => new THREE.Color(...a);
export const A = { uTime: V(0), uHaze: V(C()), uHazeSun: V(C()), uTop: V(C()), uMid: V(C()), uAmb: V(C(1, 1, 1)), uSea: V(C()), uCloud: V(C()), uSunDir: V(new THREE.Vector3()), uSunC: V(C()), uDens: V(.000135), uNight: V(0), uLamp: V(0), uGrade: V(new THREE.Vector4(.76, 1.17, .035, 0)), uRes: V(new THREE.Vector2(1, 1)), uFloor: V(1e9), uSet: V(null), uShd: V(null), uSunOn: V(0), uSetB: V(new THREE.Vector4(0, 0, 0, 0)), uShB: V(new THREE.Vector4(0, 0, 0, 0)) }; { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1, THREE.RedFormat); t.needsUpdate = true; A.uSet.value = A.uShd.value = t; }
// minute of day: haze, haze towards the sun, zenith, middle sky, light on the city, sea body, cloud, sun glint, night, lamps
const K = [
  [330, [.115, .125, .195], [.150, .135, .200], [.020, .030, .080], [.050, .068, .140], [.150, .185, .330], [.030, .055, .095], [.10, .12, .20], [0, 0, 0], 1, 1],
  [368, [.150, .165, .260], [.290, .205, .270], [.035, .055, .135], [.085, .115, .220], [.200, .245, .420], [.045, .080, .130], [.16, .17, .27], [0, 0, 0], .97, 1],
  [392, [.300, .315, .420], [.780, .470, .400], [.085, .130, .260], [.210, .270, .410], [.380, .425, .610], [.085, .150, .205], [.44, .36, .44], [.20, .10, .08], .72, .95],
  [410, [.480, .480, .560], [.960, .660, .500], [.165, .245, .400], [.370, .450, .580], [.600, .630, .770], [.125, .215, .265], [.74, .57, .57], [.55, .30, .20], .38, .75],
  [424, [.600, .600, .650], [1.00, .760, .580], [.235, .325, .460], [.480, .560, .660], [.790, .770, .830], [.145, .265, .310], [.88, .73, .68], [1.0, .62, .40], .14, .4],
  [448, [.690, .705, .735], [.980, .850, .710], [.290, .370, .470], [.555, .625, .700], [.955, .930, .910], [.158, .300, .338], [.90, .84, .80], [1.0, .84, .66], 0, .05],
  [490, [.735, .775, .800], [.920, .870, .790], [.325, .392, .470], [.595, .660, .715], [1.0, .995, .985], [.165, .315, .345], [.87, .88, .89], [1.0, .95, .86], 0, 0],
  [620, [.750, .790, .815], [.880, .870, .830], [.345, .420, .500], [.610, .685, .745], [1.02, 1.02, 1.02], [.165, .325, .360], [.90, .91, .92], [1.0, .97, .92], 0, 0]];
const NM = ['uHaze', 'uHazeSun', 'uTop', 'uMid', 'uAmb', 'uSea', 'uCloud', 'uSunC'];
export function setTime(m) {
  m = Math.min(619.9, Math.max(330, m)); let i = 0; while (i < K.length - 2 && K[i + 1][0] <= m) i++; const a = K[i], b = K[i + 1], t = (m - a[0]) / (b[0] - a[0]); NM.forEach((n, k) => { const p = a[k + 1], q = b[k + 1]; A[n].value.setRGB(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, THREE.LinearSRGBColorSpace); });
  A.uNight.value = a[9] + (b[9] - a[9]) * t; A.uLamp.value = a[10] + (b[10] - a[10]) * t; A.uDens.value = .000135 * (1 - .22 * A.uNight.value); const alt = Math.max(.05, (m - 424) * .19 * Math.PI / 180), az = (113 + (m - 424) * .13) * Math.PI / 180; A.uSunDir.value.set(Math.sin(az) * Math.cos(alt), Math.sin(alt), -Math.cos(az) * Math.cos(alt)); A.min = m;
}
setTime(490);
export const AIR = /* glsl */`uniform vec3 uHaze,uHazeSun,uTop,uMid,uSunDir,uAmb,uSea,uCloud,uSunC; uniform float uDens,uTime,uNight,uLamp; uniform vec4 uGrade,uSetB,uShB; uniform highp sampler2D uShd; uniform float uSunOn;
// how much sun reaches a point of the street: the map holds the height up to which the buildings keep it in shade
float sunv(vec3 p,vec3 n){ if(uSunOn<.01) return 0.; if(uShB.z<1.) return uSunOn; vec2 b=(vec2(p.x+n.x*2.4,-(p.z+n.z*2.4))-uShB.xy)/uShB.zw; if(b.x<0.||b.y<0.||b.x>1.||b.y>1.) return uSunOn; float h=texture2D(uShd,b).r; return smoothstep(h-.5,h+1.1,p.y)*uSunOn; }
// how dark it is under bridges and buildings, and where the street lamps shine
float cov(vec3 p){ if(uShB.z<1.) return 0.; vec2 b=(vec2(p.x,-p.z)-uShB.xy)/uShB.zw; if(b.x<0.||b.y<0.||b.x>1.||b.y>1.) return 0.; vec4 t=texture2D(uShd,b); return t.g*(1.-smoothstep(t.b-.4,t.b+.6,p.y)); }
float pool(vec3 p){ if(uShB.z<1.) return .7; vec2 b=(vec2(p.x,-p.z)-uShB.xy)/uShB.zw; if(b.x<0.||b.y<0.||b.x>1.||b.y>1.) return .7; return .30+.95*texture2D(uShd,b).a; }
// bright things roll off softly instead of burning out
vec3 soft(vec3 c){ return mix(c,1.-.34*exp(-(c-.66)/.34),step(.66,c)); }
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
vec3 airCol(vec3 d){ float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-5),normalize(vec3(uSunDir.x,0.,uSunDir.z))),0.); return mix(uHaze,uHazeSun,(s*s*s)*.75); }
vec3 sky(vec3 d){ float h=max(d.y,0.); vec3 c=mix(airCol(d),uMid,smoothstep(0.,.16,h)); c=mix(c,uTop,smoothstep(.10,.62,h)); vec2 q=d.xz/(d.y+.16); float cl=vn(q*1.3+uTime*.004)*.55+vn(q*3.1-uTime*.006)*.3+vn(q*7.)*.15; float s=max(dot(d,uSunDir),0.); vec3 k=mix(uCloud,mix(uCloud,uHazeSun,.7),s*s*s*s); return mix(c,k,smoothstep(.50,.86,cl)*smoothstep(.03,.22,h)*.32); }
vec3 air(vec3 c,vec3 p,vec3 cam){ vec3 v=p-cam; float L=length(v); float hf=exp(-max(0.,(p.y+cam.y)*.5)*.0011); float f=1.-exp(-pow(L*uDens*mix(.75,1.15,hf),1.22)); return mix(c,airCol(v/L),clamp(f,0.,1.)); }
vec3 grade(vec3 c){ float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,uGrade.x); c=pow(c,vec3(.93))*uGrade.y+uGrade.z; c*=mix(vec3(.955,.985,1.05),vec3(1.035,1.0,.955),smoothstep(.15,.75,l)); return mix(c,.74+(c-.74)*.42,step(.74,c)); }
// the two ramps down to the tunnel lie below the sea without being under water
float dry1(vec2 p,vec2 a,vec2 b){ vec2 d=b-a; float t=clamp(dot(p-a,d)/dot(d,d),0.,1.); return 1.-smoothstep(27.,30.,distance(p,a+d*t)); }
float dry(vec3 w){ vec2 p=vec2(w.x,-w.z); if(p.x>-150.||p.y<-1300.||p.y>360.) return 0.; return max(dry1(p,vec2(-196.,292.),vec2(-352.,110.)),dry1(p,vec2(-1700.,-1196.),vec2(-1944.,-1072.))); }
vec3 sea(vec3 p,vec3 cam,float shade){ vec3 v=normalize(cam-p); float L=distance(cam,p); float fd=1./(1.+L*.0016); vec2 q=p.xz; float t=uTime; vec2 g=vec2(vn(q*.055+vec2(t*.22,0.))-vn(q*.055+vec2(9.,t*.2)),vn(q*.07+vec2(3.,-t*.24))-vn(q*.07+vec2(t*.2,7.)))*.13*mix(.28,1.,fd)+vec2(vn(q*.31+t*.5)-.5,vn(q*.31-t*.45+5.)-.5)*.10*fd+vec2(vn(q*.92-t*.8)-.5,vn(q*.92+t*.7+5.)-.5)*.07*fd*fd; vec3 n=normalize(vec3(g.x,1.,g.y)); float fr=pow(1.-max(dot(n,v),0.),4.2)*.86+.03; vec3 r=reflect(-v,n); r.y=abs(r.y)+.02; vec3 c=mix(uSea*shade,sky(normalize(r)),clamp(fr,0.,.82)); float sp=max(dot(normalize(r),uSunDir),0.); sp*=sp; sp*=sp; sp*=sp; sp*=sp; sp*=sp; sp=sp*sp*sp; c+=uSunC*sp*.5*fd; c+=(vn(q*.0045+t*.01)-.5)*.018; return c; }`;
// what the lights do: windows on walls, sodium spill on streets. n = face normal, t = photo colour
export const LIT = /* glsl */`vec3 lights(vec3 c,vec3 p,vec3 n,vec3 t){ vec3 o=c*uAmb; if(uLamp<=.01) return o; float green=smoothstep(.0,.05,t.g-max(t.r,t.b)*.97);
 if(abs(n.y)<.42){ vec2 q=vec2(abs(n.x)>abs(n.z)?p.z:p.x,p.y); vec2 u=q/vec2(3.3,3.15); vec2 fw=fwidth(u); float f=max(fw.x,fw.y); vec2 id=floor(u),k=fract(u); vec2 bk=floor(p.xz/34.); float bb=h21(bk+3.7); float h=h21(id+bk*7.3); float pr=(.07+.30*bb*bb)*uLamp; float on=step(1.-pr,h); vec2 e=smoothstep(vec2(.0),vec2(.12)+fw,k-.16)*smoothstep(vec2(.0),vec2(.12)+fw,.84-k); float w=mix(on*e.x*e.y,pr*.42,smoothstep(.35,.95,f)); float hh=h21(id*1.7+9.); vec3 wc=mix(vec3(1.,.74,.42),mix(vec3(1.,.92,.78),vec3(.72,.88,1.),step(.8,hh)),step(.45,hh)); o+=wc*w*(.55+.5*hh)*smoothstep(3.,8.,p.y)*(1.-green)*uLamp; o+=vec3(1.,.62,.30)*exp(-max(p.y-4.,0.)*.11)*.13*uLamp*(1.-green*.6); }
 else if(n.y>.5){ float g=vn(p.xz*.018)*.6+vn(p.xz*.061)*.4; float lowy=1.-smoothstep(9.,26.,p.y); o+=c*vec3(1.,.60,.27)*smoothstep(.34,.72,g)*lowy*(1.-green*.75)*.95*uLamp; } return o; }`;
