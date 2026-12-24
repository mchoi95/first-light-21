"""Put the running line back on the real carriageways where the first trace left them (seen only once the course was viewed at eye level).
snap.py course.json tile_centres.json out.json. Control points are pixels in 240 m top-down pictures of the survey, 4 px a metre."""
import json,sys,numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as G
C=json.load(open(sys.argv[1]));oc=json.load(open(sys.argv[2]));X=np.stack([C['x'],C['y']],1);S=np.arange(len(X))*4.;S[-1]=C['total'];T=C['total']
def W(t,*p): c=oc[str(t)];return np.array([(c[0]-120+x/4,c[1]+120-y/4) for x,y in p])
def cut(a,b): k=(S>=a)&(S<=b);return X[k]
def tidy(P): # where two pictures overlap their points can double back
    P=[np.asarray(p) for p in P];ch=True
    while ch:
        ch=False
        for i in range(1,len(P)-1):
            a,b=P[i]-P[i-1],P[i+1]-P[i]
            if a@b<0.2*np.hypot(*a)*np.hypot(*b) or np.hypot(*a)<4: del P[i];ch=True;break
    return np.array(P)
def curve(P,step=1.):
    P=tidy(P);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T)**.5)];f=CubicSpline(d,P);q=f(np.linspace(0,d[-1],6000));l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=int(l[-1]/step);return np.stack([np.interp(np.linspace(0,l[-1],n),l,q[:,i]) for i in (0,1)],1)
seg=[]
cherry=[W(30,(905,285),(850,318),(805,362),(775,415),(745,465),(715,520),(688,580),(650,630),(600,666),(530,690)),W(31,(900,690),(820,722),(740,752),(655,784),(590,797),(530,782),(478,736),(430,672),(390,612),(348,545),(310,476),(282,425))]
exitr=[W(143,(320,20),(262,80),(225,128),(202,185),(195,245),(203,320),(228,385),(272,445),(330,489),(400,510),(470,516),(555,519),(640,508),(740,476)),W(144,(260,462),(340,443),(440,416),(540,401),(620,399),(700,406),(800,424),(900,440)),W(146,(140,378),(260,392),(400,404),(560,413),(700,414),(840,405),(950,392)),W(148,(100,338),(220,322),(330,314),(460,308),(590,308),(700,316),(820,334),(930,361)),W(150,(60,247),(160,276),(300,328),(430,378),(560,420),(690,460))]
cen=[W(163,(150,140),(255,245),(330,310),(420,390),(500,455),(565,500),(606,520),(630,505),(655,460),(680,410),(705,350),(728,300),(730,262),(712,232),(680,208),(610,180),(540,152),(420,118),(300,90)),W(168,(940,540),(800,500),(600,441),(500,416),(440,408),(395,400),(373,378),(378,350),(405,334),(445,334))]
cen2=[W(174,(300,345),(350,362),(400,368),(440,385),(466,420),(470,460),(452,495),(420,530),(375,590),(330,665),(295,730),(275,775),(282,805),(310,832)),W(175,(330,520),(400,566),(520,640),(620,702),(680,752),(715,805),(733,850))]
marsh=[W(200,(410,280),(440,360),(480,470),(520,585),(552,690),(577,768),(592,800),(618,818),(660,818),(720,800),(790,777),(870,752),(940,730))]
sugar=[W(208,(180,370),(260,394),(340,410),(405,410),(450,394),(488,366),(520,340),(560,326),(620,313),(690,293),(760,268))]
L=[('a',cut(0,2864)),('cherry',np.concatenate(cherry)),('b',cut(3166,14136)),('exit',np.concatenate(exitr)),('c',cut(15088,16080)),('central',np.concatenate(cen)),('piers',cut(16892,17300)),('central2',np.concatenate(cen2)),('d',cut(17616,19944)),('marsh',np.concatenate(marsh)),('e',cut(20190,20676)),('sugar',np.concatenate(sugar)),('f',cut(20916,T))]
old={'cherry':(2864,3166),'exit':(14136,15088),'central':(16080,16892),'central2':(17300,17616),'marsh':(19944,20190),'sugar':(20676,20916)}
D=lambda P:np.hypot(*np.diff(P,axis=0).T).sum()
for i,(n,P) in enumerate(L):
    if n in old: a=L[i-1][1][-1];b=L[i+1][1][0];Q=np.concatenate([[a],P,[b]]);c=curve(Q);print(n,'old',old[n][1]-old[n][0],'new',round(D(c)),'joins',np.hypot(*(P[0]-a)).round(1),np.hypot(*(P[-1]-b)).round(1));L[i]=(n,c[1:-1])
