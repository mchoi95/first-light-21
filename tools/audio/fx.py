"""Soundscape. Crowds, wind, feet, sea and birds are rebuilt from CC0 field recordings; bells, horn and crossing are synthesised."""
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import resample_poly, find_peaks
sys.argv=[sys.argv[0],sys.argv[2],sys.argv[1]]; from score import *
SRC=sys.argv[2]; rng=np.random.default_rng(5)
def rd(n):
    s,x=wavfile.read(f'{SRC}/{n}.wav'); x=x.astype(float)/32768; x=x if x.ndim==1 else x.mean(1); assert s==44100; k=np.nonzero(np.abs(x)>1e-3)[0]; return x[k[0]:k[-1]]
def bend(x,r): return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
def cloud(src,L,dens,gl,spread=.9,det=.07,lo=120,far=0,seed=1):
    """overlap long random slices: one small crowd becomes a big one, and the loop has no seam"""
    r=np.random.default_rng(seed); n=int(L*SR); b=np.zeros((2,n))
    for k in range(int(dens*L)):
        x=src[r.integers(len(src))]; g=r.uniform(*gl); m=int(g*SR*1.1); 
        if len(x)<=m: m=len(x)-1
        i=r.integers(0,len(x)-m); s=bend(x[i:i+m],1+r.uniform(-det,det)); s=s*np.sin(np.linspace(0,np.pi,len(s)))**.8; p=r.uniform(-spread,spread); s/= (np.sqrt((s**2).mean())+.02); d=int(r.uniform(0,.0006)*SR*np.sign(p) if p else 0)
        t=(k+r.random())/dens; add(b,np.stack([s*np.cos((p+1)*np.pi/4),np.roll(s,d)*np.sin((p+1)*np.pi/4)]),t,r.uniform(.5,1.1))
    b=cfilt(b,lo,'high'); 
    if far: b=cfilt(b,far)
    return b
def out(name,x,db,loop=True,sr=SR):
    x=x/np.sqrt((x**2).mean())*10**(db/20) if db<0 else x/np.abs(x).max()*db; pk=np.abs(x).max()
    if pk>.9: x=np.tanh(x/.9)*.9
    if loop: p=int(.35*SR); x=np.concatenate([x[:,-p:],x,x[:,:p*2]],1)
    wavfile.write(f'{OUT}/{name}.wav',SR,(x.T*32767).astype(np.int16)); print(name,round(x.shape[1]/SR,2),'peak',round(np.abs(x).max(),2))
ch=[rd('5-221567-A-22')[:int(3.2*SR)],rd('5-221568-A-22')[:int(2.8*SR)]]; ap=[rd('3-138114-A-22')[int(2.4*SR):],rd('3-149465-A-22'),rd('1-115920-B-22')[:int(2.6*SR)]]; far=[rd('3-181278-A-22')[:int(2.2*SR)],rd('1-115921-A-22')]
# kerbside: clapping with a few voices
k=cloud(ap,15,5,(1.1,2.4),seed=2)*.8+cloud(ch,15,.9,(1.2,2.4),.8,.05,220,seed=3)*.8; out('kerb',verb(k,'plate',.12),-21)
# finish: everybody
r=cloud(ch,17,7,(1.0,2.6),1,.09,140,seed=4)+cloud(ap,17,4,(1,2.4),1,.06,200,seed=5)*.45; r=verb(r,'hall',.30); t=np.arange(r.shape[1])/SR; r*=1+.14*np.sin(2*np.pi*t/17*2)+.1*np.sin(2*np.pi*t/17*5+1); out('roar',r,-17)
# wind over the highway, and singing in the cables
w=[rd('5-117773-A-16')]; h=[rd('3-117504-A-16'),rd('3-117504-B-16')]; q=[rd('1-29532-A-16'),rd('5-179496-A-16')]
x=cloud(w,19,1.6,(2.5,4.2),.8,.12,45,seed=6)+cloud(h,19,1.6,(2.5,4.2),1,.1,120,seed=7)*.8; t=np.arange(x.shape[1])/SR; g=.62+.28*np.sin(2*np.pi*t/19*3)+.16*np.sin(2*np.pi*t/19*7+2); out('wind',x*g,-19)
x=cloud(q,16,1.3,(2.6,4.4),1,.05,320,seed=8); out('cable',verb(x,'huge',.5),-24)
# harbour and morning birds
x=cloud([rd('5-208810-A-11'),rd('5-208810-B-11'),rd('2-125966-A-11')],15,1.3,(2.4,4.2),.9,.06,120,seed=9); out('sea',x,-24)
bd=[rd(n) for n in('3-181132-A-14','4-182795-A-14','4-187769-A-14','4-187769-B-14','4-223127-A-14')]; x=cloud(bd,14,1.2,(1.4,3.2),1,.04,1500,seed=10); out('birds',verb(x,'plate',.4),-28)
# night city: far tyres, air conditioning, a little life
n=int(16*SR); t=np.arange(n)/SR; z=rng.standard_normal((2,n)); x=cfilt(z,(70,340),'band')*1.2+cfilt(z[::-1],(340,1300),'band')*.22*(1+.6*np.sin(2*np.pi*t/16*2)); 
for fr in(100,150,200,300): x+=.012*np.sin(2*np.pi*round(fr*16)/16*t+fr)
for k in range(7): m=int(rng.uniform(2.6,5)*SR); s=bq(rng.standard_normal(m),(260,1500),'band')*np.sin(np.linspace(0,np.pi,m))**3; add(x,np.stack([s*np.linspace(1,.2,m),s*np.linspace(.2,1,m)]),rng.uniform(0,16),.5)
out('city',x,-27)
# feet: the runners around her
A=[]; 
for nme in('3-94343-A-25','5-244310-A-25'):
    x=bq(rd(nme),500,'high'); e=np.convolve(x**2,np.ones(400)/400,'same'); pk,_=find_peaks(e,distance=int(.3*SR),height=e.max()*.12)
    for p in pk:
        s=x[max(0,p-int(.012*SR)):p+int(.11*SR)].copy(); s*=np.minimum(1,np.arange(len(s))/120)*np.exp(-np.arange(len(s))/SR*20); s/=np.abs(s).max(); A.append(s)
