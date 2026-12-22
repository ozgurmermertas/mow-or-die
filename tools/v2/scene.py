"""Dükkan, bahçe eşyaları, çit, evler, taş avlu, yol kenarı."""
from blib import *
sin,cos,pi=math.sin,math.cos,math.pi
# --- malzemeler ---
OAK=M('wood',hx('#b98a5a'),uv=1.1,rough=1);PINE=M('wood',hx('#d3a36c'),uv=1.1);WALN=M('wood',hx('#7a5232'),uv=1.1,rough=.9);DARK=M('wood',hx('#57391f'),uv=1.1);WEATH=M('oldwood',hx('#a88a68'),uv=1.0)
CTOP=M('wood',hx('#8a5a33'),uv=.9,rough=.55);WHITEP=M('paint',hx('#efece2'),uv=1.4);REDP=M('paint',hx('#c23a28'),uv=1.4);GREENP=M('paint',hx('#2f6b3d'),uv=1.4)
STEEL=M('steel',hx('#c9ced3'),uv=1.6,metal=1,rough=.9);IRON=M('iron',hx('#6b6f73'),uv=1.6,metal=.8);BLACKI=M('iron',hx('#3a3c3f'),uv=2,metal=.7,rough=.9);BRASS=M('steel',hx('#d9a441'),uv=2,metal=1,rough=.7);GOLDP=M('paint',hx('#f0b93a'),uv=2,metal=.35,rough=.7)
GALV=M('iron',hx('#aeb6bb'),uv=1.6,metal=.75,rough=.8);TERR=M('terracotta',hx('#c9744a'),uv=1.6);SOIL=M('soil',(.62,.6,.6),uv=1.5);BURL=M('burlap',hx('#c2b193'),uv=2.2);ROPE=M('burlap',hx('#c9b48a'),uv=6)
FABR=M('fabric',hx('#c4352a'),uv=1,jit=0);FABW=M('fabric',hx('#f1e8d6'),uv=1,jit=0);LEAF=M('leaf',hx('#4f8f3a'),uv=5,rough=1,jit=.18);LEAF2=M('leaf',hx('#6fa83e'),uv=5,jit=.18);GLASSM=M('glass',hx('#a9c4cc'),uv=1,rough=1);RUB=M('rubber',hx('#3a3a3c'),uv=2.5);PAPER=M('fabric',hx('#efe7d0'),uv=2,jit=.02);WICK=M('wicker',hx('#cdb083'),uv=1.8);CONC=M('concrete',hx('#b9b4aa'),uv=.8);STONE=M('stone',hx('#c9c2b4'),uv=.7,jit=.10)
LAMP=M('glass',hx('#ffd9a0'),uv=2,emis=1,jit=0)
FCOL=[hx('#f7c92e'),hx('#ef6f9c'),hx('#9d7fe8'),hx('#fbf4e2'),hx('#ea4a36')]
def nail(m,x,y,z,r=.011,ax='z'):
    d=dict(z=(0,0,-.006),x=(.006,0,0),X=(-.006,0,0),y=(0,.006,0))[ax];m.cyl((x,y,z),(x+d[0],y+d[1],z+d[2]),r,BLACKI,r*.7,n=6)
def crate(m,s,mat=PINE,dark=None,nails=True):
    c0=m.cuts;m.cuts=0;_crate(m,s,mat,dark,nails);m.cuts=c0
def _crate(m,s,mat,dark,nails):
    """s kenarli, orijin merkezli tahta sandik"""
    dark=dark or mat.but(col=tuple(c*.80 for c in mat.col));t=s*.085;h=s/2;n=4;w=(s-2*t*.0)/n
    m.box(0,0,0,s*.90,s*.90,s*.90,dark.but(col=tuple(c*.45 for c in mat.col)),bev=0)
    for ax in range(3):
        for sg in(-1,1):
            for i in range(n):
                o=-s/2+w*(i+.5);g=w*.93;pos=[0,0,0];sz=[0,0,0];pos[ax]=sg*(h-t*.85);sz[ax]=t*.55
                a,b=[q for q in range(3) if q!=ax];
                if ax==1:a,b=b,a
                pos[a]=0;sz[a]=s-2*t*.3;pos[b]=o;sz[b]=g;
                if ax==0:sz[1],sz[2]=(sz[1],sz[2])
                m.plank(*pos,*sz,mat,bev=.006*s/.8,warp=.002)
    q=h-t*.42
    for sx in(-1,1):
        for sz in(-1,1):
            m.plank(sx*q,0,sz*q,t*1.0,s*1.0,t*1.0,dark,bev=.01*s/.8,warp=.001)
            m.plank(0,sx*q,sz*q,s-2*t,t*.98,t*.98,dark,bev=.01*s/.8,warp=.001);m.plank(sx*q,sz*q,0,t*.98,t*.98,s-2*t,dark,bev=.01*s/.8,warp=.001)
    L=(s-2*t)*1.32
    for sg in(-1,1):m.plank(0,0,sg*(h-t*.30),t*.95,L,t*.42,dark,rz=.785*sg,bev=.006,warp=.001);m.plank(sg*(h-t*.30),0,0,t*.42,L,t*.95,dark,rx=.785*sg,bev=.006,warp=.001)
    if nails:
        for sx in(-1,1):
            for sy in(-1,1):
                for d in(-.18,.18):nail(m,sx*q+d*t,sy*(q-t*.1),-h-.0005,.008*s/.8+.002);
def barrel(m,water=True):
    n=18;R=lambda y:.30+.075*sin(pi*y/.9)
    for i in range(n):
        a=i/n*2*pi;w=2*pi/n*.485;V=[];F=[];ys=[.02+k*.86/7 for k in range(8)]
        for y in ys:
            for da,ro in((-w,.0),(-w*.5,.004),(0,.006),(w*.5,.004),(w,0),(w,-.03),(-w,-.03)):V.append((sin(a+da)*(R(y)+ro),y,cos(a+da)*(R(y)+ro)))
        for k in range(7):
            for j in range(7):F.append([k*7+j,k*7+(j+1)%7,(k+1)*7+(j+1)%7,(k+1)*7+j])
        F+=[list(range(7))[::-1],[49+j for j in range(7)]];m.raw(V,F,WEATH.but(jit=.12,col=hx('#9a7348')),None,35)
    for y in(.10,.27,.63,.80):m.lathe([(R(y-.02)+.002,y-.022),(R(y-.02)+.011,y-.022),(R(y+.02)+.011,y+.022),(R(y+.02)+.002,y+.022)],IRON,n=28)
    m.lathe([(0,.05),(.29,.05)],DARK,n=20)
    if water:m.lathe([(0,.80),(.33,.80)],M('glass',hx('#3f6f86'),uv=1,rough=.6),n=24)
