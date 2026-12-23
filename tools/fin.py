import pyarrow.parquet as pq,shapely,numpy as np
from georef_lib import ll2xy
for r in pq.read_table('osm/land_use.parquet').to_pylist():
    g=shapely.from_wkb(r['geometry']); c=ll2xy(*np.array(shapely.centroid(g).coords[0]))
    if 2700<c[0]<3400 and -2300<c[1]<-1700:
        mr=shapely.minimum_rotated_rectangle(g); cc=ll2xy(*np.array(mr.exterior.coords).T) if mr.geom_type=='Polygon' else 0
        print(r['subtype'],r['class'],(r['names'] or {}).get('primary'),c.round(),np.round(cc).tolist() if r['class'] in('pitch','park') else '')
