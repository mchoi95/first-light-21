import sys,struct,collections;from tiles import *
x0,y0,x1,y1=map(float,sys.argv[1:5]);me=float(sys.argv[5]);N=walk(lambda lo,hi,e:hi[0]>x0 and lo[0]<x1 and hi[1]>y0 and lo[1]<y1,minerr=me)
D=collections.defaultdict(list)
for n in N: D[n['depth']].append(n)
import random;random.seed(1)
for d in sorted(D):
    S=random.sample(D[d],min(14,len(D[d])))
    with cf.ThreadPoolExecutor(8) as ex: B=list(ex.map(lambda n:get(n['uri']),S))
    b=B[0]; h=struct.unpack('<4s6I',b[:28]); g=28+sum(h[3:7]); J=json.loads(b[g+20:g+20+struct.unpack('<I',b[g+12:g+16])[0]]); tri=[]
    for q in B:
        h=struct.unpack('<4s6I',q[:28]);g=28+sum(h[3:7]);j=json.loads(q[g+20:g+20+struct.unpack('<I',q[g+12:g+16])[0]]); tri.append(sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']))
    print(d,len(D[d]),'tiles, mean KB %.0f'%(np.mean([len(q) for q in B])/1e3),'total MB %.1f'%(np.mean([len(q) for q in B])*len(D[d])/1e6),'tris %.0f'%np.mean(tri),'ext',J.get('extensionsUsed'),'img',len(J.get('images',[])),[i.get('mimeType') for i in J.get('images',[])][:2],'keys',list(J))
    print('   ',json.dumps(J)[:600]) if d==11 else 0
