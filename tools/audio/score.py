"""First Light: original score, rendered from scratch. 88 BPM (two footsteps a beat), D major. Every stem is one seamless 8-bar loop."""
import numpy as np, sys, os
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=44100; BPM=88; B=60/BPM; BAR=4*B; N=int(round(8*BAR*SR)); OUT=sys.argv[1]
f=lambda m: 440*2**((m-69)/12)
rng=np.random.default_rng(17)
def add(buf,x,t,g=1,pan=0):
    """mix a voice in, wrapping round the end so the loop has no seam"""
    i=int(round(t*SR))%buf.shape[1]; a=np.cos((pan+1)*np.pi/4)*g; b=np.sin((pan+1)*np.pi/4)*g
    if x.ndim==1: x=np.stack([x*a,x*b])
    else: x=x*g
    n=buf.shape[1]; k=0
    while k<x.shape[1]:
        m=min(n-i,x.shape[1]-k); buf[:,i:i+m]+=x[:,k:k+m]; k+=m; i=0
def bq(x,fc,kind='low',order=2): return sosfilt(butter(order,np.clip(np.array(fc)/(SR/2),1e-5,.98),kind,output='sos'),x)
def cfilt(x,fc,kind='low',order=2):
    """filter a loop as though it had been playing for ever"""
    p=min(x.shape[-1],SR*2); return bq(np.concatenate([x[...,-p:],x],-1),fc,kind,order)[...,p:]
def saw(fr,n,ph=0):
    fr=np.broadcast_to(fr,(n,)); dt=fr/SR; p=(ph+np.cumsum(dt))%1; y=2*p-1
    a=p<dt; t=p[a]/dt[a]; y[a]-=t+t-t*t-1; b=p>1-dt; t=(p[b]-1)/dt[b]; y[b]-=t*t+t+t+1; return y
def adsr(n,a,r,hold=None):
    e=np.ones(n); na=min(n,int(a*SR)); nr=min(n,int(r*SR)); e[:na]*=np.sin(np.linspace(0,np.pi/2,na))**2; e[-nr:]*=np.cos(np.linspace(0,np.pi/2,nr))**2; return e
def ir(sec,bright,pre=.018,seed=3):
    r=np.random.default_rng(seed); n=int(sec*1.6*SR); t=np.arange(n)/SR; o=np.zeros((2,n))
    for c in (0,1):
        w=r.standard_normal(n)
        for lo,hi,rt in ((120,500,1.0),(500,1600,.86),(1600,4500,.6*bright),(4500,11000,.34*bright)): o[c]+=bq(w,(lo,hi),'band')*10**(-3*t/(sec*rt))*(1 if lo<1600 else .8)
        for _ in range(14): k=int(r.uniform(.006,.09)*SR); o[c,k]+=r.uniform(-1,1)*3
    o*=np.minimum(1,t/.004); o=np.concatenate([np.zeros((2,int(pre*SR))),o],1); return o/np.sqrt((o**2).sum(1,keepdims=True))
IRS={'hall':ir(3.6,1.0),'plate':ir(1.7,1.4,.008,5),'huge':ir(6.5,.8,.03,9)}
def verb(x,name,wet):
    h=IRS[name]; n=x.shape[1]; H=np.zeros((2,n))
    for k in range(0,h.shape[1],n): s=h[:,k:k+n]; H[:,:s.shape[1]]+=s
    m=.75*x+.25*x[::-1]; return x+wet*np.fft.irfft(np.fft.rfft(m)*np.fft.rfft(H),n)
def delay(x,beats,fb,wet,lp=3500):
    o=x.copy(); d=x[::-1].copy()
    for k in range(1,6): d=cfilt(np.roll(d,int(beats*B*SR),1)[::-1],lp)*fb; o+=wet*d
    return o
# ---------------------------------------------------------------- voices
def pad(m,sec,bright=1400,voices=7,att=.9,rel=1.4,det=11):
    n=int((sec+rel)*SR); o=np.zeros((2,n))
    for v in range(voices):
        c=(v-(voices-1)/2)/(voices/2); t=np.arange(n)/SR; x=saw(f(m+c*det/100+.03*np.sin(2*np.pi*(.11+.05*v)*t+v)),n,rng.random()); p=c*.9; o[0]+=x*np.cos((p+1)*np.pi/4); o[1]+=x*np.sin((p+1)*np.pi/4)
    e=adsr(n,att,rel); lfo=.5-.5*np.cos(np.linspace(0,2*np.pi,n)); lo=bq(o,bright*.55); hi=bq(o,bright*1.6); return (lo*(1-lfo)+hi*lfo)*e/voices
