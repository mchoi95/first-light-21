"""Choose tiles around a line: finer close to it, coarser far away. pick.py line.json outdir"""
import sys;from conv import *
L=json.load(open(sys.argv[1]));OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True);Q=np.stack([L['x'],L['y']],1)[::15]
def dist(lo,hi): return np.sqrt((np.maximum(0,np.maximum(lo[:2]-Q,Q-hi[:2]))**2).sum(1)).min()
def thr(lo,hi): d=dist(lo,hi); return 2.2 if d<12 else 4 if d<260 else 12 if d<1300 else 24 if d<2600 else 48 if d<4600 else 110 if d<8000 else 230
t=time.time();N=walk(lambda lo,hi,e:dist(lo,hi)<13000,minerr=thr);S=[x for x in N if x['kids']==0 or x['err']<=thr(np.array(x['lo']),np.array(x['hi']))];print(len(N),len(S),round(time.time()-t,1),'s',flush=True)
M=[]
def job(kx):
    k,x=kx;r=[]
    for j,(P,uv,I,im) in enumerate(parse(get(x['uri']),x['T'])):
        f=f'{k}_{j}';o=P.mean(0);open(f'{OUT}/{f}.bin','wb').write((P-o).astype('<f4').tobytes()+uv.astype('<f4').tobytes()+I.astype('<u4').tobytes())
        if im: open(f'{OUT}/{f}.ktx2','wb').write(im[0])
        r.append(dict(f=f,nv=len(P),ni=len(I),o=o.tolist(),err=x['err'],d=float(dist(np.array(x['lo']),np.array(x['hi']))),tex=bool(im),lo=P.min(0).tolist(),hi=P.max(0).tolist()))
    return r
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(job,enumerate(S)): M+=r
json.dump(M,open(OUT+'/m.json','w'));print(len(M),'meshes',sum(m['ni'] for m in M)//3,'tris',round(time.time()-t,1),'s')
