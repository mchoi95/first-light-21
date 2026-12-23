"""Helper grids from the raw meshes: top.bin (how tall things are, lifts the camera) and lamps.bin (street lamps on real roads).
grids.py out_dir raw_dir..."""
import sys,json,struct,os,pickle,numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
OUT=sys.argv[1];D=sys.argv[2:];X0,Y0,NX,NY=-7600,-5000,13400,11400
def job(a):
    d,m=a;b=open(f"{d}/{m['f']}.bin",'rb').read(m['nv']*12);P=np.frombuffer(b,'<f4').reshape(-1,3)+np.array(m['o']);return P,m['err']
def points(ds,maxerr): # vertices plus triangle centres, enough at these scales
    J=[(d,m) for d in ds for m in json.load(open(d+'/m.json')) if m['err']<maxerr];
    def g(a):
        d,m=a;b=open(f"{d}/{m['f']}.bin",'rb').read();P=np.frombuffer(b,'<f4',m['nv']*3).reshape(-1,3).astype(float)+np.array(m['o']);I=np.frombuffer(b,'<u4',m['ni'],m['nv']*20).reshape(-1,3);T=P[I];return np.concatenate([P,T.mean(1),(T[:,0]+T[:,1])/2,(T[:,1]+T[:,2])/2,(T[:,2]+T[:,0])/2]).astype('f4')
    with TP(4) as ex: return np.concatenate(list(ex.map(g,J)))
def grid(P,c,f,init):
    nx,ny=NX//c,NY//c;i=((P[:,0]-X0)/c).astype(int);j=((P[:,1]-Y0)/c).astype(int);k=(i>=0)&(j>=0)&(i<nx)&(j<ny);G=np.full(nx*ny,init,'f4');f.at(G,j[k]*nx+i[k],P[k,2]);return G.reshape(ny,nx)
P=points(D,60);print(len(P),'points');T=grid(P,25,np.maximum,0.);ny,nx=T.shape;from scipy.ndimage import maximum_filter;T=maximum_filter(T,3)
open(OUT+'/top.bin','wb').write(struct.pack('<5i',X0,Y0,25,nx,ny)+np.clip(np.ceil(T/2.5)+1,0,255).astype('u1').tobytes())
hi=grid(P,8,np.maximum,-99.);lo=grid(P,8,np.minimum,999.)
from scipy.ndimage import minimum_filter
lo=minimum_filter(lo,5);hi2=maximum_filter(np.where(hi<-50,-99,hi),3)
S=pickle.load(open(os.environ.get('SEGS','segs.pkl'),'rb'));L=[];seen=set()
for v in S:
    if v['cls'] not in('motorway','trunk','primary','secondary') or 'tunnel' in str(v.get('flags')): continue
    p=np.array(v['xy']);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if s[-1]<20: continue
    big=v['cls'] in('motorway','trunk');
    for q in np.arange(14,s[-1],34.):
        x,y=np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1]);i,j=int((x-X0)//8),int((y-Y0)//8);c=(int(x//19),int(y//19))
        if c in seen or not(0<=i<lo.shape[1] and 0<=j<lo.shape[0]): continue
        seen.add(c);g=lo[j,i] if lo[j,i]<900 else 5.;h=hi[j,i] if hi[j,i]>-50 else g
        z=h if big and h-g>4 and h<95 else g
        if z<2.6: continue
        L.append((x,z+9.,-y))
np.array(L,'<f4').tofile(OUT+'/lamps.bin');print('lamps',len(L),'top',T.max(),nx,ny)