def sack(m,s,open_=False,seed=3):
    r=random.Random(seed);nu,nv=28,18
    def f(u,v):
        a=u*2*pi;y=v
        prof=(.36+.10*sin(pi*min(1,y*1.25)))*(1-.0*y);top=1-max(0,(y-.80)/.2)**1.5*(.62 if not open_ else .12)
        rr=prof*top*(1+.05*sin(3*a+seed)+.035*sin(5*a+y*6)+(.05*sin(11*a)*max(0,(y-.6)*2.5)));rr*=.55+.45*min(1,y*7+.35)**.5
        return(sin(a)*rr*s,(y*.92-.03*sin(a*2)*(.5-y))*s,cos(a)*rr*.88*s)
    m.sheet(f,nu,nv,BURL,smooth=180,scale=(2.4*s,1.*s),thick=0)
    m.lathe([(0,.01*s),(.24*s,.01*s)],BURL,n=16)
    if open_:
        m.sheet(lambda u,v:[c*(1+(.06*sin(v*pi)) if k!=1 else 1)+(.06*s*sin(v*pi)*0 if k!=1 else (-.10*s*v+.015*s)) for k,c in enumerate(f(u,1.))],nu,3,BURL,smooth=180,scale=(2.4*s,.1*s))
        m.ell(0,.86*s,0,.62*s,.26*s,.56*s,LEAF.but(lay='turf',col=(.7,.75,.7),uv=1.6),nu=18,nv=8)
        for k in range(70):
            a=r.random()*6.28;q=math.sqrt(r.random())*.26*s;l=r.uniform(.05,.12)*s;blade(m,sin(a)*q,.93*s-q*.35,cos(a)*q,l,.010*s,a+r.uniform(-1,1),r.uniform(.5,1.3),LEAF2 if k%3 else LEAF)
    else:
        m.pipe([(sin(a/12*6.283)*.155*s,.80*s,cos(a/12*6.283)*.138*s) for a in range(12)],.014*s,ROPE,n=6,closed=True);m.pipe([(.15*s,.80*s,.0),(.21*s,.74*s,.05*s),(.20*s,.64*s,.09*s)],.010*s,ROPE,n=5,sm=3)
        m.lathe([(.14*s,.915*s),(.10*s,.93*s),(0,.91*s)],BURL,n=14)
def blade(m,x,y,z,l,w,a,bend,mat):
    """tek ot yapragi (iki yuzlu ince serit)"""
    V=[];n=2
    for i in range(n+1):
        t=i/n;q=bend*t;ww=w*(1-t*.92);X=l*t*sin(q);Y=l*t*cos(q)
        for sg in(-1,1):V.append((x+sin(a)*X+cos(a)*ww*sg*.5,y+Y,z+cos(a)*X-sin(a)*ww*sg*.5))
    F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n)];m.raw(V,F,mat,None,30,ds=True)
def leafq(m,x,y,z,l,w,a,el,mat,curl=.6,n=3):
    V=[]
    for i in range(n+1):
        t=i/n;q=el-curl*t;ww=w*sin(pi*(.08+.90*t))**.8;X=l*t*cos(q);Y=l*t*sin(q)
        for sg in(-1,0,1):V.append((x+sin(a)*X+cos(a)*ww*sg*.5,y+Y+abs(sg)*ww*.12,z+cos(a)*X-sin(a)*ww*sg*.5))
    F=[]
    for i in range(n):
        for j in(0,1):F.append([3*i+j,3*i+j+1,3*i+j+4,3*i+j+3])
    m.raw(V,F,mat,None,70,ds=True)
def bloom(m,x,y,z,s,col,a,tilt=.4,petals=5):
    X=TR(x,y,z,rx=tilt*cos(a),rz=-tilt*sin(a));m.push(X)
    mt=M('fabric',col,uv=4,rough=.9,jit=.1)
    for k in range(petals):leafq(m,0,0,0,s,s*.72,k/petals*6.283+a,.35,mt,curl=.5,n=2)
    m.ell(0,s*.10,0,s*.42,s*.26,s*.42,M('burlap',hx('#e0a52a'),uv=8),nu=6,nv=4);m.pop()
def pot(m,s,col,seed=1,flowers=5,leaves=16):
    r=random.Random(seed);m.lathe([(0,0),(s*.19,0),(s*.21,s*.02),(s*.285,s*.42),(s*.315,s*.43),(s*.325,s*.46),(s*.325,s*.54),(s*.31,s*.555),(s*.275,s*.55),(s*.265,s*.47)],TERR,n=20,smooth=35);m.lathe([(0,s*.49),(s*.27,s*.48)],SOIL,n=14)
    for k in range(leaves):
        a=k*2.4+r.random();leafq(m,sin(a)*s*.08,s*.48,cos(a)*s*.08,s*r.uniform(.34,.52),s*.15,a,r.uniform(.55,1.35),LEAF if k%3 else LEAF2,curl=r.uniform(.5,1.1))
    for k in range(flowers):
        a=k*2.4+1;q=s*r.uniform(.05,.24);h=s*r.uniform(.86,1.10);m.pipe([(sin(a)*q*.3,s*.48,cos(a)*q*.3),(sin(a)*q*.8,(h+s*.45)*.5,cos(a)*q*.8),(sin(a)*q,h,cos(a)*q)],s*.012,LEAF,n=5,sm=2);bloom(m,sin(a)*q,h,cos(a)*q,s*.13,col,a)
def wheelbarrow(m,full=True):
    G=M('paint',hx('#2e6a45'),uv=1.4,rough=1,metal=0)
    # tekne: 4 duvarli acili kutu
    def tub(u,v):
        a=u*2*pi;c=abs(cos(a))**.35*math.copysign(1,cos(a));si=abs(sin(a))**.35*math.copysign(1,sin(a));w=.25+.12*v;l0=.36+.14*v
        z=c*l0-(.05*v if c<0 else 0)-.02;return(si*w,.50+.34*v+(.03*v if c<0 else 0),z)
    m.sheet(tub,40,6,G,thick=.012,smooth=50,scale=(2.6,.4));m.box(0,.50,-.02,.47,.014,.70,G)
    m.pipe([tub(i/40,1.) for i in range(40)],.012,G.but(rough=.8),n=6,closed=True)
    if full:
        m.ell(0,.76,-.03,.60,.34,.86,LEAF.but(lay='turf',col=(.72,.76,.72),uv=1.5),nu=22,nv=10);r=random.Random(5)
        for k in range(130):
            a=r.random()*6.28;q=math.sqrt(r.random());x=sin(a)*q*.27;z=cos(a)*q*.39-.03;blade(m,x,.76+.165*math.sqrt(max(0,1-q*q)),z,r.uniform(.05,.11),.010,r.random()*6.28,r.uniform(.4,1.4),LEAF2 if k%3 else LEAF)
    # tekerlek
    Y=TR(0,.21,-.80,rz=pi/2);m.lathe([(.135,-.045),(.185,-.045),(.205,-.02),(.21,0),(.205,.02),(.185,.045),(.135,.045)],RUB,n=24,xf=Y);m.lathe([(.03,-.05),(.05,-.05),(.055,-.02),(.14,-.032),(.14,.032),(.055,.02),(.05,.05),(.03,.05)],M('paint',hx('#d8b23a'),uv=2),n=18,xf=Y);m.cyl((-.13,.21,-.80),(.13,.21,-.80),.011,STEEL,n=8)
    for s in(-1,1):
        m.pipe([(s*.12,.21,-.84),(s*.15,.40,-.50),(s*.22,.47,-.18),(s*.26,.50,.30),(s*.30,.62,.80),(s*.31,.66,1.06)],.017,BLACKI,n=8,sm=4);m.pipe([(s*.308,.655,1.0),(s*.313,.675,1.17)],.024,M('rubber',hx('#a4362a'),uv=5),n=10)
        m.pipe([(s*.24,.49,.20),(s*.29,.10,.36),(s*.28,.012,.40),(s*.27,.012,.52)],.014,BLACKI,n=8,sm=3);m.pipe([(s*.26,.30,.28),(0,.28,.28)],.010,BLACKI,n=6)
