"""Put the whole course on the surveyed road. line2.py fine_dir course.json out.json
At every 4 m the survey may show several surfaces (road, flyover above it, trees, buses). A shortest-path search picks the
one smooth surface that also agrees with the organiser's own heights; gaps under bridges are carried across."""
import sys,json,os,numpy as np;from scipy.ndimage import gaussian_filter1d as G;from scipy.spatial import cKDTree
from deck import tris,heights
c=json.load(open(sys.argv[2]));x,y,ze=(np.array(c[k],float) for k in 'xyz');N=len(x);S=np.arange(N)*4.;Q=np.stack([x,y],1);t=np.gradient(Q,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;n=np.stack([-t[:,1],t[:,0]],1);T0,T1=11742,13736;prior=ze+1.4
# between the Rumsey Street flyover and Lung Wo Road the printed profile sits ~8 m above the surveyed street: trust the street
prior=np.where((S>15840)&(S<17600),np.interp(S,[15840,15960,17520,17600],[np.interp(15840,S,prior),6.,6.,np.interp(17600,S,prior)]),prior)
prior=np.where((S>5030)&(S<5850),np.interp(S,[5030,5564,5734,5850],[5.2,5,14.,17.]),prior)  # up the slip road, not onto the viaduct beside it
# down to the real tunnel mouths and back up, as surveyed
for a,b in (([11478,11586,11634,11690,11746],[5.6,3.4,1.1,-1.6,-4.5]),([13730,13778,13818,13858,13918],[-3.2,-1,.9,3,5.5])): prior=np.where((S>=a[0])&(S<=a[-1]),np.interp(S,a,b),prior)
tun=(S>T0-8)&(S<T1+8);T=tris(Q.min(0)[0]-30,Q.min(0)[1]-30,Q.max(0)[0]+30,Q.max(0)[1]+30,13);ce=T[:,:,:2].mean(1);rad=np.sqrt(((T[:,:,:2]-ce[:,None])**2).sum(2)).max(1);KQ=cKDTree(Q[~tun]);d,_=KQ.query(ce);T=T[d<rad+7];ce=ce[d<rad+7];rad=rad[d<rad+7];print(len(T),'tris near the course',flush=True)
big=rad>12;KT=cKDTree(ce[~big]);small=np.nonzero(~big)[0];bigi=np.nonzero(big)[0];OFF=(-4.5,-3,-1.5,0,1.5,3,4.5);H=[]
import pickle
if os.environ.get('REUSE'): H=pickle.load(open(sys.argv[3]+'.pkl','rb'))['H'];OFF=()
for o in OFF:
    R=Q+n*o;H.append([heights(T[np.r_[small[k],bigi]],[p])[0] if not tu else np.zeros(0) for k,p,tu in zip(KT.query_ball_point(R,12.5),R,tun)])
cand=[]
for i in range(N):
    v=np.sort(np.concatenate([h[i] for h in H]));v=v[(v>prior[i]-9)&(v<prior[i]+14)];g=[]
    while len(v): # cluster
        k=v<v[0]+.7;g.append((np.median(v[k]),k.sum()));v=v[~k]
    cand.append([(z,0.55*(7-min(7,m))) for z,m in g]+[(prior[i],9.)])
C=np.zeros(1);back=[];Z=[np.array([a for a,_ in cand[0]])];C=np.array([w for _,w in cand[0]])+.35*abs(Z[0]-prior[0])
for i in range(1,N):
    z=np.array([a for a,_ in cand[i]]);w=np.array([b for _,b in cand[i]])+.35*abs(z-prior[i]);dz=abs(z[:,None]-Z[-1][None]);tr=C[None]+6*np.minimum(dz,8)+30*np.maximum(0,dz-.45);b=tr.argmin(1);C=tr[np.arange(len(z)),b]+w;C-=C.min();back.append(b);Z.append(z)
k=C.argmin();p=[k]
for b in back[::-1]: k=b[k];p.append(k)
p=p[::-1];z=np.array([Z[i][p[i]] for i in range(N)]);gap=np.array([p[i]==len(Z[i])-1 for i in range(N)]);z[gap&~tun]=np.nan
i0,i1=int((T0-8)//4),int((T1+8)//4)+1
# tunnel: organiser depth inside, bent to meet the surveyed road at both mouths
ok=~np.isnan(z)&~tun;z=np.where(ok,z,np.nan);a=np.nonzero(ok&(S<T0))[0][-1];b=np.nonzero(ok&(S>T1))[0][0];u=(S-S[a])/(S[b]-S[a]);m=(np.arange(N)>a)&(np.arange(N)<b);org=ze+1.4;da,db=z[a]-org[a],z[b]-org[b];f=lambda q:np.exp(-(q/420.)**2);z[m]=org[m]+da*f(S[m]-S[a])+db*f(S[b]-S[m])
z[(S>6870)&(S<7045)]=np.nan  # one step between neighbouring decks
# over Gloucester Road on the Marsh Road flyover: read off the survey by hand, its deck is patchy there
F=([19786,19802,19818,19832,19848,19864,19880,19896,19912,19928,19944,19960,19980,20000,20020,20040],[3.5,3.6,4.3,5.5,7.3,9.0,10.4,11.3,11.6,11.3,10.4,8.8,6.8,5.2,4.0,3.5]);k=(S>=F[0][0])&(S<=F[0][-1]);z[k]=np.interp(S[k],*F)
bad=np.isnan(z);z[bad]=np.interp(S[bad],S[~bad],z[~bad]);med=np.array([np.median(z[max(0,i-5):i+6]) for i in range(N)]);z=G(med,4,mode='nearest')
r=np.array([np.min(abs(np.concatenate([h[i] for h in H])-z[i])) if not tun[i] and any(len(h[i]) for h in H) else np.nan for i in range(N)]);print('carried across gaps',int((bad&~tun).sum()),'of',N,'| line to nearest surveyed surface p50/p95/max',np.nanpercentile(r,[50,95,100]).round(2),'| vs organiser p50/p95',np.percentile(abs(z-prior)[~tun],[50,95]).round(1),'max grade %',round(100*abs(np.gradient(z,4.)).max(),1))
import pickle;pickle.dump(dict(H=H,z=z,prior=prior,cand=cand),open(sys.argv[3]+'.pkl','wb'))
for s in range(0,21098,500): i=s//4;print(s,round(z[i],1),'org',round(prior[i],1),end=' | ')
json.dump(dict(step=4,x=x.round(2).tolist(),y=y.round(2).tolist(),z=z.round(2).tolist()),open(sys.argv[3],'w'))
w=np.nonzero(r>1.)[0]*4;print('\nfar from a surface at',w[:60])
