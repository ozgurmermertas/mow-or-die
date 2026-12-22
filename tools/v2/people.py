"""Moe (dükkancı) ve bahçıvan (sürücü / oyuncu gölgesi / eller). Kıyafetler gövdeden türetilmiş kabuklar."""
from human import *
from scipy.spatial import cKDTree
hs=lambda H,names:H.W[:,[H.bi[b] for b in names if b in H.bi]].sum(1)
def groups(H):
    al=list(H.order);L=lambda *p:[b for b in al if any(b.startswith(q) for q in p)]
    G=dict(hand=hs(H,L('wrist','metacarpal','finger')),fore=hs(H,L('lowerarm')),upper=hs(H,L('upperarm')),foot=hs(H,L('foot','toe')),shin=hs(H,L('lowerleg')),thigh=hs(H,L('upperleg')),neck=hs(H,L('neck')))
    headb=[b for b in H.kids['head']];G['head']=hs(H,headb);return G
class Person:
    def __init__(s,H):
        s.H=H;s.G=groups(H);s.parts=[];s.bodyF=[f for f,g in zip(H.F,H.FG) if g=='body'];V=H.V0;s.N=vnorm(V,s.bodyF)
        s.eye={d:V[H.VG[f'helper-{d}-eye']] for d in 'lr'};s.ec={d:(e.max(0)+e.min(0))/2 for d,e in s.eye.items()};hd=np.where(s.G['head']>.5)[0];s.hd=hd
        c=hd[np.abs(V[hd,0])<.012];s.nose=V[c[np.argmin(V[c,2])]];s.mouth=(H.H['oris05']+H.H['oris01']+H.T['oris05']+H.T['oris01'])/4 if 0 else V[c[np.argmin(np.abs(V[c,1]-(s.nose[1]-.040))+10*(V[c,2]>s.nose[2]+.05))]];ch=c[(V[c,1]<s.mouth[1]-.02)&(V[c,2]<s.mouth[2]+.03)];s.chin=V[ch[np.argmin(V[ch,1])]];s.top=V[hd,1].max();s.ear=V[hd[np.argmax(np.abs(V[hd,0]))]];s.tree=cKDTree(V[:len(V)])
        ids=np.unique(np.concatenate([np.array(f) for f in s.bodyF]));s.bt=cKDTree(V[ids]);s.bids=ids
    def add(s,V,F,mat,W=None,C=None,uv=1.,ds=False,rigid=None,smoothn=180,name='',up=None):
        """W yoksa: rigid kemik ya da en yakin govde kosesi"""
        V=np.asarray(V,float)
        if W is None:
            if rigid:W=np.zeros((len(V),len(s.H.order)));W[:,s.H.bi[rigid]]=1
            else:d,i=s.bt.query(V,k=4);w=1/(d+1e-4);w/=w.sum(1,keepdims=True);W=(s.H.W[s.bids[i]]*w[...,None]).sum(1)
        s.parts.append(dict(V=V,F=F,mat=mat,W=W,C=C,uv=uv,ds=ds,name=name,sm=smoothn,up=up));return s.parts[-1]
    def frommodel(s,m,rigid=None,W=None):
        """blib.Model parcalarini kiside kullan (rest koordinatinda)"""
        for P in m.P:
            X=P['X'];V=P['V']@X[:3,:3].T+X[:3,3];p=s.add(V,P['F'],P['mat'],rigid=rigid,ds=P['ds'],smoothn=P['smooth']);p['UV']=P['UV'];p['col']=P['col']
    def region(s,mask,mode='all'):
        return [f for f in s.bodyF if (all if mode=='all' else any)(mask[i] for i in f)]
    def shell(s,mask,off,mat,it=6,name='',lap=None,fold=None,uv=1.,dec=None,hem=.006,mode='all'):
        """govdeden kumas kabugu: normal boyunca offset + yumusatma + kirisik"""
        H=s.H;F=s.region(mask,mode);F2,ids=sub(F,range(len(F)));V=H.V0[ids];N=s.N[ids];o=off(V) if callable(off) else off
        V2=V+N*np.asarray(o).reshape(-1,1) if np.ndim(o) else V+N*o
        V2=smooth(V2,F2,it,.5);
        d=((V2-V)*N).sum(1);mn=.006;V2+=N*np.maximum(0,mn-d)[:,None]
        if lap is not None:V2=lap(V2,ids)
        if fold is not None:V2=V2+vnorm(V2,F2)*fold(V2,ids)[:,None]
        W=H.W[ids]
        be=border(F2);nb={}
        for a,b in be:nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
        for _ in range(14):
            q={v:V2[v]*.4+np.mean([V2[w] for w in n_],0)*.6 for v,n_ in nb.items() if len(n_)==2}
            for v,p in q.items():V2[v]=p
        inner=np.ones(len(V2),bool);inner[list(nb)]=False;V2=smooth(V2,F2,2,.5,fix=~inner)
        # etek ucu: kenari iceri kivir
        bd=border(F2);n=len(V2);bi=sorted({v for e in bd for v in e});mp={v:n+k for k,v in enumerate(bi)};Nn=vnorm(V2,F2);V3=np.vstack([V2,V2[bi]-Nn[bi]*hem*2.2]);W3=np.vstack([W,W[bi]]);F3=F2+[[a,b,mp[b],mp[a]] for a,b in bd]
        if dec:V3,F3,W3,_=decim(V3,F3,dec,W3)
        p=s.add(V3,F3,mat,W=W3,uv=uv,name=name);p['keep']=True;return p
    def eyes(s,iris):
        for d in 'lr':
            F=[f for f,g in zip(s.H.F,s.H.FG) if g==f'helper-{d}-eye'];F2,ids=sub(F,range(len(F)));V=s.H.V0[ids];c=s.ec[d];r=np.ptp(V[:,1])/2
            # duzgun kure: kutbu bakis yonunde, iris/gozbebegi halkali
            m=[];n=18;prof=[0,.17,.20,.33,.42,.47,.52,.8,1.3];VV=[];C=[];col=dict(p=hx('#0b0b0d'),i=iris,e=tuple(v*.45 for v in iris),w=hx('#ece6dd'));cl=['p','p','i','i','e','e','w','w','w']
            for a,k in zip(prof,cl):
                for j in range(n):t=j/n*6.2832;VV.append(c+r*1.0*np.array([math.sin(a)*math.sin(t),math.sin(a)*math.cos(t),-math.cos(a)]));C.append(col[k])
            FF=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(prof)-1) for j in range(n)];s.add(np.array(VV),FF,M('skin',uv=6,rough=.10,jit=0),C=np.array(C),rigid='head',name='eye')
    def strands(s,roots,dirs,length,w,mat,seg=2,rigid='head',droop=.4,seed=1,C=None):
        r=random.Random(seed);V=[];F=[];CC=[]
        for k,(p,d) in enumerate(zip(roots,dirs)):
            L=length*r.uniform(.6,1.25);d=nrm(d+np.array([r.gauss(0,.18) for _ in range(3)]));t=nrm(np.cross(d,[r.gauss(0,1),.2,r.gauss(0,1)]));b=np.cross(d,t);b0=len(V)
            for i in range(seg+1):
                q=i/seg;c=p+d*L*q+np.array([0,-1,0])*droop*L*q*q;ww=w*(1-q*.85)
                for a in(0,2.09,4.19):V.append(c+(t*math.cos(a)+b*math.sin(a))*ww)
            for i in range(seg):
                for j in range(3):F.append([b0+i*3+j,b0+i*3+(j+1)%3,b0+(i+1)*3+(j+1)%3,b0+(i+1)*3+j])
            if C is not None:c_=np.array(C)*r.uniform(.82,1.12);CC+=[np.clip(c_*(.8+.25*i/seg),0,1) for i in range(seg+1) for _ in range(3)]
        return s.add(np.array(V),F,mat,rigid=rigid,C=np.array(CC) if C is not None else None)
    def head(s,skin,hide=None,dec=None,yneck=None):
        """bas+boyun, kose renkleri: dudak, yanak, burun, goz cevresi"""
        H=s.H;V=H.V0;yn=yneck if yneck is not None else H.H['neck01'][1]-.05;mask=(V[:,1]>yn)&(np.abs(V[:,0])<.14)&(s.G['upper']<.05)
        if hide is not None:mask&=~hide
        F=s.region(mask);F2,ids=sub(F,range(len(F)));P=V[ids];base=np.array(skin);C=np.tile(base,(len(P),1));g=lambda c,r:np.exp(-(((P-c)/r)**2).sum(1))[:,None]
        red=np.array([.80,.36,.30]);C=C+(red-C)*.34*g(s.nose+[0,-.004,.01],[.022,.018,.03]);
        for sg in(-1,1):C=C+(red-C)*.24*g(np.array([sg*.048,s.nose[1]+.004,s.nose[2]+.045]),[.024,.02,.05]);C=C+(np.array([.60,.38,.34])-C)*.30*g(s.ec['l' if s.ec['l'][0]*sg>0 else 'r']+[0,-.004,-.012],[.022,.013,.03]);C=C+(red-C)*.25*g(np.array([sg*abs(s.ear[0]),s.ear[1],s.ear[2]]),[.02,.03,.03])
        lip=g(s.mouth+[0,0,-.012],[.026,.0085,.03]);C=C+(np.array([.66,.32,.28])-C)*np.clip(lip*1.3,0,.75);s.headids=ids
        W=H.W[ids];VV=P
        if dec:VV,F2,W,C=decim(P,F2,dec,W,C)
        p=s.add(VV,F2,M('skin',uv=5,rough=1.,jit=0),W=W,C=C,name='head');p['ids']=ids if not dec else None;p['keep']=True;return p
    # --- cikti ---
    def bake(s,frames,ao=True,aod=.35,exprs=None,extra=None,ground=None):
        """frames: poz fonksiyonlari listesi -> ortak topoloji + kare basina p,n"""
        H=s.H;idx=[];src=[];uvA=[];X=[];C=[];rng=random.Random(5);off=0;Ps=[]
        poses=[]
        for fi,f in enumerate(frames):
            H.reset();f(H);poses.append({b:g.copy() for b,g in H.G.items()})
        frV=[[] for _ in frames];frN=[[] for _ in frames];kull=[]
        for part in sorted(s.parts,key=lambda q:q['ds']):
            V=part['V'];F=part['F'];mat=part['mat'];n=len(V)
            col=part.get('col',np.clip(np.array(mat.col)*(1+rng.uniform(-mat.jit,mat.jit)),0,1));uo=(rng.random()*3,rng.random()*3);tot=0;c=V.mean(0)
            for f in F:
                for i in range(1,len(f)-1):tot+=np.dot(V[f[0]]-c,np.cross(V[f[i]]-c,V[f[i+1]]-c))
            UV=part.get('UV')
            if tot<0 and not part['ds'] and not part.get('keep'):
                F=[f[::-1] for f in F];UV=None if UV is None else [u[::-1] for u in UV]
            # yumusaklik: aciya gore kose bolme (rest)
            fn=[]
            for f in F:
                a=np.zeros(3)
                for i in range(1,len(f)-1):a+=np.cross(V[f[i]]-V[f[0]],V[f[i+1]]-V[f[0]])
                fn.append(a)
            fn=np.array(fn);un=fn/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-20);hard=part['sm']<170;cs=math.cos(math.radians(min(179,part['sm'])));vf=[[] for _ in range(n)]
            for fi,f in enumerate(F):
                for i in f:vf[i].append(fi)
            seen={};loc=[];nset=[]
            for fi,f in enumerate(F):
                ax=int(np.argmax(np.abs(un[fi])));corner=[]
                for ci,i in enumerate(f):
                    if UV is not None:u=(UV[fi][ci][0]*mat.uv+uo[0],UV[fi][ci][1]*mat.uv+uo[1])
                    else:o=[(2,1),(0,2),(0,1)][ax];u=(V[i][o[0]]*mat.uv+uo[0]+ax*.3,V[i][o[1]]*mat.uv+uo[1])
                    ns=tuple(g for g in vf[i] if un[g]@un[fi]>=cs) if hard else None;k=(i,round(u[0],3),round(u[1],3),ns);j=seen.get(k)
                    if j is None:j=len(loc);seen[k]=j;loc.append(i);nset.append(ns);uvA.append(u);X.append((mat.lay,min(255,round(mat.rough*127)),round(mat.metal*255),round(mat.emis*255)));C.append(col if part['C'] is None else part['C'][i])
                    corner.append(j)
                for i in range(1,len(corner)-1):idx.append((part['ds'],off+corner[0],off+corner[i],off+corner[i+1]))
            loc=np.array(loc);src.append((loc,part));
            for q in range(len(frames)):
                H.G=poses[q];VV=V
                if exprs and exprs[q] is not None and part.get('ids') is not None:VV=V+exprs[q][part['ids']]
                P=H.skin(VV,part['W']);f2=np.array([np.sum([np.cross(P[f[i]]-P[f[0]],P[f[i+1]]-P[f[0]]) for i in range(1,len(f)-1)],0) for f in F])
                if hard:Nn=np.array([f2[list(ns)].sum(0) for ns in nset])
                else:
                    Nv=np.zeros((n,3))
                    for f,a in zip(F,f2):Nv[f]+=a
                    Nn=Nv[loc]
                frV[q].append(P[loc]);frN[q].append(Nn/(np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12))
            off+=len(loc)
        frV=[np.vstack(a) for a in frV];frN=[np.vstack(a) for a in frN];uvA=np.array(uvA);cull=3*sum(1 for t in idx if not t[0]);I=np.array([t[1:] for t in idx])
        # teget (kare 0)
        P=frV[0];N=frN[0];T_=np.zeros_like(P);B_=np.zeros_like(P);a,b,c=I.T;e1=P[b]-P[a];e2=P[c]-P[a];d1=uvA[b]-uvA[a];d2=uvA[c]-uvA[a];de=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];q=np.sign(de)[:,None]
        t=(e1*d2[:,1:2]-e2*d1[:,1:2])*q;bb=(e2*d1[:,0:1]-e1*d2[:,0:1])*q
        for v in(a,b,c):np.add.at(T_,v,t);np.add.at(B_,v,bb)
        T_-=N*(T_*N).sum(1,keepdims=True);l=np.linalg.norm(T_,axis=1,keepdims=True);T_=np.where(l>1e-12,T_/np.maximum(l,1e-12),np.cross(N,[.3,.9,.1]));sg=np.where((np.cross(N,T_)*B_).sum(1)>=0,1,-1)
        A=np.ones(len(P))
        if ao:
            bv=[tuple(v) for v in P];bf=I.tolist()
            if extra is not None:g=len(bv);bv+=[tuple(v) for v in extra[0]];bf+=[[i+g for i in f] for f in extra[1]]
            tr=BVHTree.FromPolygons(bv,bf);R=28;D_=[(math.sqrt((k+.5)/R)*math.cos(k*2.399963),math.sqrt((k+.5)/R)*math.sin(k*2.399963),math.sqrt(1-(k+.5)/R)) for k in range(R)]
            for k in range(len(P)):
                n=Vector(N[k]);u=n.orthogonal().normalized();w=n.cross(u);o=Vector(P[k])+n*.009;h=0
                for x,y,z in D_:
                    r_=tr.ray_cast(o,u*x+w*y+n*z,aod)
                    if r_[0] is not None:h+=1-r_[3]/aod*.8
                A[k]=max(.22,1-.95*h/R)
        C=np.clip(np.array(C),0,1);hw=np.concatenate([part['W'][loc][:,[H.bi[b] for b in H.kids['head']]].sum(1)+part['W'][loc][:,[H.bi[b] for b in('neck02','neck03')]].sum(1)*.5 for loc,part in src])
        return dict(P=frV,N=frN,t=np.hstack([T_,sg[:,None]]),c=np.hstack([C,A[:,None]]),uv=uvA,x=np.array(X,np.uint8),i=I.ravel().astype(np.uint32),cull=cull,hw=hw)
