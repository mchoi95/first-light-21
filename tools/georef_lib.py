import numpy as np,math
R=6371008.8; LAT0,LON0=22.30,114.16; k=math.cos(math.radians(LAT0))
def ll2xy(lon,lat): return np.stack([(np.asarray(lon)-LON0)*math.pi/180*R*k,(np.asarray(lat)-LAT0)*math.pi/180*R],-1)
def xy2ll(xy): xy=np.asarray(xy); return LON0+xy[...,0]/R/k*180/math.pi, LAT0+xy[...,1]/R*180/math.pi
