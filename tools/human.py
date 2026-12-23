"""Builds the runner (no face detail), low-poly crowd versions and baked animation clips. Everything is original geometry."""
import numpy as np,math,json,gzip
from skimage.measure import marching_cubes
import fast_simplification as fs
OUT='public/'
# --- skeleton, metres, z-forward, y-up, x = her left(+)
J=dict(pelvis=(0,.90,0),spine=(0,1.02,.0),chest=(0,1.17,0),neck=(0,1.385,-.005),
 uaL=(.150,1.335,-.005),faL=(.172,1.075,-.005),uaR=(-.150,1.335,-.005),faR=(-.172,1.075,-.005),
 thL=(.082,.875,0),shL=(.088,.475,.005),ftL=(.088,.085,-.012),thR=(-.082,.875,0),shR=(-.088,.475,.005),ftR=(-.088,.085,-.012),h1=(0,1.575,-.095),h2=(0,1.50,-.165))
B=list(J); PAR=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',uaL='chest',faL='uaL',uaR='chest',faR='uaR',thL='pelvis',shL='thL',ftL='shL',thR='pelvis',shR='thR',ftR='shR',h1='neck',h2='h1')
JP=np.array([J[b] for b in B])
# round cones: bone, a, ra, b, rb, squash(x,z)
C=[('pelvis',(0.045,.90,-.012),.098,(-.045,.90,-.012),.098),('pelvis',(.05,.875,-.035),.088,(-.05,.875,-.035),.088),
 ('spine',(0,.98,.0),.093,(0,1.09,.004),.090),('chest',(.035,1.17,.004),.098,(-.035,1.17,.004),.098),('chest',(.062,1.265,.0),.086,(-.062,1.265,.0),.086),('chest',(.04,1.215,.055),.052,(-.04,1.215,.055),.052),
 ('chest',(.10,1.345,-.012),.052,(-.10,1.345,-.012),.052),('neck',(0,1.36,-.012),.047,(0,1.46,.0),.043),
 ('neck',(0,1.545,.005),.086,(0,1.575,-.012),.090),('neck',(0,1.49,.032),.055,(0,1.52,.03),.066),
 ('uaL',(.150,1.335,-.005),.047,(.172,1.08,-.005),.034),('faL',(.172,1.075,-.005),.034,(.182,.865,.006),.024),('faL',(.183,.835,.008),.027,(.184,.785,.018),.022),
 ('uaR',(-.150,1.335,-.005),.047,(-.172,1.08,-.005),.034),('faR',(-.172,1.075,-.005),.034,(-.182,.865,.006),.024),('faR',(-.183,.835,.008),.027,(-.184,.785,.018),.022),
 ('thL',(.084,.86,-.005),.088,(.088,.49,.006),.052),('shL',(.088,.475,.004),.050,(.088,.12,-.012),.031),('shL',(.088,.37,-.028),.047,(.088,.27,-.022),.036),
 ('thR',(-.084,.86,-.005),.088,(-.088,.49,.006),.052),('shR',(-.088,.475,.004),.050,(-.088,.12,-.012),.031),('shR',(-.088,.37,-.028),.047,(-.088,.27,-.022),.036),
 ('ftL',(.088,.052,-.038),.040,(.088,.040,.100),.032),('ftL',(.088,.034,.05),.040,(.088,.034,.112),.033),
 ('ftR',(-.088,.052,-.038),.040,(-.088,.040,.100),.032),('ftR',(-.088,.034,.05),.040,(-.088,.034,.112),.033),
 ('h1',(0,1.59,-.088),.046,(0,1.525,-.142),.056),('h2',(0,1.515,-.150),.056,(0,1.325,-.178),.018)]
def rc(P,a,ra,b,rb):
    a,b=np.array(a),np.array(b); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def field(P):
    d=None
    groups=[[c for c in C if c[0][:2] in g] for g in(('pe','sp','ch','ne','ua','fa'),('th','sh','ft'),('h1','h2'))]
    legs=[]
    for sd in 'LR':
        e=None
        for c in C:
            if c[0] in('th'+sd,'sh'+sd,'ft'+sd): x=rc(P,*c[1:]); e=x if e is None else smin(e,x,.028)
        legs.append(e)
    t=None
    for c in C:
        if c[0] in('pelvis','spine','chest','neck'): x=rc(P,*c[1:]); t=x if t is None else smin(t,x,.045)
    for sd in 'LR':
        e=None
        for c in C:
            if c[0] in('ua'+sd,'fa'+sd): x=rc(P,*c[1:]); e=x if e is None else smin(e,x,.02)
        t=smin(t,e,.028)
    lg=np.minimum(*legs); t=smin(t,lg,.035)
    h=smin(rc(P,*C[-2][1:]),rc(P,*C[-1][1:]),.02); t=smin(t,h,.012)
    return t