def felt(m,vel=.7,sec=4.5):
    n=int(sec*SR); t=np.arange(n)/SR; o=np.zeros((2,n)); f0=f(m); inh=.00035
    for k in range(1,15):
        fk=f0*k*np.sqrt(1+inh*k*k)
        if fk>9500: break
        a=(1/k**(1.25+.9*(1-vel)))*(.55 if k==7 else 1); d=(.55+f0/520)*(1+.34*(k-1)); s=0
        for dt in (-.35,.4): s=s+np.sin(2*np.pi*(fk+dt*.35*k**.4)*t+rng.random()*6)
        env=.62*np.exp(-t*d*2.1)+.38*np.exp(-t*d*.55); p=.32*np.sin(k*1.7+m*.2); o[0]+=a*s*env*(1-p); o[1]+=a*s*env*(1+p)
    h=bq(rng.standard_normal(int(.05*SR)),(180,1500),'band')*np.exp(-np.arange(int(.05*SR))/SR*90); o[:,:len(h)]+=h*.16*vel
    o*=np.minimum(1,t/(.006-.003*vel)); o[:,-4000:]*=np.linspace(1,0,4000); return o*vel*.5
def pluck(m,vel=.8,dark=1.,sec=1.6):
    n=int(sec*SR); t=np.arange(n)/SR; f0=f(m); o=np.zeros(n)
    for k in range(1,26):
        if f0*k>12000: break
        o+=np.sin(2*np.pi*f0*k*t*(1+.00004*k*k)+k*k*.7)/k**1.05*np.exp(-t*(3.0+dark*1.5*k))
    fm=np.sin(2*np.pi*f0*2*t+1.7*np.exp(-t*16)*np.sin(2*np.pi*f0*7*t))*np.exp(-t*6)*.22; o=(o*.5+fm)*np.minimum(1,t/.0025); o[-3000:]*=np.linspace(1,0,3000); return o*vel*.5
def glass(m,vel=.7,sec=3.2):
    n=int(sec*SR); t=np.arange(n)/SR; f0=f(m); o=np.sin(2*np.pi*f0*t+1.5*np.exp(-t*7)*np.sin(2*np.pi*f0*3.5*t))*np.exp(-t*1.7)+.4*np.sin(2*np.pi*f0*2.001*t+.8*np.exp(-t*12)*np.sin(2*np.pi*f0*5.4*t))*np.exp(-t*2.6); o*=np.minimum(1,t/.002); o[-3000:]*=np.linspace(1,0,3000); return o*vel*.42
def bass(m,sec,vel=.8):
    n=int((sec+.12)*SR); t=np.arange(n)/SR; f0=f(m); s=saw(f0,n)+saw(f0*1.004,n,.4); x=np.sin(2*np.pi*f0*t)*.95+.22*np.sin(4*np.pi*f0*t)+bq(s,260+900*0)*.22+bq(s,900)*.12*np.exp(-t*5); return np.tanh(x*1.25)*adsr(n,.012,.11)*vel*.55