def basket(m):
    m.lathe([(0,0),(.17,0),(.19,.02),(.235,.12),(.265,.215),(.25,.215),(.22,.12),(.16,.03),(0,.03)],WICK,n=28);m.pipe([(sin(a/24*6.283)*.262,.215,cos(a/24*6.283)*.262) for a in range(24)],.015,ROPE,n=6,closed=True)
    m.pipe([(-.25,.20,0),(-.22,.40,0),(-.10,.50,0),(.10,.50,0),(.22,.40,0),(.25,.20,0)],.012,WICK,n=7,sm=4);m.ell(0,.20,0,.46,.17,.46,LEAF.but(lay='turf',col=(.72,.76,.72),uv=1.8),nu=18,nv=8);r=random.Random(8)
    for k in range(80):
        a=r.random()*6.28;q=math.sqrt(r.random())*.20;blade(m,sin(a)*q,.27-q*.25,cos(a)*q,r.uniform(.04,.10),.008,r.random()*6.28,r.uniform(.4,1.4),LEAF2 if k%3 else LEAF)
def register(m):
    B=M('paint',hx('#7c1f1c'),uv=2,rough=.7);K=M('paint',hx('#f3ecd8'),uv=3,rough=.8);C=BRASS
    m.box(0,.055,0,.48,.11,.44,B,bev=.012);m.box(0,.055,-.222,.42,.075,.012,B.but(col=hx('#8f2a25')),bev=.006);m.pipe([(-.05,.055,-.232),(-.045,.05,-.25),(.045,.05,-.25),(.05,.055,-.232)],.006,C,n=6,sm=2);m.box(0,.115,0,.50,.014,.46,C,bev=.005)
    # yan kesit: egimli tus alani
    m.extrude([(-.20,0),(.20,0),(.20,.27),(.13,.30),(.02,.27),(-.14,.10),(-.20,.07)],.42,B,TR(0,.12,0,ry=-pi/2),bev=.012,seg=2)
    X=TR(0,.12+.192,-.068,rx=.80);m.push(X)
    for r_ in range(4):
        for c in range(6):
            x=-.15+c*.06;y=-.075+r_*.052;m.cyl((x,y,.004),(x,y,-.022),.008,C,n=6);m.cyl((x,y,-.022),(x,y,-.030),.0195,(REDP if c==5 else K),n=12,bev=.003)
    m.pop()
    m.box(0,.47,.09,.40,.13,.10,B,bev=.02,seg=3);m.box(0,.475,.037,.32,.075,.012,BLACKI,bev=.004);m.box(0,.475,.030,.30,.058,.006,M('glass',hx('#ffe2a0'),uv=1,emis=.35),bev=0);m.box(0,.545,.09,.44,.018,.12,C,bev=.006)
    for k,ch in enumerate('$2.50'):m.text(ch,.055,.004,M('paint',hx('#1c1c1c'),uv=3),TR(.10-k*.05,.475,.025,ry=pi),bev=0)
    m.cyl((-.235,.22,.03),(-.29,.22,.03),.016,C,n=10);m.pipe([(-.285,.22,.03),(-.29,.30,-.01),(-.29,.33,-.03)],.009,C,n=7);m.ell(-.29,.345,-.036,.034,.034,.034,M('wood',hx('#4a2c18'),uv=4),nu=10,nv=6)
def lantern(m,x,y,z,s=1.):
    m.push(TR(x,y,z,s=s));m.pipe([(sin(a/14*6.283)*.045,.17,cos(a/14*6.283)*.0+.0+cos(a/14*6.283)*.045*0) if 0 else (cos(a/14*6.283)*.04,.20+sin(a/14*6.283)*.04,0) for a in range(14)],.005,BLACKI,n=5,closed=True)
    m.lathe([(0,.165),(.02,.165),(.035,.14),(.075,.105),(.08,.095),(.0,.095)],BLACKI,n=12);m.lathe([(0,-.12),(.07,-.12),(.075,-.105),(.07,-.09),(0,-.09)],BLACKI,n=12);m.lathe([(.055,-.09),(.066,-.03),(.066,.03),(.055,.095)],LAMP,n=12)
    for k in range(4):a=k*pi/2+.4;m.pipe([(sin(a)*.066,-.09,cos(a)*.066),(sin(a)*.078,0,cos(a)*.078),(sin(a)*.066,.095,cos(a)*.066)],.004,BLACKI,n=4,sm=2)
    m.pop()
def can(m,x,y,z,h,r,col):
    m.push(TR(x,y,z,ry=m.rng.random()*6));m.lathe([(0,0),(r,0),(r,.006),(r*.97,.01),(r*.97,h-.012),(r,h-.008),(r,h),(r*.9,h),(r*.88,h-.006),(0,h-.006)],STEEL,n=18);m.lathe([(r*.985,h*.14),(r*.985,h*.84)],M('paint',col,uv=2),n=18);m.lathe([(r*.99,h*.38),(r*.99,h*.62)],PAPER,n=18);m.pipe([(r,h*.86,0),(r*.7,h*.55,r*.75),(0,h*.45,r*1.03),(-r*.7,h*.55,r*.75),(-r,h*.86,0)],.0025,STEEL,n=4,sm=2);m.pop()
