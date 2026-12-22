"""İnsan gövdesi: MakeHuman/MPFB temel ağı (CC0) + şekil hedefleri + iskelet. Poz verme (IK) ve kıyafet kabukları burada."""
import json,gzip,os
from blib import *
D=os.environ.get('MPFB','/home/claude/ext/mpfb2/src/mpfb/data/')
def nrm(v):v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-12)
def rotab(a,b):
    a,b=nrm(a),nrm(b);q=Vector(a).rotation_difference(Vector(b));return np.array(q.to_matrix())
def axang(ax,an):return np.array(Matrix.Rotation(an,3,Vector(nrm(ax))))
class Human:
    def __init__(s,targets):
        V=[];F=[];FG=[];g='';VG={}
        for l in open(D+'3dobjs/base.obj'):
            if l.startswith('v '):V.append([float(q) for q in l.split()[1:4]])
            elif l.startswith('g '):g=l.split()[1]
            elif l.startswith('f '):f=[int(q.split('/')[0])-1 for q in l.split()[1:]];F.append(f);FG.append(g);VG.setdefault(g,set()).update(f)
        s.V0=np.array(V);s.F=F;s.FG=FG;s.VG={k:np.array(sorted(v)) for k,v in VG.items()};s.D={}
        for t,w in targets.items():s.V0=s.V0+w*s.target(t)
        y0=s.V0[s.VG['joint-ground']].mean(0)[1];s.V0=(s.V0-[0,y0,0])*.1*[-1,1,-1]   # metre, -z'ye bakar
        r=json.load(open(D+'rigs/standard/rig.default.json'));r=r.get('bones',r);s.B=r;s.par={b:r[b]['parent'] for b in r};s.order=[];done=set()
        while len(s.order)<len(r):
            for b in r:
                if b not in done and (not s.par[b] or s.par[b] in done):s.order.append(b);done.add(b)
        W=json.load(open(D+'rigs/standard/weights.default.json'))['weights'];s.bi={b:i for i,b in enumerate(s.order)};s.W=np.zeros((len(s.V0),len(r)))
        for b,l in W.items():
            if b in s.bi:
                for i,w in l:s.W[i,s.bi[b]]=w
        q=s.W.sum(1);s.W[q<1e-6,s.bi['root']]=1;s.W/=s.W.sum(1,keepdims=True)
        s.kids={b:[b] for b in r}
        for b in s.order:
            p=s.par[b]
            while p:s.kids[p].append(b);p=s.par[p]
        s.H={b:s.jp(r[b]['head']) for b in r};s.T={b:s.jp(r[b]['tail']) for b in r};s.reset()
    def target(s,t):
        d=np.zeros((19158,3))
        for l in gzip.open(D+'targets/'+t+'.target.gz','rt'):
            if l[0]=='#' or not l.strip():continue
            a=l.split();d[int(a[0])]=[float(q) for q in a[1:4]]
        return d
    def expr(s,t,w=1.):return w*s.target(t)*.1*[-1,1,-1]
    def jp(s,e):
        st=e['strategy']
        if st=='CUBE':return s.V0[s.VG[e['cube_name']]].mean(0)
        if st=='VERTEX':return s.V0[e['vertex_index']]
        if st=='MEAN':return s.V0[e['vertex_indices']].mean(0)
        raise ValueError(st)
    # --- poz ---
    def reset(s):s.G={b:np.eye(4) for b in s.order}
    def h(s,b):return (s.G[b]@[*s.H[b],1])[:3]
    def t(s,b):return (s.G[b]@[*s.T[b],1])[:3]
    def rot(s,b,R,only=None,pivot=None):
        p=s.h(b) if pivot is None else np.asarray(pivot);M_=np.eye(4);M_[:3,:3]=R;M_[:3,3]=p-R@p
        for k in s.kids[b]:s.G[k]=M_@s.G[k]
    def move(s,d,b='root'):
        for k in s.kids[b]:s.G[k][:3,3]+=d
    def limb(s,a,b,c,tgt,pole):
        """iki kemikli IK: a (omuz/kalca) b (dirsek/diz) c (bilek)"""
        S,E,W=s.h(a),s.h(b),s.h(c);l1=np.linalg.norm(E-S);l2=np.linalg.norm(W-E);tgt=np.asarray(tgt,float);d=tgt-S;L=np.linalg.norm(d);L=min(L,(l1+l2)*.998);u=nrm(d)
        x=(l1*l1-l2*l2+L*L)/(2*L);y=math.sqrt(max(0,l1*l1-x*x));po=np.asarray(pole,float);po=nrm(po-u*(po@u));E2=S+u*x+po*y;W2=S+u*L
        s.rot(a,rotab(E-S,E2-S));E=s.h(b);W=s.h(c);s.rot(b,rotab(W-E,W2-E));return W2
    def hand(s,sd,fdir,palm):
        """el yonu: parmak yonu fdir, avuc ici normali palm. donmenin yarisi on kola dagitilir"""
        w='wrist.'+sd;k3=s.h('finger3-1.'+sd);wr=s.h(w);k2=s.h('finger2-1.'+sd);k5=s.h('finger5-1.'+sd);f=nrm(k3-wr);sg=1 if sd=='L' else -1
        side=nrm(k2-k5);pn=nrm(np.cross(f,side))*(sg);pn=nrm(pn-f*(pn@f))
        f2=nrm(fdir);p2=np.asarray(palm,float);p2=nrm(p2-f2*(p2@f2));A=np.stack([f,pn,np.cross(f,pn)],1);B=np.stack([f2,p2,np.cross(f2,p2)],1);R=B@A.T
        # burulmayi on kola yay
        q=Matrix(R.tolist()).to_quaternion();ax=nrm(wr-s.h('lowerarm01.'+sd));v=np.array([q.x,q.y,q.z]);tw=2*math.atan2(v@ax,q.w);tw=(tw+math.pi)%(2*math.pi)-math.pi
        s.rot('lowerarm02.'+sd,axang(ax,tw*.55));s.rot(w,R@axang(ax,tw*.55).T);return tw
    def curl(s,sd,a,thumb=(0,0,0),spread=0.,thumbopp=0.):
        """parmak bukme: a = {2..5:(k1,k2,k3)} radyan"""
        wr=s.h('wrist.'+sd);sg=1 if sd=='L' else -1
        side=nrm(s.h('finger2-1.'+sd)-s.h('finger5-1.'+sd));f=nrm(s.h('finger3-1.'+sd)-wr);pn=nrm(np.cross(f,side))*sg
        for i in(2,3,4,5):
            for j in(1,2,3):
                b=f'finger{i}-{j}.{sd}';d=nrm(s.t(b)-s.h(b));ax=nrm(np.cross(d,pn)) if abs(d@pn)<.98 else side
                ax=nrm(side*(1 if np.cross(side,f)@pn>0 else -1));s.rot(b,axang(ax,a[i][j-1]))
        # basparmak: avuca dogru
        b='finger1-1.'+sd;d=nrm(s.t(b)-s.h(b));s.rot(b,axang(f*(1 if np.cross(f,-side*1.)@pn>0 else -1)*-1,thumbopp))
        for j,an in zip((1,2,3),thumb):
            b=f'finger1-{j}.{sd}';d=nrm(s.t(b)-s.h(b));to=nrm(-side*.8+pn*.6);ax=np.cross(d,to)
            if np.linalg.norm(ax)>.05:s.rot(b,axang(ax,an))
    def skin(s,V=None,W=None):
        V=s.V0 if V is None else V;W=s.W if W is None else W;G=np.stack([s.G[b] for b in s.order]);M_=np.tensordot(W,G,axes=(1,0));return np.einsum('nij,nj->ni',M_[:,:3,:3],V)+M_[:,:3,3]
