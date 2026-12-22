"""Blender (bpy/bmesh) ile oyun modeli kurma yardımcıları.
Koordinatlar oyunla aynı: +y yukarı, -z ileri. Her parça pahlanır, dokusu kendi eksenine göre serilir,
sonunda köşe başına ortam gölgesi (BVH ışınları) hesaplanıp 32 baytlık köşe biçiminde dışa aktarılır."""
import bpy,bmesh,math,random,struct,numpy as np
from mathutils import Matrix,Vector,Euler,Quaternion,noise
from mathutils.bvhtree import BVHTree
LAY={n:i for i,n in enumerate("paint wood oldwood steel iron rooftile plaster stone brick soil turf asphalt fabric burlap rubber leather skin hair terracotta concrete leaf glass meadow wicker".split())}
class M:
    """malzeme: katman, renk (sRGB), metre başına doku tekrarı, pürüz çarpanı, metal, ışıma"""
    def __init__(s,lay,col=(.735,.735,.735),uv=1.,rough=1.,metal=0.,emis=0.,mode='box',jit=.05):
        s.lay=LAY[lay];s.col=col;s.uv=uv;s.rough=rough;s.metal=metal;s.emis=emis;s.mode=mode;s.jit=jit
    def but(s,**k):
        import copy;m=copy.copy(s)
        for a,b in k.items():setattr(m,a,LAY[b] if a=='lay' else b)
        return m
