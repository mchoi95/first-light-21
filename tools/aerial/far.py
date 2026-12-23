"""Backdrop = official sheets near the course + the coarse territory-wide mesh further out, with the overlap cut away.
far.py index.json sheets_base_dir coarse_dir out_dir"""
import sys,json,os,numpy as np;from scipy.spatial import cKDTree
IDX,DB,DC,O=sys.argv[1:5];os.makedirs(O,exist_ok=True);mb=json.load(open(DB+'/m.json'));mc=json.load(open(DC+'/m.json'));used={m['sheet'] for m in mb};U=np.array([u[2] for u in json.load(open(IDX)) if u[1] in used],float);print(len(used),'sheets in use')
out=[]
for m in mb:
    for e in('.bin','.jpg','.ktx2'):
        if os.path.exists(f"{DB}/{m['f']}{e}") and not os.path.exists(f"{O}/{m['f']}{e}"): os.symlink(os.path.abspath(f"{DB}/{m['f']}{e}"),f"{O}/{m['f']}{e}")
    out.append(m)
cut=0
for m in mc:
    if not m['tex']: continue
    b=open(f"{DC}/{m['f']}.bin",'rb').read();nv=m['nv'];P=np.frombuffer(b,'<f4',nv*3).reshape(-1,3);I=np.frombuffer(b,'<u4',m['ni'],nv*20).reshape(-1,3);C=P[I].mean(1)[:,:2]+np.array(m['o'][:2]);k=np.ones(len(I),bool)
    lo,hi=np.array(m['lo'][:2]),np.array(m['hi'][:2])
    for u in U[(U[:,0]<hi[0])&(U[:,2]>lo[0])&(U[:,1]<hi[1])&(U[:,3]>lo[1])]: k&=~((C[:,0]>u[0])&(C[:,0]<u[2])&(C[:,1]>u[1])&(C[:,1]<u[3]))
    cut+=(~k).sum();I=I[k]
    if len(I)<3: continue
    f='x'+m['f'];open(f'{O}/{f}.bin','wb').write(b[:nv*20]+I.tobytes());W=P[I.ravel()]+np.array(m['o']);n=dict(m,f=f,ni=int(I.size),lo=W.min(0).tolist(),hi=W.max(0).tolist());e='.ktx2' if os.path.exists(f"{DC}/{m['f']}.ktx2") else '.jpg'
    if not os.path.exists(f'{O}/{f}{e}'): os.symlink(os.path.abspath(f"{DC}/{m['f']}{e}"),f'{O}/{f}{e}')
    out.append(n)
json.dump(out,open(O+'/m.json','w'));print(len(out),'meshes; triangles cut',int(cut))
