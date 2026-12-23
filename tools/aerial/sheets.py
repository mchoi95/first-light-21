"""Official sheet zips -> raw meshes. sheets.py index.json course.json bridge.json fine_dir base_dir
fine: detailed tiles along the course (and the bridge flight); base: one coarse level for every sheet around it."""
import sys,json,os,time,io,math,numpy as np,concurrent.futures as cf;os.environ.setdefault('LANDSD_KEY','x')
from zipr import *; from conv import parse; from tiles import loc; from PIL import Image
IDX,CO,BR,DF,DB=sys.argv[1:6];U=json.load(open(IDX));c=json.load(open(CO));b=json.load(open(BR));S=np.arange(len(c['x']))*4.;k=(S<11560)|(S>13960)
Q=np.r_[np.c_[c['x'],c['y']][k][::5],];Q2=np.c_[b['x'],b['y']][150::6]
def dd(lo,hi,q): return np.sqrt((np.maximum(0,np.maximum(lo[:2]-q,q-hi[:2]))**2).sum(1)).min()
def dist(lo,hi): return min(dd(lo,hi,Q),dd(lo,hi,Q2)+25)
def lvl(d): return 3 if d<95 else 2 if d<430 else 0      # quadtree depth: 38 m, 76 m, 150 m pieces
FINE=560;EX=[tuple(map(float,q.split(','))) for q in os.environ.get('EXTRA','').split(';') if q]   # EXTRA='x,y,radius;...' adds views the course looks towards
def seen(lo,hi): return any(np.hypot(max(0,lo[0]-x,x-hi[0]),max(0,lo[1]-y,y-hi[1]))<r for x,y,r in EX)
t0=time.time();jf=[];jb=[]
def sheet(u):
    near,name,bb,url=u; bd=dist(np.array(bb[:2]),np.array(bb[2:]));
    if bd>1500 or EX and not seen(bb[:2],bb[2:]): return
    z=Zip(url,name);F=[];B=[]
    fs=sorted(n for n in z.D if n.count('/')==1 and n.endswith('tileset.json'))
    if not fs and 'tileset.json' in z.D:      # a few sheets come from another supplier: 150 m tiles, one file per texture size (L15 = 512 px ... L17 = 2048 px), split in two from L18
        for n in json.loads(z.get('tileset.json'))['root']['children']:
            u=os.path.normpath(n['content']['uri'])[:-5];T=np.eye(4);p=loc(np.array(n['boundingVolume']['sphere'][:3]));D=dist(p-76,p+76)
            if D<1500: B.append((u+'_L15_00.b3dm',T,D))
            if D<430: F.extend((q,T,D,3) for q in sorted(z.D) if q.startswith(u+'_L18_') and q.endswith('.b3dm')) if D<95 else F.append((u+'_L17_0000.b3dm',T,D,2))
        return z,F,B
    for f in fs:
        base=f.rsplit('/',1)[0]+'/';j=json.loads(z.get(f));R=j['root'];T=np.array(R.get('transform',np.eye(4).ravel())).reshape(4,4).T
        lab='OSGBLab' in j['asset'].get('generatetool','')
        def box(n):
            v=n['boundingVolume'];s=v.get('sphere') or v['box'][:3]+[float(np.linalg.norm(v['box'][3:]))];p=loc((T@np.r_[s[:3],1])[:3]);return p,s[3]
        def go(n,d):
            uri=os.path.normpath((n.get('content') or {}).get('uri') or (n.get('content') or {}).get('url') or '');uri=None if uri=='.' else uri;kids=n.get('children',[])
            if uri:
                p,r=box(n);half=[r*.7,r*.7,r];D=dist(p-half,p+half)
                if EX:
                    if d>=2 or not kids:
                        if D>=430 and seen(p-half,p+half): F.append((base+uri,T,D,2))
                        return
                    for q in kids: go(q,d+1)
                    return
                if d==(2 if lab else 0): B.append((base+uri,T,D))
                if D>FINE and d>=(2 if lab else 0): return
                if d>=lvl(D)+(2 if lab else 0)+(1 if lab and lvl(D)==3 else 0) or not kids: F.append((base+uri,T,D,d));return
                for q in kids: go(q,d+1)
            else:
                for q in kids: go(q,d)
        go(R,0)
    return z,F,B
with cf.ThreadPoolExecutor(10) as ex: SH=[s for s in ex.map(sheet,U) if s]
nf=sum(len(s[1]) for s in SH);by=sum(s[0].D[x[0]][1] for s in SH for x in {q[0]:q for q in s[1]+s[2]}.values());print(len(SH),'sheets',nf,'fine nodes',sum(len(s[2]) for s in SH),'base; to fetch',round(by/1e9,2),'GB',round(time.time()-t0),'s',flush=True)
for d in(DF,DB): os.makedirs(d,exist_ok=True)
import hashlib
def job(a):
    z,nm,T,D,out,lev=a;r=[];h=hashlib.md5(nm.encode()).hexdigest()[:10]
    if os.path.exists(f'{out}/{h}.j'): return json.load(open(f'{out}/{h}.j'))
    P0=parse(z.get(nm),T,True)
    for i,(P,uv,I,im) in enumerate(P0):
        if not im or len(I)<3: continue
        f=f'{h}_{i}';o=P.mean(0);open(f'{out}/{f}.bin','wb').write((P-o).astype('<f4').tobytes()+uv.astype('<f4').tobytes()+I.astype('<u4').tobytes());open(f'{out}/{f}.'+('ktx2' if 'ktx2' in im[1] else 'jpg'),'wb').write(im[0]);lo,hi=P.min(0),P.max(0);r.append(dict(f=f,nv=len(P),ni=len(I),o=o.tolist(),err=[20,14,7,3.5,2][min(lev,4)],lev=lev,d=float(dist(lo,hi)),tex=True,lo=lo.tolist(),hi=hi.tolist(),sheet=z.name))
    json.dump(r,open(f'{out}/{h}.j','w'));return r
J=[(z,n,T,D,DF,l) for z,F,B in SH for n,T,D,l in F]+[(z,n,T,D,DB,0) for z,F,B in SH for n,T,D in B];M={DF:[],DB:[]};n=0;t0=time.time()
with cf.ThreadPoolExecutor(10) as ex:
    for a,r in zip(J,ex.map(job,J)):
        M[a[4]]+=r;n+=1
        if n%250==0: print(n,'/',len(J),round(time.time()-t0),'s',flush=True)
for d in(DF,DB): json.dump(M[d],open(d+'/m.json','w'));print(d,len(M[d]),'meshes',round(sum(m['ni'] for m in M[d])/3e6,2),'M tris')
json.dump([ [s[0].name,[u[2] for u in U if u[1]==s[0].name][0]] for s in SH],open(DB+'/sheets.json','w'));print('DONE')