g=.0125; xs=np.arange(-.30,.301,g); ys=np.arange(-.03,1.72,g); zs=np.arange(-.26,.22,g)
P=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1); D=field(P)
v,f,_,_=marching_cubes(D,0,spacing=(g,g,g)); v+=np.array([xs[0],ys[0],zs[0]])
def normals(v):
    e=.004; n=np.stack([field(v+np.eye(3)[i]*e)-field(v-np.eye(3)[i]*e) for i in range(3)],-1); return n/np.linalg.norm(n,axis=1,keepdims=True)
def skin(v):
    ds=np.full((len(v),len(B)),9.)
    for c in C: i=B.index(c[0]); ds[:,i]=np.minimum(ds[:,i],np.maximum(rc(v,*c[1:]),-.02)+.02)
    # keep left/right limbs from grabbing each other
    for i,b in enumerate(B):
        if b[-1]=='L' and b!='pelvis': ds[v[:,0]<-.012,i]=9
        if b[-1]=='R': ds[v[:,0]>.012,i]=9
    w=1/(ds+1e-3)**5; w[ds>5]=0; o=np.argsort(-w,1)[:,:2]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); return o,ww
def region(v,o):
    r=np.zeros(len(v),int); b=np.array(B)[o[:,0]]; x,y,z=v.T              # 0 skin 1 top 2 shorts 3 shoe 4 hair 5 sock
    tors=np.isin(b,['pelvis','spine','chest'])
    r[tors&(y>1.0)&(y<1.385-.9*np.clip(np.abs(np.abs(x)-.075)-.035,0,1))]=1; r[tors&(y>=1.345)&(np.abs(np.abs(x)-.075)>.03)]=0
    r[tors&(y<=1.0)]=2; r[np.isin(b,['thL','thR'])&(y>.70)]=2
    r[np.isin(b,['ftL','ftR'])]=3; r[np.isin(b,['shL','shR'])&(y<.125)]=5
    r[np.isin(b,['h1','h2'])]=4; hd=(b=='neck')&(y>1.47); r[hd&((z<.045-(y-1.55)*.0)&(y>1.505)|(y>1.60))]=4
    return r
def make(n,name):
    vv,ff=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=n,agg=4)
    nn=normals(vv); a=vv[ff[:,1]]-vv[ff[:,0]];b=vv[ff[:,2]]-vv[ff[:,0]]; s=(np.cross(a,b)*nn[ff].sum(1)).sum(1); ff[s<0]=ff[s<0][:,[0,2,1]]
    o,w=skin(vv); r=region(vv,o); print(name,len(vv),len(ff),np.bincount(r)); return vv,nn,o,w,r,ff
hi=make(6400,'hi'); lo=make(620,'lo'); xl=make(230,'xl')
# --- animation -------------------------------------------------------------
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
from scipy.interpolate import CubicSpline
def cyc(k,v): return CubicSpline(np.r_[k,1],np.r_[v,v[0]],bc_type='periodic')
rad=math.radians
hip=cyc([0,.12,.24,.34,.42,.55,.68,.80,.91],[30,20,4,-14,-17,6,35,49,42]); knee=cyc([0,.10,.22,.33,.42,.54,.64,.76,.87,.95],[13,36,30,14,30,82,106,86,40,15]); ank=cyc([0,.12,.25,.34,.42,.6,.8,.93],[4,16,12,-20,-24,-6,4,6])
def fk(rot,root):
    M={}
    for i,b in enumerate(B):
        p=PAR[b]; R=rot.get(b,np.eye(3))
        if p is None: M[b]=(R,root)
        else: Rp,tp=M[p]; M[b]=(Rp@R,tp+Rp@(JP[i]-JP[B.index(p)]))
    return M
def runpose(t,amp=1):
    r={}; tl,tr=t%1,(t+.5)%1; s=math.sin(2*math.pi*(t+.03))
    r['pelvis']=Rx(rad(7))@Ry(rad(7)*math.cos(2*math.pi*(t-.02)))@Rz(rad(3.2)*math.sin(2*math.pi*(t-.02)))
    r['spine']=Ry(-rad(7)*math.cos(2*math.pi*(t-.02))); r['chest']=Rx(rad(2))@Ry(-rad(10)*math.cos(2*math.pi*(t-.02))); r['neck']=Rx(rad(-7))@Ry(rad(9)*math.cos(2*math.pi*(t-.02)))
    for sd,q in(('L',tl),('R',tr)):
        r['th'+sd]=Rx(-rad(float(hip(q))+7)); r['sh'+sd]=Rx(rad(float(knee(q)))); r['ft'+sd]=Rx(-rad(float(ank(q))))
        a=-math.cos(2*math.pi*(q-.03)); sg=1 if sd=='L' else -1    # arm opposes its own leg
        r['ua'+sd]=Rx(-rad(-14+36*a))@Rz(sg*rad(10)); r['fa'+sd]=Ry(-sg*rad(20))@Rx(-rad(98+13*a))
    lag=math.sin(4*math.pi*(t-.16)); r['h1']=Rx(rad(16+12*lag))@Rz(rad(9)*math.sin(2*math.pi*(t-.1))); r['h2']=Rx(rad(10+16*math.sin(4*math.pi*(t-.24))))@Rz(rad(13)*math.sin(2*math.pi*(t-.18)))
    y=.90-.012+.026*math.cos(4*math.pi*(t-.41)); return r,np.array([0,y,0])
