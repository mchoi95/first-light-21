// splits are differences of whole-second clock times, as in the pace table, so they may sit up to 1 s from the raw plan
// watch against the pacing plan, worked out a second way, at the start, ramp, tunnel and finish
import fs from 'node:fs'; globalThis.document={createElement:()=>({getContext:()=>({})})};
import {buildPlan,timeAt,splits} from '../src/pace.js'; import {Watch} from '../src/run/watch.js';
const c=JSON.parse(fs.readFileSync(new URL('../public/course.json', import.meta.url))); let bad=0,n=0; const ok=(b,m)=>{n++;if(!b){bad++;console.log('BAD',m)}};
for(const goal of [7110,6300,9000]){const P=buildPlan(c,goal),S=splits(P),w=new Watch(480);for(const s of [0,3,500,999.9,1000.1,5600,6000.5,11600,12500,13990,14100,20999,21097.5]){const r=w.read(P,S,s,176,true,3),T=timeAt(P,s),k=Math.floor(s/1000);ok(r.T===T,'T '+s);ok(Math.abs(r.km*r.avg-T)<.01||s<=5,'avg*km '+s);const cum=k?S[k-1].cum:0;ok(s-k*1000<=12||Math.abs(cum+r.lap*(s-k*1000)/1000-T)<.51,'lap '+s+' '+(cum+r.lap*(s-k*1000)/1000-T));if(k&&k<=21)ok(Math.abs(r.split-(timeAt(P,k*1000)-timeAt(P,k*1000-1000)))<1,'split '+k);ok(r.tun===(s>11517&&s<14035),'tun '+s);}
// every km buzzes exactly once at 0.5x, 1x, 2x; never after a skip
for(const v of [1.5,3,6]){let b=0;w.last=null;w.buzz=null;for(let s=0;s<21097.5;s+=v/30*4)b+=w.tick(w.read(P,S,s,176),s,.1,false);ok(b===21,'buzz '+b);}w.last=null;w.tick(w.read(P,S,900,176),900,.1,false);ok(!w.tick(w.read(P,S,5200,176),5200,.1,true),'skip');}
console.log(n,'checks',bad,'bad');
