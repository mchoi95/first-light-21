"""Spectators: whole Rocketbox adults in their own clothes, moved by the library's cheering, clapping and waving clips.
usage: fans.py <raw avatar dir> <kit dir> <clip npz dir> <clips dir> <people.json>"""
import sys,os,json,itertools,numpy as np
from PIL import Image
sys.argv=[sys.argv[0]]+sys.argv[1:];RAW,KIT,NPZ,OUT,PJ=sys.argv[1:6]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import kit as K
from scipy.ndimage import distance_transform_edt as edt
from scipy.spatial.transform import Rotation as Ro,Slerp
K.FIST=0;NF=96;B=K.B;PAR=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
FANS=dict(a1='Female_Adult_05',a2='Female_Adult_12',a3='Female_Adult_14',b1='Male_Adult_06',b2='Male_Adult_10',b3='Male_Adult_17')
CLIPS=['cheer_01','cheer_02','cheer_03','cheer_05','claphands_01','claphands_02','wave_01','wave_02']
def body(name,src):
    col=np.zeros((2048,1024,4),'f4');nor=np.zeros((2048,1024,3),'f4');nor[...]=[.5,.5,1];V,N,U,Bn,W,I=[],[],[],[],[],[];off=0
    rs=lambda a,w:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((w,1024),Image.LANCZOS)).astype('f4')/255
    for p in K.load(src):
        k=p['kind'];c=p['img']['col'];n=p['img'].get('nor')
        if k=='body': o=(0,0,1024);c=np.dstack([c[...,:3],np.ones(c.shape[:2],'f4')])
        elif k=='head': o=(1024,0,700);c=np.dstack([c[...,:3],np.ones(c.shape[:2],'f4')])
        else: o=(1024,704,320)
        col[o[0]:o[0]+1024,o[1]:o[1]+o[2]]=rs(c,o[2])
        if n is not None: nor[o[0]:o[0]+1024,o[1]:o[1]+o[2]]=rs(n,o[2])
        V.append(p['V']);N.append(p['N']);U.append(p['U']%1.0*[o[2]/1024,.5]+[o[1]/1024,o[0]/2048]);Bn.append(p['B']);W.append(p['W']);I.append(p['I']+off);off+=len(p['V'])
    V,N,U,Bn,W,I=map(np.concatenate,(V,N,U,Bn,W,I));nb=np.zeros((len(V),4),'u1');nw=np.zeros((len(V),4),'f4')
    for a in range(len(V)):
        t={}
        for q,w in zip(Bn[a],W[a]): t[q]=t.get(q,0)+w
        for j,(q,w) in enumerate(sorted(t.items(),key=lambda x:-x[1])[:4]): nb[a,j]=q;nw[a,j]=w
    nw/=nw.sum(1,keepdims=True);d=f'{KIT}/{name}';os.makedirs(d,exist_ok=True)
    for k,a in dict(V=V.astype('<f4'),N=N.astype('<f4'),U=U.astype('<f4'),B=nb,W=nw.astype('<f4'),I=I.astype('<u4'),P=np.full(len(V),4,'u1')).items(): np.ascontiguousarray(a).tofile(f'{d}/{k}.bin')
    im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'));im(col).save(d+'/col.png');im(nor).resize((512,1024),Image.LANCZOS).save(d+'/nor.png');Image.new('RGB',(512,1024)).save(d+'/msk.png');print(name,src,len(V),len(I),flush=True)
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def cube():
    for p in itertools.permutations(range(3)):
        for s in itertools.product((1,-1),repeat=3):
            m=np.zeros((3,3))
            for i in range(3): m[i,p[i]]=s[i]
            if np.linalg.det(m)>0: yield m
