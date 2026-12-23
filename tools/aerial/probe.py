import sys,collections;from tiles import *
x0,y0,x1,y1=map(float,sys.argv[1:5]);me=float(sys.argv[5]) if len(sys.argv)>5 else 0
t=time.time();N=walk(lambda lo,hi,e:hi[0]>x0 and lo[0]<x1 and hi[1]>y0 and lo[1]<y1,minerr=me);print(len(N),'nodes',round(time.time()-t,1),'s');D=collections.defaultdict(list)
for n in N: D[n['depth']].append(n)
for d in sorted(D): v=D[d]; print(d,len(v),'err %.1f-%.1f'%(min(n['err'] for n in v),max(n['err'] for n in v)),'size',np.round(np.median([np.array(n['hi'])-np.array(n['lo']) for n in v],0)),'leaf',sum(n['kids']==0 for n in v),v[0]['uri'][len(BASE):][:80])
json.dump(N,open(CACHE+'/last.json','w'))