def string(m,sec,vel=.8,att=.16,rel=.5,pl=6):
    n=int((sec+rel)*SR); t=np.arange(n)/SR; o=np.zeros((2,n))
    for v in range(pl):
        vb=.16*np.minimum(1,np.maximum(0,(t-.18)/.5))*np.sin(2*np.pi*(5.1+.35*v)*t+v*1.3); dr=np.cumsum(rng.standard_normal(n//400+2))*.004; dr=np.interp(np.arange(n),np.arange(len(dr))*400,dr-dr.mean()); x=saw(f(m+vb+dr+(v-2.5)*.028),n,rng.random()); p=(v-(pl-1)/2)/pl*1.5; o[0]+=x*np.cos((p+1)*np.pi/4); o[1]+=x*np.sin((p+1)*np.pi/4)
    o=bq(o,min(7200,f(m)*7),order=2); o+=.5*bq(o,(380,620),'band',1)+.35*bq(o,(2300,3400),'band',1); return bq(o,150,'high')*adsr(n,att,rel)*vel/pl*.8
def choir(m,sec,vel=.8,att=.55,rel=1.0,pl=8,vow=((760,90),(1180,110),(2850,190),(3600,240))):
    n=int((sec+rel)*SR); t=np.arange(n)/SR; o=np.zeros((2,n))
    for v in range(pl):
        vb=.17*np.minimum(1,t/1.2)*np.sin(2*np.pi*(4.7+.27*v)*t+v*2.1)+.05*np.sin(2*np.pi*.7*t+v); x=saw(f(m+vb+(v-3.5)*.035),n,rng.random()); p=(v-(pl-1)/2)/pl*1.8; o[0]+=x*np.cos((p+1)*np.pi/4); o[1]+=x*np.sin((p+1)*np.pi/4)
    y=.10*bq(o,600)
    for (fc,bw),g in zip(vow,(1,.62,.26,.15)): y+=g*bq(o,(fc-bw,fc+bw),'band',1)
    br=bq(rng.standard_normal((2,n)),(1500,7000),'band')*.03; return (y+br)*adsr(n,att,rel)*vel/pl*1.5
def kick(v=1.,soft=False):
    n=int(.42*SR); t=np.arange(n)/SR; fr=46+(95 if soft else 135)*np.exp(-t*(34 if soft else 42)); x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*7.5); 
    if not soft: x+=bq(rng.standard_normal(n),(1800,6000),'band')*np.exp(-t*260)*.35
    return np.tanh(x*1.5)*v*.8*np.minimum(1,(n-np.arange(n))/2000)
def snare(v=1.):
    n=int(.5*SR); t=np.arange(n)/SR; w=rng.standard_normal((2,n)); x=bq(w,(900,8500),'band')*np.exp(-t*13)*.5+np.sin(2*np.pi*(186*t+7*(1-np.exp(-t*50))/10))*np.exp(-t*20)*.6
    for k in (.0,.011,.021): i=int(k*SR); x[:,i:]+=bq(w,(1100,5200),'band')[:,:n-i]*np.exp(-t[:n-i]*60)*.34
    return x*v*.6
def hat(v=1.,dec=42,seed=None): n=int(.22*SR); t=np.arange(n)/SR; return bq(rng.standard_normal(n),7200,'high',3)*np.exp(-t*dec)*v*.4*np.minimum(1,t/.0012)
def shaker(v=1.): n=int(.12*SR); t=np.arange(n)/SR; return bq(rng.standard_normal(n),(4200,11000),'band')*np.sin(np.minimum(1,t/.1)*np.pi)**1.6*v*.42
def tom(m=43,v=1.): n=int(1.1*SR); t=np.arange(n)/SR; fr=f(m)*(1+.45*np.exp(-t*24)); return np.tanh((np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*4.6)+bq(rng.standard_normal(n),(150,1400),'band')*np.exp(-t*34)*.6)*1.3)*v*.6
def swell(sec,lo=500,hi=9000,curve=2.6):
    n=int(sec*SR); w=rng.standard_normal((2,n)); u=np.linspace(0,1,n); a=bq(w,(lo,2500),'band'); b=bq(w,(2500,hi),'band'); return (a*(1-u)+b*u)*u**curve*.35
def crash(v=1.,sec=4.):
    n=int(sec*SR); t=np.arange(n)/SR; x=bq(rng.standard_normal((2,n)),(2600,14000),'band')*(np.exp(-t*1.3)*.5+np.exp(-t*9)*.6); s=sum(np.sin(2*np.pi*fr*t+k)*np.exp(-t*(1.6+k*.2)) for k,fr in enumerate((3170,4230,5410,6890,7310)))*.02; return (x+s)*v*.45*np.minimum(1,(n-np.arange(n))/8000)