def sub(F,keep):
    """yuz listesinden kose altkumesi -> (yeni yuzler, eski kose indisleri)"""
    F=[F[i] for i in keep];ids=np.unique(np.concatenate([np.array(f) for f in F]));m={int(v):i for i,v in enumerate(ids)};return [[m[v] for v in f] for f in F],ids
def adj(F,n):
    A=[set() for _ in range(n)]
    for f in F:
        for i,v in enumerate(f):A[v].add(f[i-1]);A[f[i-1]].add(v)
    return [np.array(sorted(a),int) for a in A]
def vnorm(V,F):
    N=np.zeros_like(V)
    for f in F:
        n=np.zeros(3)
        for i in range(1,len(f)-1):n+=np.cross(V[f[i]]-V[f[0]],V[f[i+1]]-V[f[0]])
        for v in f:N[v]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def smooth(V,F,it,k=.5,fix=None):
    A=adj(F,len(V));V=V.copy();E=np.array([(i,j) for i,a in enumerate(A) for j in a]);dg=np.bincount(E[:,0],minlength=len(V))[:,None]
    for _ in range(it):
        S=np.zeros_like(V);np.add.at(S,E[:,0],V[E[:,1]]);M_=S/np.maximum(dg,1);D_=(M_-V)*k
        if fix is not None:D_[fix]=0
        V+=D_
    return V
