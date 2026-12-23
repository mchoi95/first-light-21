import os
"""Line for a stretch of road: smooth centre line, offset to one lane, heights from the surveyed model. line.py tiles_dir out.json"""
import sys;from deck import *
V=pickle.load(open(os.environ.get('SEGS','segs.pkl'),'rb'));f=lambda a,b:next(np.array(q['xy']) for q in V if np.abs(q['xy'][0]-np.array(a)).max()<2 and np.abs(q['xy'][-1]-np.array(b)).max()<2)
A=f((-2144,3068),(-3143,2314));B=f((-3143,2314),(-4819,3311));W=[np.array(q['xy']) for q in V if np.hypot(*(np.array(q['xy'][0])-B[-1]))<3 and 'motorway' in q['cls'] and len(q['xy'])>1];print('beyond',[(w[0].round(),w[-1].round(),len(w)) for w in W])
P=np.concatenate([A,B[1:]]+([max(W,key=len)[1:]] if W else []));s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];q=np.arange(0,s[-1],4.);Q=np.stack([np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])],1)
from scipy.ndimage import gaussian_filter1d as G,median_filter
Q=np.stack([G(Q[:,0],6,mode='nearest'),G(Q[:,1],6,mode='nearest')],1);t=np.gradient(Q,axis=0);t/=np.hypot(*t.T)[:,None];n=np.stack([-t[:,1],t[:,0]],1)
T=tris(*(Q.min(0)-30),*(Q.max(0)+30),13)
from scipy.spatial import cKDTree
KQ=cKDTree(Q);ce=T[:,:,:2].mean(1);rad=np.sqrt(((T[:,:,:2]-ce[:,None])**2).sum(2)).max(1);dd,_=KQ.query(ce);T=T[dd<rad+7];T=T[T[:,:,2].max(1)<135];print('tris near line',len(T),flush=True);ce=T[:,:,:2].mean(1);rad=np.sqrt(((T[:,:,:2]-ce[:,None])**2).sum(2)).max(1);big=rad>12;KT=cKDTree(ce[~big]);small=np.nonzero(~big)[0];bigi=np.nonzero(big)[0]
def surf(off):
    R=Q+n*off;H=[heights(T[np.r_[small[k],bigi]],[p])[0] for k,p in zip(KT.query_ball_point(R,12.5),R)];z=np.full(len(Q),np.nan)
    for i,h in enumerate(H):
        if len(h): z[i]=h[-1]
    return z
Zs=np.array([surf(o) for o in(-4,-2,0,2,4)]);z=np.nanmedian(Zs,0);bad=np.isnan(z);z[bad]=np.interp(np.nonzero(bad)[0],np.nonzero(~bad)[0],z[~bad]);z=median_filter(z,31,mode='nearest');z=G(z,5,mode='nearest')
r=Zs-z;print('len',s[-1],'z range',z.min().round(1),z.max().round(1),'height above water over the span',(z[(Q[:,0]<-3930)&(Q[:,0]>-4600)].min()-2.2).round(1),'residual p50/p95',np.nanpercentile(abs(r),[50,95]).round(2),'missing',int(bad.sum()))
json.dump(dict(step=4,x=Q[:,0].round(2).tolist(),y=Q[:,1].round(2).tolist(),z=z.round(2).tolist()),open(sys.argv[2],'w'))