def boom(v=1.): n=int(4*SR); t=np.arange(n)/SR; return np.tanh((np.sin(2*np.pi*np.cumsum(34+60*np.exp(-t*9))/SR)*np.exp(-t*1.3)+bq(rng.standard_normal(n),200)*np.exp(-t*5)*1.4)*1.3)*v*.8*np.minimum(1,(n-np.arange(n))/8000)
# ---------------------------------------------------------------- the piece
# A: night on the road            B: the island, morning, home
CA=[(47,[54,59,61,66,74]),(43,[54,59,62,66,69]),(42,[57,62,66,69,73]),(45,[57,59,64,69,71]),(47,[54,59,62,66,73]),(43,[55,59,62,66,71]),(40,[55,59,62,66,69]),(45,[57,61,64,69,71])]
CB=[(43,[55,59,62,66,71]),(45,[57,61,64,69,71]),(47,[59,62,66,69,74]),(42,[57,62,66,69,74]),(43,[55,59,62,67,71]),(45,[57,61,64,69,73]),(38,[57,62,66,69,74]),(45,[57,61,64,69,73])]
MA=[(0,1.5,66),(1.5,.5,69),(2,2,71),(4,1,74),(5,1,71),(6,2,69),(8,1.5,66),(9.5,.5,69),(10,2,74),(12,1.5,76),(13.5,.5,73),(14,2,69),(16,1.5,78),(17.5,.5,76),(18,1,74),(19,1,71),(20,1,69),(21,1,71),(22,2,74),(24,1.5,79),(25.5,.5,78),(26,1,76),(27,1,74),(28,3,76),(31,.5,69),(31.5,.5,73)]
MB=[(0,1.5,74),(1.5,.5,76),(2,2,78),(4,1.5,76),(5.5,.5,78),(6,2,81),(8,1.5,83),(9.5,.5,81),(10,1,78),(11,1,76),(12,3,78),(15,1,81),(16,1.5,83),(17.5,.5,85),(18,2,86),(20,1.5,85),(21.5,.5,83),(22,2,81),(24,1,78),(25,1,81),(26,2,86),(28,1,86),(29,1,85),(30,2,81)]
new=lambda n=N: np.zeros((2,n))
def pump(x,depth=.45,every=1):
    t=(np.arange(x.shape[1])/SR)%(B*every); return x*(1-depth*np.exp(-t*7.5))
def padA():
    b=new()
    for i,(r,c) in enumerate(CA):
        for j,m in enumerate(c): add(b,pad(m,BAR,1100+130*i),i*BAR-.25,.30 if j else .36)
        add(b,pad(r,BAR,420,5),i*BAR-.2,.34)
    return verb(cfilt(b,95,'high'),'hall',.55)
def arpA():
    b=new(); pat=[0,2,3,4,3,2,4,1,3,2,4,3,1,3,2,4]
    for i,(r,c) in enumerate(CA):
        for k in range(16): m=c[pat[(k+i*3)%16]]+(12 if k%8==5 else 0); add(b,pluck(m,.42+.24*(k%4==0)+.1*(k%8==6),1.4-.5*np.sin(i/8*np.pi)),(i*4+k*.25)*B,.5,.55*np.sin(k*2.1+i))
    return verb(delay(b,.75,.52,.42),'plate',.34)
def pianoA():
    b=new()
    for t,d,m in MA:
        add(b,felt(m,.78),t*B,.62)
        if t%4==0: add(b,felt(m-12,.4),t*B+.012,.36)
    for i,(r,c) in enumerate(CA): add(b,felt(r,.5,6),i*BAR,.46); add(b,felt(r+12,.36,6),i*BAR+.02,.3); add(b,felt(c[1],.3),i*BAR+2*B,.26); add(b,felt(c[3],.28),i*BAR+2.5*B,.22)
    return verb(b,'hall',.62)
def bassA():
    b=new()
    for i,(r,c) in enumerate(CA):
        for t,d,o,v in ((0,1.4,0,.95),(1.5,.4,0,.6),(2,.9,0,.8),(3,.4,12,.45),(3.5,.4,7 if i%4!=2 else 5,.55)): add(b,bass(r-12+o if r>40 else r+o,d*B*.94,v),(i*4+t)*B,.8)
    return b
def drums1(): # her heartbeat: soft kick, brushed eighths where her feet land
    b=new()
    for i in range(8):
        for k in range(4): add(b,kick(.72 if k%2==0 else .5,True),(i*4+k)*B,.85)
        for k in range(8): add(b,shaker(.75 if k%2 else .5),(i*4+k*.5)*B-.03,.5,.3 if k%2 else -.3)
        add(b,hat(.4,24),(i*4+3.5)*B,.5,.2)
    return verb(b,'plate',.10)
def drums2():
    b=new()
    for i in range(8):
        for k,v in ((0,1),(1,.0),(1.5,.55),(2,.9),(3.5 if i%2 else 2.75,.5)):
            if v: add(b,kick(v),(i*4+k)*B,.9)
        for k in (1,3): add(b,snare(.8),(i*4+k)*B,.62)
        for k in range(16): add(b,hat((.62,.22,.42,.26)[k%4]*(1+.1*rng.standard_normal()),55 if k%8!=6 else 15),(i*4+k*.25)*B,.42,.35*(-1)**k)
        if i in(3,7):
            for k in range(4): add(b,tom((50,47,45,43)[k],.5+.1*k),(i*4+3+k*.25)*B,.5,-.5+.3*k)
    return verb(b,'plate',.16)
