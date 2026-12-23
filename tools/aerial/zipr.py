"""Read single files out of a very large remote zip with range requests (official sheet downloads from the CSDI portal index)."""
import struct,zlib,os,json,time,hashlib
CACHE=os.environ.get('TILE_CACHE','/tmp/tiles')
import threading,requests
_l=threading.local()
def rng(url,a,b):
    for k in range(6):
        try:
            if not hasattr(_l,'s'): _l.s=requests.Session();_l.s.headers['User-Agent']='map-sheet-reader/1.0'
            r=_l.s.get(url,headers={'Range':f'bytes={a}-{b}'},timeout=90);d=r.content
            if r.status_code==206 and len(d)==b-a+1: return d,int(r.headers['Content-Range'].split('/')[1])
            raise IOError(f'{r.status_code} {len(d)}')
        except Exception as e:
            if k==5: raise
            _l.__dict__.pop('s',None);time.sleep(1.5*2**k)
class Zip:
    def __init__(s,url,name):
        s.url=url;s.name=name;p=f'{CACHE}/{name}.dir'
        if os.path.exists(p): s.D=json.load(open(p));return
        _,n=rng(url,0,0);t,_=rng(url,max(0,n-70000),n-1);i=t.rfind(b'PK\5\6');cnt,sz,off=struct.unpack('<HII',t[i+10:i+20]);j=t.rfind(b'PK\6\6')
        if j>=0: cnt,sz,off=struct.unpack('<QQQ',t[j+32:j+56])
        c,_=rng(url,off,off+sz-1);D={};k=0
        while k<len(c) and c[k:k+4]==b'PK\1\2':
            m,=struct.unpack('<H',c[k+10:k+12]);cs,us=struct.unpack('<II',c[k+20:k+28]);nl,xl,ml=struct.unpack('<3H',c[k+28:k+34]);o,=struct.unpack('<I',c[k+42:k+46]);nm=c[k+46:k+46+nl].decode('utf8','replace');x=c[k+46+nl:k+46+nl+xl];q=0
            while q+4<=len(x):
                h,l=struct.unpack('<HH',x[q:q+4])
                if h==1:
                    v=list(struct.unpack('<%dQ'%(l//8),x[q+4:q+4+l//8*8]))
                    if us==0xffffffff: us=v.pop(0)
                    if cs==0xffffffff: cs=v.pop(0)
                    if o==0xffffffff: o=v.pop(0)
                q+=4+l
            D[nm]=[o,cs,m,us];k+=46+nl+xl+ml
        s.D=D;json.dump(D,open(p,'w'))
    def get(s,nm):
        p=f"{CACHE}/{s.name}_{hashlib.md5(nm.encode()).hexdigest()}{os.path.splitext(nm)[1]}"
        if os.path.exists(p): return open(p,'rb').read()
        o,cs,m,us=s.D[nm];b,_=rng(s.url,o,o+30+len(nm)+400+cs-1 if cs else o+29);nl,xl=struct.unpack('<HH',b[26:30]);a=30+nl+xl;d=b[a:a+cs]
        if len(d)<cs: d,_=rng(s.url,o+a,o+a+cs-1)
        if m==8: d=zlib.decompress(d,-15)
        open(p+'.t','wb').write(d);os.replace(p+'.t',p);return d
