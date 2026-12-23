import struct;from tiles import *
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def parse(b,T=None,zup=False):
    """b3dm -> list of (positions in course metres, uv, indices, texture bytes, mime)"""
    h=struct.unpack('<4s6I',b[:28]);ft=json.loads(b[28:28+h[3]] or b'{}');g=28+sum(h[3:7]);jl=struct.unpack('<I',b[g+12:g+16])[0];J=json.loads(b[g+20:g+20+jl]);bo=g+20+jl+8;B=b[bo:]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];n=NC[a['type']];d=np.dtype(CT[a['componentType']]);o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0)
        if st and st!=n*d.itemsize: r=np.ndarray((a['count'],n),d,B,o,(st,d.itemsize)).copy()
        else: r=np.frombuffer(B,d,a['count']*n,o).reshape(-1,n)
        return r
    out=[]
    def node(i,M):
        n=J['nodes'][i]
        if 'matrix' in n: M=M@np.array(n['matrix']).reshape(4,4).T
        elif any(k in n for k in('translation','rotation','scale')): 
            L=np.eye(4); s=n.get('scale',[1,1,1]);x,y,z,w=n.get('rotation',[0,0,0,1]);L[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s;L[:3,3]=n.get('translation',[0,0,0]);M=M@L
        if 'mesh' in n:
            for p in J['meshes'][n['mesh']]['primitives']:
                dr=(p.get('extensions')or{}).get('KHR_draco_mesh_compression')
                if dr:
                    import DracoPy
                    v=J['bufferViews'][dr['bufferView']];m=DracoPy.decode(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]);P=np.asarray(m.points,float).reshape(-1,3)@M[:3,:3].T+M[:3,3];P=P+np.array(ft.get('RTC_CENTER',(J.get('extensions')or{}).get('CESIUM_RTC',{}).get('center',[0,0,0])));uv=np.asarray(m.tex_coord,float).reshape(-1,2);I=np.asarray(m.faces).ravel().astype('u4')
                    if T is not None: Tm=np.array(T);P=P@Tm[:3,:3].T+Tm[:3,3]
                    mt=J['materials'][p['material']];tx=mt['pbrMetallicRoughness']['baseColorTexture'];im=J['images'][J['textures'][tx['index']]['source']];v=J['bufferViews'][im['bufferView']];out.append((loc(P),uv,I,(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']],im['mimeType'])));continue
                P=acc(p['attributes']['POSITION']).astype(float);P=P@M[:3,:3].T+M[:3,3];P=(P if zup else np.stack([P[:,0],-P[:,2],P[:,1]],1))+np.array(ft.get('RTC_CENTER',[0,0,0]))
                if T is not None: Tm=np.array(T);P=P@Tm[:3,:3].T+Tm[:3,3]
                uv=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(P),2)); m=J['materials'][p['material']]; tx=(m.get('pbrMetallicRoughness')or{}).get('baseColorTexture'); im=None
                if tx: t=J['textures'][tx['index']]; s=t.get('source',(t.get('extensions',{}).get('KHR_texture_basisu')or{}).get('source',0)); im=J['images'][s]; v=J['bufferViews'][im['bufferView']]; im=(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']],im['mimeType'])
                out.append((loc(P),uv,acc(p['indices']).ravel(),im))
        for c in n.get('children',[]): node(c,M)
    for r in J['scenes'][J.get('scene',0)]['nodes']: node(r,np.eye(4))
    return out