def drums3(): # the last kilometre: taikos under everything
    b=new()
    for i in range(8):
        for t,m,v in ((0,38,1),(.75,38,.5),(1.5,43,.7),(2,38,.85),(2.75,38,.5),(3,43,.75),(3.5,45,.7),(3.75,45,.55)): add(b,tom(m,v),(i*4+t)*B,.8,.35*np.sin(t*4))
        for k in range(4): add(b,hat(.8,13),(i*4+k+.5)*B,.36)
        if i%4==0: add(b,crash(.8),i*BAR,.62)
        if i%4==3: add(b,swell(BAR*.9),(i+1)*BAR-BAR*.9,.8)
    return verb(b,'hall',.22)
def padB():
    b=new()
    for i,(r,c) in enumerate(CB):
        for j,m in enumerate(c): add(b,string(m,BAR*.98,.62,.28,.7,5),i*BAR-.06,.62); add(b,pad(m,BAR,2100,5),i*BAR-.2,.2)
        add(b,string(r,BAR*.98,.75,.2,.6,4),i*BAR-.05,.6)
    return pump(verb(cfilt(b,90,'high'),'hall',.5),.28)
def arpB():
    b=new(); pat=[0,2,4,3,2,4,3,1]
    for i,(r,c) in enumerate(CB):
        for k in range(16): m=c[pat[(k+i)%8]]+(12 if k%2 else 0); add(b,pluck(m,.5+.26*(k%4==0),.75),(i*4+k*.25)*B,.44,.6*np.sin(k*1.9+i*.7))
        for k in (0,6,10): add(b,glass(c[(k//2)%5]+12,.4),(i*4+k*.25)*B,.34,.5*np.cos(k))
    return verb(delay(b,.75,.45,.34,5200),'plate',.32)
def bassB():
    b=new()
    for i,(r,c) in enumerate(CB):
        rr=r-12 if r>40 else r
        for k in range(8): add(b,bass(rr+(12 if k in(3,7) else 0),.44*B,.95 if k%2==0 else .72),(i*4+k*.5)*B,.8)
    return pump(b,.35)
def leadB():
    b=new()
    for t,d,m in MB: add(b,string(m,d*B*1.0,.95,.07,.32,7),t*B-.02,.78); add(b,string(m-12,d*B*1.0,.8,.08,.32,5),t*B-.02,.55); add(b,glass(m,.55),t*B,.4,.1); add(b,felt(m,.8),t*B,.3)
    return verb(b,'hall',.52)
def choirB():
    b=new()
    for i,(r,c) in enumerate(CB):
        for m in (c[1],c[2],c[3],c[4]): add(b,choir(m,BAR*.97,.8,.3,.8),i*BAR-.08,.62)
        add(b,choir(c[0]-(12 if c[0]>58 else 0),BAR*.97,.8,.3,.8,6),i*BAR-.08,.5)
    for t,d,m in MB:
        if d>=1.5: add(b,choir(m,d*B,.6,.12,.5,6),t*B-.04,.45)
    return verb(b,'huge',.5)
def tunnel(): # under the harbour: a held breath
    b=new()
    for i in range(8):
        for m,g in ((26,.7),(38,.34),(45,.16)): add(b,pad(m,BAR,240,5,1.3,1.6),i*BAR-.3,g)
        add(b,kick(.62,True),i*BAR,.8); add(b,kick(.42,True),i*BAR+.27,.8)
        n=int(BAR*SR*1.2); w=bq(rng.standard_normal((2,n)),(90,420),'band')*np.sin(np.linspace(0,np.pi,n))**2; add(b,w,i*BAR,.16)
        if i%2: add(b,glass((62,66,57,69)[i//2],.35,4),i*BAR+(2.5+.5*(i%3))*B,.22,(-1)**(i//2)*.6)
    return verb(b,'huge',.8)
def finale(): # one-shot, starts on the tape
    L=int(31*SR); b=np.zeros((2,L+SR*8)); C=[(38,[57,62,66,69,74]),(43,[55,59,62,67,74]),(45,[57,61,64,69,76]),(47,[59,62,66,71,78]),(43,[55,59,62,67,79]),(45,[57,61,64,69,76]),(38,[57,62,66,74,78])]
    add(b,crash(1.2,6),.0,.8); add(b,boom(1),0,.85); add(b,tom(38,1),0,.9)
    for i,(r,c) in enumerate(C):
        d=BAR if i<6 else BAR*2.2; t=i*BAR
        for m in c: add(b,string(m,d,.75,.05 if i==0 else .2,1.2,6),t,.62); add(b,choir(m,d,.8,.06 if i==0 else .3,1.4,6),t,.55 if i<5 else .4); add(b,pad(m,d,2000,5,.2,2),t,.14)
        add(b,bass(r-12 if r>40 else r,d*.98,.9),t,.7); add(b,string(r,d,.7,.1,1.0,4),t,.55)
        if i<5:
            for k,v in ((0,1),(1.5,.6),(2,.8),(3,.7),(3.5,.75)): add(b,tom(38 if k<3 else 43,v),t+k*B,.62*(1-i*.1))
            for k in range(4): add(b,hat(.7,12),t+(k+.5)*B,.3)
        for k in range(16 if i<6 else 8): add(b,pluck(c[(0,2,4,3,2,4,3,1)[k%8]]+12*(k%2),.5*(1 if i<6 else 1-k/9),.8),t+k*.25*B,.34,.6*np.sin(k*1.9))
    add(b,crash(.9),2*BAR,.5); add(b,crash(.8),4*BAR,.45)
    for t,d,m in [(0,2,86),(2,1,85),(3,1,81),(4,3,83),(7,1,81),(8,1.5,81),(9.5,.5,83),(10,2,85),(12,3,86),(15,1,83),(16,1.5,81),(17.5,.5,83),(18,2,86),(20,2,85),(22,2,81),(24,6,86)]:
        add(b,string(m,d*B,.9,.06,.5,7),t*B,.62*(1 if t<20 else .7)); add(b,glass(m,.6),t*B,.42); add(b,felt(m,.8),t*B,.34)
    for t,m in ((28,66),(29,69),(30,71),(32,74),(34,78),(36,81)): add(b,felt(m,.55,6),t*B,.6); 
    add(b,felt(38,.6,7),28*B,.5); add(b,felt(50,.5,7),28*B,.4)
    b=verb(np.concatenate([b,np.zeros((2,SR*6))],1),'hall',.5)[:,:L]; b*=np.minimum(1,(L-np.arange(L))/(SR*5))**1.3; return b
def hits(): # burst out of the tunnel
    L=int(7*SR); b=np.zeros((2,L)); add(b,crash(1.2,6),0,.8); add(b,boom(1),0,.8)
    for m in (50,57,62,66,69,74,78): add(b,string(m,2.6,.7,.03,2.6,6),0,.5); add(b,choir(m,2.6,.8,.05,2.8,6),0,.42)
    return verb(np.concatenate([b,np.zeros((2,SR*3))],1),'huge',.4)[:,:L]*np.minimum(1,(L-np.arange(L))/(SR*2.))
def riser(): # last seconds of the tunnel; ends on the burst
    L=int(6*SR); b=np.zeros((2,L)); add(b,swell(6,300,11000,2.2),0,.9); n=L; t=np.arange(n)/SR; u=t/6
    for k,m in enumerate((38,45,50,57)): x=saw(f(m+12*u**2.2+.06*k),n,k*.3); add(b,bq(x,900)*u**2,0,.12,(-1)**k*.6)
    for k in range(18): add(b,tom(38,.15+.045*k),6-B*4+k*B*4/18,.5)
    b*=np.minimum(1,(n-np.arange(n))/600); return verb(b,'plate',.2)
LV=dict(padA=-22,arpA=-24,pianoA=-23,bassA=-21,drums1=-24,drums2=-21,drums3=-21,padB=-21,arpB=-24,bassB=-21,leadB=-21,choirB=-22,tunnel=-21,finale=-15.5,hits=-15,riser=-17)
def main(name):
    x=globals()[name](); x=x-x.mean(1,keepdims=True); rms=np.sqrt((x**2).mean()); g=10**(LV[name]/20)/rms; pk=np.abs(x).max()*g
    if pk>.89: x=np.tanh(x*g/.89*.98)*.89; 
    else: x=x*g
    if name not in('finale','hits','riser'): p=int(.35*SR); x=np.concatenate([x[:,-p:],x,x[:,:p*2]],1)
    wavfile.write(f'{OUT}/{name}.wav',SR,(x.T*32767).astype(np.int16)); print(name,x.shape[1]/SR,'peak %.2f'%np.abs(x).max(),'pk0 %.2f'%pk,flush=True)
if __name__=='__main__': [main(n) for n in sys.argv[2:]]