def hairshell(s,mask,thick,mat,col,seed=1,it=2,noise_=.35,down=0.,dec=.24):
    """yuz/sac bolgesi: kalinlik haritali, gurultulu kabuk"""
    H=s.H;F=s.region(mask(H.V0)>0.02);F2,ids=sub(F,range(len(F)));V=H.V0[ids];
    # bir kez alt bol
    bm=bmesh.new();vs=[bm.verts.new(v) for v in V];
    for f in F2:
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True);bm.verts.index_update();V=np.array([v.co for v in bm.verts]);F2=[[v.index for v in f.verts] for f in bm.faces];bm.free()
    d,i=s.bt.query(V);N=smooth(s.N[s.bids[i]],F2,2);N/=np.linalg.norm(N,axis=1,keepdims=True);k=np.clip(mask(V),0,1);bi={v for e in border(F2) for v in e}
    for b in bi:k[b]=0
    k=smooth(k[:,None],F2,1)[:,0];nz=np.array([noise.noise(Vector(v*[90,28,90])+Vector((seed,0,0))) for v in V])*noise_+np.array([noise.noise(Vector(v*[240,60,240]))for v in V])*noise_*.5
    V2=V+N*(thick*k*(1+nz)-.0015*(k<.02))[:,None]+np.array([0,-1,0])*(down*k*k)[:,None];C=np.clip(np.array(col)[None]*(.80+.22*k+.35*nz)[:,None],0,1);V3,F3,_,C3=decim(V2,F2,dec,np.ones((len(V2),1)),C);p=s.add(V3,F3,mat,rigid='head',C=C3);p['keep']=True;return p,V2,k,N
