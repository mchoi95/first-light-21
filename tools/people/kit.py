"""Build race-kit runners out of Rocketbox parts: pick pieces, repaint cloth as neutral detail + colour masks, add bibs,
half-tights, sleeves and caps, relax the hands into loose fists. One mesh + one 1024x2048 atlas each.
usage: kit.py <raw avatar dir> <out dir> [names]"""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
from scipy.spatial.transform import Rotation as Ro
RAW,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
B=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
BI={b:i for i,b in enumerate(B)}
def bone(n):
    n=n.replace('Bip01 ','').replace('Bip01','Pelvis')
    if n in BI: return BI[n]
    if 'Finger' in n: return BI[n[0]+' Hand']
    return BI['Head']
_c={}
def load(n):
    if n in _c: return _c[n]
    d=f'{RAW}/{n}.mid/';J=json.load(open(d+'j.json'));W={x['name']:np.array(x['world']).reshape(4,4).T for x in J['nodes']};out=[]
    for k,p in enumerate(J['prims']):
        r=lambda s,c:np.fromfile(d+f'p{k}_{s}.bin','f4').reshape(-1,c);nm=J['skins'][p['skin']];ib=np.fromfile(d+f"ibm{p['skin']}.bin",'f4').reshape(-1,4,4).transpose(0,2,1)
        M=np.array([W[a] for a in nm])@ib;w=r('WEIGHTS_0',4);w/=w.sum(1,keepdims=True);b=r('JOINTS_0',4).astype(int);P=r('POSITION',3)
        V=np.einsum('nk,nkij,nj->ni',w,M[b],np.c_[P,np.ones(len(P))])[:,:3];N=np.einsum('nk,nkij,nj->ni',w,M[b][:,:,:3,:3],r('NORMAL',3));N/=np.linalg.norm(N,axis=1,keepdims=True)
        # loose fist: bend every finger joint towards the palm, then everything rides on the hand bone
        for s in('L','R') if FIST else():
            for f in range(5):
                chain=[f'Bip01 {s} Finger{f}{x}' for x in('','1','2')];h=W[f'Bip01 {s} Hand'][:3,3];palm=np.cross(W[f'Bip01 {s} Finger1'][:3,3]-h,W[f'Bip01 {s} Finger4'][:3,3]-h)*(1 if s=='L' else -1);palm/=np.linalg.norm(palm)
                T=np.eye(4);G={}
                for i,c in enumerate(chain):
                    o=W[c][:3,3];nx=W[chain[i+1]][:3,3] if i<2 else o+(o-W[chain[i-1]][:3,3]);u=(nx-o)/np.linalg.norm(nx-o);ax=np.cross(u,palm*PALM);ax/=np.linalg.norm(ax)
                    a=np.radians([(18,20,25),(48,62,42),(52,66,45),(56,68,46),(60,68,46)][f][i]);R=np.eye(4);Q=Ro.from_rotvec(ax*a).as_matrix();R[:3,:3]=Q;R[:3,3]=o-Q@o;T=T@R;G[c]=T.copy()
                nb=np.array(nm)[b]
                for c in chain:
                    q=np.where((nb==c)&(w>0))
                    if len(q[0]): out_=np.einsum('ij,nj->ni',G[c],np.c_[V[q[0]],np.ones(len(q[0]))])[:,:3];dV.setdefault(k,np.zeros_like(V));np.add.at(dV[k],q[0],(out_-V[q[0]])*w[q][:,None])
        if k in dV: V=V+dV.pop(k)
        bb=np.array([bone(x) for x in nm])[b];I=np.fromfile(d+f'p{k}_idx.bin','u4').reshape(-1,3)
        g=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(len(V),)*2);_,l=cc(g,False)
        img={q:np.asarray(Image.open(d+J['mats'][p['mat']][q]).convert('RGBA' if q=='col' else 'RGB').resize((1024,1024),Image.LANCZOS)).astype('f4')/255 for q in('col','nor') if q in J['mats'][p['mat']]}
        out.append(dict(kind=p['mat'].split('_')[-1],V=V,N=N,U=r('TEXCOORD_0',2),B=bb,W=w,I=I,l=l,img=img,src=n))
    _c[n]=out;return out