print('step grains',len(A))
def step(v,side,near=1.):
    n=int(.22*SR); t=np.arange(n)/SR; th=np.sin(2*np.pi*np.cumsum(58+70*np.exp(-t*60))/SR)*np.exp(-t*30)*.75; ru=bq(rng.standard_normal(n),(700,3600),'band')*np.exp(-t*55)*.42*np.minimum(1,t/.002); toe=np.zeros(n); d=int(rng.uniform(.045,.06)*SR); q=bq(rng.standard_normal(n-d),(1400,5200),'band')*np.exp(-t[:n-d]*70)*.2; toe[d:]=q; s=th+ru+toe; g=A[rng.integers(len(A))]; g=bend(g,rng.uniform(.9,1.2)); m=min(n,len(g)); s[:m]+=g[:m]*.5; return s*v*np.minimum(1,(n-np.arange(n))/1500)
S=np.zeros((2,int(12*.3*SR)))
for k in range(12): sd=-1 if k%2 else 1; add(S,step(rng.uniform(.86,1),sd),k*.3,1,.22*sd)
out('steps',S,.85,False)
F=np.zeros((2,int(12*SR)))
for j in range(26):
    cad=rng.uniform(2.75,3.05); cad=round(cad*12)/12; ph=rng.random(); p=rng.uniform(-1,1); v=rng.uniform(.2,.8)
    for k in range(int(cad*12)): add(F,bq(step(v,1),2600),(k+ph)/cad+rng.normal(0,.008),.5,p)
out('pack',verb(F,'plate',.08),-25)
# breath, from a runner
def sprite(L): return np.zeros((2,int(L*SR)))
b=rd('5-238492-A-23'); out('breath',np.stack([b,b]),.6,False)
# one-shots: tram ding-ding | ferry horn | crossing tick loop bits | start air horn | cowbells
X=sprite(24)
def bell(f0,v=1.):
    n=int(2.4*SR); t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f0*r*t+i)*np.exp(-t*d) for i,(r,a,d) in enumerate(((1,.8,2.2),(1.003,.5,2.4),(2.02,.55,3.6),(2.74,.42,4.6),(3.76,.3,6),(5.1,.22,9),(6.6,.15,13))))*np.minimum(1,t/.0008)*v*np.minimum(1,(n-np.arange(n))/3000)
add(X,bell(1046),0,.4,-.3); add(X,bell(1046),.27,.42,-.3)                       # 0 - 3
n=int(4.2*SR); t=np.arange(n)/SR; hn=sum(saw(fr*(1+.002*np.sin(2*np.pi*4*t)),n,k*.2) for k,fr in enumerate((87,88.1,110.4,131.2))); hn=bq(hn,520)*adsr(n,.18,1.1)*.3; add(X,hn,4,.7,.4)   # 4 - 9
for k in range(4): m=int(.05*SR); tk=np.arange(m)/SR; add(X,(np.sin(2*np.pi*1180*tk)+.5*np.sin(2*np.pi*2330*tk))*np.exp(-tk*110),10+k*.55,.5,-.6)   # 10 - 12.2 waiting tick
n=int(1.5*SR); ah=sum(saw(fr,n,k*.3) for k,fr in enumerate((466,470,587,592))); t=np.arange(n)/SR; ah=bq(np.tanh(ah*.6),(350,5200),'band')*adsr(n,.02,.3)*.5; add(X,ah,13,.7,0)      # 13 - 16
for k in range(14): add(X,bell(rng.choice([812,934,1205]),.5)[:int(.35*SR)]*np.exp(-np.arange(int(.35*SR))/SR*9),17+k*.17+rng.normal(0,.012),.4,rng.uniform(-.8,.8))   # 17 - 20 cowbells
X=verb(np.concatenate([X,np.zeros((2,SR))],1),'hall',.28)[:,:24*SR]; out('oneshots',X,.8,False)