def moe():
    H=Human({**MOE_T,**{'expression/units/caucasian/'+k:v for k,v in MOE_E.items()}});s=Person(H);V=H.V0;G=s.G;skin=hx('#dda283');WHT=hx('#ece8df');H_=M('hair',uv=9,rough=1.1,jit=0)
    yw=H.H['upperleg01.L'][1];e0=(s.ec['l'][1]+s.ec['r'][1])/2;s.head(skin,hide=(V[:,1]>e0+.075)|((V[:,1]>e0-.005)&(V[:,2]>s.ear[2]+.03)),yneck=H.H['neck01'][1]-.03);s.eyes(hx('#5d86a0'))
    e=s.ec;ey=(e['l'][1]+e['r'][1])/2;ez=e['l'][2];nz=s.nose;mo=s.mouth;ch=s.chin;ex=abs(e['l'][0])
    print('goz',e['l'].round(3),'burun',nz.round(3),'agiz',mo.round(3),'cene',ch.round(3),'tepe',round(s.top,3),'kulak',s.ear.round(3))
    # --- sakal: sakak - cene - biyik ---
    zc=(s.ear[2]+nz[2])/2
    def beard(P):
        y=P[:,1];x=np.abs(P[:,0]);z=P[:,2];side=ss_(s.ear[2]+.005,s.ear[2]-.02,z);line=nz[1]-.030-(.0)+.045*ss_(.035,.070,x);b=ss_(line+.012,line-.008,y)*side*ss_(ch[1]-.050,ch[1]-.018,y)*(G_near(P,'head')>.3)
        lipz=np.exp(-((x/.030)**4+((y-mo[1]+.001)/.0115)**4));mus=ss_(nz[1]-.012,nz[1]-.022,y)*ss_(mo[1]-.001,mo[1]+.006,y)*ss_(.050,.030,x)*(z<ez+.03)
        return np.clip(np.maximum(b*(1-1.*lipz)*(.55+.6*ss_(.05,.0,x)*ss_(mo[1],ch[1],y)),mus*.8),0,1)
    def G_near(P,g):d,i=s.bt.query(P);return G[g][s.bids[i]]
    _,VB,kB,NB=hairshell(s,beard,.026,H_,WHT,2,down=.012)
    r=np.random.default_rng(3);w=np.clip(kB-.25,0,1);pi_=r.choice(len(VB),260,p=w/w.sum());p=VB[pi_];d=NB[pi_]*.55+np.array([0,-1.,0])+np.stack([np.sign(p[:,0])*.15,0*p[:,0],0*p[:,0]],1);s.strands(p-NB[pi_]*.004,d,.024,.0017,H_,C=WHT,seed=4)
    # biyik uclari
    for sg in(-1,1):
        q=[np.array([sg*(.004+.034*t),mo[1]+.0165-.014*t*t,mo[2]-.006+.024*t**1.6]) for t in np.linspace(0,1,80)];q=np.array([[a[0],a[1],a[2]] for a in q])+r.normal(0,.0032,(80,3))*[.6,1,.5];s.strands(q,np.tile([sg*.75,-.55,-.22],(80,1)),.022,.0021,H_,C=hx('#f4f1ea'),seed=6+sg,droop=.3)
    # saclar (yan + ense)
    def hair(P):
        y=P[:,1];z=P[:,2];x=np.abs(P[:,0]);er=np.exp(-(((P[:,2]-s.ear[2])/.022)**2+((y-s.ear[1])/.034)**2))*(x>.062);return ss_(ez+.055,ez+.075,z)*ss_(s.ear[1]-.055,s.ear[1]-.02,y)*(1-er)*(G_near(P,'head')>.3)
    hairshell(s,hair,.016,H_,WHT,5,down=.004)
    # kaslar
    for sg in(-1,1):
        c=e['l' if e['l'][0]*sg>0 else 'r'];q=[]
        for k in range(60):
            t=r.random();x=c[0]+sg*(-.021+.046*t);y=c[1]+.0235+.006*math.sin(t*3.0)+r.normal(0,.0024);d_,i=s.bt.query([x,y,c[2]-.03]);q.append(V[s.bids[i]]*[0,0,1]+[x,y,-.0035])
        s.strands(q,np.tile([sg*.75,.18,-.62],(60,1)),.0125,.0017,H_,C=WHT,seed=11+sg,droop=.2)
    # --- gozluk ---
    m=Model(1);WR=M('steel',hx('#b08d4a'),uv=4,metal=1,rough=.6);gz=ez-.030;gy=ey-.003
    for sg in(-1,1):m.pipe([(sg*(ex+.002)+math.cos(a/22*6.283)*.0235,gy+math.sin(a/22*6.283)*.0215,gz+.004*abs(math.cos(a/22*6.283))*0) for a in range(22)],.0014,WR,n=6,closed=True);m.pipe([(sg*(ex+.025),gy+.004,gz),(sg*(abs(s.ear[0])-.004),gy+.006,gz+.02),(sg*(abs(s.ear[0])-.002),gy+.004,s.ear[2]-.005),(sg*(abs(s.ear[0])-.006),gy-.016,s.ear[2]+.012)],.0013,WR,n=5,sm=3)
    m.pipe([(-ex+.0215,gy+.004,gz),(0,gy+.0095,gz-.004),(ex-.0215,gy+.004,gz)],.0014,WR,n=5,sm=4);s.frommodel(m,rigid='head')
    # --- kasket ---
    TW=M('fabric',hx('#6a7466'),uv=2.2,rough=1);cy=ey+.055;hx_=.0
    sk=V[s.hd];sk=sk[sk[:,1]>cy-.005];cx0=np.abs(sk[:,0]).max();zf_,zb=sk[:,2].min(),sk[:,2].max();cc=np.array([0,cy,(zf_+zb)/2]);rx_,rz_=cx0+.010,(zb-zf_)/2+.012
    def cap(u,v):
        a=u*6.2832;t=v;f=.5+.5*math.cos(a);# on taraf f=1 (z-)
        bul=1+.16*math.sin(min(1,t*1.5)*math.pi)*(1-.35*f);q=t*math.pi/2;rr=math.cos(q)**.62*bul;y=.090*math.sin(q)-.016*f*math.sin(q)*(1)+.012*(1-f)*math.sin(q)
        fold=.0022*math.sin(a*8)*math.sin(q*2);return(cc[0]+math.sin(a)*(rx_*rr+fold),cc[1]+y+.004*math.cos(a)*-1,cc[2]-math.cos(a)*(rz_*rr+fold)-.010*f*math.sin(q*2))
    m=Model(2);m.sheet(cap,32,9,TW,smooth=180,scale=(.6,.14));m.P[-1]['ds']=False
    m.pipe([cap(i/32,0.) for i in range(32)],.0055,TW.but(col=hx('#535c50')),n=7,closed=True)
    def visor(u,v,o=0):a=(u-.5)*1.9;rr=1+v*.44*math.cos(a*.85)**.8;return(math.sin(a)*rx_*(1+v*.06),cc[1]-.004-.020*v*v+.010*math.cos(a)*(1-v)*0-.010*abs(math.sin(a))*v,cc[2]-math.cos(a)*rz_*rr)
    m.sheet(visor,18,6,TW.but(col=hx('#5d6759')),thick=.006,smooth=60,scale=(.25,.06));m.ell(0,cc[1]+.091,cc[2]-.0,.026,.010,.020,TW,nu=10,nv=6);s.frommodel(m,rigid='head')
    # --- govde kiyafetleri ---
    Y=V[:,1];nk=H.H['neck01'];CARD=M('burlap',hx('#d8a63c'),uv=3.2,rough=1);SHIRT=M('fabric',hx('#eef0ee'),uv=1.6);APR=M('fabric',hx('#2f6a43'),uv=1.4);TRO=M('fabric',hx('#4a4c55'),uv=1.5)
    tors=(G['head']<.02)&(G['hand']<.25)&(Y>yw-.10)&(Y<nk[1]+.03)&(G['thigh']+G['shin']+G['foot']<.6)
    vneck=lambda P:np.abs(P[:,0])<np.clip((P[:,1]-(nk[1]-.19))*.55,0,.1)
    card=tors&~((V[:,2]<nk[2])&vneck(V)&(Y>nk[1]-.19))&(Y<nk[1]+.005)
    fold=lambda P,ids:.0045*np.sin(P[:,1]*70+3*np.sin(P[:,0]*22)+P[:,2]*15)*(G['fore'][ids]+G['upper'][ids]*.6)+.0035*np.sin(P[:,1]*48+4*np.sin(P[:,0]*14))*(1-G['fore'][ids]-G['upper'][ids])
    s.shell(card,.021,CARD,it=10,fold=fold,name='card',hem=.005,dec=.5)
    shr=tors&(Y>nk[1]-.30)&(Y<nk[1]+.055);s.shell(shr|((G['neck']>.3)&(Y<nk[1]+.035)),.007,SHIRT,it=4,name='shirt',dec=.5)
    cuffs(s,.016,CARD.but(col=hx('#b98b2c')))
    leg=(Y<yw+.06)&(G['foot']<.4)&(G['hand']+G['fore']<.05);s.shell(leg,.016,TRO,it=8,name='pants',dec=.3);s.shell(G['foot']>.35,.012,M('leather',hx('#40281a'),uv=4),it=4,name='shoe',dec=.25)
    # gomlek yakasi
    bt=BVHTree.FromPolygons([tuple(v) for v in V],s.bodyF)
    def ringpt(a,y,o):
        d=Vector((math.sin(a),0,-math.cos(a)));q=bt.ray_cast(Vector((0,y,nk[2]-.005))+d*.2,-d);p=q[0] if q[0] else Vector((0,y,nk[2]))+d*.07;return p+d*o
    m=Model(3)
    for sg in(-1,1):
        def col(u,v,sg=sg):a=sg*(.12+u*3.03);y=nk[1]+.012+.034*u**.8;p=ringpt(a,y,.011);f=(1-u)**3;o=.004+.020*math.sin(v*1.6);return p+Vector((math.sin(a)*o+sg*.012*f*v,.008*math.sin(v*3.1)-v*(.026+.034*f),-math.cos(a)*o*.9))
        m.sheet(col,16,5,SHIRT,thick=.003,smooth=70,scale=(.25,.05))
    # onluk: on gogusten bele, govdeye oturur
    shell=[p for p in s.parts if p['name']=='card'][0];sh2=[p for p in s.parts if p['name']=='shirt'][0];k0=len(shell['V']);bc=BVHTree.FromPolygons([tuple(v) for v in shell['V']]+[tuple(v) for v in sh2['V']],shell['F']+[[i+k0 for i in f] for f in sh2['F']])
    def front(x,y,o):
        q=bc.ray_cast(Vector((x,y,-.9)),Vector((0,0,1)));z=q[0].z if q[0] else -.05;return Vector((x,y,z-o))
    yt,yb=nk[1]-.115,yw-.02;Z=lambda x,y:min(front(x*k,y+dy,0).z for k in(1,.8,.6) for dy in(0,.02,-.02))
    import cv2
    gx=np.linspace(-.26,.26,53);gy=np.linspace(yb-.03,yt+.03,60);ZG=np.array([[front(x,y,0).z for x in gx] for y in gy],np.float32);ZG=cv2.erode(ZG,np.ones((5,5)));ZG=np.minimum(cv2.GaussianBlur(ZG,(0,0),2.6),ZG+.004)
    def zat(x,y):return float(cv2.remap(ZG,np.float32([[(x-gx[0])/(gx[1]-gx[0])]]),np.float32([[(y-gy[0])/(gy[1]-gy[0])]]),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0,0])
    def bib(u,v):
        y=yt+(yb-yt)*v;w=.105+.10*ss1(.30,.62,v);x=(u-.5)*2*w;return Vector((x,y+.004*math.sin(u*3.14)*(1-v),zat(x,y)-.010-.003*math.sin(x*45+v*3)*v))
    m.sheet(bib,14,22,APR,thick=.004,smooth=70,scale=(.4,.6));m.sheet(lambda u,v:bib(.27+u*.46,.47+v*.22)+Vector((0,0,-.006-.010*math.sin(v*2.2)*math.sin(u*3.14))),8,6,APR.but(col=hx('#28593a')),thick=.004,smooth=60,scale=(.2,.13))
    for sg in(-1,1):
        pts=[]
        for t in np.linspace(0,1,11):
            a0=sg*(.105-.02*0);x=sg*(.095-.012*t);y=yt-.004+(nk[1]+.000-yt)*t;p=front(x,y,.010);
            pts.append(p)
        m.pipe(pts,.008,APR,n=6);m.cyl(bib(.06 if sg<0 else .94,.02)+Vector((0,-.004,-.002)),bib(.06 if sg<0 else .94,.02)+Vector((0,-.004,-.010)),.010,M('steel',hx('#d9a441'),uv=3,metal=1),n=12)
    # cepte makas + kursun kalem
    c=bib(.42,.47);m.cyl(c+Vector((0,-.03,-.010)),c+Vector((.004,.045,-.012)),.0042,M('paint',hx('#e2a83a'),uv=3),n=6);m.cyl(c+Vector((.004,.045,-.012)),c+Vector((.0045,.054,-.012)),.0042,M('paint',hx('#d98a8a'),uv=3),n=6);
    s.frommodel(m)
    # eller
    hm=(G['hand']>.45);F=s.region(hm,'any');F2,ids=sub(F,range(len(F)));P=V[ids];n=H.H['finger3-1.L'];C=np.tile(np.array(skin),(len(P),1));P,F2,W_,C=decim(P,F2,.42,H.W[ids],C);s.add(P,F2,M('skin',uv=5,jit=0),W=W_,C=C,name='hand')['keep']=True
    return s