def ang(R): return np.degrees(np.arccos(np.clip((np.trace(R,axis1=-2,axis2=-1)-1)/2,-1,1)))
def clips(g,src,J):
    W={x['name']:np.array(x['world']).reshape(4,4).T[:3,:3] for x in json.load(open(f'{RAW}/{src}.mid/j.json'))['nodes']};un=lambda m:m/np.linalg.norm(m,axis=-2,keepdims=True);bn=['Bip01 '+b for b in B];R0=np.array([un(W[b if b in W else 'Bip01']) for b in bn]);out=[]
    for c in CLIPS:
        z=np.load(f'{NPZ}/{g}_{c}.npz');nm=[str(x) for x in z['names']];ix=[nm.index(b) for b in bn];M=z['M'][:,ix];R=un(C@M[:,:,:3,:3]);P=M[:,:,:3,3]@C.T
        best=min(((ang((R[:,q]@k@R0[q].transpose(0,2,1))[::7]).mean(),i) for i,k in enumerate(cube()) for q in[[0,2,3,5,14,15,18,19]]),key=lambda t:t[0]);k=list(cube())[best[1]];D=R@k@R0.transpose(0,2,1)
        # face +z whatever way the clip looks
        yaw=np.arctan2(*(D[:,3]@np.array([0,0,1.])).mean(0)[[0,2]]);Y=Ro.from_euler('y',-yaw).as_matrix();D=Y@D;P=P@Y.T
        # best closing window of 2.4 to 5 seconds that has some life in it
        n=len(D);f=(D[:,[3,7,8,11,12]]@np.array([1.,.3,.2])).reshape(n,-1);bb=None
        for a in range(5,n-60,2):
            for L in range(72,min(150,n-a-9),3):
                e=np.linalg.norm(f[a:a+8:3]-f[a+L:a+L+8:3],axis=1).mean()-.35*min(f[a:a+L].std(0).mean(),.35)
                if bb is None or e<bb[0]: bb=(e,a,L)
        if bb is None: bb=(9,0,n-9)
        e,a,L=bb;t=a+np.arange(NF)*L/NF;q=[]
        for b in range(22):
            S=Slerp(np.arange(n),Ro.from_matrix(D[:,b]));r=S(np.clip(t,0,n-1));w=np.clip((np.arange(NF)-(NF-14))/14,0,1);w=w*w*(3-2*w);pr=S(np.clip(t-L,0,n-1));q.append((r*Ro.from_rotvec((r.inv()*pr).as_rotvec()*w[:,None])).as_quat())
        q=np.stack(q,1);pel=np.stack([np.interp(t,np.arange(n),P[:,0,i]) for i in range(3)],1);pb=np.stack([np.interp(t-L,np.arange(n),P[:,0,i]) for i in range(3)],1);pel=pel*(1-w[:,None])+pb*w[:,None];pel[:,[0,2]]-=pel[:,[0,2]].mean(0)
        Dq=Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(NF,22,3,3);H=np.zeros((NF,22,3));H[:,0]=pel
        for b in range(1,22): H[:,b]=H[:,PAR[b]]+np.einsum('nij,j->ni',Dq[:,PAR[b]],J[b]-J[PAR[b]])
        lo=np.minimum(H[:,17,1],H[:,21,1]).min()-J[17,1];pel[:,1]-=lo
        print(g,c,'fit %.1f°'%best[0],'yaw %.0f'%np.degrees(yaw),'window',a,L,'close %.2f'%e,'lift %.3f'%lo,'hand top %.2f'%(H[:,[9,13],1].max()-lo),flush=True);out.append((dict(name=c,dur=round(L/30,3)),q,pel))
    return out
if __name__=='__main__':
    if len(sys.argv)<7:
        for n,s in FANS.items(): body(n,s)
    J=json.load(open(PJ))['anim']['joints'];meta=dict(clips={},frames=NF,joints={})
    for s,g,src in(('A','F','Female_Adult_05'),('B','M','Male_Adult_06')):
        o=clips(g.lower(),src,np.array(J[g]));meta['clips'][s]=[x[0] for x in o];meta['joints'][s]=J[g];q=np.array([x[1] for x in o]);q*=np.where(q[...,3:]<0,-1,1);open(f'{OUT}/{s}.bin','wb').write((np.round(q*32767).astype('<i2')).tobytes()+np.array([x[2] for x in o],'<f4').tobytes())
    json.dump(meta,open(f'{OUT}/fans.json','w'),separators=(',',':'))
