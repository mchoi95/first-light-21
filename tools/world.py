import numpy as np,json,pickle,shapely,struct,gzip,re,math,sys
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
from scipy.ndimage import minimum_filter,median_filter,gaussian_filter,map_coordinates
from shapely.strtree import STRtree
import pyarrow.parquet as pq, mapbox_earcut as ec
from georef_lib import ll2xy
rng=np.random.default_rng(27)
OUT='/home/user/first-light/public/'
C=json.load(open('/home/user/first-light/data/course.json')); CP=np.stack([C['x'],C['y']],-1); CZ=np.array(C['z']); CS=np.r_[np.arange(len(CP)-1)*4.0,C['total']]
leg=dict((a,b) for a,b in C['legs'])
tun0,tun1=11492,14000
und=(CS>tun0-10)&(CS<tun1+20)
deck=np.zeros(len(CS),bool); deck|=(CS>5150)&(CS<10950); deck|=(CS>14280)&(CS<17150)   # raised structure
ground=~und&~deck
T=cKDTree(CP); TG=cKDTree(CP[ground]); CZG=CZ[ground]; TS=cKDTree(CP[~und]); 
# ---------- terrain
z=np.load('dem.npz'); D=z['D']; gx,gy=z['gx'],z['gy']
D=np.clip(median_filter(D,5),-5,900); G=gaussian_filter(minimum_filter(D,5),1.3); G=np.where(G<14,np.clip(4.6+(G-2)*.12,4.5,6.2),6+(G-14)*1.04)
G=np.maximum(gaussian_filter(G,1.0),4.5)
XX,YY=np.meshgrid(gx,gy); d,i=TG.query(np.stack([XX,YY],-1).reshape(-1,2)); d=d.reshape(XX.shape); cz=CZG[i].reshape(XX.shape)
w=np.clip(1-(d-70)/160,0,1); w=w*w*(3-2*w); G=G*(1-w)+np.maximum(cz,.7)*w
def gh(p): 
    p=np.atleast_2d(p); return map_coordinates(G,[(p[:,1]-gy[0])/50,(p[:,0]-gx[0])/50],order=1,mode='nearest')
print('peak',G.max())
# ---------- land polygon
sea=[]
for r in pq.read_table('osm/water.parquet').to_pylist():
    g=shapely.from_wkb(r['geometry'])
    if r['subtype']=='ocean' and g.geom_type in('Polygon','MultiPolygon'): 
        sea.append(shapely.transform(g,lambda c: ll2xy(c[:,0],c[:,1])))
sea=shapely.union_all(sea); frame=shapely.box(-7600,-4200,4600,7200)
from pyproj import CRS
land=frame.difference(sea.buffer(0)).buffer(0)
# data bbox limit of overture download
bx0,by0=ll2xy(114.085,22.262); bx1,by1=ll2xy(114.205,22.365); print('bbox',bx0,by0,bx1,by1,'land frac',land.area/frame.area)
land=land.buffer(-3).buffer(6).buffer(-3); land=shapely.simplify(land,4)
polys=[p for p in (land.geoms if hasattr(land,'geoms') else [land]) if p.area>1500]; land=shapely.MultiPolygon(polys)
V=[];F=[];vm={}
def vid(x,y):
    k=(round(x*4),round(y*4))
    if k not in vm: vm[k]=len(V); V.append((x,y))
    return vm[k]