def cuffs(s,off,mat,l0=.055,l1=.012,sides='LR'):
    """bilekte sikı manset"""
    H=s.H;V=H.V0
    for sd in sides:
        w=H.H['wrist.'+sd];ax=nrm(w-H.H['lowerarm01.'+sd]);t=(V-w)@ax;r=np.linalg.norm(V-w-t[:,None]*ax,axis=1);s.shell((t>-l0)&(t<l1)&(r<.07),off,mat,it=2,name='cuff')
STRAW=M('wicker',hx('#e6c987'),uv=2.2,rough=1);RIB=M('fabric',hx('#7a3326'),uv=3);GLOVE=M('leather',hx('#c89a5e'),uv=11,rough=1.05,jit=0);JEAN=M('fabric',hx('#3f5b86'),uv=2.4,jit=0);BOOT=M('leather',hx('#6a4427'),uv=4);SKIN2=hx('#d99a78')
def plaid(P):
    """kareli gomlek: kose rengi"""
    a=np.sin(P[:,1]*2*np.pi/.075);b=np.sin((np.abs(P[:,0])*.8+P[:,2]*.6)*2*np.pi/.075);k=.5+.25*(np.tanh(a*3)+np.tanh(b*3))[:,None];return np.array(hx('#7e2420'))*(1-k)+np.array(hx('#c8443a'))*k
