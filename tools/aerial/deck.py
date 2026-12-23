import os
"""Bonus line: from the U-turn over Stonecutters Bridge. Heights are read off the surveyed 3D model, so the line sits on the deck."""
import json,sys,numpy as np,pickle
D=sys.argv[1];M=json.load(open(D+'/m.json'))
def tris(x0,y0,x1,y1,maxerr=5):
    o=[]
    for m in M:
        if m['hi'][0]<x0 or m['lo'][0]>x1 or m['hi'][1]<y0 or m['lo'][1]>y1 or m['err']>maxerr: continue
        b=open(f"{D}/{m['f']}.bin",'rb').read();P=np.frombuffer(b,'<f4',m['nv']*3).reshape(-1,3)+np.array(m['o']);I=np.frombuffer(b,'<u4',m['ni'],m['nv']*20).reshape(-1,3);o.append(P[I])
    return np.concatenate(o)
def heights(T,Q):
    """all surface heights under each point"""
    a,b,c=T[:,0],T[:,1],T[:,2];out=[]
    lo=T.min(1)[:,:2];hi=T.max(1)[:,:2]
    for q in Q:
        k=np.nonzero((lo[:,0]<=q[0])&(hi[:,0]>=q[0])&(lo[:,1]<=q[1])&(hi[:,1]>=q[1]))[0];A,B,C=a[k],b[k],c[k];d=(B[:,1]-C[:,1])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,1]-C[:,1]);d=np.where(abs(d)<1e-9,1e-9,d);u=((B[:,1]-C[:,1])*(q[0]-C[:,0])+(C[:,0]-B[:,0])*(q[1]-C[:,1]))/d;v=((C[:,1]-A[:,1])*(q[0]-C[:,0])+(A[:,0]-C[:,0])*(q[1]-C[:,1]))/d;w=1-u-v;g=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6);out.append(np.sort((u*A[:,2]+v*B[:,2]+w*C[:,2])[g]))
    return out
if __name__=='__main__':
    T=tris(-5200,1700,-3000,3700); w=tris(-4400,2300,-4100,2600);z=w[:,:,2].ravel();h,e=np.histogram(z,np.arange(-6,12,.25));print('sea level mode',e[h.argmax()],'n',h.max(),dict(zip(np.round(e[:-1],2)[h>50],h[h>50])))
    V=pickle.load(open(os.environ.get('SEGS','segs.pkl'),'rb'));L=[np.array(q['xy']) for q in V if '昂船洲大橋' in (q.get('name')or'')]
    for P in L:
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];q=np.arange(0,s[-1],60);Q=np.stack([np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])],1);H=heights(T,Q);print([(round(a[0]),round(a[1]),[round(float(x),1) for x in hh]) for a,hh in zip(Q,H)])
    # lateral profile across the main span
    C=np.array([-4263.,2861.]);u=np.array([-752,627.])/np.hypot(752,627);n=np.array([-u[1],u[0]])
    for a in(-300,0,300): bb=np.arange(-34,35,2);H=heights(T,[C+u*a+n*b for b in bb]);print(a,[(int(b),round(float(h[-1]),1) if len(h) else None) for b,h in zip(bb,H)])
    # towers: centroid of everything above 200 m
    t=T[T[:,:,2].min(1)>150].reshape(-1,3);r=(t[:,:2]-C);al=r@u;bl=r@n
    for sgn in(-1,1): k=al*sgn>0;print('tower along',al[k].mean().round(1),'across',bl[k].mean().round(1),'top',t[k,2].max().round(1),'w150',np.ptp(al[k]).round(1))
