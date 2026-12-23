"""Clear the traffic: anything standing on the race carriageway in the survey (cars, buses, their shadows of geometry) is pressed
flat to the road, so the clean road surface can lie on top. flat.py raw_dir line.json bridge.json  (rewrites raw_dir in place, once)"""
import sys,json,os,numpy as np;from scipy.spatial import cKDTree;from concurrent.futures import ThreadPoolExecutor as TP
D,LN,BR=sys.argv[1:4];HW=[[0,8.5],[2180,7.5],[2576,7],[3148,6.4],[5150,5.6],[11000,5.6],[11400,5.2],[14060,5.2],[16000,5],[17568,6.4],[18492,5.6],[19300,6.4],[20112,8],[20844,6],[20960,5.2],[21110,5.2]]
def dense(j,off,hw,skip=()):
    x,y,z=(np.array(j[k],float) for k in 'xyz');s=np.arange(len(x))*4.;t=np.stack([np.gradient(x),np.gradient(y)],1);t/=np.hypot(*t.T)[:,None]+1e-9;x=x-t[:,1]*off;y=y+t[:,0]*off;q=np.arange(0,s[-1],1.);w=np.interp(q,s,hw(s));k=np.ones(len(q),bool)
    for a,b in skip:k&=~((q>a)&(q<b))
    return np.c_[np.interp(q,s,x),np.interp(q,s,y),np.interp(q,s,z),w][k]
h=np.array(HW);A=dense(json.load(open(LN)),0,lambda s:np.interp(s,h[:,0],h[:,1]),[(11488,14044)]);B=dense(json.load(open(BR)),-1.6,lambda s:np.full(len(s),5.3));C=np.r_[A,B];K=cKDTree(C[:,:2]);M=json.load(open(D+'/m.json'));n=0
if os.path.exists(D+'/flat.done'): sys.exit('already done')
def job(m):
    if m['d']>30: return 0
    p=f"{D}/{m['f']}.bin";b=bytearray(open(p,'rb').read());P=np.frombuffer(b,'<f4',m['nv']*3).reshape(-1,3);W=P+np.array(m['o']);d,i=K.query(W[:,:2],k=6,distance_upper_bound=14);r=np.zeros(len(W),bool);Z=np.zeros(len(W))
    # several legs can pass near one another at different heights: use the one whose road this point stands on
    for j in range(6):
        ok=np.isfinite(d[:,j]);c=C[np.where(ok,i[:,j],0)];z=W[:,2]-c[:,2];g=ok&(d[:,j]<c[:,3]+.9)&(z>-1.6)&(z<5.4)&~r;r|=g;Z[g]=c[g,2]-.12
    if not r.any(): return 0
    P[r,2]=(Z[r]-m['o'][2]).astype('f4');open(p,'wb').write(b);return int(r.sum())
with TP(4) as ex: n=sum(ex.map(job,M))
open(D+'/flat.done','w').write('1');print('points pressed flat',n)