dV={};PALM=-1;FIST=1
def pick(n,kind,ids=None,no=()):
    p=next(x for x in load(n) if x['kind']==kind);t=p['l'][p['I'][:,0]];k=np.isin(t,ids) if ids is not None else ~np.isin(t,list(no));return dict(p,I=p['I'][k])
def raster(U,I,A,S):
    """per-texel interpolation of vertex attributes A over UV triangles"""
    out=np.zeros((S,S,A.shape[1]),'f4');hit=np.zeros((S,S),bool);uv=np.clip(U,0,.99999)*S-.5
    for t in I:
        a,b,c=uv[t];x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S-1),min(y1,S-1)
        if x1<x0 or y1<y0: continue
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;m=(w0>-.02)&(w1>-.02)&(w2>-.02)
        if m.any(): out[Y[m],X[m]]=w0[m][:,None]*A[t[0]]+w1[m][:,None]*A[t[1]]+w2[m][:,None]*A[t[2]];hit[Y[m],X[m]]=1
    return out,hit
def lum(c): return c[...,:3]@np.array([.3,.59,.11])
def isskin(c):
    r,g,b=c[...,0],c[...,1],c[...,2];return (r>g*1.08)&(g>b*1.02)&(r-b>.10)&(r>.33)
REF=np.array([.80,.605,.475])
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',150)
def bib(num):
    im=Image.new('RGB',(512,400),(246,246,243));d=ImageDraw.Draw(im);d.rectangle((0,0,512,74),fill=(18,110,86));d.rectangle((0,352,512,400),fill=(20,60,130));d.text((256,212),num,font=FONT,fill=(16,18,22),anchor='mm')
    for x in(22,490):
        for y in(20,380): d.ellipse((x-6,y-6,x+6,y+6),fill=(150,150,150))
    return np.asarray(im).astype('f4')/255
def cap(head,g):
    """running cap grown from the head's own shape + a curved brim"""
    V,N,I=head['V'],head['N'],head['I'];top=V[:,1].max();y0=top-(.105);zc=V[V[:,1]>y0][:,2].mean()
    f=lambda p:p[:,1]-(y0+(p[:,2]-zc)*.16);sel=I[(f(V)[I]>-.004).all(1)]
    u=np.unique(sel);m=-np.ones(len(V),int);m[u]=np.arange(len(u));v=V[u]+N[u]*.017;v[:,1]+=.004
    # smooth away the hair relief
    s=m[sel];A=coo_matrix((np.ones(len(s)*6),(s[:,[0,1,2,1,2,0]].ravel(),s[:,[1,2,0,0,1,2]].ravel())),(len(u),)*2).tocsr();w=np.unique(v.round(4),axis=0,return_inverse=True)[1].ravel()
    for _ in range(6):
        d=np.maximum(np.asarray(A.sum(1)).ravel(),1);v2=(A@v)/d[:,None];v=v*.45+v2*.55
        c=np.zeros((w.max()+1,3));n=np.bincount(w);np.add.at(c,w,v);v=(c/n[:,None])[w]
    n=v-np.array([0,y0-.03,zc]);n/=np.linalg.norm(n,axis=1,keepdims=True);v+=n*.004
    a=np.linspace(-1.05,1.05,13);rim=v[f(V[u])<.018] if (f(V[u])<.018).any() else v
    front=v[:,2].max();hw=np.abs(v[:,0]).max();br=[];bi=[];bn=[]
    for i,t in enumerate(a):
        for r in(0,.5,1):
            x=np.sin(t)*hw*(.93+.02*r);z=zc+np.cos(t)*(front-zc)*.97+r*.068*np.cos(t*.9);y=y0+(z-zc)*.16*(1-r*.9)+.012-.012*r-np.sin(abs(t))**2*.012;br.append((x,y,z));bn.append((0,1,.2))
        if i:
            for r in(0,1): p=(i-1)*3+r;bi+=[(p,p+3,p+1),(p+1,p+3,p+4),(p,p+1,p+3),(p+1,p+4,p+3)]
    return np.r_[v,np.array(br)],np.r_[n,np.array(bn)/1.0198],np.r_[s,np.array(bi)+len(v)]
