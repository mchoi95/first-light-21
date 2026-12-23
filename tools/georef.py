import numpy as np, pyarrow.parquet as pq, shapely, math, pickle
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
R=6371008.8; LAT0,LON0=22.30,114.16
k=math.cos(math.radians(LAT0))
def ll2xy(lon,lat): return np.stack([(np.asarray(lon)-LON0)*math.pi/180*R*k,(np.asarray(lat)-LAT0)*math.pi/180*R],-1)
segs=[]
for r in pq.read_table('osm/segment.parquet').to_pylist():
    if r['subtype']!='road': continue
    g=shapely.from_wkb(r['geometry']); c=np.array(g.coords); 
    segs.append(dict(id=r['id'],xy=ll2xy(c[:,0],c[:,1]),cls=r['class'],name=(r['names'] or {}).get('primary') or '',flags=r['road_flags'] or [],lev=r['level_rules'] or [],acc=r['access_restrictions'] or [],conn=[(x['connector_id'],x['at']) for x in r['connectors']]))
pickle.dump(segs,open('segs.pkl','wb'))
im=np.array(Image.open('maps/half.jpg').convert('RGB')).astype(int)
pink=(im[...,0]>200)&(im[...,1]<60)&(im[...,2]>90)&(im[...,2]<160)
ys,xs=np.nonzero(pink)
# remove marker circles
S=2500/1600
P=np.stack([xs,ys],-1)/S
keep=np.ones(len(P),bool)
for cx,cy,r in[(579,220,60),(712,626,42),(528,1235,60),(1178,1278,45)]: keep&=np.hypot(P[:,0]-cx,P[:,1]-cy)>r
for x0,x1,y0,y1 in [(530,560,245,275),(735,766,595,622),(488,510,1178,1205),(1140,1160,1310,1335)]: keep&=~((P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1))
P=P[keep]; print('pink',len(P))
# initial control points: (px) -> lon,lat approx
cp=[((996,922),(114.1721,22.3003)),((944,497),(114.1694,22.3184)),((768,518),(114.1613,22.3189)),((1315,1325),(114.1890,22.2822)),((316,198),(114.1310,22.3375)),((1135,1353),(114.1797,22.2790))]
A=np.array([c[0] for c in cp],float); B=ll2xy([c[1][0] for c in cp],[c[1][1] for c in cp])
def ap(p,X): return np.stack([p[0]*X[:,0]+p[1]*X[:,1]+p[2],p[3]*X[:,0]+p[4]*X[:,1]+p[5]],-1)
p=least_squares(lambda p:(ap(p,A)-B).ravel(),[5,0,0,0,-5,0]).x
print('init resid',np.round(np.hypot(*(ap(p,A)-B).T)))
names=('彌敦道','亞皆老街','連翔道','西九龍公路','青葵公路','干諾道','龍和道','鴻興道','馬師道','軒尼詩道','博覽道','西區海底隧道','怡和街','高士威道','櫻桃街')
pts=[]
for s in segs:
    if any(n in s['name'] for n in names):
        L=shapely.LineString(s['xy']); pts.append(np.array([L.interpolate(d).coords[0] for d in np.arange(0,L.length,8)]))
pts=np.concatenate(pts); T=cKDTree(pts)
rng=np.random.default_rng(1); Q=P[rng.choice(len(P),6000)]
for it,sc in enumerate([120,80,50,40,30,30,25,25]):
    X=ap(p,Q); d,i=T.query(X)
    m=d<sc*4
    p=least_squares(lambda p:(ap(p,Q[m])-pts[i[m]]).ravel(),p,loss='soft_l1',f_scale=sc).x
d,_=T.query(ap(p,Q)); print('median dist m',np.median(d),np.percentile(d,[75,90,97]))
print(p,'scale m/px',math.hypot(p[0],p[3]),math.hypot(p[1],p[4]),'rot',math.degrees(math.atan2(p[3],p[0])))
np.save('affine.npy',p); np.save('pink.npy',ap(p,P[::20]))
for n,q in {'5':(531,272),'10':(770,598),'15':(493,1182),'20':(1142,1332),'start':(996,922),'fin':(1315,1325),'uturn':(312,198)}.items():
    x=ap(p,np.array([q],float))[0]; print(n,np.round(x), 'lat %.5f lon %.5f'%(LAT0+x[1]/R*180/math.pi, LON0+x[0]/R/k*180/math.pi))