# sideways nudges to the middle of the lane, measured on the unrolled survey: distance, metres to her right
ADJ=np.array([[2960,0],[2990,1],[3010,1.5],[3030,-2.5],[3060,-3],[3090,-1.5],[3120,-.5],[3150,2],[3190,3],[3225,1],[3260,0],[13840,0],[13870,-3],[13930,-2],[13985,2],[14003,3.6],[14030,3],[14060,1],[14100,0],[14270,0],[14320,-2],[14350,-3.6],[14376,-5.4],[14392,-2.4],[14450,-1],[14500,1],[14530,3],[14550,5.5],[14575,1.5],[14590,-2.5],[14606,-.7],[14650,0],[14700,-.7],[14750,-2],[14800,.5],[14850,1],[14900,3],[14950,4],[14970,2.2],[15000,1.5],[15050,1],[15800,.5],[15950,0],[16000,2.5],[16050,4],[16100,7],[16150,8],[16190,7],[16215,3],[16240,0],[16310,0],[16350,-1.5],[16420,-1.5],[16600,-2.5],[16700,-3],[16760,-1],[16800,0],[16850,-2],[16880,-5],[17040,-5],[17100,-3],[17150,-1.4],[17200,-1],[17240,0],[19930,0],[19945,2],[19956,3.5],[19970,5],[19990,4],[20010,3],[20035,1.5],[20060,0],[20150,-1],[20205,-3.5],[20290,-5],[20640,-5],[20760,-4],[20800,0]],float)
AD2=np.array([[13950,0],[13975,.5],[14000,3.5],[14030,3],[14070,2],[14100,1],[14200,0],[14320,0],[14345,-1.2],[14370,-3],[14395,0],[14525,0],[14540,1],[14560,4],[14578,1],[14586,-1],[14600,0],[16840,0],[16870,-1.5],[17040,-1.5],[17070,0]],float)
def uturn(Q,r=4.7):
    # out and back share one carriageway: she joins from its right-hand side and goes back down its other half, so she keeps right each way and turns left round a cone
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];i=int(np.argmin(abs(d-6300)));t=Q[i]-Q[i-40];t/=np.hypot(*t);k=np.nonzero((d>6250)&(d<6700))[0];j=k[np.argmax((Q[k]-Q[i])@t)]
    g=np.gradient(Q,axis=0);g/=np.hypot(*g.T)[:,None]+1e-9;n=np.stack([g[:,1],-g[:,0]],1);A,B=Q[:j-8],Q[j+9:];na,nb=n[:j-8],n[j+9:];da,db=d[j]-d[:j-8],d[j+9:]-d[j];w=lambda x,a,b:.5-.5*np.cos(np.pi*np.clip((b-x)/(b-a),0,1))
    A=A+na*(r*w(da,390,530))[:,None];B=B+nb*(r*w(db,390,530))[:,None];c=(A[-1]+B[0])/2;h=(A[-1]-B[0])/2;f=np.array([-h[1],h[0]]);f*=np.sign(f@(Q[j]-Q[j-30]));a=np.linspace(0,np.pi,16)[1:-1];return np.concatenate([A,c+np.cos(a)[:,None]*h+np.sin(a)[:,None]*f,B])
