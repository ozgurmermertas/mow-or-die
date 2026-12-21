import json,struct,io,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class GLB:
    def __init__(s,path):
        d=open(path,'rb').read()
        assert d[:4]==b'glTF'
        off=12;s.bin=b''
        while off<len(d):
            ln,ty=struct.unpack_from('<II',d,off);off+=8
            if ty==0x4E4F534A: s.j=json.loads(d[off:off+ln])
            elif ty==0x004E4942: s.bin=d[off:off+ln]
            off+=ln
    def acc(s,i):
        a=s.j['accessors'][i];bv=s.j['bufferViews'][a['bufferView']]
        dt=CT[a['componentType']];n=NC[a['type']];cnt=a['count']
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);st=bv.get('byteStride',0)
        isz=np.dtype(dt).itemsize*n
        if st and st!=isz:
            out=np.zeros((cnt,n),dt)
            for k in range(cnt): out[k]=np.frombuffer(s.bin,dt,n,off+k*st)
        else: out=np.frombuffer(s.bin,dt,cnt*n,off).reshape(cnt,n).copy()
        if a.get('normalized'):
            out=out.astype(np.float32)/{np.uint8:255,np.uint16:65535,np.int8:127,np.int16:32767}[dt]
        return out
    def image(s,idx):
        from PIL import Image
        im=s.j['images'][idx];bv=s.j['bufferViews'][im['bufferView']];o=bv.get('byteOffset',0)
        return Image.open(io.BytesIO(s.bin[o:o+bv['byteLength']])).convert('RGB')
def trs(n):
    if 'matrix' in n: return np.array(n['matrix'],np.float64).reshape(4,4).T
    return compose(n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1]))
def quat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def compose(t,r,sc):
    m=np.eye(4);m[:3,:3]=quat(r)*np.array(sc);m[:3,3]=t;return m