def straw(s,m,lo=False):
    ey=(s.ec['l'][1]+s.ec['r'][1])/2;V=s.H.V0;sk=V[s.hd];sk=sk[sk[:,1]>ey+.045];cx=np.abs(sk[:,0]).max()+.006;zf,zb=sk[:,2].min()-.006,sk[:,2].max()+.006;c=np.array([0,ey+.050,(zf+zb)/2]);rz=(zb-zf)/2
    def hat(u,v):
        a=u*6.2832
        if v<.45:q=v/.45;rr=1+(1-q)*1.05;y=-.018*(1-q)**2+.020*math.cos(2*a)*(1-q)**1.5*-1-.0
        else:
            q=(v-.45)/.55
            if q<.62:rr=1-.10*(q/.62)**2;y=.090*(q/.62)
            else:w=(q-.62)/.38;rr=.90*(1-w)**.8;y=.090+.014*math.sin(w*math.pi)*1-.020*w*(math.cos(a)**2)
        return(c[0]+math.sin(a)*cx*rr,c[1]+y,c[2]-math.cos(a)*rz*rr*(1+.05*(v<.45)))
    n=16 if lo else 34;m.sheet(hat,n,8 if lo else 20,STRAW,smooth=70,scale=(.95,.42))
    if not lo:
        m.pipe([hat(i/34,0.) for i in range(34)],.0045,STRAW.but(col=hx('#c9a862')),n=5,closed=True)
        rb=[]
        for v in(.455,.56):rb.append([Vector(hat(i/34,v))*1+Vector((math.sin(i/34*6.2832),0,-math.cos(i/34*6.2832)))*.003 for i in range(34)])
        V_=[p for r_ in rb for p in r_];m.raw(V_,[[i,(i+1)%34,34+(i+1)%34,34+i] for i in range(34)],RIB,None,180,ds=True)
