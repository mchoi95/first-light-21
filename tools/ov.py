import sys,time,os
import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.parquet as pq
theme,typ,out=sys.argv[1:4]
bbox=(114.085,22.262,114.205,22.365)
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
t=time.time()
d=ds.dataset(f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}/',filesystem=s3)
f=(pc.field('bbox','xmin')<bbox[2])&(pc.field('bbox','xmax')>bbox[0])&(pc.field('bbox','ymin')<bbox[3])&(pc.field('bbox','ymax')>bbox[1])
T=d.to_table(filter=f); pq.write_table(T,out); print(typ,T.num_rows,round(time.time()-t),'s')