SPEC=dict(
 y1=dict(g='F',top=('Sports_Female_02',[6,7,9,10]),num='',arms=1),
 m1=dict(g='M',top=('Sports_Male_04',[0,1,3,4,6,7,8]),bot=('Sports_Male_04',[2,5]),leg=('Sports_Male_04',[9,12]),shoe=('Sports_Male_04',[15,16,17,18]),head='Sports_Male_04',hair=(.16,.13,.12),num='21847'),
 m2=dict(g='M',top=('Male_Adult_16',[8,9,10,11,12]),bot=('Sports_Male_04',[2,5]),leg=('Sports_Male_04',[9,12]),shoe=('Sports_Male_04',[15,16,17,18]),head='Male_Adult_10',hair=(.10,.09,.09),num='20316'),
 m3=dict(g='M',top=('Male_Adult_16',[8,9,10,11,12]),leg=('Sports_Male_01',[2,6]),tight=.60,shoe=('Sports_Male_04',[15,16,17,18]),head='Male_Adult_09',hair=(.10,.09,.09),cap=1,num='23590'),
 m4=dict(g='M',top=('Sports_Male_04',[0,1,3,4,6,7,8]),leg=('Sports_Male_01',[2,6]),tight=.17,sleeve=1,shoe=('Sports_Male_04',[15,16,17,18]),head='Sports_Male_02',hair=(.13,.11,.10),num='22078'),
 m5=dict(g='M',top=('Sports_Male_02',[0,1,2,7,8]),bot=('Sports_Male_02',[5,6]),leg=('Sports_Male_04',[9,12]),calf=1,shoe=('Sports_Male_04',[15,16,17,18]),head='Male_Adult_16',hair=(.30,.23,.16),num='24463'),
 f1=dict(g='F',top=('Sports_Female_02',[0,1,4,6,7,9,10]),bot=('Female_Party_01',[21,22,23,24]),leg=('Sports_Female_01',[12,25]),tight=.86,shoe=('Sports_Female_02',[45,46,50,51]),head='Sports_Female_02',hair=(.10,.09,.09),num='31204'),
 f2=dict(g='F',top=('Female_Adult_17',[0,1,2,4,5,11,12,17]),leg=('Sports_Female_01',[12,25]),tight=.60,shoe=('Sports_Female_02',[45,46,50,51]),head='Female_Adult_12',hair=(.13,.10,.09),num='30655'),
 f3=dict(g='F',top=('Sports_Female_02',[0,1,4,6,7,9,10]),leg=('Sports_Female_01',[12,25]),tight=.16,shoe=('Sports_Female_02',[45,46,50,51]),head='Female_Adult_01',hair=(.12,.10,.09),cap=1,num='33918'),
 f4=dict(g='F',top=('Female_Adult_17',[0,1,2,4,5,11,12,17]),bot=('Female_Party_01',[21,22,23,24]),leg=('Sports_Female_01',[12,25]),tight=.86,calf=1,shoe=('Sports_Female_02',[45,46,50,51]),head='Female_Adult_17',hair=(.17,.12,.09),num='32740'),
 f5=dict(g='F',top=('Sports_Female_02',[0,1,4,6,7,9,10]),leg=('Sports_Female_01',[12,25]),tight=.68,sleeve=1,shoe=('Sports_Female_02',[45,46,50,51]),head='Sports_Female_02',hair=(.12,.10,.10),cap=1,num='30129'))
