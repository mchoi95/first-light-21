import pickle,shapely,numpy as np,sys
from shapely.ops import linemerge,substring
from scipy.ndimage import gaussian_filter1d
from plot import draw
segs=pickle.load(open('segs.pkl','rb')); C={}
def lines(names):
    k=tuple(names)
    if k not in C:
        L=[shapely.LineString(s['xy']) for s in segs if any((n in s['name']) if n else s['name']=='' for n in names) and s['cls'] in('motorway','trunk','primary','secondary','tertiary','residential','unclassified')]
        M=linemerge(L); C[k]=[M] if M.geom_type=='LineString' else list(M.geoms)
    return C[k]
def al(names,p0,p1,tol=40):
    a,b=shapely.Point(p0),shapely.Point(p1)
    g=min(lines(names),key=lambda g:g.distance(a)+g.distance(b)); d=g.distance(a),g.distance(b)
    if max(d)>tol: print('!! far',names,p0,p1,[round(x) for x in d])
    return np.array(substring(g,g.project(a),g.project(b)).coords)
WK=['西區海底隧道','西九龍公路','青葵公路']
def build(ut):
    W=al(WK,(-2920,4388),(-1816,-1144)); LW=shapely.LineString(W)
    tin=np.array(LW.interpolate(LW.project(shapely.Point(-2350,3800))+ut).coords[0])
    L=[('Nathan Road',[al(['彌敦道'],(1243,-17),(1180,560)),al(['彌敦道'],(1150,900),(985,2020))]),
     ('Argyle Street',[al(['亞皆老街'],(955,2130),(700,2070))]),
     ('Cherry Street',[al(['櫻桃街'],(560,2075),(100,1968))]),
     ('Lin Cheung Road',[al(['連翔道'],(20,2075),(-88,2270)),al(['連翔道'],(-200,2430),(-560,2850)),al(['連翔道'],(-660,2950),(-1178,3303)),al(['連翔道'],(-1640,3475),(-2168,3728))]),
     ('Tsing Kwai Highway',[al(['青葵公路'],(-2260,3790),tuple(tin+[8,16]))]),
     ('West Kowloon Highway',[al(WK,tuple(tin),(-106,431))]),
     ('Western Harbour Crossing',[al(WK,(-106,431),(-1816,-1144))]),
     ('Connaught Road West',[np.array([(-1860,-1100),(-1915,-1078),(-1965,-1092),(-1995,-1135),(-1990,-1180),(-1950,-1213),(-1890,-1228)]),al(['干諾道西天橋'],(-1700,-1232),(-1205,-1285))]),
     ('Rumsey Street Flyover',[al(['林士街天橋','干諾道西天橋'],(-1180,-1285),(-290,-1415))]),
     ('Man Po Street',[al(['民寶街'],(-270,-1425),(-10,-1600)),np.array([(6,-1597),(8,-1584),(-4,-1580)]),al(['民寶街'],(-20,-1590),(-275,-1418))+[8,10],np.array([(-330,-1400),(-400,-1385),(-440,-1368),(-438,-1348)])]),
     ('Man Kwong Street',[al(['民光街'],(-400,-1343),(45,-1507)),np.array([(76,-1522),(82,-1560),(75,-1610),(90,-1650)])]),
     ('Lung Wo Road',[al(['耀星街','龍和道'],(120,-1690),(170,-1842)),al(['龍和道'],(243,-1869),(502,-1943)),al(['龍和道'],(502,-1943),(860,-1968))]),
     ('Expo Drive',[al(['博覽道'],(895,-1952),(1125,-1943)),al(['博覽道'],(1150,-1930),(1430,-1802)),al(['博覽道'],(1458,-1820),(1465,-1927)),np.array([(1470,-1965)])]),
     ('Hung Hing Road',[al(['鴻興道'],(1500,-1990),(1860,-1945))]),
     ('Marsh Road',[al(['馬師道'],(1885,-1960),(2055,-2370))]),
     ('Hennessy Road',[al(['軒尼詩道'],(2075,-2385),(2500,-2215))]),
     ('Yee Wo Street',[al(['怡和街'],(2530,-2215),(2715,-2262))]),
     ('Sugar Street',[al(['糖街'],(2735,-2255),(2790,-2215))])]
    return L
def smooth(L,step=2.0,sig=9):
    P=np.concatenate([np.concatenate(g) for _,g in L]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    keep=np.r_[True,np.diff(d)>.01]; P=P[keep]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    s=np.arange(0,d[-1],step); Q=np.stack([np.interp(s,d,P[:,i]) for i in(0,1)],-1)
    a,b=Q[0].copy(),Q[-1].copy()
    n=int(60/step); pad0=2*a-Q[1:n+1][::-1]; pad1=2*b-Q[-n-1:-1][::-1]
    Q=gaussian_filter1d(np.concatenate([pad0,Q,pad1]),sig/step,axis=0)[n:-n]
    return Q
if __name__=='__main__':
    ut=float(sys.argv[1]) if len(sys.argv)>1 else 0
    L=build(ut)
    for n,g in L: print(n,round(sum(np.hypot(*np.diff(x,axis=0).T).sum() for x in g)),[ (x[0].round().tolist(),x[-1].round().tolist()) for x in g][:4])
    Q=smooth(L); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; print('to end of legs',d[-1])
    for k in(5,10,15,20): i=np.searchsorted(d,k*1000); print(k,Q[min(i,len(Q)-1)].round())
    np.save('Q.npy',Q)
    for i,(x0,x1,y0,y1) in enumerate([(-2900,-500,2700,4150),(-2300,-1000,-1450,-900),(-900,350,-1950,-1250),(700,2300,-2450,-1700),(2100,3300,-2550,-1950)]): draw(x0,x1,y0,y1,f'z{i}.png',Q,lab=False,w=14,minor=i==4)
