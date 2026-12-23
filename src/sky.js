import * as THREE from 'three'; import { U, INK } from './tod.js';
export function buildSky(scene) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position*100.,1.); gl_Position=p.xyww; gl_Position.z*=.99999; }', fragmentShader: `varying vec3 vD; ${INK}
    float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
    void main(){ vec3 d=normalize(vD); vec3 c=skyCol(d); float e=max(d.y,0.); float ht=dots(gl_FragCoord.xy);
      // layered paper clouds, printed with a halftone edge
      vec2 p=d.xz/(e+.12); float n1=ns(p*vec2(1.0,2.1)+uTime*.006)+.5*ns(p*vec2(2.3,4.9)-uTime*.004)+.25*ns(p*vec2(5.,10.)); float n2=ns(p*vec2(.55,1.5)+9.+uTime*.004)+.5*ns(p*vec2(1.7,3.3)+4.);
      float sd=max(dot(normalize(vec3(d.x,0.,d.z)),normalize(vec3(uSunDir.x,0.,uSunDir.z))),0.); vec3 cl=mix(mix(uMid,uHor,.72),uGlow,pow(sd,3.)*.85); vec3 cd=mix(uMid,uZen,.35); float ev=smoothstep(.02,.16,e)*smoothstep(.95,.35,e);
      float k1=smoothstep(.0,.16,n1-.98+(ht-.5)*.10),k2=smoothstep(.0,.2,n2-.92+(ht-.5)*.10); c=mix(c,cd,k2*ev*.45); c=mix(c,cl,k1*ev*mix(.75,.30,uNight));
      // stars, then the sun as a printed disc with rings
      vec2 sp=vec2(atan(d.x,d.z)*60.,d.y*70.); vec3 r=h32(floor(sp)); float s=smoothstep(.10,.02,length(fract(sp)-.5-(r.xy-.5)*.7))*step(.90,r.z)*smoothstep(.15,.5,e); c+=s*smoothstep(.80,1.,uNight)*(.35+.4*sin(uTime*2.+r.x*40.));
      float sa=acos(clamp(dot(d,uSunDir),-1.,1.)); float vis=smoothstep(-.09,.02,uSunDir.y); float disc=smoothstep(.052,.0495,sa); vec3 sc=mix(vec3(1.,.55,.42),vec3(1.,.96,.80),smoothstep(-.02,.28,uSunDir.y)); 
      float ring=0.; for(int i=0;i<4;i++){ float R=.075+float(i)*.032; ring+=smoothstep(.0085-.001*float(i),.0045-.001*float(i),abs(sa-R))*(.34-.07*float(i)); } c=mix(c,sc,clamp(ring*vis*step(ht,.95),0.,1.)); c+=uGlow*exp(-sa*3.2)*.20*vis; c=mix(c,sc,disc*vis);
      c+=(h12(gl_FragCoord.xy+fract(uTime)*7.)-.5)*uGrain; gl_FragColor=vec4(c*uDim,1.); }` }));
  m.frustumCulled = false; m.renderOrder = 1; scene.add(m); return m;
}
