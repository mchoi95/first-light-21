import numpy as np,json
from route2 import build,smooth
from georef_lib import xy2ll
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
FIN=np.array([(2838,-2196),(2872,-2168),(2949,-2110)],float); T=21097.5
def full(ut,sm=9):
    L=build(ut)+[('Victoria Park',[FIN])]; Q=smooth(L,2.0,sm); return L,Q,np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
ut=brentq(lambda u:full(u)[2][-1]-T,-450,-50,xtol=.02); L,Q,d=full(ut)
d=d*(T/d[-1]); print('uturn offset',ut,'len',d[-1])
s=np.r_[np.arange(0,T,4.0),T]; P=np.stack([np.interp(s,d,Q[:,i]) for i in(0,1)],-1)
# leg starts: project first point of each leg progressively
legs=[];pos=0
for n,g in L:
    a=g[0][0]; j=np.arange(len(s))[s>=pos]; dd=np.hypot(*(P[j]-a).T); 
    w=j[(s[j]<pos+5200)]; k=w[np.argmin(np.hypot(*(P[w]-a).T))]; pos=s[k]; legs.append([n,float(round(pos))])
legs[0][1]=0
for x in legs:
    if x[0]=='Tsing Kwai Highway': x[1]=float(round(s[np.argmin(np.hypot(*(P[:1700]-[-2281,3740]).T))]))
    if x[0]=='West Kowloon Highway': x[1]=float(round(s[1640+np.argmin(np.hypot(*(P[1640:2200]-[-1640,3490]).T))]))
for x in legs: print(x)
D=dict((n,v) for n,v in legs)
# organiser's 2026 profile, read off the printed chart (+-1 m)
km=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21.0975]; el=[12.5,6,5,4.5,9,7.5,20,20,20,20,10,6,0,-30,0,16.5,14.7,13,5,5,6,5]
E=PchipInterpolator(np.array(km)*1000,el)(s); 
E=gaussian_filter1d(E,60/4,mode='nearest')
E=E+ (np.interp(13000,[0],[0]))
g=np.gradient(E,s)*100; up=np.clip(np.diff(E),0,None).sum()
print('gain',up,'loss',np.clip(np.diff(E),None,0).sum(),'max grade',g.max(),g.min(),'min el',E.min(),s[E.argmin()])
por=[D['Western Harbour Crossing']]; print('portal',por)
lon,lat=xy2ll(P)
json.dump(dict(total=T,step=4,legs=legs,x=np.round(P[:,0],2).tolist(),y=np.round(P[:,1],2).tolist(),z=np.round(E,2).tolist(),anchors=[[k,e] for k,e in zip(km,el)]),open('/home/user/first-light/data/course.json','w'))
for k in(5,10,15,20,13): i=np.searchsorted(s,k*1000); print(k,P[i].round(),'%.5f,%.5f'%(lat[i],lon[i]),E[i].round(1))
i=np.argmin(np.hypot(P[:,0]+2700,P[:,1]-4000)); print('uturn',s[i],P[i],lat[i],lon[i])
from plot import draw; draw(-3300,3300,-2700,4300,'route_all.png',P,lab=False,w=13)