def boots(s,lo):
    H=s.H;V=H.V0
    for sd in 'LR':
        f=V[(s.G['foot']>.5)&((V[:,0]<0) if sd=='L' else (V[:,0]>0))];an=H.H['foot.'+sd];d=H.T['foot.'+sd]-an;yaw=math.atan2(-d[0],-d[2]);R=np.array(Matrix.Rotation(yaw,3,'Y'));q=(f-an)@R;z0,z1=q[:,2].min()-.014,q[:,2].max()+.012;cx=(q[:,0].min()+q[:,0].max())/2;hw=np.ptp(q[:,0])/2+.004;yb=-an[1]
        X=Matrix.Translation(an)@Matrix.Rotation(yaw,4,'Y');m=Model(5);m.push(X);n=10 if lo else 20;secs=[]
        prof=[(0,.35,.045),(.04,.62,.085),(.14,.74,.125),(.30,.74,.135),(.45,.80,.118),(.60,.95,.092),(.76,1.,.074),(.90,.86,.062),(.97,.60,.050),(1.,.30,.034)]
        for t,w,h in prof:
            z=z1+(z0-z1)*t;c=[]
            for k in range(n):
                a=k/n*6.2832;c.append((cx*ss1(.2,.8,t)+math.sin(a)*hw*w*(1-.12*(math.cos(a)>0)*math.cos(a)),yb+.012+h*(.5+.5*math.copysign(abs(math.cos(a))**.7,math.cos(a))),z))
            secs.append(c)
        m.loft(secs,BOOT,smooth=180)
        so=[(cx*ss1(.2,.8,t)+sg*(hw*w+.006),-(z1+.004+(z0-z1-.008)*t)) for sg,pr in((1,prof),(-1,prof[::-1])) for t,w,h in pr];m.extrude(so,.020,M('rubber',hx('#2b2320'),uv=5),TR(0,yb+.010,0,rx=-pi_),bev=0 if lo else .004)
        m.lathe([(.052,yb+.10),(.058,yb+.13),(.056,yb+.20),(.062,yb+.255),(.066,yb+.262),(.058,yb+.262)],BOOT,n=n,xf=TR(0,0,.022),smooth=180)
        if not lo:
            for k in range(5):z=-.045-.024*k;y=yb+.133-.0085*k-.002*k*k;m.pipe([(-.024,y-.006,z),(0,y+.003,z-.003),(.024,y-.006,z)],.003,ROPE_,n=5)
        m.pop();s.frommodel(m,rigid='foot.'+sd)