def wcan(m,mat):
    m.lathe([(0,0),(.115,0),(.12,.01),(.115,.10),(.105,.205),(.11,.215),(.10,.215),(.095,.20)],mat,n=22);m.lathe([(0,.16),(.10,.16)],BLACKI,n=16)
    m.pipe([(-.09,.05,0),(-.17,.10,0),(-.27,.235,0)],lambda t:.022-.010*t,mat,n=10,sm=3);m.cyl((-.262,.225,0),(-.30,.27,0),.014,mat,.038,n=14);m.pipe([(.11,.05,0),(.19,.07,0),(.20,.15,0),(.105,.19,0)],.009,mat,n=8,sm=4);m.pipe([(-.02,.215,.09),(0,.29,.0),(.02,.215,-.09)],.007,mat,n=7,sm=4)
def gnome(m):
    sk=M('skin',hx('#e8b08e'),uv=5);m.lathe([(0,0),(.05,0),(.062,.02),(.06,.07),(.04,.12),(0,.13)],M('paint',hx('#2d5fa8'),uv=3),n=16);m.lathe([(.0585,.058),(.0625,.06),(.0615,.073),(.0565,.075)],M('leather',hx('#3b2618'),uv=6),n=16);m.ell(0,.145,-.004,.075,.07,.07,sk,nu=12,nv=8);m.ell(0,.142,-.042,.02,.018,.02,sk.but(col=hx('#dd8f74')),nu=8,nv=6)
    m.lathe([(0,.0),(.006,.002),(.028,.045),(.034,.07),(.025,.085),(0,.09)],M('hair',hx('#f0ede6'),uv=10),n=12,xf=TR(0,.055,-.030,rx=.12));m.lathe([(.043,.0),(.045,.006),(.032,.05),(.014,.10),(0,.125)],REDP,n=14,xf=TR(0,.160,0,rx=.12))
    for s in(-1,1):m.ell(s*.024,.012,-.028,.036,.026,.055,M('leather',hx('#4a2f1c'),uv=6),nu=8,nv=6);m.ell(s*.013,.156,-.036,.007,.009,.006,BLACKI,nu=6,nv=4)