def hx(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
def rot(rx=0,ry=0,rz=0):return Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(rz,4,'Z')
def TR(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1):return Matrix.Translation((x,y,z))@rot(rx,ry,rz)@Matrix.Scale(s,4)
def aim(p,q):
    """yerel +Y eksenini p->q yönüne çeviren matris (merkez p)"""
    d=(Vector(q)-Vector(p));return Matrix.Translation(p)@d.to_track_quat('Y','Z').to_matrix().to_4x4()
class Model:
    def __init__(s,seed=1):s.P=[];s.rng=random.Random(seed);s.seg=2;s.minbev=0;s.cuts=1;s.nk=1.;s.stack=[Matrix.Identity(4)]
    @property
    def X(s):return s.stack[-1]
    def push(s,m):s.stack.append(s.X@m);return s
    def pop(s):s.stack.pop()
    # --- dusuk seviye ---
    def add(s,bm,mat,xf=None,smooth=40,uv=None,tint=None,free=True,uvoff=None,w=None):
        """bm yerel koordinatta; uv yerelde kutu izdusumu ile hesaplanir"""
        bm.normal_update();bm.verts.ensure_lookup_table();V=np.array([v.co for v in bm.verts],float).reshape(-1,3)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.verts.index_update()
        F=[[v.index for v in f.verts] for f in bm.faces];V=np.array([v.co for v in bm.verts],float)
        UV=None
        if uv=='layer':
            l=bm.loops.layers.uv.active;UV=[[tuple(lp[l].uv) for lp in f.loops] for f in bm.faces]
        if free:bm.free()
        s.raw(V,F,mat,xf,smooth,UV,tint,uvoff,w)
    def raw(s,V,F,mat,xf=None,smooth=40,UV=None,tint=None,uvoff=None,w=None,N=None,C=None,ds=False):
        X=s.X@xf if xf is not None else s.X;X=np.array(X);V=np.asarray(V,float)
        c=np.array(mat.col if tint is None else tint,float)*(1+s.rng.uniform(-mat.jit,mat.jit))
        off=(s.rng.random()*7,s.rng.random()*7) if uvoff is None else uvoff
        s.P.append(dict(V=V,F=F,X=X,mat=mat,smooth=smooth,UV=UV,col=np.clip(c,0,1),off=off,w=w,N=N,C=C,ds=ds))
    # --- parcalar ---
    def box(s,x,y,z,sx,sy,sz,mat,rx=0,ry=0,rz=0,bev=.012,seg=1,**k):
        seg=min(seg,s.seg);bev=0 if bev<s.minbev else bev;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
        b=min(bev,min(sx,sy,sz)*.45)
        if b>0:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.7,affect='EDGES',clamp_overlap=True)
        s.add(bm,mat,TR(x,y,z,rx,ry,rz),**k)
    def plank(s,x,y,z,sx,sy,sz,mat,rx=0,ry=0,rz=0,bev=.008,warp=.004,**k):
        """hafif egri, uclari yipranmis tahta"""
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);D=[sx,sy,sz];ax=D.index(max(D))
        es=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co)[ax])>.5];
        if s.cuts:bmesh.ops.subdivide_edges(bm,edges=es,cuts=s.cuts)
        bmesh.ops.scale(bm,vec=D,verts=bm.verts);r=s.rng;o=[a for a in range(3) if a!=ax];ph=r.random()*6
        for v in bm.verts:
            t=v.co[ax]/D[ax];
            for a in o:v.co[a]+=warp*math.sin(t*5+ph+a)*(1 if D[a]>min(D) else .5)
        if bev>=s.minbev:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.6],offset=min(bev,min(D)*.4),segments=1,affect='EDGES',clamp_overlap=True)
        s.add(bm,mat,TR(x,y,z,rx,ry,rz),**k)
    def cyl(s,p,q,r0,mat,r1=None,n=20,bev=0,cap=True,xf=None,smooth=40,**k):
        r1=r0 if r1 is None else r1;h=(Vector(q)-Vector(p)).length;pr=[]
        if bev:pr=[(r0-bev,0),(r0-bev*.3,bev*.3),(r0,bev),(r1,h-bev),(r1-bev*.3,h-bev*.3),(r1-bev,h)]
        else:pr=[(r0,0),(r1,h)]
        if cap:pr=[(0,0)]+pr+[(0,h)]
        A=aim(p,q);s.lathe(pr,mat,n=n,xf=(xf@A if xf is not None else A),smooth=smooth,**k)
    def lathe(s,prof,mat,n=24,xf=None,a0=0,a1=2*math.pi,smooth=40,uvr=None,**k):
        """profil (r,y) y ekseni etrafinda; doku cevre boyunca u, profil boyunca v"""
        n=max(6,round(n*s.nk));V=[];F=[];U=[];full=abs(a1-a0-2*math.pi)<1e-6;m=n if full else n+1;L=[0]
        for i in range(1,len(prof)):L.append(L[-1]+math.hypot(prof[i][0]-prof[i-1][0],prof[i][1]-prof[i-1][1]))
        rm=max(p[0] for p in prof);C=(a1-a0)*rm if uvr is None else uvr
        if full and mat.uv:C=max(1,round(C*mat.uv))/mat.uv
        for r,y in prof:
            for j in range(m):a=a0+(a1-a0)*j/n;V.append((math.sin(a)*r,y,math.cos(a)*r))
        for i in range(len(prof)-1):
            if prof[i]==prof[i+1]:continue
            for j in range(n):
                j1=(j+1)%m;a,b,c,d=i*m+j,i*m+j1,(i+1)*m+j1,(i+1)*m+j;u0,u1=j/n*C,(j+1)/n*C
                if prof[i][0]<1e-7:F.append([a,c,d]);U.append([(u0,L[i]),(u1,L[i+1]),(u0,L[i+1])])
                elif prof[i+1][0]<1e-7:F.append([a,b,c]);U.append([(u0,L[i]),(u1,L[i]),(u0,L[i+1])])
                else:F.append([a,b,c,d]);U.append([(u0,L[i]),(u1,L[i]),(u1,L[i+1]),(u0,L[i+1])])
        s.raw(V,F,mat,xf,smooth,U,**k)
    def pipe(s,pts,r,mat,n=10,closed=False,smooth=50,xf=None,cap=True,sm=0,**k):
        """noktalar boyunca boru; sm>0: Catmull-Rom yumusatma"""
        P=[Vector(p) for p in pts];n=max(4,round(n*s.nk));sm=max(2,round(sm*s.nk)) if sm else 0
        if sm:
            Q=[];m=len(P);rng=range(m if closed else m-1)
            g=lambda i:P[i%m] if closed else P[max(0,min(m-1,i))]
            for i in rng:
                a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
                for t in range(sm):t/=sm;Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t))
            if not closed:Q.append(P[-1])
            P=Q
        m=len(P);R=r if callable(r) else (lambda t:r);V=[];F=[];U=[];up=None;L=0
        for i,p in enumerate(P):
            t=(P[(i+1)%m]-P[i-1]) if closed else (P[min(m-1,i+1)]-P[max(0,i-1)]);t.normalize()
            if up is None:up=t.orthogonal().normalized()
            up=(up-t*up.dot(t)).normalized();b=t.cross(up);rr=R(i/max(1,m-1))
            if i:L+=(P[i]-P[i-1]).length
            for j in range(n):a=j/n*2*math.pi;V.append(p+up*math.cos(a)*rr+b*math.sin(a)*rr)
            U.append(L)
        cu=2*math.pi*max(R(0),R(.5));UV=[]
        for i in range(m if closed else m-1):
            i1=(i+1)%m;l0=U[i];l1=U[i1] if i1 else L+(P[0]-P[-1]).length
            for j in range(n):j1=(j+1)%n;F.append([i*n+j,i*n+j1,i1*n+j1,i1*n+j]);UV.append([(j/n*cu,l0),((j+1)/n*cu,l0),((j+1)/n*cu,l1),(j/n*cu,l1)])
        if cap and not closed:F.append(list(range(n))[::-1]);UV.append([(0,0)]*n);F.append([(m-1)*n+j for j in range(n)]);UV.append([(0,0)]*n)
        s.raw(V,F,mat,xf,smooth,UV,**k)
    def ell(s,x,y,z,sx,sy,sz,mat,rx=0,ry=0,rz=0,nu=16,nv=10,**k):
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=nu,v_segments=nv,radius=.5);bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(-math.pi/2,3,'X'));bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts);s.add(bm,mat,TR(x,y,z,rx,ry,rz),smooth=180,**k)
    def extrude(s,poly,d,mat,xf=None,bev=.004,seg=1,smooth=35,**k):
        """XY düzlemindeki çokgeni z ekseninde d kadar kalinlastir (ortali)"""
        bm=bmesh.new();vs=[bm.verts.new((p[0],p[1],-d/2)) for p in poly];f=bm.faces.new(vs);bm.normal_update()
        r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)],vec=(0,0,d));bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if bev:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.7],offset=bev,segments=seg,affect='EDGES',clamp_overlap=True)
        s.add(bm,mat,xf,smooth=smooth,**k)
    def loft(s,secs,mat,xf=None,cap=True,smooth=45,**k):
        """ayni nokta sayisina sahip kapali kesitler"""
        n=len(secs[0]);V=[p for c in secs for p in c];F=[]
        for i in range(len(secs)-1):
            for j in range(n):j1=(j+1)%n;F.append([i*n+j,i*n+j1,(i+1)*n+j1,(i+1)*n+j])
        if cap:F.append(list(range(n))[::-1]);F.append([(len(secs)-1)*n+j for j in range(n)])
        bm=bmesh.new();vs=[bm.verts.new(p) for p in V]
        for f in F:
            try:bm.faces.new([vs[i] for i in f])
            except ValueError:pass
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);s.add(bm,mat,xf,smooth=smooth,**k)
    def sheet(s,fn,nu,nv,mat,xf=None,thick=0,smooth=60,scale=(1,1),tint=None,**k):
        """fn(u,v)->nokta; kumas/levha. scale: metre cinsinden doku boyu"""
        V=[];F=[];U=[]
        for j in range(nv+1):
            for i in range(nu+1):V.append(Vector(fn(i/nu,j/nv)))
        w=nu+1
        for j in range(nv):
            for i in range(nu):F.append([j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i]);U.append([(a/nu*scale[0],b/nv*scale[1]) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
        if thick:
            bm=bmesh.new();vs=[bm.verts.new(p) for p in V];l=bm.loops.layers.uv.new()
            for f,u in zip(F,U):
                q=bm.faces.new([vs[i] for i in f])
                for lp,c in zip(q.loops,u):lp[l].uv=c
            bm.normal_update();bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=thick);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);s.add(bm,mat,xf,smooth=smooth,uv='layer',tint=tint,**k)
        else:s.raw(V,F,mat,xf,smooth,U,tint=tint,ds=True,**k)
    def text(s,txt,size,depth,mat,xf=None,bev=.006,font=None):
        cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.extrude=depth/2;cu.bevel_depth=bev;cu.bevel_resolution=1;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=4
        if font:cu.font=bpy.data.fonts.load(font)
        o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);s.add(bm,mat,xf,smooth=30);bpy.data.objects.remove(o)
    # --- cikti ---
    def build(s,ao=1,aod=.7,ground=True,aomin=.25,aoK=1.,extra=None,rays=40):
        """tum parcalari birlestir -> dict(p,n,t,c,uv,x,i)"""
        AV=[];AF=[];base=0;out=[]
        for P in s.P:   # kapali parcalarda yuzler disa baksin
            V=P['V'];vol=0.;c=V.mean(0)
            for f in P['F']:
                for i in range(1,len(f)-1):vol+=np.dot(V[f[0]]-c,np.cross(V[f[i]]-c,V[f[i+1]]-c))
            if vol<0 and not P['ds']:
                P['F']=[f[::-1] for f in P['F']]
                if P['UV'] is not None:P['UV']=[u[::-1] for u in P['UV']]
        for P in s.P:
            X=P['X'];V=P['V']@X[:3,:3].T+X[:3,3];AV.append(V);AF+=[[i+base for i in f] for f in P['F']];base+=len(V)
        AV=np.concatenate(AV)
        bv=[tuple(v) for v in AV];bf=list(AF)
        if ground:g=len(bv);bv+=[(-60,ground if ground is not True else 0,-60),(60,ground if ground is not True else 0,-60),(60,ground if ground is not True else 0,60),(-60,ground if ground is not True else 0,60)];bf.append([g,g+1,g+2,g+3])
        if extra is not None:g=len(bv);bv+=[tuple(v) for v in extra[0]];bf+=[[i+g for i in f] for f in extra[1]]
        tree=BVHTree.FromPolygons(bv,bf,epsilon=0) if ao else None
        r=random.Random(3);D=[]
        for k in range(rays):
            u=(k+.5)/rays;ph=k*2.399963;st=math.sqrt(u);D.append((st*math.cos(ph),st*math.sin(ph),math.sqrt(1-u)))
        cache={}
        def aoat(p,n):
            key=(round(p[0],3),round(p[1],3),round(p[2],3),round(n[0]*4),round(n[1]*4),round(n[2]*4));a=cache.get(key)
            if a is not None:return a
            n=Vector(n);t=n.orthogonal().normalized();b=n.cross(t);o=Vector(p)+n*.004;h=0.
            for x,y,z in D:
                d=t*x+b*y+n*z;q=tree.ray_cast(o,d,aod)
                if q[0] is not None:h+=1-(q[3]/aod)**1.0*.75
            a=max(aomin,1-aoK*h/rays);cache[key]=a;return a
        p_,n_,t_,c_,uv_,x_,idx=[],[],[],[],[],[],[];s.P.sort(key=lambda q:q['ds']);cull=None;seen={};k=0
        for P in s.P:
            if P['ds'] and cull is None:cull=len(idx)
            X=P['X'];mat=P['mat'];V=P['V'];W=V@X[:3,:3].T+X[:3,3];F=P['F'];flip=np.linalg.det(X[:3,:3])<0
            sc=np.array([np.linalg.norm(X[:3,a]) for a in range(3)]);LV=V*sc
            # yuz normalleri + alan
            fn=[];
            for f in F:
                a=np.zeros(3)
                for i in range(1,len(f)-1):a+=np.cross(W[f[i]]-W[f[0]],W[f[i+1]]-W[f[0]])
                fn.append(-a if flip else a)
            fn=np.array(fn);ar=np.linalg.norm(fn,axis=1)+1e-20;un=fn/ar[:,None]
            vf=[[] for _ in range(len(V))]
            for fi,f in enumerate(F):
                for i in f:vf[i].append(fi)
            cs=math.cos(math.radians(P['smooth']));ext=np.ptp(LV,axis=0);la=int(np.argmax(ext))
            lnm=np.linalg.inv(X[:3,:3]/sc)  # dunya normalini yerele cevir (olceksiz)
            for fi,f in enumerate(F):
                n=un[fi];ln=np.abs(lnm@n);ax=int(np.argmax(ln))
                if P['UV'] is not None:uvs=[(a*mat.uv+P['off'][0],b*mat.uv+P['off'][1]) for a,b in P['UV'][fi]]
                else:
                    o=[a for a in range(3) if a!=ax]
                    if la in o:v_=la;u_=[a for a in o if a!=la][0]
                    else:u_,v_=o
                    uvs=[(LV[i][u_]*mat.uv+P['off'][0]+ax*.37,LV[i][v_]*mat.uv+P['off'][1]+ax*.21) for i in f]
                # teget: u artis yonu
                T_=np.zeros(3)
                for i in range(1,len(f)-1):
                    e1=W[f[i]]-W[f[0]];e2=W[f[i+1]]-W[f[0]];d1=np.subtract(uvs[i],uvs[0]);d2=np.subtract(uvs[i+1],uvs[0]);de=d1[0]*d2[1]-d2[0]*d1[1]
                    if abs(de)>1e-12:T_+=(e1*d2[1]-e2*d1[1])/de*abs(de)
                corner=[]
                for ci,i in enumerate(f):
                    if P['N'] is not None:cn=P['N'][i]@X[:3,:3].T
                    else:
                        cn=np.zeros(3)
                        for g in vf[i]:
                            if un[g]@n>=cs:cn=cn+fn[g]
                    cn=cn/(np.linalg.norm(cn)+1e-20);t=T_-cn*(T_@cn);l=np.linalg.norm(t)
                    t=t/l if l>1e-12 else np.array(Vector(cn).orthogonal().normalized())
                    # bitanjant isareti
                    e1=W[f[1]]-W[f[0]];e2=W[f[2]]-W[f[0]];d1=np.subtract(uvs[1],uvs[0]);d2=np.subtract(uvs[2],uvs[0]);de=d1[0]*d2[1]-d2[0]*d1[1];B=(e2*d1[0]-e1*d2[0])*(1 if de>=0 else -1);sg=1 if np.cross(cn,t)@B>=0 else -1
                    w=0 if P['w'] is None else (P['w'][i] if hasattr(P['w'],'__len__') else P['w'])
                    col=P['col'] if P['C'] is None else P['C'][i]
                    q=(tuple(np.round(W[i],4)),tuple(np.round(cn*40).astype(int)),tuple(np.round(t*30).astype(int)),sg,tuple(np.round(uvs[ci],3)),mat.lay,tuple(np.round(np.asarray(col)*255).astype(int)))
                    j=seen.get(q)
                    if j is None:
                        j=k;k+=1;seen[q]=j;a=max(getattr(mat,'aomin',0),aoat(W[i],cn)) if ao else 1.
                        p_.append(W[i]);n_.append((*cn,w));t_.append((*t,sg));c_.append((*np.clip(col,0,1),a));uv_.append(uvs[ci]);x_.append((mat.lay,min(255,round(mat.rough*127)),round(mat.metal*255),round(mat.emis*255)))
                    corner.append(j)
                if flip:corner=corner[::-1]
                for i in range(1,len(corner)-1):idx+=[corner[0],corner[i],corner[i+1]]
        return dict(p=np.array(p_,np.float32),n=np.array(n_,np.float32),t=np.array(t_,np.float32),c=np.array(c_,np.float32),uv=np.array(uv_,np.float32),x=np.array(x_,np.uint8),i=np.array(idx,np.uint32),cull=len(idx) if cull is None else cull)
def pack(m):
    """32 baytlik ic ice kose tamponu"""
    k=len(m['p']);uv=m['uv'].copy();
    # doku kaymasini ucgen bazinda bozmadan modelin tamaminda kucult
    uv-=np.floor(uv.min(0));assert np.abs(uv).max()<63,('uv',np.abs(uv).max())
    a=np.zeros(k,np.dtype([('p','<f4',3),('n','i1',4),('t','i1',4),('c','u1',4),('uv','<i2',2),('x','u1',4)]))
    a['p']=m['p'];a['n']=np.round(np.clip(m['n'],-1,1)*127);a['t']=np.round(m['t']*127);a['c']=np.round(m['c']*255);a['uv']=np.round(uv*512);a['x']=m['x'];return a.tobytes()
def stats(n,m):print(f"{n:16s} kose {len(m['p']):6d} ucgen {len(m['i'])//3:6d} (kapali {m['cull']//3}) kutu {m['p'].min(0).round(2)} {m['p'].max(0).round(2)}",flush=True)