ROPE_=M('fabric',hx('#d8c9a0'),uv=8);pi_=math.pi/2
def gardener(lo=False,only=None):
    H=Human({**MAN_T,'expression/units/caucasian/mouth-corner-puller':.35});s=Person(H);V=H.V0;G=s.G;yw=H.H['upperleg01.L'][1];nk=H.H['neck01'];Y=V[:,1];d=(lambda x:.10) if lo else (lambda x:x)
    full=only is None
    if full:
        if lo:s.head(SKIN2,yneck=nk[1]-.03,dec=.07)
        else:
            e0=(s.ec['l'][1]+s.ec['r'][1])/2;s.head(SKIN2,hide=(V[:,1]>e0+.075),yneck=nk[1]-.03);s.eyes(hx('#5a4a32'))
            H_=M('hair',uv=9,rough=1.1,jit=0);HC=hx('#4a3322')
            def hair(P):
                y=P[:,1];z=P[:,2];x=np.abs(P[:,0]);er=np.exp(-(((z-s.ear[2])/.022)**2+((y-s.ear[1])/.034)**2))*(x>.055);dd,i=s.bt.query(P);return ss_(s.ear[2]-.030,s.ear[2]-.012,z)*ss_(s.ear[1]-.05,s.ear[1]-.02,y)*(1-er)*(G['head'][s.bids[i]]>.3)
            hairshell(s,hair,.010,H_,HC,5,noise_=.25,dec=.3);r=np.random.default_rng(3)
            for sg in(-1,1):
                c=s.ec['l' if s.ec['l'][0]*sg>0 else 'r'];q=[]
                for k in range(50):
                    t=r.random();x=c[0]+sg*(-.019+.042*t);y=c[1]+.0225+.006*math.sin(t*3.0)+r.normal(0,.0016);d_,i=s.bt.query([x,y,c[2]-.03]);q.append(V[s.bids[i]]*[0,0,1]+[x,y,-.0015])
                s.strands(q,np.tile([sg*.9,.10,-.25],(50,1)),.010,.0013,H_,C=HC,seed=11+sg,droop=.1)
        m=Model(2);straw(s,m,lo);s.frommodel(m,rigid='head')
    fold=None if lo else (lambda P,ids:.0050*np.sin(P[:,1]*66+3*np.sin(P[:,0]*22)+P[:,2]*17)*(G['fore'][ids]+G['upper'][ids]*.7)+.0040*np.sin(P[:,1]*46+4*np.sin(P[:,0]*14))*(1-G['fore'][ids]-G['upper'][ids]))
    SH=M('fabric',hx('#b23a30'),uv=2.2,jit=0);w={};t={}
    tors=(G['head']<.4)&(G['hand']<.25)&(Y>yw-.02)&((Y<nk[1]+.03)|((G['neck']>.25)&(Y<nk[1]+.062)&(G['head']<.4)))&(G['thigh']+G['shin']+G['foot']<.6)
    if only:tors=(G['fore']+(0 if only=='R0' else G['upper'])>.4)&(G['hand']<.25)&(V[:,0]>0 if only=='R0' else True)
    p=s.shell(tors,.017,SH,it=6 if lo else 8,fold=fold,name='shirt',dec=.09 if lo else (None if only else .7))
    p['ds']=bool(only)
    if not lo:p['C']=plaid(p['V'])
    cuffs(s,.020,SH.but(col=hx('#8e2a24')),.05,.012,'R' if only=='R0' else 'LR') if not lo else None
    if full:
        leg=(Y<yw+.05)&(G['foot']<.4)&(G['hand']+G['fore']<.05);s.shell(leg,.017,JEAN,it=8,name='jean',dec=.09 if lo else .45,fold=None if lo else (lambda P,ids:.005*np.sin(P[:,1]*52+3*np.sin(P[:,0]*18)+P[:,2]*9)*(G['shin'][ids]+.5*G['thigh'][ids])))
        boots(s,lo)
        if not lo:
            m=Model(3);yb=yw+.045;tr=BVHTree.FromPolygons([tuple(v) for v in p['V']],p['F']);P=[]
            for i in range(30):
                a=i/30*6.2832;dr=Vector((math.sin(a),0,-math.cos(a)));q=tr.ray_cast(Vector((0,yb,H.H['spine05'][2]))+dr*.6,-dr);P.append((q[0] or Vector((0,yb,0)))+dr*.004)
            for k in range(2):m.pipe([v+Vector((0,-.012+.024*k,0)) for v in P],.012,M('leather',hx('#3b2415'),uv=5),n=6,closed=True)
            m.box(P[0].x,yb,P[0].z-.012,.05,.045,.008,M('steel',hx('#d2b36a'),uv=3,metal=1),bev=.003)
            for sg in(-1,1):m.sheet(lambda u,v,sg=sg:[(lambda a,y:(lambda q:(q+Vector((math.sin(a)*(.006+.022*math.sin(v*1.6)),.006*math.sin(v*3.1)-v*(.024+.024*(1-u)**3),-math.cos(a)*(.006+.022*math.sin(v*1.6))))))(ringp(s,a,y,nk)))(sg*(.14+u*3.0),nk[1]+.010+.030*u**.8)][0],12,4,SH.but(col=hx('#a5342b')),thick=.003,smooth=70,scale=(.25,.05))
            s.frommodel(m)
    # eldiven
    F=s.region((G['hand']>.30)&(V[:,0]>0 if only=='R0' else True),'any');F2,ids=sub(F,range(len(F)));N=s.N[ids];P=V[ids]+N*.0028;P=smooth(P,F2,2,.35);P+=N*.0012;W=H.W[ids]
    if lo or full:P,F2,W,_=decim(P,F2,.06 if lo else .4,W)
    s.add(P,F2,GLOVE,W=W,name='glove')['keep']=True
    if not lo:
        for sd in ('R' if only=='R0' else 'LR'):
            w_=H.H['wrist.'+sd];ax=nrm(w_-H.H['lowerarm01.'+sd]);t_=(V-w_)@ax;r_=np.linalg.norm(V-w_-t_[:,None]*ax,axis=1);q=s.shell((t_>-.035)&(t_<.030)&(r_<.075),lambda A,ax=ax,w_=w_:.007+.010*np.clip(-((A-w_)@ax)/.035,0,1),GLOVE.but(col=hx('#a87a44')),it=1,name='gcuff')
    return s
def ringp(s,a,y,nk):
    if not hasattr(s,'rbt'):s.rbt=BVHTree.FromPolygons([tuple(v) for v in s.H.V0],s.bodyF)
    d=Vector((math.sin(a),0,-math.cos(a)));q=s.rbt.ray_cast(Vector((0,y,nk[2]-.005))+d*.2,-d);p=q[0] if q[0] else Vector((0,y,nk[2]))+d*.07;return p+d*.011
FIST={2:(1.05,1.25,.7),3:(1.15,1.3,.75),4:(1.2,1.3,.8),5:(1.25,1.3,.8)}
WHEEL=dict(c=np.array([0,1.31,-.56]),tilt=.85,r=.185)
def wheelpt(ph):
    t=WHEEL['tilt'];v=np.array([0,math.sin(t),-math.cos(t)]);return WHEEL['c']+WHEEL['r']*(math.cos(ph)*np.array([1,0,0])+math.sin(ph)*v),math.cos(ph)*np.array([1,0,0])+math.sin(ph)*v,np.array([0,math.cos(t),math.sin(t)])
def drive(steer):
    def f(H):
        hip=(H.H['upperleg01.L']+H.H['upperleg01.R'])/2;H.move(np.array([0,1.085,.02])-hip);H.rot('root',axang([1,0,0],.10),pivot=[0,1.085,.02]);H.rot('spine03',axang([1,0,0],-.16));H.rot('spine01',axang([1,0,0],-.10));H.rot('neck01',axang([1,0,0],.04));H.rot('head',axang([0,1,0],-steer*.35)@axang([1,0,0],-.02))
        for sd,sg in(('L',-1),('R',1)):
            H.limb('upperleg01.'+sd,'lowerleg01.'+sd,'foot.'+sd,[sg*.27,.645,-.66],[sg*.45,1,-.35]);tf=nrm(H.t('foot.'+sd)-H.h('foot.'+sd));H.rot('foot.'+sd,rotab(tf,[sg*.18,-.42,-.89]))
            ph=(.18 if sg>0 else math.pi-.18)-steer;p,rad,n=wheelpt(ph);tan=np.cross(n,rad)*sg;fd=nrm(-n*.72+tan*.50+rad*.10);pl=nrm(-rad*.9-n*.35);w=p+rad*.022+n*.012-fd*.088
            H.rot('clavicle.'+sd,axang([0,0,1],sg*-.05));H.limb('upperarm01.'+sd,'lowerarm01.'+sd,'wrist.'+sd,w,[sg*.8,-.7,.25]);H.hand(sd,fd,pl);H.curl(sd,{i:(.85,1.25,.8) for i in(2,3,4,5)},(.25,.45,.45))
    return f
def legs(H,ph,run=1.):
    for sd,sg,o in(('L',-1,0),('R',1,.5)):
        t=(ph+o)%1
        if t<.55:q=t/.55;z=-.30+.62*q;y=.085+.05*max(0,q-.7)/.3
        else:q=(t-.55)/.45;z=.32-.62*q;y=.085+.13*math.sin(q*math.pi)+.05*(1-q)
        H.limb('upperleg01.'+sd,'lowerleg01.'+sd,'foot.'+sd,[sg*.10,y,z*run+.02],[sg*.1,.1,-1]);tf=nrm(H.t('foot.'+sd)-H.h('foot.'+sd));H.rot('foot.'+sd,rotab(tf,nrm([sg*.12,-.45-.5*(t>.45)*(t<.8),-.88])))
