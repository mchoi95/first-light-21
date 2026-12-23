"""Walk the Lands Department 3D Visualisation Map (Cesium 3D Tiles). Key comes from the LANDSD_KEY environment variable, never from this file."""
import json,os,sys,math,hashlib,urllib.request,urllib.parse,concurrent.futures as cf,time,numpy as np
KEY=os.environ['LANDSD_KEY']; BASE='https://data.map.gov.hk/api/3d-data/3dtiles/f2/'; CACHE=os.environ.get('TILE_CACHE','/tmp/tiles'); os.makedirs(CACHE,exist_ok=True)
def get(uri):
    p=os.path.join(CACHE,hashlib.md5(uri.encode()).hexdigest()+os.path.splitext(uri)[1])
    if os.path.exists(p): return open(p,'rb').read()
    for k in range(5):
        try:
            b=urllib.request.urlopen(urllib.request.Request(uri+'?key='+KEY,headers={'User-Agent':'map-sheet-reader/1.0'}),timeout=60).read(); open(p+'.t','wb').write(b); os.replace(p+'.t',p); return b
        except Exception as e:
            if k==4 or getattr(e,'code',0) in(401,403,404): raise
            time.sleep(1.5*2**k)
R=6371008.8;LA0,LO0=22.30,114.16
def ecef2ll(P):
    a=6378137.0;f=1/298.257223563;e2=f*(2-f);b=a*(1-f);ep=(a*a-b*b)/(b*b);x,y,z=P[...,0],P[...,1],P[...,2];p=np.hypot(x,y);th=np.arctan2(z*a,p*b);la=np.arctan2(z+ep*b*np.sin(th)**3,p-e2*a*np.cos(th)**3);lo=np.arctan2(y,x);N=a/np.sqrt(1-e2*np.sin(la)**2);return np.degrees(la),np.degrees(lo),p/np.cos(la)-N
def loc(P): la,lo,h=ecef2ll(np.asarray(P,float)); return np.stack([np.radians(lo-LO0)*R*math.cos(math.radians(LA0)),np.radians(la-LA0)*R,h],-1)
def bbox(bv):
    b=np.array(bv['box']).reshape(4,3); c=[b[0]+i*b[1]+j*b[2]+k*b[3] for i in(-1,1) for j in(-1,1) for k in(-1,1)]; q=loc(np.array(c)); return q.min(0),q.max(0)
def walk(hit,maxdepth=99,minerr=0,workers=12):
    """hit(lo,hi,err)->bool decides whether to go into a node. Returns list of nodes with content."""
    out=[]
    def node(n,base,depth,T,par):
        T=T@np.array(n['transform']).reshape(4,4).T if 'transform' in n else T; bv=n['boundingVolume']; 
        if not np.allclose(T,np.eye(4)): b=np.array(bv['box']).reshape(4,3); b=np.r_[[(T@np.r_[b[0],1])[:3]],(T[:3,:3]@b[1:].T).T]; bv={'box':b.ravel().tolist()}
        lo,hi=bbox(bv); err=n['geometricError']
        if not hit(lo,hi,err): return []
        todo=[]; me=par
        for c in ([n['content']] if 'content' in n else [])+n.get('contents',[]):
            u=urllib.parse.urljoin(base,(c.get('uri') or c.get('url')).split('?')[0])
            if u.endswith('.json'): todo.append((u,depth,T,par))
            else: me=len(out); out.append(dict(uri=u,lo=lo.tolist(),hi=hi.tolist(),err=err,depth=depth,parent=par,T=None if np.allclose(T,np.eye(4)) else T.tolist(),kids=0)); 
        if par is not None and me!=par: out[par]['kids']+=1
        if depth<maxdepth and err>(minerr(lo,hi) if callable(minerr) else minerr):
            for c in n.get('children',[]): todo+=node(c,base,depth+1,T,me)
        return todo
    todo=node(json.loads(get(BASE+'tileset.json'))['root'],BASE,0,np.eye(4),None)
    with cf.ThreadPoolExecutor(workers) as ex:
        while todo:
            J=list(ex.map(lambda t:(t,json.loads(get(t[0]))),todo)); todo=[]
            for (u,d,T,par),j in J: todo+=node(j['root'],u,d+1,T,par)
    return out