shapely.prepare(land); S=100
for a in np.arange(-7600,4950,S):
    for b in np.arange(-5900,7600,S):
        c=shapely.box(a,b,a+S,b+S)
        if land.contains(c): q=[vid(a,b),vid(a+S,b),vid(a+S,b+S),vid(a,b+S)]; F.append((q[0],q[1],q[2]));F.append((q[0],q[2],q[3])); continue
        if not land.intersects(c): continue
        g=land.intersection(c)
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.area<4: continue
            rings=[np.array(p.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in p.interiors]
            pts=np.concatenate(rings); t=ec.triangulate_float64(pts,np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1,3)
            ids=[vid(*q) for q in pts]; F+= [tuple(ids[k] for k in tt) for tt in t]
V=np.array(V);F=np.array(F); a=V[F[:,1]]-V[F[:,0]];b=V[F[:,2]]-V[F[:,0]]; cr=a[:,0]*b[:,1]-a[:,1]*b[:,0]; F[cr<0]=F[cr<0][:,[0,2,1]]; F=F[np.abs(cr)>.5]
VZ=gh(V); dg,_=TG.query(V); VZ=np.where(dg<120,VZ-1.2,VZ-.3)
# keep tunnel approach open cut from being buried
print('land',len(V),len(F))
# quay edges
quay=[]
for p in polys:
    for r in [p.exterior]+list(p.interiors):
        c=np.array(r.coords); quay.append(c)
# ---------- buildings
B,P=pickle.load(open('bld.pkl','rb')); pp=defaultdict(list)
for p in P: pp[p['bid']].append(p)
CUSTOM={'icc':(23,374,60),'ifc2':(-74,-1636,45),'cplaza':(1403,-2230,48),'hkcec':(1335,-1840,75),'cultural':(1053,-692,75),'clock':(980,-712,10),'jardine':(-87,-1886,32),'hopewell':(1186,-2822,35),'boc':(168,-2302,30),'central':(-74,-1636,0)}
def known(b): return b['h'] or (b['fl'] and b['fl']*(3.25 if b['cls'] in('apartments','residential','house') or b['sub']=='residential' else 3.7)+2)
K=[(b['xy'].mean(0),known(b),shapely.Polygon(b['xy']).area) for b in B if known(b)]
KT=cKDTree(np.array([k[0] for k in K])); KH=np.array([k[1] for k in K]); KA=np.log(np.array([k[2] for k in K])+1)
items=[];est=0;stat=Counter()
def add(b,h,mh,estd):
    c=b['xy']; pg=shapely.Polygon(c).buffer(0)
    if pg.geom_type!='Polygon' : pg=max(pg.geoms,key=lambda g:g.area)
    A=pg.area; ctr=np.array(pg.centroid.coords[0])
    if not(-7600<ctr[0]<4900 and -5900<ctr[1]<7500): return
    dr=TS.query(ctr)[0]
    if A<18 or h<2.6: return
    if dr>500 and (A<60 or h<8): return
    if dr>1300 and (h<16 and A<900): return
    if dr>2600 and h<28 and A<2500: return
    # clear of the running line
    e=np.array(pg.exterior.coords); 
    line_d=pg.distance(CL) if dr<120+math.sqrt(A) else 99
    base=gh(ctr)[0]
    if line_d<5.5:
        q=np.array(CL.interpolate(CL.project(pg.centroid)).coords[0]); cz=CZ[T.query(q)[1]]
        stat['cleared']+=1
        if A<700 or line_d<=0 and A<4000: return
        pg2=pg.difference(CL.buffer(8)); pg2=max(pg2.geoms,key=lambda g:g.area) if hasattr(pg2,'geoms') else pg2
        if pg2.is_empty or pg2.area<40: return
        pg=pg2
    tol=.7 if dr<350 else 1.6 if dr<1200 else 3
    s=shapely.simplify(pg,tol); s=s if s.geom_type=='Polygon' and s.area>10 else pg
    s=shapely.geometry.polygon.orient(s,1); pts=np.array(s.exterior.coords)[:-1]
    if len(pts)>60: pts=np.array(shapely.simplify(pg,tol*3).exterior.coords)[:-1]; 
    sub,cls=b['sub'],b['cls']
    if h>75 and (cls in('office','commercial','hotel') or sub=='commercial'): st=1
    elif cls in('apartments','residential','house') or sub=='residential': st=0
    elif cls in('industrial','warehouse') or sub in('industrial','transportation'): st=3
    elif cls in('office','commercial','retail','hotel') or sub in('commercial','civic','education','medical'): st=1 if h>42 else 2
    else: st=0 if h>45 and A<1400 else (2 if h>9 else 3)
    base=base-(4 if mh==0 else 0)
    if mh==0 and dr<200: base-=2
    zb=base+mh; zt=gh(ctr)[0]+h
    stat[st]+=1
    items.append((ctr,pts,zb,zt,st,int(estd),dr))
CL=shapely.LineString(CP[~und&(CS<tun0)]).union(shapely.LineString(CP[~und&(CS>tun1)]))
for b in B:
    if b['und'] or b['cls'] in('roof','shelter','carport','storage_tank') or b['sub']=='outbuilding': continue
    ctr=b['xy'].mean(0)
    if any(np.hypot(*(ctr-(x,y)))<r for x,y,r in CUSTOM.values() if r): stat['custom']+=1; continue
    q=[p for p in pp.get(b['id'],[]) if p['h']]
    h=known(b)
    if len(q)>=2:
        for p in q: add(dict(p,sub=b['sub'],cls=b['cls']),p['h'],p['mh'] or 0,False)
        mx=max(p['h'] for p in q); low=min(p['mh'] or 0 for p in q)
        if h and low<1: continue
        h=min(p['h'] for p in q) if low<1 else low
        if h: add(b,h,0,True)
        continue
    e=False
    if not h:
        A=shapely.Polygon(b['xy']).area; dd,ii=KT.query(ctr,24); wt=np.exp(-dd/70)*np.exp(-np.abs(KA[ii]-math.log(A+1))*1.1)+1e-9
        h=float((KH[ii]*wt).sum()/wt.sum()); 
        if b['cls']=='school': h=min(h,24)
        if A<70: h=min(h,9)
        elif A<150: h=min(h,28)
        h*=float(np.exp(rng.normal(0,.13))); e=True; est+=1
    if b['name'].startswith('M+'): h=18
    add(b,h,0,e)
print('buildings',len(items),'est',sum(i[5] for i in items),stat,'pts',sum(len(i[1]) for i in items))
TS_=500
tiles=defaultdict(list)
for it in items: tiles[(int((it[0][0]+8000)//TS_),int((it[0][1]+8000)//TS_))].append(it)
buf=bytearray();idx=[]
q=lambda v:int(np.clip(round(v*4),-32767,32767))
for (tx,ty),L in sorted(tiles.items()):
    L.sort(key=lambda i:-i[3]); o=len(buf)
    for c,pts,zb,zt,st,e,dr in L:
        near=0 if dr<420 else 1 if dr<1200 else 2
        buf+=struct.pack('<BBBBhh',len(pts),st|(e<<3)|(near<<4),int(rng.integers(256)),0,q(zb),q(zt))
        for p in pts: buf+=struct.pack('<hh',q(p[0]),q(p[1]))
    idx.append([tx,ty,o,len(L),int(max(i[3] for i in L))])
# ---------- roads (not the course): graph with believable ramps
segs=pickle.load(open('segs.pkl','rb')); W=dict(motorway=8.5,trunk=8.5,primary=8,secondary=7.5,tertiary=6.5,residential=6,unclassified=6,living_street=5)
nodes=[];nk={};edges=[];strips=[]
def nid(p,key=None):
    k=key or (round(p[0]),round(p[1]),'x',len(nodes))
    if k not in nk: nk[k]=len(nodes); nodes.append(p)
    return nk[k]
tgt={};wt={}
BM=np.array([-4263.,2861.]);BE=np.array([-3650.,2350.]);BA=np.array([-752.,627.]);BA/=np.hypot(*BA)  # fitted to the mapped carriageways and shorelines
for s in segs:
    if s['cls'] not in W: continue
    m=s['xy'].mean(0); dr=TS.query(s['xy'][::max(1,len(s['xy'])//6)])[0].min()
    if dr>(3300 if s['cls'] in('motorway','trunk') else 1500 if s['cls']=='primary' else 700 if s['cls']=='secondary' else 260): continue
    if not frame.contains(shapely.Point(m)): continue
    L=shapely.LineString(s['xy'])
    if L.length<6: continue
    fl=[(v,q['between']) for q in s['flags'] for v in q['values']]; lv=s['lev']
    def isf(t,name): return any(v==name and (b is None or b[0]-1e-6<=t<=b[1]+1e-6) for v,b in fl)
    def lev(t):
        for q_ in lv:
            if q_['between'] is None or q_['between'][0]<=t<=q_['between'][1]: return q_['value']
        return 0
    cs=sorted(set([0,1]+[round(a,6) for _,a in s['conn']])); cid={round(a,6):i for i,a in s['conn']}
    ts=[]
    for a,b in zip(cs,cs[1:]):
        n=max(1,int(L.length*(b-a)//28)); ts+=list(a+(b-a)*np.arange(n)/n)
    ts.append(1.0); ids=[];tf=[]
    for t in ts:
        p=np.array(L.interpolate(t,normalized=True).coords[0]); i=nid(p,cid.get(round(t,6))); ids.append(i); br=isf(t,'is_bridge'); tu=isf(t,'is_tunnel'); tf.append(tu)
        g=gh(p)[0]
        if br: v=g+5.8+4.6*(max(1,lev(t))-1); w_=.5
        elif tu: v=g-7; w_=.6
        else: v=g+.05; w_=.35
        if cid.get(round(t,6)) and 0<t<1 or t in(0,1): w_*=.3
        tgt.setdefault(i,[]).append((v,w_))
        if '昂船洲大橋' in s['name']: tgt[i]=[(79-max(0,abs(np.dot(p-BM,BA))-509)*.022,30.)]
        elif '青沙公路' in s['name'] and p[0]<-1700 and p[0]>-3640: tgt[i]=[(max(22,68-np.hypot(*(p-BE))*.036),20.)]
        # ride alongside the course
        dc,ic=TS.query(p); 
        if dc<34 and any(k in s['name'] for k in('西九龍公路','青葵公路','干諾道西天橋','林士街天橋')) : tgt[i].append((CZ[~und][ic],3.0))
    edges+=list(zip(ids,ids[1:])); strips.append((ids,W[s['cls']]*(1.25 if s['cls'] in('motorway','trunk') else 1),tf,s['cls']))
N=np.array(nodes); tv=np.array([sum(a*b for a,b in tgt[i])/sum(b for a,b in tgt[i]) for i in range(len(N))]); tw=np.array([min(30,max(b for a,b in tgt[i])) for i in range(len(N))])
import scipy.sparse as sp,scipy.sparse.linalg as sl
E=np.array(edges); ln=np.hypot(*(N[E[:,0]]-N[E[:,1]]).T)+1; ew=28/ln*2.2
A=sp.coo_matrix((np.r_[ew,ew],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(N),)*2).tocsr(); Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A
RZ=sl.spsolve((Lp+sp.diags(tw)).tocsc(),tw*tv); RZ=np.maximum(RZ,np.where(tv<gh(N)-2,-20,gh(N)+.05))
rbuf=bytearray();rn=0;rp=0;rt=defaultdict(list)
for ids,wd,tf,cl in strips:
    c=N[ids[len(ids)//2]]; rt[(int((c[0]+8000)//1000),int((c[1]+8000)//1000))].append((ids,wd,tf,cl))
ridx=[]
for (tx,ty),L in sorted(rt.items()):
    o=len(rbuf);n=0
    for ids,wd,tf,cl in L:
        # drop pieces which coincide with the course ribbon or are underground
        run=[]
        def flush():
            global rp
            nonlocal_run=run[:]
            run.clear()
            if len(nonlocal_run)<2: return 0
            for k in range(0,len(nonlocal_run)-1,250):
                r=nonlocal_run[k:k+251]; rbuf.extend(struct.pack('<BBBB',len(r),int(wd*10),1 if cl in('motorway','trunk') else 2 if cl in('primary','secondary') else 3,int(rng.integers(256))))
                for j in r: rbuf.extend(struct.pack('<hhh',q(N[j][0]),q(N[j][1]),q(RZ[j])))
                rp+=len(r)
            return 1
        for j,t in zip(ids,tf):
            dc,ic=TS.query(N[j]); same=dc<7.5 and abs(CZ[~und][ic]-RZ[j])<4.5
            if t or same: 
                if run: n+=flush()
            else: run.append(j)
        n+=flush()
    ridx.append([tx,ty,o,n])
print('roads',len(strips),'pts',rp)
# ---------- trees & piers
trees=[]
for r in pq.read_table('osm/land.parquet',columns=['subtype','class','geometry']).to_pylist():
    if r['class'] in('tree','tree_row') and shapely.from_wkb(r['geometry']).geom_type in('Point','LineString'):
        g=shapely.from_wkb(r['geometry']); c=np.array(g.coords); c=ll2xy(c[:,0],c[:,1])
        if len(c)>1: L=shapely.LineString(c); c=np.array([L.interpolate(t).coords[0] for t in np.arange(0,L.length,9)])
        trees+=list(c)
print('osm trees',len(trees))
parks=[]
for r in pq.read_table('osm/land_use.parquet').to_pylist():
    if r['class'] in('park','garden','grass') or r['subtype'] in('park',):
        g=shapely.from_wkb(r['geometry'])
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon': p=shapely.Polygon(ll2xy(*np.array(p.exterior.coords).T)); parks.append(p.buffer(0))
for r in pq.read_table('osm/land.parquet').to_pylist():
    if r['class'] in('wood','forest','scrub'):
        pass
bt=STRtree([shapely.Polygon(i[1]) for i in items]); pit=[]
for p in parks:
    d0=p.distance(CL)
    if d0>260: continue
    mnx,mny,mxx,mxy=p.bounds; n=int(min(p.area/110,900)); Q=np.stack([rng.uniform(mnx,mxx,n*2),rng.uniform(mny,mxy,n*2)],-1)
    ok=shapely.contains_xy(p,Q[:,0],Q[:,1]); trees+=list(Q[ok])
# street trees along the course where there's room
trees=np.array(trees); dd,ii=TS.query(trees); trees=trees[(dd>10.5)&(dd<330)]
hit=bt.query(shapely.points(trees),predicate='within')[0]; m=np.ones(len(trees),bool); m[hit]=0; trees=trees[m]
# victoria park: keep pitches + finish straight open
fa,fb=CP[-60],CP[-1]; ax=(np.array([3120,-1980])-np.array([2885,-2160.])); ax/=np.hypot(*ax); r=trees-np.array([2885,-2160.]); u=r@ax; v=r@np.array([-ax[1],ax[0]]); trees=trees[~((u>-60)&(u<330)&(abs(v)<42))]
order=np.random.default_rng(3).permutation(len(trees)); sel=[];occ=set()
for i in order:
    k=(int(trees[i][0]//7),int(trees[i][1]//7))
    if k in occ: continue
    occ.add(k); sel.append(i)
trees=trees[sel]; tz=gh(trees); print('trees',len(trees))
piers=[]
for r in pq.read_table('osm/infrastructure.parquet').to_pylist():
    if r['class'] in('pier','quay'):
        g=shapely.from_wkb(r['geometry']); g=shapely.transform(g,lambda c: ll2xy(c[:,0],c[:,1]))
        if g.geom_type=='LineString': g=g.buffer(4,cap_style='flat')
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon' and p.area>80: piers.append(np.array(shapely.simplify(p,1.5).exterior.coords)[:-1])
# ---------- write
sec={}
def put(name,arr):
    global blob
    while len(blob)%4: blob+=b'\0'
    sec[name]=[len(blob),len(arr) if isinstance(arr,(bytes,bytearray)) else arr.size,'u8' if isinstance(arr,(bytes,bytearray)) else str(arr.dtype)]
    blob+=arr if isinstance(arr,(bytes,bytearray)) else arr.tobytes()
blob=bytearray()
Q=lambda a:np.clip(np.round(np.asarray(a)*4),-32767,32767).astype('<i2')
put('bld',buf); put('road',rbuf); put('landv',Q(np.c_[V,VZ])); put('landf',F.astype('<u2') if len(V)<65536 else F.astype('<u4')); put('tree',Q(np.c_[trees,tz]))
qb=bytearray();qn=0
for c in quay+piers:
    c=c if len(c)<250 else c
    for k in range(0,max(1,len(c)-1),250):
        r=c[k:k+251]; qb+=struct.pack('<Bx',len(r))+Q(r).tobytes(); qn+=1
put('quay',qb)
pb=bytearray()
for c in piers: c=c[:250]; pb+=struct.pack('<Bx',len(c))+Q(c).tobytes()
put('pier',pb)
i50=slice(None); GG=np.round(G*4).astype('<i2'); put('gh',GG)
meta=dict(sec=sec,tiles=idx,roads=ridx,quayN=qn,pierN=len(piers),gh=dict(x0=float(gx[0]),y0=float(gy[0]),nx=len(gx),ny=len(gy),s=50),nb=len(items),nest=sum(i[5] for i in items),nland=len(V))
open(OUT+'world.bin.gz','wb').write(gzip.compress(bytes(blob),9,mtime=0)); json.dump(meta,open(OUT+'world.json','w'),separators=(',',':'))
import os; print({k:v[1] for k,v in sec.items()},'gz',os.path.getsize(OUT+'world.bin.gz'))
c2={k:C[k] for k in('total','step','legs','x','y','z','anchors')}; c2['zones']=dict(tun=[tun0,tun1],deck=[[5150,10950],[14280,17150]]); json.dump(c2,open(OUT+'course.json','w'),separators=(',',':'))