def build(name,s):
    S=1024;g=s['g'];pc=[]
    for part in('top','bot','leg','shoe'):
        if part in s: pc.append((part,pick(s[part][0],'body',s[part][1])))
    col=np.zeros((2048,1024,4),'f4');nor=np.zeros((2048,1024,3),'f4');nor[...]=[.5,.5,1];msk=np.zeros((2048,1024,3),'f4');hit=np.zeros((2048,1024),bool)
    MV,MN,MU,MB,MW,MI,MP=[],[],[],[],[],[],[];off=0
    def add(p,V,U,part,N=None,B_=None,W_=None,I=None):
        nonlocal off
        I=p['I'] if I is None else I;u=np.unique(I);m=-np.ones(I.max()+1,int);m[u]=np.arange(len(u))
        MV.append(V[u]);MN.append((p['N'] if N is None else N)[u]);MU.append(U[u]);MB.append((p['B'] if B_ is None else B_)[u]);MW.append((p['W'] if W_ is None else W_)[u]);MI.append(m[I]+off);MP.append(np.full(len(u),part,'u1'));off+=len(u)
    for part,p in pc:
        V=p['V'].copy();pos,h=raster(p['U'],p['I'],np.c_[V,p['N']],S);c=p['img']['col'].copy();n=p['img']['nor'].copy();x,y,z=pos[...,0],pos[...,1],pos[...,2];sk=isskin(c)&h;L=lum(c);tint=np.zeros((S,S,3),'f4')
        cloth=h&~sk if part in('top','bot') else np.zeros_like(h)
        if part=='top':
            hand=np.abs(x)>(.36 if g=='F' else .40);cloth&=~hand
            cloth=gf(cloth.astype('f4'),1.2)>.5;cloth&=h;cloth|=h&(np.abs(x)<.26)&(y<(1.24 if g=='M' else 1.20))
        # neutral cloth: keep folds, drop the old colour and print
        if cloth.any():
            cf=cloth.astype('f4');b=gf(L*cf,26)/np.maximum(gf(cf,26),1e-3);det=np.clip(L/np.maximum(b,.05),.55,1.4)
            if s[part][0]=='Sports_Male_02': det=np.ones_like(det)
            if s[part][0]=='Male_Adult_16': det=1+(det-1)*np.where(pos[...,5]>.1,.0,.8)
            if s[part][0]=='Female_Party_01': det=1+(np.clip(gf(det*cf,5)/np.maximum(gf(cf,5),1e-3),.85,1.12)-1)*.6
            lo=gf(L*cf,60)/np.maximum(gf(cf,60),1e-3)
            for q in range(3): c[...,q]=np.where(cloth,.74*det,c[...,q])
            tint[...,0 if part=='top' else 1]=cloth
        skin=h&sk&~cloth
        if part=='leg': skin=h.copy()
        if part=='top': skin=h&~cloth
        if part!='shoe' and skin.any():
            q=skin&isskin(p['img']['col'])
            if q.any():
                m=p['img']['col'][q][:,:3].mean(0);c[...,:3]=np.where(skin[...,None],np.clip(p['img']['col'][...,:3]/m*REF,0,1),c[...,:3])
            tint[...,2]=skin
        if part=='leg' and 'tight' in s:
            t=h&(y>s['tight']);d=np.clip(1+(L/np.maximum(gf(L*h,20)/np.maximum(gf(h.astype('f4'),20),1e-3),.05)-1)*.35,.8,1.15);d=np.where(y>(.84 if g=='F' else .80),1,d);sh=.62+.12*np.clip(pos[...,5]*.5+.5,0,1)
            for q in range(3): c[...,q]=np.where(t,sh*d*np.where(np.abs(y-s['tight']-.006)<.005,.7,1),c[...,q])
            tint[t]=[0,1,0]
        if part=='leg' and s.get('calf'):
            t=h&(y>.15)&(y<(.44 if g=='M' else .42));L0=.66*np.where((np.abs(y-.16)<.008)|(np.abs(y-(.43 if g=='M' else .41))<.008),.75,1)
            for q in range(3): c[...,q]=np.where(t,L0,c[...,q])
            tint[t]=[0,1,0]
        if part=='leg': # ankle sock above the shoe
            t=h&(y<(.165 if g=='M' else .15))
            if not(s.get('tight',9)<.2):
                c[t]=[.82,.82,.82,1];tint[t]=0
        if part=='top' and s.get('sleeve'):
            r=np.abs(x);t=h&~cloth&(r>.27 if g=='F' else r>.29)&(r<(.515 if g=='F' else .565))
            for q in range(3): c[...,q]=np.where(t,.68*np.clip(1+(L/np.maximum(gf(L,18),.05)-1)*.5,.8,1.2),c[...,q])
            tint[t]=[0,1,0]
        if part=='top' and s['num']:
            im=bib(s['num']);cy=1.12 if g=='M' else 1.075;hw,hh=(.118,.092) if g=='M' else (.108,.084);bx=(x+hw)/(2*hw);by=(cy+hh-y)/(2*hh);t=h&(pos[...,5]>.25)&(bx>0)&(bx<1)&(by>0)&(by<1)
            px=im[np.clip((by*400).astype(int),0,399),np.clip((bx*512).astype(int),0,511)];c[...,:3]=np.where(t[...,None],px*np.clip(.55+.45*L/np.maximum(gf(L,20),.05),.8,1.08)[...,None],c[...,:3]);tint[t]=0
        if part=='shoe': c[...,:3]=np.clip(lum(c)[...,None]*.45+c[...,:3]*.55,0,1)
        if s.get(part,[0])[0]=='Female_Party_01': n=n*.3+np.array([.5,.5,1.])*.7
        fr=h&~hit[:S];col[:S][fr]=c[fr];nor[:S][fr]=n[fr];msk[:S][fr]=tint[fr];hit[:S]|=h
        if part=='bot': # waistband tucks under the shirt
            k=np.clip((V[:,1]-(.90 if g=='M' else .915))/.04,0,1);V-=p['N']*k[:,None]*.012
        if part=='leg': # keep hips and thighs well inside shirt hems and loose shorts
            hem=.93 if g=='F' else .90;k=np.clip((V[:,1]-hem)/.05,0,1)*.026
            if 'bot' in s: k=np.maximum(k,np.clip((V[:,1]-(.785 if g=='F' else .60))/.02,0,1)*.014)
            V-=p['N']*k[:,None]
        add(p,V,p['U']*[1,.5],1 if part=='shoe' else 0)
    if 'head' in s:
     # head
     H=pick(s['head'],'head');V=H['V'];l=H['l'];kill=[]
     for q in np.unique(l):
         v=V[l==q];e=v.max(0)-v.min(0)
         if len(v)<100 and e[1]<.05 and v[:,2].min()>-.03 and np.abs(v[:,0]).max()<.045 and v[:,1].max()<(1.64 if g=='M' else 1.575): kill.append(q)
     H=pick(s['head'],'head',no=kill);HC=np.array(s['hair'])
     pos,h=raster(H['U'],H['I'],np.c_[V,H['N']],S);c=H['img']['col'].copy();u_=np.arange(S)/S;eye=(np.arange(S)[None,:]<S*.36)&(np.arange(S)[:,None]>S*.60)
     sk=isskin(c)&h&~eye;q=sk&(lum(c)>.4);m=c[q][:,:3].mean(0);sat=(c[...,:3].max(-1)-c[...,:3].min(-1));L=lum(c)
     bl=s['head'] in('Male_Adult_16','Female_Adult_17','Female_Adult_01')
     face=np.clip((pos[...,2]-(.055 if g=='M' else -.005))/.03,0,1)*np.clip(((1.735 if g=='M' else 1.665)-pos[...,1])/.02,0,1)
     neck=np.clip(((1.60 if g=='M' else 1.535)-pos[...,1])/.02,0,1)*np.clip((pos[...,2]+(.10 if g=='M' else .125))/.015,0,1)
     if bl: hair=1-np.maximum(face,neck);ear=(np.abs(pos[...,0])>(.072 if g=='M' else .066))&(pos[...,1]<(1.70 if g=='M' else 1.63))&(L>.5)&(c[...,0]>c[...,1]*1.12);hair=np.where(ear,hair*.2,hair)
     else: hair=np.clip((.42-L)/.14,0,1)*(1-face*np.clip((L-.2)*5,0,1))
     hair=np.where(eye,0,hair)*h;hl=np.clip(L/np.maximum(gf(L*(hair>.5),24)/np.maximum(gf((hair>.5).astype('f4'),24),1e-2),.03),.4,2.1)
     sc=np.clip(c[...,:3]/m*REF,0,1);c[...,:3]=np.where(eye[...,None],c[...,:3],sc*(1-hair[...,None])+HC*hl[...,None]*hair[...,None])
     tint=np.zeros((S,S,3),'f4');tint[...,2]=np.where(eye,0,1-hair)*h
     f=lambda a,w:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((w,1024),Image.LANCZOS)).astype('f4')/255
     def dil(a,hh): i=edt(~hh,return_distances=False,return_indices=True);return a[i[0],i[1]]
     col[1024:,:700,:3]=f(dil(c[...,:3],h),700);nor[1024:,:700]=f(dil(H['img']['nor'],h),700);msk[1024:,:700]=f(dil(tint,h),700);hit[1024:,:700]=1
     add(H,V,H['U']*[700/1024,.5]+[0,.5],0)
     hp=[x for x in load(s['head']) if x['kind']=='opacity']
     if hp:
         O=hp[0];v=O['V'];L=lum(O['img']['col']);a=O['img']['col'][...,3];t=v[O['I']].mean(1);keep=~((t[:,2]>(.05 if g=='M' else .02))&(t[:,1]>(1.63 if g=='M' else 1.56))&(t[:,1]<(1.72 if g=='M' else 1.65)))
         O=dict(O,I=O['I'][keep]);m=(a>.5);hl=np.clip(L/max(L[m].mean(),.03),.4,2.0);o=np.zeros((S,S,4),'f4');o[...,:3]=HC*hl[...,None];o[...,3]=a
         oo=f(o,320);col[1024:,704:]=oo;hit[1024:,704:]=1
         if len(O['I']): add(O,v,O['U']*[320/1024,.5]+[704/1024,.5],0)
     col[:,:704,3]=1;col[:1024,:,3]=1
     # small neutral cloth patch for caps (unused corner of the head sheet)
     cx,cy=560,2000;col[cy-20:cy+20,cx-20:cx+20]=[.74,.74,.74,1];msk[cy-20:cy+20,cx-20:cx+20]=0;nor[cy-20:cy+20,cx-20:cx+20]=[.5,.5,1]
     if s.get('cap'):
         v,n,i=cap(pick(s['head'],'head',[l[np.argmax(V[:,1])]]),g);k=len(v);add({},v,np.tile([cx/1024,cy/2048],(k,1)),2,n,np.tile([5,0,0,0],(k,1)),np.tile([1.,0,0,0],(k,1)),i)
    if 'head' not in s: col[...,3]=1
    # bleed colours outside the islands
    i=edt(~hit,return_distances=False,return_indices=True);col[...,:3]=col[...,:3][i[0],i[1]];nor=nor[i[0],i[1]];msk=msk[i[0],i[1]]
    V,N,U,Bn,W,I,P=[np.concatenate(a) for a in(MV,MN,MU,MB,MW,MI,MP)]
    # merge duplicate influences after the face and finger bones collapsed
    nb=np.zeros((len(V),4),'u1');nw=np.zeros((len(V),4),'f4')
    for a in range(len(V)):
        t={}
        for q,w in zip(Bn[a],W[a]): t[q]=t.get(q,0)+w
        for j,(q,w) in enumerate(sorted(t.items(),key=lambda x:-x[1])[:4]): nb[a,j]=q;nw[a,j]=w
    nw/=nw.sum(1,keepdims=True)
    d=f'{OUT}/{name}';os.makedirs(d,exist_ok=True)
    np.savez(d+'/mesh.npz',V=V.astype('f4'),N=N.astype('f4'),U=U.astype('f4'),B=nb,W=nw,I=I.astype('u4'),P=P)
    for k,a in dict(V=V.astype('<f4'),N=N.astype('<f4'),U=U.astype('<f4'),B=nb,W=nw.astype('<f4'),I=I.astype('<u4'),P=P).items(): np.ascontiguousarray(a).tofile(f'{d}/{k}.bin')
    im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'));im(col).save(d+'/col.png');im(nor).resize((512,1024),Image.LANCZOS).save(d+'/nor.png');im(msk).resize((512,1024),Image.BOX).save(d+'/msk.png')
    print(name,'verts',len(V),'tris',len(I),'y %.2f..%.2f'%(V[:,1].min(),V[:,1].max()),flush=True)
if __name__=='__main__':
    for n in(sys.argv[3:] or SPEC): build(n,SPEC[n])
