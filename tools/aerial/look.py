import sys;from conv import *
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);C=np.array([-4263.,2861.]);u=np.array([-752,627.])/np.hypot(752,627);n=np.array([-u[1],u[0]])
def dist(lo,hi):
    # distance from the box to the bridge segment (sampled)
    q=C+np.outer(np.linspace(-800,800,33),u); return np.sqrt((np.maximum(0,np.maximum(lo[:2]-q,q-hi[:2]))**2).sum(1)).min()
def thr(lo,hi): d=dist(lo,hi); return 1.2 if d<60 else 4 if d<700 else 12 if d<2200 else 24 if d<5000 else 60
t=time.time();N=walk(lambda lo,hi,e:dist(lo,hi)<9000,minerr=thr);S=[x for x in N if x['kids']==0 or x['err']<=thr(np.array(x['lo']),np.array(x['hi']))];print(len(N),len(S),round(time.time()-t,1),'s')
M=[];tot=0
def job(kx):
    k,x=kx; b=get(x['uri']); r=[]
    for j,(P,uv,I,im) in enumerate(parse(b,x['T'])):
        f=f'{k}_{j}'; o=P.mean(0); open(f'{OUT}/{f}.bin','wb').write((P-o).astype('<f4').tobytes()+uv.astype('<f4').tobytes()+I.astype('<u4').tobytes())
        if im: open(f'{OUT}/{f}.ktx2','wb').write(im[0])
        r.append(dict(f=f,nv=len(P),ni=len(I),o=o.tolist(),err=x['err'],tex=bool(im),lo=P.min(0).tolist(),hi=P.max(0).tolist()))
    return r,len(b)
with cf.ThreadPoolExecutor(12) as ex:
    for r,l in ex.map(job,enumerate(S)): M+=r;tot+=l
json.dump(M,open(OUT+'/m.json','w'));print(len(M),'meshes',tot/1e6,'MB raw',sum(m['ni'] for m in M)//3,'tris',round(time.time()-t,1),'s')
print('max z near bridge',max(m['hi'][2] for m in M if m['err']<4),'min z',np.median([m['lo'][2] for m in M]))
b=open(f'{OUT}/0_0.ktx2','rb').read();print('ktx2 fmt,size,levels,scheme',struct.unpack('<9I',b[12:48]))