def shop():
    m=Model(4);m.nk=.72;m.seg=1;m.minbev=.005;m.cuts=0;W=2.44
    # taban ve doseme
    for i in range(11):m.plank(-2.4+i*.48,.075,.05,.465,.085,2.5,WEATH if i%3 else OAK,bev=.010,warp=.003)
    for z in(-1.17,0,1.25):m.box(0,.025,z,5.0,.05,.12,DARK)
    # direkler
    for s in(-1,1):
        for z,h in((-1.0,2.66),(1.12,3.02)):
            m.box(s*W,h/2+.02,z,.125,h,.125,WALN,bev=.018,seg=2);m.box(s*W,.20,z,.150,.14,.150,IRON,bev=.008)
            for q in(-1,1):nail(m,s*W+q*.04,.20,z-.075,.012)
        m.box(s*W,2.80,.06,.09,.11,2.35,WALN,rx=-.168,bev=.012)
        m.plank(s*W,2.27,-.72,.07,.075,.78,WALN,rx=.80);m.plank(s*W,2.58,.83,.07,.075,.72,WALN,rx=-.80)
        for i in range(6):m.plank(s*W,.70,-.80+i*.345,.045,1.14,.33,PINE if i%2 else OAK,bev=.007)
        m.box(s*W,1.30,.06,.10,.06,2.06,WALN,bev=.012);m.box(s*W,.22,.06,.09,.07,2.06,WALN,bev=.012)
        m.plank(s*(W-.035),.74,.05,.03,.09,2.2,WALN,rx=.50*s)
    # arka duvar
    for i in range(13):m.plank(-2.28+i*.38,1.50,1.15,.368,2.76,.045,[OAK,PINE,WEATH][i%3],bev=.007,warp=.004)
    m.box(0,1.50,1.178,4.86,2.74,.016,DARK,bev=0)
    for y in(.55,2.70):m.box(0,y,1.19,4.80,.10,.05,WALN)
    m.box(0,2.98,1.12,5.0,.10,.12,WALN,bev=.015);m.box(0,2.62,-1.0,5.0,.12,.11,WALN,bev=.015)
    # tezgah onu
    for i in range(14):m.plank(-2.21+i*.34,.64,-.965,.328,1.0,.036,[PINE,OAK,PINE,WEATH][i%4],bev=.007,warp=.003)
    for y,h in((.18,.12),(1.085,.09)):m.box(0,y,-1.00,4.86,h,.045,WALN,bev=.010)
    for x in(-2.36,-1.18,0,1.18,2.36):m.box(x,.635,-1.005,.10,.82,.050,WALN,bev=.010);[nail(m,x+q*.02,yy_,-1.031,.010) for q in(-1,1) for yy_ in(.27,1.0)]
    for k in range(4):m.plank(-1.77+k*1.18,.635,-1.0,1.28,.075,.030,WALN,rz=(.62 if k%2 else -.62),bev=.008)
    # tezgah ustu: uc kalin tahta, yuvarlak kenar
    for k,(z,d) in enumerate(((-1.12,.26),(-.855,.26),(-.59,.26))):m.box(0,1.178,z,5.12,.062,d,CTOP,bev=.014 if k else .024,seg=3)
    m.box(0,1.125,-.86,4.9,.05,.70,DARK,bev=0)
    # cati: egimli tahta + kiremit
    rx=-.168;m.box(0,3.04,.52,5.22,.05,1.62,WALN,rx=rx);RT=M('rooftile',(.95,.90,.88),uv=.62,jit=0)
    def tile(u,v):
        x=-2.68+5.36*u;t=1.72*v;return(x,2.985-.0+ -sin(rx)*0+(.285-t*sin(-rx))*1.0+.06,.52+.86*0+(.86-1.72*v)*cos(rx)*-1)
    # kiremit yuzeyi gercek oluklu
    n=5*4*8;V=[];F=[];U=[];rows=6
    for r_ in range(rows):
        for e in(0,1):
            for i in range(n+1):
                x=-2.68+5.36*i/n;ph=(x*3.72)%1;hh=.030*math.sqrt(max(0,1-((ph-.42)/.44)**2));t=(r_+e*1.06)/rows*1.70;z=-.33+t;y=3.118-(z-.52)*math.tan(rx)*1.0*-1*-1
                y=3.115+(z-.52)*math.tan(.168)*1.0+hh+(.028*(1-e));V.append((x,y,z));
    for r_ in range(rows):
        b=r_*2*(n+1)
        for i in range(n):F.append([b+i,b+i+1,b+n+1+i+1,b+n+1+i]);U.append([((-2.68+5.36*q/n)*3.72/6/.62,-(r_+e)/6/.62) for q,e in((i,0),(i+1,0),(i+1,1),(i,1))])
    m.raw(V,F,RT.but(uv=.62),None,60,U,uvoff=(0,0));m.raw([(x,y-.012,z) for x,y,z in V],[f[::-1] for f in F],RT,None,60,[u[::-1] for u in U],uvoff=(0,0))
    m.box(0,3.03,-.335,5.36,.10,.03,WALN);
    for s in(-1,1):m.box(s*2.69,3.10,.52,.03,.12,1.74,WALN,rx=rx)
    # tente: cizgili kumas, sarkik, dalgali etek
    NS=10;ns=7
    for i in range(NS):
        mt=FABR if i%2 else FABW
        def aw(u,v,i=i):
            x=-2.52+(i+u)*5.04/NS;xx_=(i+u)/NS;t=v;sag=.055*sin(pi*t)*(1-.25*cos(xx_*pi*2*NS/2))+.012*sin(xx_*pi*2*NS)*t;z=-.40-1.72*t;return(x,2.965-.47*t-sag,z)
        m.sheet(aw,ns,14,mt,thick=.006,smooth=70,scale=(.504,1.8))
        def val(u,v,i=i):
            x=-2.52+(i+u)*5.04/NS;d=.13+.09*sin(pi*u)**.6;return(x,2.495-d*v,-2.122-.012*sin(u*pi)*v-.010*sin((i+u)*6.283)*v)
        m.sheet(val,ns,3,mt,thick=.006,smooth=60,scale=(.504,.22));m.pipe([val(k/8,1.) for k in range(9)],.007,M('fabric',hx('#e8c25a'),uv=8),n=5)
    m.cyl((-2.54,2.492,-2.115),(2.54,2.492,-2.115),.017,STEEL,n=10);m.cyl((-2.54,2.955,-.40),(2.54,2.955,-.40),.02,BLACKI,n=10)
    for s in(-1,1):m.pipe([(s*2.50,2.49,-2.11),(s*2.48,2.30,-1.55),(s*2.45,2.05,-1.06)],.014,BLACKI,n=8,sm=4);m.pipe([(s*2.51,2.49,-2.11),(s*2.51,2.955,-.42)],.013,BLACKI,n=8)
    # raflar
    for y in(1.72,2.22):
        m.plank(0,y,.98,4.62,.045,.31,WALN,bev=.010,warp=.002)
        for x in(-2.0,-.68,.68,2.0):m.pipe([(x,y-.025,1.12),(x,y-.17,1.115),(x,y-.17,1.10),(x,y-.03,.86)],.009,BLACKI,n=6);
    y=1.745
    for i in range(4):m.push(TR(-1.92+i*.42,y,.98));pot(m,.32,FCOL[i],seed=i+2,flowers=4,leaves=11);m.pop()
    for i in range(6):
        m.push(TR(.02+i*.165,y+.115,1.00,rx=.14));m.box(0,0,0,.135,.225,.012,PAPER.but(col=FCOL[i%5]),bev=.004);m.box(0,.02,-.008,.10,.11,.004,PAPER,bev=0);bloom(m,0,.02,-.014,.030,FCOL[(i+2)%5],0,tilt=0);m.pop()
    m.push(TR(1.42,y,.97));wcan(m,M('paint',hx('#3f86ad'),uv=2,rough=.8));m.pop();m.push(TR(1.98,y,.96,ry=.2));gnome(m);m.pop()
    m.push(TR(1.72,y+.045,.96));[m.pipe([(sin(a/16*6.283)*(.085-.012*k),.02*k,cos(a/16*6.283)*(.085-.012*k)) for a in range(16)],.016,ROPE,n=6,closed=True) for k in range(4)];m.pop()
    y=2.245;CC=[hx('#c8432f'),hx('#3f8a4c'),hx('#e2b43a'),hx('#4a78b5')]
    for i in range(7):can(m,-1.98+i*.27,y,.98,.20+.05*(i%3),.082,CC[i%4])
    for i in range(3):m.push(TR(.38+i*.47,y+.16,.98,ry=.12*(i-1)));crate(m,.30,PINE,nails=False);m.pop()
    for i in range(4):
        x=1.66+i*.17;m.lathe([(0,0),(.055,0),(.058,.01),(.058,.12),(.045,.14),(.045,.155)],M('glass',hx('#bcd6cf'),uv=2),n=14,xf=TR(x,y,.97));m.lathe([(0,.0),(.05,0),(.05,.10),(0,.10)],[M('burlap',c,uv=6) for c in(hx('#d8a43a'),hx('#7a4a2a'),hx('#c7c08a'),hx('#8a3a2a'))][i],n=10,xf=TR(x,y+.006,.97));m.lathe([(0,.168),(.048,.168),(.050,.15),(.050,.145)],BRASS,n=14,xf=TR(x,y,.97))
    # duvarda asili aletler
    for x,k in((-1.75,0),(-1.35,1),(1.35,2),(1.8,3)):
        nail(m,x,1.52,1.125,.014);m.cyl((x,.72,1.105),(x,1.50,1.105),.014,PINE,.016,n=8);X=TR(x,.70,1.10)
        if k==0:m.extrude([(-.09,0),(.09,0),(.10,-.16),(.05,-.25),(0,-.28),(-.05,-.25),(-.10,-.16)],.008,STEEL,X)
        elif k==1:
            m.box(x,.70,1.10,.26,.03,.02,IRON)
            for q in range(7):m.pipe([(x-.12+q*.04,.70,1.10),(x-.12+q*.04,.66,1.07),(x-.12+q*.04,.60,1.075)],.006,IRON,n=5)
        elif k==2:
            for q in(-.055,0,.055):m.pipe([(x+q*.6,.72,1.10),(x+q,.64,1.095),(x+q,.45,1.095)],.007,STEEL,n=5)
        else:m.box(x,.63,1.10,.16,.15,.010,IRON,bev=.004)
    # tezgah ustu esyalar
    m.push(TR(1.45,1.21,-.82));register(m);m.pop();m.push(TR(-1.55,1.21,-.82));basket(m);m.pop()
    m.push(TR(.60,1.21,-.93));m.lathe([(0,0),(.072,0),(.075,.012),(.055,.02),(0,.02)],WALN,n=18);m.lathe([(.058,.028),(.060,.034),(.052,.062),(.030,.082),(.010,.088),(0,.088)],BRASS,n=20);m.cyl((0,.086,0),(0,.104,0),.009,BRASS,.007,n=10);m.pop()
    m.push(TR(-.72,1.212,-.92,ry=.2));m.box(0,.010,0,.30,.018,.22,M('leather',hx('#5b3a24'),uv=3));m.box(.004,.024,0,.28,.012,.20,PAPER);[m.box(.0,.031,-.07+k*.022,.22,.0015,.004,M('paint',hx('#6a7f9a'),uv=1),bev=0) for k in range(7)];m.cyl((.05,.037,.05),(.17,.037,-.05),.0055,M('paint',hx('#e0a63a'),uv=2),n=6);m.pop()
    m.push(TR(-2.12,1.21,-.80));pot(m,.30,FCOL[4],seed=31,flowers=5,leaves=12);m.pop();m.push(TR(2.18,1.21,-.80,ry=.4));gnome(m);m.pop()
    # fenerler
    for s in(-1,1):m.pipe([(s*W,2.36,-1.06),(s*W,2.40,-1.20),(s*W,2.36,-1.30),(s*W,2.33,-1.31)],.008,BLACKI,n=6,sm=3);lantern(m,s*W,2.09,-1.31,1.15)
    m.pipe([(0,2.60,-.55),(0,2.47,-.55)],.004,BLACKI,n=5);lantern(m,0,2.22,-.55,1.2)
    # tabela tahtasi (yazi ayri)
    for k in range(3):m.plank(0,3.165+k*.205,-.40,3.0,.20,.045,WALN if k%2 else DARK,bev=.008,warp=.002)
    for y_ in(3.045,3.69):m.box(0,y_,-.415,3.16,.07,.085,OAK,bev=.012)
    for s in(-1,1):
        m.box(s*1.545,3.367,-.415,.07,.71,.085,OAK,bev=.012);m.pipe([(s*1.15,3.36,-.37),(s*1.15,3.22,.05)],.02,BLACKI,n=8)
        m.pipe([(s*.85,3.72,-.40),(s*.85,3.90,-.45),(s*.85,3.93,-.62),(s*.85,3.86,-.70)],.011,BLACKI,n=7,sm=4);m.lathe([(.018,.10),(.03,.085),(.085,.02),(.088,.01),(.075,.012),(.0,.05)],GREENP,n=16,xf=TR(s*.85,3.78,-.72,rx=.35));m.ell(s*.85,3.795,-.722,.06,.06,.06,LAMP,nu=10,nv=7)
    # yan esyalar (carpisma kutusu ayni)
    m.push(TR(-3.35,.425,.45,ry=.12));crate(m,.85,PINE);m.pop();m.push(TR(-3.3,1.16,.4,ry=-.3));crate(m,.62,OAK);m.pop();m.push(TR(-3.5,.30,-.55,ry=.5));crate(m,.60,WEATH.but(col=hx('#b59a74')));m.pop()
    m.push(TR(-2.86,0,-.76,ry=.4));sack(m,.80,True,3);m.pop();m.push(TR(-3.98,0,.3));sack(m,.72,False,5);m.pop();m.push(TR(-4.02,0,-.38,ry=1));sack(m,.60,False,9);m.pop()
    m.push(TR(3.25,0,.75));barrel(m);m.pop();m.push(TR(3.5,0,-.35,ry=.25));wheelbarrow(m);m.pop()
    for x,z,s,c,sd in((2.8,-1.05,.7,1,11),(3.85,.95,.55,0,12),(-2.75,.95,.5,2,13),(4.0,-1.05,.45,3,14)):m.push(TR(x,0,z));pot(m,s,FCOL[c],seed=sd,flowers=8,leaves=22);m.pop()
    return m
