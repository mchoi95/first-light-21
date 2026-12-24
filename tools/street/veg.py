# Where trees stand beside the road, read from the survey's colours and heights, so that the melted photo trees can be swapped for proper ones
# in the same places. veg.py colours.npy heights.npy line.json out.bin
import numpy as np,json,sys,struct
from scipy.ndimage import uniform_filter,binary_closing,binary_opening,binary_dilation,minimum_filter
C=np.load(sys.argv[1]);H=np.nan_to_num(np.load(sys.argv[2]),nan=-99.);Z=np.array(json.load(open(sys.argv[3]))['z']);n=len(C);z=np.interp(np.arange(n)*2,np.arange(len(Z))*4,Z);rng=np.random.default_rng(5)
sm=lambda a:uniform_filter(a,(3,4));R,G,B=(sm(C[...,i]) for i in range(3));L=(R+G+B)/3;S=(2*G-R-B)/(R+G+B+1)
g0=minimum_filter(np.where(H<-50,99,H),(11,22));g0=np.where(g0>50,0,g0);V=((L<122)&(G-R>-3)&(G-B>-1.5))|((S>.03)&(L<118));T=V&(L>8)&(H>2)&(H<24)&(H-g0>2.4)&(H-g0<22)
T=binary_opening(binary_closing(T,np.ones((3,3))),np.ones((2,3)));Hv=np.where(T,H,-99.)
for a,b,lo,hi,top in [(11556,11722,-48,-1,6.0),(11556,11722,1,48,6.0),(11722,11770,-48,48,6.0),(13660,13702,-48,48,6.4),(13702,13800,-48,-1,6.4)]: # parks on both sides of and above the tunnel mouths
    i=slice(a//2,b//2);u=slice(48+lo,48+hi);q=np.zeros_like(T);q[i,u]=1;q&=(H<26);T|=q;g0=np.where(q,(top-z)[:,None],g0);Hv=np.where(q,(top-z)[:,None]+rng.uniform(5,11,T.shape),Hv)
D=binary_dilation(T,np.ones((3,3)));rows=[];tr=[];cell={}
for i in range(n):
    r=[];on=None
    for j in range(97):
        v=j<96 and D[i,j]
        if v and on is None:on=j
        if not v and on is not None:
            r.append((on-48,j-48,float(np.median(g0[i,on:j]))));on=None
    rows.append(r)
P=np.argwhere(T);rng.shuffle(P)
for i,j in P:
    k=(i*2//5,j//5)
    if any(((i-a)*2)**2+(j-b)**2<24 for dx in(-1,0,1) for dy in(-1,0,1) for a,b in cell.get((k[0]+dx,k[1]+dy),[])):continue
    cell.setdefault(k,[]).append((i,j));h=np.max(Hv[max(0,i-1):i+2,max(0,j-2):j+3])-g0[i,j]
    if h>2.2:tr.append((i*2+rng.uniform(0,2),j-47.5+rng.uniform(-.4,.4),g0[i,j],min(h,17)))
tr.sort();F=[(i,*x) for i,r in enumerate(rows) for x in r];print('strips',len(F),'trees',len(tr),'cells',int(D.sum()))
c=lambda v,k:int(np.clip(round(v*k),-32000,32000))
open(sys.argv[4],'wb').write(struct.pack('<ii',len(F),len(tr))+b''.join(struct.pack('<Hbbh',i,a,b,c(g,100)) for i,a,b,g in F)+b''.join(struct.pack('<Hhhh',c(s,1.5),c(u,100),c(g,100),c(h,100)) for s,u,g,h in tr))