def footmin(M):
    m=9
    for sd in 'LR':
        R,t=M['ft'+sd]
        for p in((0,-.082,-.075),(0,-.083,.145)): m=min(m,(t+R@np.array(p))[1])
    return m
def clip(fn,n):
    fr=[]
    for k in range(n):
        r,root=fn(k/n); fr.append(fk(r,root))
    return fr
N=32
def run(t): return runpose(t)
RF=clip(run,N); mins=np.array([footmin(m) for m in RF]); 
# put the stance foot on the ground, keep a short flight phase
from scipy.ndimage import gaussian_filter1d
ph=np.arange(N)/N; st=np.array([((p%.5)<.33) for p in ph]); off=np.where(st,-mins,np.nan); idx=np.arange(N*3); o3=np.tile(off,3); ok=~np.isnan(o3); off=np.interp(idx,idx[ok],o3[ok])+0; fly=np.array([max(0,math.sin(math.pi*((p%.5)-.33)/.17))*.022 if (p%.5)>=.33 else 0 for p in ph]); off=gaussian_filter1d(off,1.0,mode='wrap')[N:2*N]+fly
RF=[{b:(R,t+np.array([0,o,0])) for b,(R,t) in m.items()} for m,o in zip(RF,off)]
print('foot min after',np.round([footmin(m) for m in RF],3))
def cheer(t):
    r={}; b=abs(math.sin(2*math.pi*t)); k=math.sin(4*math.pi*t)
    r['pelvis']=Rz(.04*k); r['chest']=Rx(-.08)
    for sd,sg in(('L',1),('R',-1)):
        r['th'+sd]=Rx(-.35*(1-b))@Rz(sg*.06); r['sh'+sd]=Rx(.6*(1-b)); r['ft'+sd]=Rx(-.25*(1-b)); r['ua'+sd]=Rz(sg*(2.55+.28*math.sin(4*math.pi*t+sg)))@Rx(-.2); r['fa'+sd]=Rz(sg*(.35+.3*math.sin(4*math.pi*t+1+sg)))
    return r,np.array([0,.865+.10*b,0])
def clap(t):
    r={}; k=.5+.5*math.cos(8*math.pi*t); r['pelvis']=Rz(.05*math.sin(2*math.pi*t)); r['neck']=Ry(.12*math.sin(2*math.pi*t))
    for sd,sg in(('L',1),('R',-1)): r['ua'+sd]=Rx(-.75)@Rz(sg*.12); r['fa'+sd]=Ry(-sg*(.15+.75*k))@Rx(-1.35); r['th'+sd]=Rz(sg*.05)
    return r,np.array([0,.898,0])
def phone(t):
    r={}; w=math.sin(2*math.pi*t); r['pelvis']=Rz(.03*w); r['uaL']=Rx(-1.5)@Rz(-.25); r['faL']=Rx(-.9); r['uaR']=Rz(-(2.4+.35*w)); r['faR']=Rz(-(.3+.4*math.sin(4*math.pi*t))); r['thL']=Rz(.05); r['thR']=Rz(-.05)
    return r,np.array([0,.897,0])
clips=[RF,clip(cheer,N),clip(clap,N),clip(phone,N)]
A=np.zeros((len(clips)*N,len(B)*3,4),np.float32)
for c,cl in enumerate(clips):
    for k,M in enumerate(cl):
        for i,b in enumerate(B):
            R,t=M[b]; A[c*N+k,i*3:i*3+3,:3]=R; A[c*N+k,i*3:i*3+3,3]=t-R@JP[i]
sec={};blob=bytearray()
def put(n,a):
    while len(blob)%4: blob.append(0)
    sec[n]=[len(blob),a.size,str(a.dtype)]; blob.extend(a.tobytes())
for nm,(vv,nn,o,w,r,ff) in(('hi',hi),('lo',lo),('xl',xl)):
    put(nm+'p',np.round(vv*8000).astype('<i2')); put(nm+'n',np.round(nn*127).astype('i1')); put(nm+'s',np.c_[o,np.round(w[:,0]*255),r].astype('u1')); put(nm+'f',ff.astype('<u2'))
put('anim',A.astype('<f4'))
import base64
open(OUT+'human.bin.gz','wb').write(gzip.compress(bytes(blob),9,mtime=0)); json.dump(dict(sec=sec,frames=N,clips=len(clips),bones=len(B)),open(OUT+'human.json','w'))
import os; print('gz',os.path.getsize(OUT+'human.bin.gz'))