def nudge(Q,d):
    t=np.gradient(Q,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;o=np.interp(d,ADJ[:,0],ADJ[:,1],0,0)+np.interp(d,AD2[:,0],AD2[:,1],0,0);return Q+np.stack([t[:,1],-t[:,0]],1)*G(o,5.)[:,None]
def whole(du):
    out=[]
    for n,P in L:
        if n=='b': # slide the highway U-turn along the highway
            s=S[(S>=3166)&(S<=14136)];i0=np.argmin(abs(s-6440));i1=np.argmin(abs(s-6512));t=P[i0]-P[i0-15];t/=np.hypot(*t);P=np.concatenate([P[s<6440+min(0,du)-4],P[i0:i1+1]+t*du,P[s>6512-min(0,du)+4]]) if du<0 else np.concatenate([P[:i0],P[i0:i1+1]+t*du,P[i1+1:]])
        out.append(P)
    Q=uturn(np.concatenate(out));d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];k=np.r_[True,np.diff(d)>.05];Q=Q[k];d=d[k];q=np.arange(0,d[-1],1.);Q=np.stack([np.interp(q,d,Q[:,i]) for i in (0,1)],1);Q=nudge(G(Q,3.,axis=0,mode='nearest'),q);a,b=Q[0].copy(),Q[-1].copy();pad=lambda x,e:2*e-x;Q=np.concatenate([pad(Q[1:31][::-1],a),Q,pad(Q[-31:-1][::-1],b)]);Q=G(Q,2.5,axis=0,mode='nearest')[30:-30];return Q,np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
for du in (0,-20,-40,-60,-80,-100): Q,d=whole(du);print(du,round(d[-1],1))
if len(sys.argv)>3:
    lo,hi=-160.,0.
    for _ in range(40):
        m=(lo+hi)/2;lo,hi=(m,hi) if whole(m)[1][-1]<T else (lo,m)
    Q,d=whole(m);print('U-turn moved',round(m,1),'total',d[-1]);d*=T/d[-1];N=np.stack([np.interp(S,d,Q[:,i]) for i in (0,1)],1);from scipy.spatial import cKDTree
    K=cKDTree(N);leg=[]
    for n,s0 in C['legs']:
        i=int(s0/4);k=K.query_ball_point(X[i],45);k=[j for j in k if abs(j*4-s0)<260];leg.append([n,s0 if s0==0 or not k else float(min(k,key=lambda j:np.hypot(*(N[j]-X[i])))*4)])
    leg[0][1]=0;print(leg);C.update(x=N[:,0].round(2).tolist(),y=N[:,1].round(2).tolist(),legs=leg);json.dump(C,open(sys.argv[3],'w'))
    cu=np.gradient(np.unwrap(np.arctan2(*np.gradient(N,axis=0).T[::-1])),4.);print('tightest bends (m, radius):',[(int(S[i]),round(1/abs(cu[i]),1)) for i in range(2,len(S)-2) if abs(cu[i])>1/14 and abs(cu[i])>=abs(cu[i-1]) and abs(cu[i])>=abs(cu[i+1])])
if len(sys.argv)>4:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,ax=plt.subplots(2,3,figsize=(21,13));Q0,_=whole(0)
    for a,(x0,x1,y0,y1) in zip(ax.flat,[(-60,330,1950,2250),(-2100,-1700,-1300,-1050),(-1900,-1150,-1350,-1150),(-480,150,-1720,-1330),(-40,220,-1780,-1480),(1880,2900,-2450,-2100)]):
        a.plot(X[:,0],X[:,1],'r-',lw=1);a.plot(Q0[:,0],Q0[:,1],'b.-',ms=2);a.set_xlim(x0,x1);a.set_ylim(y0,y1);a.set_aspect('equal')
        for n,P in L:
            if n in old:a.plot(P[:,0],P[:,1],'g-',lw=1)
    plt.tight_layout();plt.savefig(sys.argv[4],dpi=60)