def sign(txt):
    m=Model(2);m.text(txt,.62 if len(txt)<6 else .56,.05,GOLDP,TR(0,3.355,-.445,ry=pi),bev=.008);return m
# --- cit ---
def fence(L,lod=0):
    """L uzunlugunda bir bolme: solda babası; +x boyunca"""
    m=Model(9);m.nk=.7;W=M('paint',hx('#dbd7ca'),uv=1.3,rough=1.25,jit=.03);n=round(L/.21);st=L/n
    if lod:
        for y in(.32,.74):m.box(L/2,y,.028,L,.075,.03,W,bev=0)
        for i in range(n):m.extrude([(-.045,.06),(.045,.06),(.045,.93),(0,1.0),(-.045,.93)],.022,W,TR((i+.5)*st,0,-.0),bev=0)
        m.box(0,.56,.02,.12,1.12,.12,W,bev=0);return m
    for y in(.32,.74):m.box(L/2,y,.028,L,.078,.032,W,bev=.006,seg=1)
    for i in range(n):
        x=(i+.5)*st;w=.046;h=.93+.004*sin(i*2.3);p=[(-w,.055),(w,.055),(w,h-.03)]+[(w*.98*cos(a)+0,h-.03+.10*sin(a)) for a in(.5,1.0)]+[(0,h+.085)]+[(-w*.98*cos(a),h-.03+.10*sin(a)) for a in(1.0,.5)]+[(-w,h-.03)]
        m.extrude(p,.022,W,TR(x,0,.0,rz=.006*sin(i*3.1)),bev=.004)
    m.box(0,.56,.02,.125,1.12,.125,W,bev=.012);m.box(0,1.13,.02,.165,.035,.165,W,bev=.010);m.lathe([(.05,0),(.052,.012),(.035,.025),(.06,.055),(.066,.085),(.055,.118),(.028,.138),(0,.143)],W,n=16,xf=TR(0,1.147,.02));m.box(0,.05,.02,.15,.10,.15,CONC,bev=.015)
    return m
