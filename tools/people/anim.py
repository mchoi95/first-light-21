"""Motion-captured running (CMU Graphics Lab, BVH conversion by B. Hahne) -> looping
in-place gait cycles on the two Rocketbox skeletons, with every planted foot locked to the ground.
usage: anim.py <bvh dir> <raw avatar dir> <out dir>"""
import sys,os,json,numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.signal import savgol_filter as sg
S=2.54/100/.45;NF=32
BV,RAW,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True)
# clip, first frame, frames in one cycle (found by scanning for the best closing steady stride)
CL=[('02_03',52,97),('16_36',36,93),('16_35',32,97),('104_06',208,99),('35_17',32,89),('35_18',24,95),('104_04',4,97),('09_02',4,89),('35_23',20,89)]
B=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
PAR=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
SRC=['Hips','LowerBack','Spine','Spine1','Neck1','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
AIM={7:8,8:9,11:12,12:13,14:15,15:16,18:19,19:20}
def rx(ax,a):
    c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=np.ones_like(a)
    m={'X':[i,o,o,o,c,-s,o,s,c],'Y':[c,o,s,o,i,o,-s,o,c],'Z':[c,-s,o,s,c,o,o,o,i]}[ax];return np.stack(m,-1).reshape(a.shape+(3,3))
def bvh(f):
    L=open(f).read().split('\n');J=[];st=[];i=0
    while not L[i].startswith('MOTION'):
        w=L[i].split();i+=1
        if not w: continue
        if w[0] in('ROOT','JOINT'): J.append(dict(n=w[1],p=st[-1] if st else -1,c=[]));cur=len(J)-1
        elif w[0]=='End': J.append(dict(n=J[st[-1]]['n']+'_end',p=st[-1],c=[]));cur=len(J)-1
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET': J[st[-1]]['o']=np.array(w[1:4],float)*S
        elif w[0]=='CHANNELS': J[st[-1]]['c']=w[2:]
    n=int(L[i+1].split()[1]);dt=float(L[i+2].split()[2]);D=np.array([l.split() for l in L[i+3:i+3+n]],float);k=0
    R=np.zeros((n,len(J),3,3));P=np.zeros((n,len(J),3))
    for j,b in enumerate(J):
        q=np.tile(np.eye(3),(n,1,1));t=np.tile(b['o'],(n,1))
        for c in b['c']:
            v=D[:,k];k+=1
            if 'pos' in c: t[:,'XYZ'.index(c[0])]+=v*S
            else: q=q@rx(c[0],np.radians(v))
        R[:,j]=q if b['p']<0 else R[:,b['p']]@q;P[:,j]=t if b['p']<0 else P[:,b['p']]+(R[:,b['p']]@t[:,:,None])[:,:,0]
    ix=[[b['n'] for b in J].index(s) for s in SRC];return P[:,ix],R[:,ix],1/dt
def swing(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c)
    return np.eye(3) if s<1e-6 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
def fk(D,root,J):
    P=np.zeros((len(D),22,3));P[:,0]=root
    for b in range(1,22): P[:,b]=P[:,PAR[b]]+np.einsum('nij,j->ni',D[:,PAR[b]],J[b]-J[PAR[b]])
    return P
def skel(n,parts):
    j=json.load(open(f'{RAW}/{n}.mid/j.json'));W={x['name']:np.array(x['world']).reshape(4,4).T for x in j['nodes']}
    return np.array([W['Bip01 '+b][:3,3] for b in B])
HEAD={'02_03':7,'16_36':3,'16_35':8,'104_06':2,'35_17':5,'35_18':10,'104_04':1,'09_02':4,'35_23':6} # degrees of downward gaze (varied by hand)
SK=dict(M=skel('Sports_Male_04',0),F=skel('Sports_Female_01',0))
# sole points in the rest pose (heel, ball, toe tip): the shoes are built to stand on y=0
def sole(J,s):
    a,t=J[16+4*s],J[17+4*s];return dict(heel=np.array([a[0],0,a[2]-.062]),ball=np.array([t[0],0,t[2]+.01]),tip=np.array([t[0]+(t[0]-a[0])*.35,.012,t[2]+.075]))
def smooth(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def run(g,c):
    name,a,ln=c;J=SK[g];P,R,fps=bvh(f'{BV}/{name}.bvh');T0P,T0R=P[0],R[0];P,R=P[1:],R[1:]
    d=P[a+ln,0]-P[a,0];yaw=np.arctan2(d[0],d[2]);C=rx('Y',np.array(-yaw));P=P@C.T;R=C@R
    # heading is removed from the capture's T-pose too: it faces +Z already
    legS=np.linalg.norm(T0P[14]-T0P[15])+np.linalg.norm(T0P[15]-T0P[16]);legT=np.linalg.norm(J[14]-J[15])+np.linalg.norm(J[15]-J[16]);k=legT/legS
    A=[np.eye(3)]*22
    for b,ch in AIM.items(): A[b]=swing(J[ch]-J[b],T0P[ch]-T0P[b])
    for b in(16,20):
        u=J[b+1]-J[b];v=T0P[b+1]-T0P[b];A[b]=swing(np.array([u[0],0,u[2]]),np.array([v[0],0,v[2]]));A[b+1]=A[b]
    for b in(9,13): A[b]=A[b-1]
    A=np.array(A);D=np.einsum('nbij,bkj,bkl->nbil',R,T0R,A)
    # look at the road ahead: take out each recording's average head tilt and turn, keep its movement
    seg=slice(a,a+ln);m=Ro.from_matrix(D[seg,5]).mean();fw=m.as_matrix()@np.array([0,0,1.]);want=Ro.from_euler('YX',[0,HEAD.get(name,4)],degrees=True);fix=want*m.inv()
    half=Ro.from_rotvec(fix.as_rotvec()*.5).as_matrix();D[:,5]=fix.as_matrix()@D[:,5];D[:,4]=half@D[:,4]
    t=a+np.linspace(0,ln,NF+1);q=[Slerp(np.arange(len(D)),Ro.from_matrix(D[:,b]))(t) for b in range(22)]
    ip=lambda x:np.stack([np.interp(t,np.arange(len(x)),x[:,i]) for i in range(3)],1)
    pel=ip(P[:,0]);per=ln/fps;stride=(pel[-1,2]-pel[0,2])*k;v=stride/per
    ramp=np.linspace(0,1,NF+1)
    # close the loop: spread the small end/start difference over the whole cycle
    Dn=np.zeros((NF+1,22,3,3))
    for b in range(22):
        e=(q[b][0]*q[b][-1].inv()).as_rotvec();Dn[:,b]=(Ro.from_rotvec(e*(ramp[:,None]-.5))*q[b]).as_matrix()
    gap=max(np.degrees(np.linalg.norm((q[b][0]*q[b][-1].inv()).as_rotvec())) for b in range(22))
    root=np.zeros((NF+1,3));y=pel[:,1]-(pel[-1,1]-pel[0,1])*(ramp-.5);root[:,1]=J[0,1]+(y-T0P[0,1])*k
    x=pel[:,0]-(pel[-1,0]-pel[0,0])*ramp;root[:,0]=(x-x.mean())*k;z=pel[:,2]-pel[0,2]-(pel[-1,2]-pel[0,2])*ramp;root[:,2]=(z-z.mean())*k
    # stance from the capture itself: ball of the foot (nearly) still in the world and low
    st=[]
    for s in(0,1):
        toe=P[:,17+4*s];w=np.linalg.norm(np.gradient(sg(toe,9,2,axis=0),axis=0),axis=1)*fps;w=np.interp(t,np.arange(len(w)),w);h=np.interp(t,np.arange(len(toe)),toe[:,1])
        on=(w<.42*v/k)&(h<h.min()+.05);on=on[:-1]
        best=(0,0);i=0
        ex=np.r_[on,on]
        while i<2*NF:
            if ex[i]:
                j=i
                while j<2*NF and ex[j]: j+=1
                if j-i>best[1]: best=(i,j-i)
                i=j
            else: i+=1
        st.append((best[0]%NF,min(best[1],NF-4)-1))
    D=Dn[:NF];root=root[:NF];tt=np.arange(NF)
    # legs: lock the ball of the planted foot to the moving ground, keep every sole out of the ground
    P2=fk(D,root,J);tg=[];core=[]
    for s in(0,1):
        f=16+4*s;so=sole(J,s);s0,n=st[s]
        rel=(tt-s0+NF/2)%NF-NF/2 # frames relative to touch-down, wrapped
        rel=np.where((tt-s0)%NF<=n+3,(tt-s0)%NF,(tt-s0)%NF-NF)
        W=np.where(rel<0,smooth(1+rel/4),np.where(rel>n-1,smooth(1-(rel-n+1)/3.),1.));core.append((rel>=0)&(rel<=n-2))
        flat=np.zeros((NF,3,3))
        for i in range(NF):
            fw=D[i,f+1]@np.array([0,0,1.]);ya=np.arctan2(fw[0],fw[2]);flat[i]=rx('Y',np.array(ya))
        fy=Ro.from_matrix(flat[(s0+np.arange(n))%NF]).mean().as_matrix() # one yaw for the whole contact
        for i in range(NF):
            r=Slerp([0,1],Ro.from_matrix([D[i,f+1],fy]))(W[i]);D[i,f+1]=r.as_matrix()
        # foot: take out yaw/roll twist while planted, keep the pitch that rolls heel -> toe
        for i in range(NF):
            fw=D[i,f]@np.array([0,0,1.]);p=np.arctan2(fw[1],fw@(fy@np.array([0,0,1.])))
            if rel[i]>=0 and rel[i]<n: p=min(p,.35)
            r=Slerp([0,1],Ro.from_matrix([D[i,f],fy@rx('X',np.array(-p))]))(W[i]);D[i,f]=r.as_matrix()
        P2=fk(D,root,J);an=P2[:,f];ball=an+np.einsum('nij,j->ni',D[:,f],J[f+1]-J[f])
        mid=[(s0+i)%NF for i in range(int(n*.25),max(int(n*.75),int(n*.25)+1))];rm=np.array([rel[i] for i in mid])
        x0=ball[mid,0].mean();z0=(ball[mid,2]+rm*stride/NF).mean()
        want=an.copy()
        for i in range(NF):
            b=np.array([x0,0,z0-rel[i]*stride/NF]);off=D[i,f]@(J[f+1]-J[f]);w=an[i].copy();w[[0,2]]=(b-off)[[0,2]]
            lo=min((D[i,f]@(so['heel']-J[f]))[1],(D[i,f]@(J[f+1]-J[f])+D[i,f+1]@(so['ball']-J[f+1]))[1],(D[i,f]@(J[f+1]-J[f])+D[i,f+1]@(so['tip']-J[f+1]))[1])
            w[1]=-lo;want[i]=an[i]*(1-W[i])+w*W[i];want[i,1]=max(want[i,1],-lo+(1-W[i])*.004)
        tg.append(want)
    # pelvis height so that the planted legs can reach
    L1,L2=np.linalg.norm(J[15]-J[14]),np.linalg.norm(J[16]-J[15]);drop=0
    def over(dy):
        q=root.copy();q[:,1]-=dy;H=fk(D,q,J);return max((np.linalg.norm(tg[s]-H[:,14+4*s],axis=1))[core[s]].max() for s in(0,1))
    while over(drop)>(L1+L2)*.9965 and drop<.09: drop+=.002
    root[:,1]-=drop;H=fk(D,root,J)
    for s in(0,1):
        h=14+4*s
        for i in range(NF):
            O=H[i,h];K=O+D[i,h]@(J[h+1]-J[h]);E=K+D[i,h+1]@(J[h+2]-J[h+1]);G=tg[s][i];dv=G-O;L=min(np.linalg.norm(dv),(L1+L2)*.9985);u=dv/np.linalg.norm(dv)
            ca=(L1*L1+L*L-L2*L2)/(2*L1*L);pole=(K-O)-((K-O)@u)*u;pole/=np.linalg.norm(pole);K2=O+u*L1*ca+pole*L1*np.sqrt(max(0,1-ca*ca));E2=O+u*L
            D[i,h]=swing(K-O,K2-O)@D[i,h];D[i,h+1]=swing(D[i,h+1]@(J[h+2]-J[h+1]),E2-K2)@D[i,h+1]
    P3=fk(D,root,J)
    # check: how far does a planted ball of the foot move over the ground?
    slip=[]
    for s in(0,1):
        s0,n=st[s];ix=(s0+np.arange(n))%NF;ix=ix[[P3[i,17+4*s,1]<J[17,1]+.015 for i in ix]];b=P3[ix,17+4*s];g0=b[:,2]+((ix-s0)%NF)*stride/NF;st[s]=(s0,len(ix));slip.append((np.ptp(g0)*100,np.ptp(b[:,0])*100))
    low=min((P3[:,16+4*s]+np.einsum('nij,j->ni',D[:,16+4*s],sole(J,s)['heel']-J[16+4*s]))[:,1].min() for s in(0,1))
    print(g,name,'stride %.2f natural %.2f m/s cad %.0f stance L%d R%d /32 closing %.1f° drop %.1fcm slip(cm) %s heel low %.3f bob %.3f'%(stride,v,120/per,st[0][1],st[1][1],gap,drop*100,' '.join('%.2f/%.2f'%x for x in slip),low,np.ptp(root[:,1])),flush=True)
    return dict(name=name,stride=stride,v=v,strike=[s[0]/NF for s in st],stance=[s[1]/NF for s in st]),np.stack([Ro.from_matrix(D[:,b]).as_quat() for b in range(22)],1),root
meta=dict(frames=NF,bones=B,parent=PAR,clips={},joints={})
for g in 'MF':
    qs,rs,m=[],[],[]
    for c in CL:
        a,b,r=run(g,c);m.append(a);qs.append(b);rs.append(r)
    q=np.array(qs);q*=np.where(q[...,3:]<0,-1,1);np.savez(f'{OUT}/{g}.npz',q=q,root=np.array(rs),J=SK[g])
    (np.round(q*32767).astype('<i2')).tofile(f'{OUT}/{g}.q.bin');np.array(rs,'<f4').tofile(f'{OUT}/{g}.r.bin')
    meta['clips'][g]=m;meta['joints'][g]=SK[g].round(5).tolist()
def palm(n):
    j=json.load(open(f'{RAW}/{n}.mid/j.json'));W={x['name']:np.array(x['world']).reshape(4,4).T[:3,3] for x in j['nodes']};h=W['Bip01 L Hand'];v=np.cross(W['Bip01 L Finger1']-h,W['Bip01 L Finger4']-h);return (v/np.linalg.norm(v)).round(4).tolist()
meta['palm']=dict(M=palm('Sports_Male_04'),F=palm('Sports_Female_01'))
json.dump(meta,open(f'{OUT}/anim.json','w'),separators=(',',':'))