def walk(ph):
    def f(H):
        s2=math.sin(ph*2*math.pi);H.move([0,-.035-.015*math.cos(ph*4*math.pi),0]);H.rot('spine03',axang([1,0,0],-.06));legs(H,ph)
        H.limb('upperarm01.L','lowerarm01.L','wrist.L',H.h('upperarm01.L')+np.array([-.10,-.50,-.10-.24*s2]),[-.3,0,1]);H.curl('L',FIST,(.2,.4,.4))
        H.limb('upperarm01.R','lowerarm01.R','wrist.R',[.24,1.16,-.34],[.6,-1,.4]);H.hand('R',[-.05,.05,-1],[-.9,-.3,0]);H.curl('R',FIST,(.2,.4,.4))
    return f
GRIP=np.array([.20,1.02,0.0]);PZ=.46
def push(ph,leg=True):
    def f(H):
        H.move([0,-.05,PZ]);H.rot('spine03',axang([1,0,0],-.16));H.rot('spine01',axang([1,0,0],-.10));H.rot('head',axang([1,0,0],.1))
        if leg:
            H.move([0,0,-PZ]);legs(H,ph);H.move([0,0,PZ])
        if not leg:H.move([0,-.17,.12])
        for sd,sg in(('L',-1),('R',1)):
            g=GRIP*[sg,1,1];fd=nrm([sg*.05,.25,-.97]);w=g+np.array([0,.030,0])-fd*.085;H.limb('upperarm01.'+sd,'lowerarm01.'+sd,'wrist.'+sd,w,[sg*.7,-1,.2]);H.hand(sd,fd,[-sg*.05,-1,-.15]);H.curl(sd,{i:(1.0,1.35,.85) for i in(2,3,4,5)},(.35,.5,.5))
    return f
def fphand(kind):
    """sag el: tutus merkezi orijinde. tool: alet -z'ye uzanir; gun: tabanca kabzasi"""
    def f(H):
        if kind=='tool':fd=nrm([-.10,.10,-1]);pl=nrm([-.86,-.50,.04]);fa=nrm([-.24,.42,-.88])
        else:fd=nrm([-.02,.06,-1]);pl=nrm([-1,-.02,.04]);fa=nrm([-.20,.34,-.92])
        w=np.array([.0,0,0]);S=H.h('upperarm01.R');E=H.h('lowerarm01.R');W_=H.h('wrist.R');el=w-fa*np.linalg.norm(W_-E);H.rot('upperarm01.R',rotab(E-S,[0,-1,0]));E=H.h('lowerarm01.R');H.rot('lowerarm01.R',rotab(H.h('wrist.R')-E,fa));H.hand('R',fd,pl)
        if kind=='tool':H.curl('R',{2:(.95,1.15,.55),3:(1.15,1.35,.75),4:(1.2,1.4,.8),5:(1.2,1.4,.8)},(.30,.22,.28),thumbopp=0)
        else:H.curl('R',{2:(.42,.85,.45),3:(1.05,1.35,.7),4:(1.1,1.35,.7),5:(1.12,1.3,.7)},(.35,.25,.2),thumbopp=0)
        k=(H.h('finger3-1.R')+H.h('finger3-3.R')+H.h('finger4-2.R')+H.h('finger2-1.R'))/4;H.move(-k+np.array(pl)*0)
    return f
def ss_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ss1(a,b,x):t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
FLAT={2:(.10,.12,.10),3:(.08,.12,.10),4:(.10,.14,.12),5:(.16,.18,.14)}
MOE_E={'eye-left-opened-up':.45,'eye-right-opened-up':.45,'eyebrows-left-up':.5,'eyebrows-right-up':.5,'mouth-corner-puller':.7}
def moepose(H,lean=.0):
    H.move([0,-.02,0]);H.rot('spine03',axang([1,0,0],-.10-lean));H.rot('spine01',axang([1,0,0],-.06));H.rot('head',axang([1,0,0],.10))
    for sd,sg in(('L',-1),('R',1)):
        H.rot('clavicle.'+sd,axang([0,0,1],sg*-.04));H.limb('upperarm01.'+sd,'lowerarm01.'+sd,'wrist.'+sd,[sg*.25,1.155,-.545],[sg*.9,-.25,.45]);H.hand(sd,[-sg*.42,-.10,-.90],[-sg*.05,-1,0.]);H.curl(sd,FLAT,(.05,.12,.10))
def breathe(H):moepose(H,.012);H.move([0,.004,0],'spine03')
def show(b,out,cam,look,fr=0,**k):
    F=b['i'].reshape(-1,3).tolist();preview([(b['P'][fr],F,b['c'][:,:3]*b['c'][:,3:]**.7)],out,cam,look,**k)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='moe':
        s=moe();b=s.bake([moepose]);print('ucgen',len(b['i'])//3);show(b,'/home/claude/work/p1.jpg',(.35,1.62,-1.05),(0,1.50,0),res=(700,700));show(b,'/home/claude/work/p2.jpg',(.0,1.75,-2.0),(0,1.2,0),res=(700,700))
    if sys.argv[1]=='man':
        s=gardener();b=s.bake([drive(0),drive(.9),push(.2),walk(.1)]);print('kose',len(b['uv']),'ucgen',len(b['i'])//3)
        show(b,'/home/claude/work/p1.jpg',(1.6,1.9,-1.7),(0,1.25,-.25),res=(620,620));show(b,'/home/claude/work/p2.jpg',(-.3,1.75,-1.7),(0,1.4,-.3),1,res=(620,620));show(b,'/home/claude/work/p3.jpg',(2.2,1.6,-1.7),(0,.9,.2),2,res=(620,620));show(b,'/home/claude/work/p4.jpg',(-1.6,1.6,-2.4),(0,.95,0),3,res=(620,620))
    if sys.argv[1]=='hand':
        for i,k in enumerate(('tool','gun')):
            s=gardener(only='R0');b=s.bake([fphand(k)]);print(k,'ucgen',len(b['i'])//3,b['P'][0].min(0).round(2),b['P'][0].max(0).round(2));show(b,f'/home/claude/work/p{i*2+1}.jpg',(-.35,.28,.30),(0,-.03,.0),res=(620,620));show(b,f'/home/claude/work/p{i*2+2}.jpg',(-.45,.05,-.15),(0,-.02,0),res=(620,620))