# --- evler ---
def house(kind,lod=1):
    """orijin zeminde, on yuz -z. Duvar rengi 'plaster' + cati 'rooftile' oyunda evden eve boyanir"""
    m=Model(20+kind);m.seg=1;m.minbev=.02;m.cuts=0;m.nk=.6;w,d,h=[(12.4,8.,4.9),(11.6,8.4,5.1),(13.2,7.8,4.7)][kind];P=M('plaster',(.98,.98,.98),uv=.45,jit=0);T=M('paint',hx('#e0dccf'),uv=1);RT=M('rooftile',(.98,.94,.92),uv=.42,jit=0);BR=M('brick',(.95,.92,.90),uv=.62,jit=0);G=GLASSM.but(emis=.5,jit=0,uv=.5);P.aomin=.86;RT.aomin=.9;BR.aomin=.75;G.aomin=1
    zf=-d/2;rise=w*.30 if kind!=2 else w*.24;ov=.55
    m.box(0,h/2+.2,0,w,h-.2,d,P,bev=0);m.box(0,.225,0,w+.12,.45,d+.12,BR if kind!=1 else M('stone',(.92,.90,.87),uv=.5),bev=.03)
    # besik cati: iki kalin kanat + saçak
    sl=math.atan2(rise,w/2);ln=(w/2+ov)/cos(sl)
    for s in(-1,1):
        X=TR(s*(w/4+ov/2),h+rise/2-ov/2*math.tan(sl)+.10,0,rz=-s*sl);nseg=8
        V=[(-ln/2 if 0 else 0,0,0)];a,b=ln/2,d/2+ov
        P0=[(-a,.09,-b),(a,.09,-b),(a,.09,b),(-a,.09,b)];uvs=[[((q[2])/1.,(q[0]*s)/1.) for q in P0]];m.raw(P0,[[0,3,2,1]],RT,X,30,[[uvs[0][0],uvs[0][3],uvs[0][2],uvs[0][1]]],uvoff=(0,0),ds=True);m.box(0,0,0,ln,.17,2*b,T.but(col=hx('#d9d2c2')),bev=0,xf=None) if 0 else None
        m.push(X);m.box(0,0,0,ln-.02,.16,2*b-.02,M('wood',hx('#8a6a4c'),uv=.8),bev=0)
        for e in(-1,1):m.box(0,-.01,e*(b+.015),ln+.04,.24,.045,T,bev=.008)
        m.pop();x=s*(w/2+ov+.03);y=h-ov*math.tan(sl)+.10
        m.pipe([(x,y-.03,-b-.05),(x,y-.03,b+.05)],.075,M('steel',hx('#e6e4de'),uv=1,metal=.2),n=8);m.pipe([(x,y-.06,zf+.12-.2),(x-s*.2,y-.45,zf+.12-.2),(s*(w/2+.06),y-.75,zf-.06),(s*(w/2+.06),.25,zf-.06)],.05,M('steel',hx('#e6e4de'),uv=1,metal=.2),n=8)
    for k in range(int((d+2*ov)/.42)):m.lathe([(.13,-.22),(.145,-.2),(.13,.22)],RT.but(uv=.3),n=10,a0=-pi/2,a1=pi/2,xf=TR(0,h+rise+.12,-d/2-ov+.21+k*.42,rx=pi/2,rz=0)@Matrix.Rotation(pi,4,'Y')) if not lod else None
    # alin ucgenleri
    for e in(-1,1):
        z=e*(d/2-.001);tri=[(-w/2,h,z),(w/2,h,z),(0,h+rise,z)];m.raw(tri,[[0,1,2] if e>0 else [2,1,0]],P,None,30,ds=True);m.lathe([(0,0),(.42,0)],DARK,n=16,xf=TR(0,h+rise*.42,e*(d/2+.02),rx=e*pi/2));m.lathe([(.36,0),(.36,.05),(.46,.05),(.46,0)],T,n=20,xf=TR(0,h+rise*.42,e*(d/2+.0),rx=e*pi/2))
        for q in(-.18,-.06,.06,.18):m.box(0,h+rise*.42+q,e*(d/2+.04),.70-abs(q)*1.6,.03,.03,T,bev=0,rx=.5*e)
    # koseler
    for sx in(-1,1):
        for sz in(-1,1):m.box(sx*w/2,h/2+.2,sz*d/2,.24,h-.4,.24,T,bev=.015)
    m.box(0,h-.06,zf-.02,w+.05,.24,.10,T,bev=.01);m.box(0,h-.06,d/2+.02,w+.05,.24,.10,T,bev=.01)
    def window(x,y,z,ry,ww=1.25,hh=1.35,box=True,sh=None):
        m.push(TR(x,y,z,ry=ry));m.box(0,0,.02,ww,hh,.05,G,bev=0);t=.10
        for sg in(-1,1):m.box(sg*(ww/2+t/2-.01),0,-.045,t,hh+2*t,.11,T,bev=.012);m.box(0,sg*(hh/2+t/2-.01),-.045,ww+2*t,t,.12,T,bev=.012)
        m.box(0,0,-.028,.05,hh,.05,T,bev=.006);m.box(0,.12,-.028,ww,.05,.05,T,bev=.006);m.box(0,-hh/2-.14,-.10,ww+.36,.07,.26,T,bev=.014)
        for sg in(-1,1):m.sheet(lambda u,v,sg=sg:(sg*(ww/2-.02-u*.34),hh/2-.02-v*(hh-.05),-.012+.012*sin(u*14)),6,1,M('fabric',hx('#efe4cf'),uv=1.4),thick=.004,scale=(.4,1.3))
        if sh:
            for sg in(-1,1):
                m.push(TR(sg*(ww/2+.42),0,-.045));m.box(0,0,0,.50,hh+.12,.045,sh,bev=.008)
                if not lod:[m.box(0,-hh/2+.10+k*.115,-.028,.38,.075,.02,sh.but(col=tuple(c*.92 for c in sh.col)),rx=.45,bev=.004) for k in range(int(hh/.115))]
                m.pop()
        if box:
            m.box(0,-hh/2-.30,-.20,ww+.05,.20,.24,WALN,bev=.012);r=random.Random(int(x*10+kind))
            for k in range(16 if not lod else 7):
                a=r.random()*6.28;xx_=-ww/2+.05+(k+.5)/16*(ww-.1) if not lod else -ww/2+(k+.5)/7*ww;leafq(m,xx_,-hh/2-.20,-.20,.20,.09,a,r.uniform(.5,1.2),LEAF)
                if k%2==0:bloom(m,xx_,-hh/2-.04+r.random()*.06,-.22,.075,FCOL[(kind*2+k//4)%5],a)
        m.pop()
    SH=M('paint',[hx('#3f6b5a'),hx('#4a5f86'),hx('#8a4a3a')][kind],uv=1.2);y0=h*.56
    if kind==0:
        for x in(-w*.32,w*.32):window(x,y0,zf-.02,0,sh=SH)
        window(0,h+rise*.0+0-.0,zf+9e9,0) if 0 else None;dx=0
    elif kind==1:
        window(-w*.30,y0,zf-.02,0,2.3,1.45);window(w*.33,y0,zf-.02,0,sh=SH);dx=w*.06
    else:
        for x in(-w*.36,-w*.12,w*.36):window(x,y0,zf-.02,0,1.15,1.35,sh=SH if x!=-w*.12 else None)
        dx=w*.13
    for s in(-1,1):window(s*(w/2+.02),y0,-d*.05,-s*pi/2,1.3,1.3,box=False)
    window(-w*.22,y0,d/2+.02,pi,1.3,1.3,box=False);window(w*.22,y0,d/2+.02,pi,1.3,1.3,box=False)
    # kapi + veranda
    D=M('paint',[hx('#a8372b'),hx('#2f5d74'),hx('#3d6e45')][kind],uv=1.2,rough=.8);m.box(dx,1.42,zf-.03,1.04,2.14,.08,D,bev=.01)
    for q in((-.24,1.95),(.24,1.95)):m.box(dx+q[0],q[1],zf-.075,.36,.62,.02,G,bev=0);
    for q in((-.24,.95),(.24,.95),(-.24,1.42),(.24,1.42)):m.box(dx+q[0],q[1],zf-.075,.36,.36,.025,D.but(col=tuple(c*.9 for c in D.col)),bev=.012)
    for s in(-1,1):m.box(dx+s*.60,1.46,zf-.05,.15,2.24,.14,T,bev=.012)
    m.box(dx,2.60,zf-.05,1.40,.17,.18,T,bev=.014);m.ell(dx+.42,1.38,zf-.11,.07,.07,.07,BRASS,nu=10,nv=6)
    pw=[3.0,3.6,2.8][kind];pd=1.9;m.box(dx,.17,zf-pd/2,pw,.34,pd,CONC,bev=.02)
    for k in range(9):m.plank(dx,.355,zf-pd+.10+k*.212,pw-.06,.035,.205,WEATH,bev=.006)
    for k in range(2):m.box(dx,.115-k*.0+.0-(.0),zf-pd-.17-.30*k,1.7,.23-.11*k,.34,CONC,bev=.02) if k==0 else m.box(dx,.06,zf-pd-.47,1.9,.12,.34,CONC,bev=.02)
    for s in(-1,1):
        x=dx+s*(pw/2-.12);m.box(x,1.48,zf-pd+.12,.13,2.25,.13,T,bev=.014);m.box(x,2.56,zf-pd+.12,.20,.10,.20,T,bev=.012);m.box(x,.95,zf-pd/2,.06,.07,pd-.2,T,bev=.012);m.box(x,.50,zf-pd/2,.05,.05,pd-.2,T,bev=.008)
        for k in range(8):m.box(x,.72,zf-pd+.30+k*.21,.035,.46,.035,T,bev=0)
        if pw/2-.95>.35:
            c=dx+s*(pw/2+.95)/2-s*.03;L_=pw/2-.95-.1;m.box(c,.95,zf-pd+.12,L_,.07,.06,T,bev=.012);m.box(c,.5,zf-pd+.12,L_,.05,.05,T,bev=.008)
    m.box(dx,2.68,zf-pd/2+.05,pw+.1,.14,pd+.1,T,bev=.012);a=.30;X=TR(dx,2.98,zf-pd/2-.02,rx=-a)
    P0=[(-pw/2-.22,.07,-pd/2-.32),(pw/2+.22,.07,-pd/2-.32),(pw/2+.22,.07,pd/2+.12),(-pw/2-.22,.07,pd/2+.12)];u=[(q[0],-q[2]) for q in P0];m.raw(P0,[[0,3,2,1]],RT,X,30,[[u[0],u[3],u[2],u[1]]],uvoff=(0,0),ds=True);m.push(X);m.box(0,0,0,pw+.42,.12,pd+.42,T,bev=.01);m.pop()
    for s in(-1,1):m.raw([(dx+s*pw/2,2.74,zf-pd),(dx+s*pw/2,2.74,zf),(dx+s*pw/2,3.25,zf)],[[0,1,2] if s>0 else [2,1,0]],T,None,30,ds=True)
    m.push(TR(dx+pw*.28,2.42,zf-pd+.5));lantern(m,0,0,0,1.6);m.pop()
    m.push(TR(dx-pw*.36,.375,zf-pd+.42));pot(m,.62,FCOL[kind],seed=kind+40,flowers=5,leaves=12) ;m.pop()
    # baca
    cx,cz=w*.24,d*.18;yb=h+rise*(1-abs(cx)/(w/2));m.box(cx,yb+.45,cz,.80,1.9,.70,BR,bev=.01);m.box(cx,yb+1.42,cz,.96,.13,.86,CONC,bev=.02);[m.lathe([(.10,0),(.115,0),(.10,.30),(.12,.32),(.10,.34),(.085,.30)],TERR,n=12,xf=TR(cx+q,yb+1.48,cz)) for q in(-.18,.18)]
    # kose calilari
    r=random.Random(kind)
    for x in(-w*.44,w*.46):
        for k in range(60 if not lod else 20):a=r.random()*6.28;q=r.random()**.5*.5;leafq(m,x+sin(a)*q,.05+r.random()*.55,zf-.75+cos(a)*q*.8,.32,.16,a+r.uniform(-1,1),r.uniform(.1,1.3),LEAF if k%4 else LEAF2)
    return m
# --- tas avlu ---
def patio(x0,x1,z0,z1):
    m=Model(6);r=random.Random(4);y=z0
    COL=[hx('#cfc7b6'),hx('#bdb6a8'),hx('#d6cbb2'),hx('#aeaaa2'),hx('#c6b79d')]
    # degisken genislikte sira sira dogal tas
    zs=[.62,.80,.70,.86,.66,.78];k=0
    while y<z1-.01:
        h=min(zs[k%6],z1-y);h=z1-y if z1-y-h<.35 else h;x=x0
        while x<x1-.01:
            w=r.uniform(.62,1.25);w=x1-x if x1-x-w<.45 else min(w,x1-x);g=.016;c=r.choice(COL);hh=.030+r.uniform(-.006,.006)
            a,b,cz,dz=x+g,x+w-g,y+g,y+h-g;j=lambda:r.uniform(0,.018);p=[(a+j(),-(cz+j())),((a+b)/2+j(),-(cz+j()*.8)),(b-j(),-(cz+j())),(b-j()*.6,-(cz+dz)/2),(b-j(),-(dz-j())),((a+b)/2-j(),-(dz-j()*.8)),(a+j(),-(dz-j())),(a+j()*.6,-(cz+dz)/2)]
            m.extrude(p,.05,STONE.but(jit=.06),TR(0,hh-.025,0,rx=-pi/2)@TR(rx=r.uniform(-.004,.004),ry=r.uniform(-.004,.004)),bev=.012,seg=1,tint=c,smooth=50);x+=w
        y+=h;k+=1
    return m
def curb(L=4.):
    m=Model(3);n=4
    for i in range(n):m.box((i+.5)*L/n,.05,0,L/n-.012,.20,.20,CONC,bev=.022)
    return m
def lamppost():
    m=Model(3);I=M('iron',hx('#2f3a36'),uv=1.5,metal=.6)
    m.lathe([(0,0),(.17,0),(.17,.05),(.12,.10),(.105,.30),(.075,.36),(.05,.45),(.042,1.6),(.05,1.63),(.05,1.68),(.040,1.72),(.034,3.35),(.05,3.38),(.03,3.42)],I,n=16)
    m.pipe([(-.28,3.18,0),(.28,3.18,0)],.014,I,n=6);[m.ell(s*.28,3.18,0,.05,.05,.05,I,nu=8,nv=6) for s in(-1,1)];m.lathe([(0,3.42),(.11,3.42),(.13,3.46),(.12,3.48)],I,n=6);m.lathe([(.11,3.48),(.17,3.86)],LAMP,n=6,smooth=10);m.lathe([(.19,3.86),(.20,3.89),(.10,4.02),(.03,4.08),(.03,4.12),(0,4.16)],I,n=6,smooth=20)
    for k in range(6):a=(k)/6*6.283;m.pipe([(sin(a)*.115,3.48,cos(a)*.115),(sin(a)*.175,3.86,cos(a)*.175)],.008,I,n=4)
    return m
