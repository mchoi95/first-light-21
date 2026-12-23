"""The finish straight: masts and scraps the survey left where the crowd stands are pressed to the ground. plaza.py raw_dir line.json"""
import sys,json,numpy as np
D,LN=sys.argv[1:3];l=json.load(open(LN));e=np.array([l['x'][-1],l['y'][-1]]);z0=l['z'][-1];b=np.array([l['x'][-24],l['y'][-24]]);t=(e-b)/np.linalg.norm(e-b);n=np.array([-t[1],t[0]]);k=0
for m in json.load(open(D+'/m.json')):
    if m['d']>=430 or np.hypot(*(np.array(m['o'][:2])-e))>320: continue
    p=f"{D}/{m['f']}.bin";q=bytearray(open(p,'rb').read());P=np.frombuffer(q,'<f4',m['nv']*3).reshape(-1,3);W=P+np.array(m['o']);a=(W[:,:2]-e)@t;c=(W[:,:2]-e)@n
    r=(a>-110)&(a<95)&(abs(c)<30)&(W[:,2]>z0+1.2)
    if r.any(): P[r,2]=z0-.1-m['o'][2];open(p,'wb').write(q);k+=int(r.sum());print(m['f'],r.sum(),W[r,2].max().round(1),a[r].mean().round(),c[r].mean().round())
print('pressed',k)
