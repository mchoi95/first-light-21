import pickle,numpy as np,networkx as nx,shapely,math,json
from scipy.spatial import cKDTree
from plot import draw
segs=pickle.load(open('segs.pkl','rb'))
G=nx.Graph(); pos={}
def cut(L,a,b): 
    from shapely.ops import substring
    return np.array(substring(L,a,b,normalized=True).coords)
for s in segs:
    if s['cls'] in('steps','cycleway','footway','path','pedestrian','track','service','living_street'): continue
    L=shapely.LineString(s['xy']); fl=[v for q in s['flags'] for v in q['values']]
    c=sorted(s['conn'],key=lambda x:x[1])
    for (a,ta),(b,tb) in zip(c,c[1:]):
        if tb-ta<1e-9: continue
        g=cut(L,ta,tb); d=np.hypot(*np.diff(g,axis=0).T).sum()
        pos[a]=g[0];pos[b]=g[-1]
        if G.has_edge(a,b) and G[a][b]['d']<=d: continue
        G.add_edge(a,b,d=d,g=g,a=a,name=s['name'],cls=s['cls'],br='is_bridge' in fl,tu='is_tunnel' in fl)
ids=list(pos); T=cKDTree(np.array([pos[i] for i in ids]))
def path(wps,names,pen=6,minor=8):
    def w(u,v,e):
        k=1
        if names and not any(n in e['name'] for n in names): k*=pen
        if e['cls'] in('footway','path','pedestrian','service','track'): k*=minor
        return e['d']*k
    out=[];info=[]
    def near(p):
        best=None
        for i in T.query(p,40)[1]:
            n=ids[i]
            if names and not any(any(m in e['name'] for m in names) for _,_,e in G.edges(n,data=True)): continue
            return n
        return ids[T.query(p)[1]]
    ns=[near(p) for p in wps]
    for a,b in zip(ns,ns[1:]):
        P=nx.shortest_path(G,a,b,weight=w)
        for u,v in zip(P,P[1:]):
            e=G[u][v]; g=e['g'] if e['a']==u else e['g'][::-1]
            out.append(g if not out else g[1:]); info+= [(e['name'],e['cls'],e['br'],e['tu'])]*(len(g) if len(out)==1 else len(g)-1)
    return np.concatenate(out),info
legs=[
 ('Nathan Road',[(1243,-60),(980,2060)],['彌敦道']),
 ('Argyle Street',[(980,2140),(640,2070)],['亞皆老街']),
 ('Cherry Street',[(640,2070),(90,1950)],['櫻桃街','亞皆老街']),
 ('Lin Cheung Road',[(60,2030),(-560,2890),(-1500,3420)],['連翔道']),
 ('Tsing Kwai out',[(-1500,3420),(-2700,4000)],['青葵公路','西九龍公路','連翔道']),
 ('West Kowloon Hwy',[(-2700,3960),(-900,3100),(-10,2000),(75,1200),(-100,500)],['青葵公路','西九龍公路']),
 ('WHC',[(-60,560),(-1430,-1120),(-1900,-1120)],['西區海底隧道','西隧']),
 ('loop',[(-1900,-1120),(-1850,-1060),(-1990,-1150),(-1700,-1230)],None),
 ('Connaught W flyover',[(-1700,-1230),(-700,-1445),(-230,-1450)],['干諾道西','林士街','干諾道中']),
 ('Central E',[(-230,-1455),(60,-1610)],None),
 ('Lung Wo',[(140,-1700),(300,-1880),(870,-1960)],['龍和道']),
 ('Expo',[(870,-1960),(1180,-1880),(1270,-1815),(1445,-1805),(1460,-1990)],['博覽道']),
 ('Hung Hing',[(1460,-1990),(1870,-1945)],['鴻興道']),
 ('Marsh',[(1870,-1945),(2060,-2410)],['馬師道']),
 ('Hennessy',[(2060,-2410),(2510,-2215)],['軒尼詩道']),
 ('Yee Wo',[(2510,-2215),(2710,-2260)],['怡和街']),
 ('Sugar',[(2710,-2260),(2790,-2200)],['糖街']),
]
if __name__=='__main__':
    R=[]
    for n,w,nm in legs:
        g,i=path(w,nm); d=np.hypot(*np.diff(g,axis=0).T).sum(); print(n,round(d),np.round(g[0]),np.round(g[-1])); R.append(g)
        last=None
        for q in i:
            if q!=last: print('   ',q); last=q
        
    pickle.dump(R,open('R.pkl','wb'))
    for i,(x0,x1,y0,y1) in enumerate([(-2900,-500,2800,4150),(-300,400,300,2300),(-2300,-1100,-1400,-900),(-900,300,-1950,-1250),(700,2900,-2500,-1700)]): draw(x0,x1,y0,y1,f'z{i}.png',np.concatenate(R),lab=False,w=14)
