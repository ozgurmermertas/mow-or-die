import numpy as np,os,glob
from glb import *
UP='/mnt/user-data/uploads/';ZG='/home/claude/raw/z_aac2f273-Ultimate_Guns_Pack-glb/'
def up(pat): return [p for p in glob.glob(UP+'*'+pat+'*') if p.endswith(('.glb','.zip','.png','.jpg'))][0]
def srgb(c): return np.clip(np.asarray(c,np.float64),0,1)**(1/2.2)
def gloss_of(name):
    n=(name or '').lower()
    if any(k in n for k in ('lightmetal','lightsteel','lightgrey','silver','barrel')): return .85
    if any(k in n for k in ('metal','steel','grey','detail')): return .6
    if 'glass' in n: return .95
    if 'black' in n or 'main' in n: return .35
    return .08
def world_mats(g):
    j=g.j;W={}
    def rec(n,M):
        m=M@trs(j['nodes'][n]);W[n]=m
        for c in j['nodes'][n].get('children',[]): rec(c,m)
    for r in j['scenes'][j.get('scene',0)]['nodes']: rec(r,np.eye(4))
    return W
def static_node(g,node,keep_translation=False):
    j=g.j;W=world_mats(g)[node].copy()
    if not keep_translation: W[:3,3]=0
    m=j['meshes'][j['nodes'][node]['mesh']]
    Ps=[];Ns=[];UVs=[];Cs=[];Is=[];Ms=[];base=0
    R=W[:3,:3];Rn=np.linalg.inv(R).T
    for pr in m['primitives']:
        P=g.acc(pr['attributes']['POSITION']).astype(np.float64)
        N=g.acc(pr['attributes']['NORMAL']).astype(np.float64) if 'NORMAL' in pr['attributes'] else np.tile([0,1,0.],(len(P),1))
        UV=g.acc(pr['attributes']['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in pr['attributes'] else np.zeros((len(P),2))
        I=g.acc(pr['indices']).reshape(-1).astype(np.int64) if 'indices' in pr else np.arange(len(P))
        P=P@R.T+W[:3,3];N=N@Rn.T;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        mat=j['materials'][pr['material']] if 'material' in pr else {}
        pb=mat.get('pbrMetallicRoughness',{});f=np.array(pb.get('baseColorFactor',[1,1,1,1])[:3])
        if 'baseColorTexture' in pb:
            im=np.asarray(g.image(j['textures'][pb['baseColorTexture']['index']]['source']),np.float64)/255
            h,w=im.shape[:2];u=np.clip((UV[:,0]%1)*w,0,w-1).astype(int);v=np.clip((UV[:,1]%1)*h,0,h-1).astype(int)
            col=im[v,u]*srgb(f)
        else: col=np.tile(srgb(f),(len(P),1))
        C=np.concatenate([col,np.full((len(P),1),gloss_of(mat.get('name')))],1)
        Ps.append(P);Ns.append(N);UVs.append(UV);Cs.append(C);Is.append(I+base);Ms.append(np.full(len(I),pr.get('material',0)));base+=len(P)
    return dict(P=np.concatenate(Ps),N=np.concatenate(Ns),UV=np.concatenate(UVs),C=np.concatenate(Cs),I=np.concatenate(Is),M=np.concatenate(Ms))
def mesh_nodes(g): return [i for i,n in enumerate(g.j['nodes']) if 'mesh' in n]
def merge(ms):
    out=dict(P=[],N=[],UV=[],C=[],I=[],M=[]);b=0
    for m in ms:
        for k in ('P','N','UV','C','M'): out[k].append(m[k])
        out['I'].append(m['I']+b);b+=len(m['P'])
    return {k:np.concatenate(v) for k,v in out.items()}
def xform(m,R=None,s=1.0,t=(0,0,0)):
    R=np.eye(3) if R is None else R
    m['P']=(m['P']@R.T)*s+np.array(t);m['N']=m['N']@R.T;return m
def RYm(a):
    c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def RXm(a):
    c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def RZm(a):
    c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def load_obj(path):
    mtl={};cur=None
    for l in open(path[:-4]+'.mtl',errors='ignore'):
        t=l.split()
        if not t: continue
        if t[0]=='newmtl': cur=t[1];mtl[cur]=[.5,.5,.5]
        elif t[0]=='Kd' and cur: mtl[cur]=[float(x) for x in t[1:4]]
    V=[];VN=[];P=[];N=[];C=[];cur=None
    for l in open(path,errors='ignore'):
        t=l.split()
        if not t: continue
        if t[0]=='v': V.append([float(x) for x in t[1:4]])
        elif t[0]=='vn': VN.append([float(x) for x in t[1:4]])
        elif t[0]=='usemtl': cur=t[1]
        elif t[0]=='f':
            idx=[x.split('/') for x in t[1:]]
            for k in range(1,len(idx)-1):
                tri=[idx[0],idx[k],idx[k+1]];pp=[V[int(a[0])-1] for a in tri]
                fn=np.cross(np.subtract(pp[1],pp[0]),np.subtract(pp[2],pp[0]));fn=fn/max(np.linalg.norm(fn),1e-9)
                for a,p in zip(tri,pp):
                    P.append(p);N.append(VN[int(a[2])-1] if len(a)>2 and a[2] else fn);C.append(list(srgb(mtl.get(cur,[.5,.5,.5])))+[gloss_of(cur)])
    P=np.array(P);return dict(P=P,N=np.array(N),UV=np.zeros((len(P),2)),C=np.array(C),I=np.arange(len(P)),M=np.zeros(len(P),int)),mtl
def preview(meshes,path,cell=260):
    from PIL import Image,ImageDraw
    names=list(meshes);W=Image.new('RGB',(cell*3,cell*len(names)),(40,44,52));d=ImageDraw.Draw(W);pix=W.load()
    for r,nm in enumerate(names):
        m=meshes[nm];P=m['P'];C=(np.clip(m['C'][:,:3]*1.6+.08,0,1)*255).astype(np.uint8)
        mn=P.min(0);mx=P.max(0);ext=(mx-mn).max() or 1;ctr=(mn+mx)/2
        for vi,(a,b,sa,sb,dep) in enumerate([(0,1,1,1,2),(0,2,1,-1,1),(2,1,1,1,0)]):
            o=np.argsort(P[:,dep])
            xs=((P[o,a]-ctr[a])*sa/ext*.9+.5)*cell+vi*cell;ys=(.5-(P[o,b]-ctr[b])*sb/ext*.9)*cell+r*cell
            for x,y,c in zip(xs.astype(int),ys.astype(int),C[o]):
                for dx in (0,1):
                    for dy in (0,1):
                        if 0<=x+dx<W.width and 0<=y+dy<W.height: pix[x+dx,y+dy]=tuple(int(v) for v in c)
            ox=((0-ctr[a])*sa/ext*.9+.5)*cell+vi*cell;oy=(.5-(0-ctr[b])*sb/ext*.9)*cell+r*cell
            d.line([ox-6,oy,ox+6,oy],fill=(255,0,0));d.line([ox,oy-6,ox,oy+6],fill=(255,0,0))
        d.text((4,r*cell+2),'%s  size %s  min %s'%(nm,np.round(mx-mn,3),np.round(mn,3)),fill=(255,255,0))
    d.text((4,W.height-12),'XY (side)',fill=(255,255,255));d.text((cell+4,W.height-12),'X,-Z (top)',fill=(255,255,255));d.text((2*cell+4,W.height-12),'ZY (front)',fill=(255,255,255))
    W.save(path)