def border(F):
    c={}
    for f in F:
        for i in range(len(f)):e=(f[i-1],f[i]);c[tuple(sorted(e))]=c.get(tuple(sorted(e)),0)+1
    return [e for e,n in c.items() if n==1]
def decim(V,F,ratio,W,C=None,keepb=True):
    """Blender decimate; agirlik/renk en yakin eski koseden"""
    me=bpy.data.meshes.new('d');me.from_pydata([tuple(v) for v in V],[],F);o=bpy.data.objects.new('d',me);bpy.context.collection.objects.link(o);md=o.modifiers.new('x','DECIMATE');md.ratio=ratio;md.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=e.to_mesh();V2=np.array([v.co for v in m2.vertices]);F2=[list(p.vertices) for p in m2.polygons];bpy.data.objects.remove(o)
    from scipy.spatial import cKDTree;d,i=cKDTree(V).query(V2,k=3);w=1/(d+1e-5);w/=w.sum(1,keepdims=True);W2=(W[i]*w[...,None]).sum(1);C2=None if C is None else C[i[:,0]];return V2,F2,W2,C2
def preview(parts,out,cam,look,res=(560,560),lens=50,samples=24):
    """parts: [(V,F,renkler)] hizli Cycles onizleme"""
    sc=bpy.context.scene
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    B=lambda p:(p[0],-p[2],p[1])
    for V,F,C in parts:
        me=bpy.data.meshes.new('m');me.from_pydata([B(v) for v in V],[],F);a=me.color_attributes.new('c','FLOAT_COLOR','POINT');C=np.asarray(C,float)
        if C.ndim==1:C=np.tile(C[:3],(len(V),1))
        a.data.foreach_set('color',np.concatenate([C[:,:3]**2.2,np.ones((len(V),1))],1).ravel());me.shade_smooth();o=bpy.data.objects.new('m',me);sc.collection.objects.link(o)
        mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.55;n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name='c';nt.links.new(n.outputs[0],p.inputs['Base Color']);me.materials.append(mt)
    for loc,e,sz in(((-2.5,3,4),260,2.),((3,2.5,2),90,3)):
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;o=bpy.data.objects.new('l',l);o.location=Vector(B(look))+Vector(loc);o.rotation_euler=(Vector(B(look))-o.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w') if not sc.world else sc.world;sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);o.location=B(cam);o.rotation_euler=(Vector(B(look))-Vector(B(cam))).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=out;sc.render.image_settings.file_format='JPEG';sc.view_settings.view_transform='Standard';bpy.ops.render.render(write_still=True)
MOE_T={'macrodetails/caucasian-male-old':1.,'macrodetails/universal-male-old-averagemuscle-averageweight':.55,'macrodetails/universal-male-old-averagemuscle-maxweight':.45,'nose/nose-scale-horiz-incr':.45,'nose/nose-volume-incr':.6,'nose/nose-point-width-incr':.5,'ears/l-ear-scale-incr':.35,'ears/r-ear-scale-incr':.35,'head/head-round':.4,'head/head-age-incr':.25}
MAN_T={'macrodetails/caucasian-male-young':1.,'macrodetails/universal-male-young-averagemuscle-averageweight':1.,'head/head-square':.25,'chin/chin-prominent-incr':.2}
if __name__=='__main__':
    H=Human(MOE_T);print('boy',H.V0[H.VG['body']][:,1].max(),{b:H.H[b].round(3) for b in('upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','upperleg01.L','lowerleg01.L','foot.L','head','neck01')})
    k=[i for i,g in enumerate(H.FG) if g=='body'];F,ids=sub(H.F,k);print(len(ids),len(F));hy=H.H['head'][1]+.06
    preview([(H.V0[ids],F,(.85,.62,.5))],'/home/claude/work/h1.jpg',(.35,hy,-.75),(0,hy,-.05))
