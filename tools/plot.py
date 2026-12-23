import pickle,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import re
segs=pickle.load(open('segs.pkl','rb')); pk=np.load('pink.npy')
def draw(x0,x1,y0,y1,out,route=None,w=16,lab=True,minor=False):
    f,a=plt.subplots(figsize=(w,w*(y1-y0)/(x1-x0)),dpi=75)
    seen={}
    for i,s in enumerate(segs):
        X=s['xy']; 
        if X[:,0].max()<x0 or X[:,0].min()>x1 or X[:,1].max()<y0 or X[:,1].min()>y1: continue
        if s['cls'] in('footway','steps','path','pedestrian','cycleway','service') and not minor: continue
        fl=[v for q in s['flags'] for v in q['values']]
        c='#c33' if 'is_bridge' in fl else '#33c' if 'is_tunnel' in fl else '#777'
        a.plot(X[:,0],X[:,1],c=c,lw=1.6 if s['cls'] in('motorway','trunk','primary') else .7)
        m=X[len(X)//2]; n=re.sub(r'[^\x00-\x7f]','',s['name']).strip()
        if lab and n and x0<m[0]<x1 and y0<m[1]<y1 and np.hypot(*(np.array(seen.get(n,(9e9,9e9)))-m))>(x1-x0)/4: seen[n]=m; a.text(*m,n,fontsize=7,color='#060')
    a.scatter(pk[:,0],pk[:,1],s=.5,c='m',alpha=.25)
    if route is not None: a.plot(route[:,0],route[:,1],c='orange',lw=2.5,alpha=.8)
    a.set_xlim(x0,x1);a.set_ylim(y0,y1);a.set_aspect('equal');a.grid(alpha=.3);f.tight_layout();f.savefig(out);plt.close(f)
if __name__=='__main__':
    draw(-3600,1500,-300,4300,'p1.png'); draw(-2700,600,-1900,-300,'p2.png'); draw(200,3400,-2700,-1100,'p3.png')
