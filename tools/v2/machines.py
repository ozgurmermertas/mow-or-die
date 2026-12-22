"""İtmeli ve motorlu biçme makinesi, traktör, el aletleri. -z ileri."""
from scene import *
import people
CASTR=lambda c:M('paint',hx(c),uv=1.6,rough=.75,metal=.15)
CHROME=M('steel',hx('#dfe4e8'),uv=2,metal=1,rough=.45);RUBK=M('rubber',hx('#2a2a2c'),uv=3);PLB=M('rubber',hx('#26282a'),uv=2.5,rough=.8);BLADE=M('steel',hx('#d5dade'),uv=3,metal=1,rough=.6)
def bolt(m,p,q,r=.012,mat=GALV):m.cyl(p,q,r,mat,n=6)
def swheel(m,x,y,z,R,w,sd,rim='#d9d9d6'):
    """kucuk plastik tekerlek"""
    X=TR(x,y,z,rz=-pi/2*sd);k=R/.135;pr=[(R*.72,-w/2),(R*.93,-w/2),(R,-w*.30),(R,w*.30),(R*.93,w/2),(R*.72,w/2)];m.lathe(pr,RUBK,n=28,xf=X);n=22
    for i in range(n):a=i/n*6.2832;m.push(X);m.box(sin(a)*R,0,cos(a)*R,w*.0+.012*k,w*.88,.010*k,RUBK,ry=a+pi/2*0,bev=0);m.pop()
    m.lathe([(0,w*.32),(R*.16,w*.36),(R*.22,w*.10),(R*.58,w*.12),(R*.64,w*.48),(R*.74,w*.48),(R*.74,-w*.48),(0,-w*.46)],M('paint',hx(rim),uv=3,rough=.8),n=24,xf=X)
    for i in range(6):a=i/6*6.2832;m.push(X);m.box(sin(a)*R*.40,w*.20,cos(a)*R*.40,R*.12,w*.20,R*.40,M('paint',hx(rim),uv=3),ry=a,bev=.003);m.pop()
    m.cyl((x+sd*w*.30,y,z),(x+sd*(w*.5+.008),y,z),R*.10,GALV,n=6)
def handle(m,w0,z0,y0,wt):
    """GRIP'e giden boru gidon"""
    gy,gz=people.GRIP[1],people.GRIP[2];T=M('paint',hx('#2b2d2f'),uv=2,rough=.8,metal=.4)
    P=[(-w0,y0,z0),(-w0,y0+.10,z0+.13),(-wt,gy-.06,gz-.12),(-wt,gy,gz-.03)];m.pipe([(-w0,y0,z0),(-w0*.99,y0+.12,z0+.17),(-(w0+wt)/2,(y0+gy)/2,(z0+gz)/2-.02),(-wt,gy-.05,gz-.09),(-wt*.94,gy,gz-.012),(-wt*.7,gy,gz),(wt*.7,gy,gz),(wt*.94,gy,gz-.012),(wt,gy-.05,gz-.09),((w0+wt)/2,(y0+gy)/2,(z0+gz)/2-.02),(w0*.99,y0+.12,z0+.17),(w0,y0,z0)],.0135,T,n=10,sm=5)
    for s in(-1,1):m.cyl((s*.135,gy,gz),(s*.265,gy,gz),.0175,M('rubber',hx('#1f2022'),uv=8),n=12,bev=.003);[m.lathe([(.0178,0),(.0192,.002),(.0178,.004)],RUBK,n=12,xf=TR(s*(.145+k*.015),gy,gz,rz=-pi/2)) for k in range(8)]
    return T
def pushmower():
    """silindirli itmeli makine + 0.95 m govde"""
    m=Model(3);m.nk=.9;R=CASTR('#c8261d');z=-1.15;W=.95
    # sac govde: yuvarlatilmis, sisirilmis tabla
    def deck(u,v,inn=0):
        a=u*2*pi;p=.42;c=math.copysign(abs(cos(a))**p,cos(a));s=math.copysign(abs(sin(a))**p,sin(a))
        prof=[(1.0,.105),(1.0,.165),(.985,.205),(.93,.235),(.80,.248),(.52,.252),(.50,.285),(.46,.300),(.0,.305)];t=v*(len(prof)-1);i=min(len(prof)-2,int(t));f=t-i;r=prof[i][0]*(1-f)+prof[i+1][0]*f;y=prof[i][1]*(1-f)+prof[i+1][1]*f
        k=1 if r>.55 else 1;return(s*(W/2)*r,y,z+c*.40*r)
    m.sheet(deck,56,16,R,smooth=50,scale=(2.7,.6));m.P[-1]['ds']=True;m.pipe([deck(i/56,0) for i in range(56)],.010,R.but(col=hx('#a81f18')),n=6,closed=True)
    m.box(0,.19,z-.415,W*.80,.055,.035,R.but(col=hx('#e8e4da')),bev=.012);[bolt(m,(x,.255,z+dz),(x,.264,z+dz)) for x in(-.36,.36) for dz in(-.28,.28)]
    # motor
    m.cyl((0,.30,z),(0,.335,z),.185,M('iron',hx('#8d9296'),uv=3,metal=.7),n=28,bev=.006)
    for k in range(7):m.cyl((0,.340+k*.013,z),(0,.346+k*.013,z),.150-.0*k,GALV,n=24)
    m.cyl((0,.335,z),(0,.43,z),.125,BLACKI,n=20)
    m.lathe([(.170,.425),(.178,.435),(.176,.490),(.160,.520),(.120,.538),(.0,.542)],CASTR('#24282b'),n=30,xf=TR(0,0,z));m.lathe([(.055,.546),(.060,.553),(.0,.557)],R,n=20,xf=TR(0,0,z))
    for k in range(18):a=k/18*6.2832;m.push(TR(sin(a)*.115,.540,z+cos(a)*.115,ry=a));m.box(0,0,0,.010,.006,.060,PLB,bev=0);m.pop()
    m.box(.215,.40,z+.02,.12,.11,.19,CASTR('#e9e6de'),bev=.028,seg=2);m.cyl((.215,.455,z+.06),(.215,.480,z+.06),.028,PLB,n=14,bev=.004)
    m.box(-.205,.385,z-.02,.09,.085,.16,M('iron',hx('#7d7a75'),uv=3,metal=.6),bev=.015);[m.box(-.253,.36+k*.018,z-.02,.006,.007,.12,BLACKI,bev=0) for k in range(4)]
    m.pipe([(.05,.50,z+.175),(.04,.56,z+.28),(.0,.70,z+.50)],.004,PLB,n=5,sm=3);m.pipe([(-.02,.565,z+.165),(.02,.575,z+.185),(.06,.565,z+.165)],.010,PLB,n=7,sm=2)
    for s in(-1,1):
        for dz in(-.30,.30):swheel(m,s*(W/2+.045),.135,z+dz,.135,.062,s,'#e8e5dc');bolt(m,(s*(W/2-.02),.17,z+dz),(s*(W/2+.02),.17,z+dz),.02)
        m.box(s*(W/2-.075),.262,z+.33,.05,.055,.10,GALV,bev=.008)
    T=handle(m,W/2-.075,z+.33,.27,.285);gy,gz=people.GRIP[1],people.GRIP[2];m.pipe([(-.20,gy-.030,gz-.045),(0,gy-.034,gz-.052),(.20,gy-.030,gz-.045)],.006,R,n=6);m.box(0,gy-.10,gz-.17,.20,.05,.035,PLB,rx=.5,bev=.01)
    m.pipe([(-.36,.52,-.62),(.0,.53,-.61),(.36,.52,-.62)],.010,T,n=7);return m
def gasmower():
    """genis bicakli, torbali, kendinden yuruyen"""
    m=Model(4);m.nk=.9;Y=CASTR('#e8a90c');z=-1.15;W=1.7;K=CASTR('#2a2d30')
    def deck(u,v):
        a=u*2*pi;p=.34;c=math.copysign(abs(cos(a))**p,cos(a));s=math.copysign(abs(sin(a))**p,sin(a));prof=[(1.,.10),(1.,.17),(.985,.215),(.94,.245),(.86,.258),(.60,.262),(.585,.29),(.55,.302),(0,.306)];t=v*(len(prof)-1);i=min(len(prof)-2,int(t));f=t-i;r=prof[i][0]*(1-f)+prof[i+1][0]*f;return(s*(W/2)*(1-(1-r)*.75),prof[i][1]*(1-f)+prof[i+1][1]*f,z+c*.42*r)
    m.sheet(deck,64,16,Y,smooth=50,scale=(4.2,.6));m.P[-1]['ds']=True;m.pipe([deck(i/64,0) for i in range(64)],.012,Y.but(col=hx('#b98200')),n=6,closed=True)
    for s in(-1,1):m.lathe([(0,.30),(.23,.30),(.25,.315),(.235,.355),(.16,.375),(0,.38)],K,n=26,xf=TR(s*.52,0,z));m.cyl((s*.52,.375,z),(s*.52,.41,z),.035,GALV,n=8);[bolt(m,(s*.52+sin(a)*.19,.36,z+cos(a)*.19),(s*.52+sin(a)*.19,.37,z+cos(a)*.19),.011) for a in(0,1.57,3.14,4.71)]
    m.box(0,.150,z-.44,W*.92,.10,.05,K,bev=.016);[m.box(s*.80,.19,z-.40,.06,.13,.10,K,bev=.015) for s in(-1,1)]
    # motor: iki silindirli
    m.box(0,.36,z,.46,.12,.44,M('iron',hx('#84898d'),uv=3,metal=.7),bev=.02,seg=2);m.cyl((0,.42,z),(0,.47,z),.20,BLACKI,n=24)
    for s in(-1,1):
        for k in range(6):m.box(s*(.23+k*.019),.43,z-.03,.009,.15,.19,GALV,bev=0)
        m.box(s*.255,.43,z-.03,.12,.11,.14,BLACKI,bev=.01);m.box(s*.355,.43,z-.03,.035,.12,.15,GALV,bev=.012)
    m.lathe([(.205,.46),(.215,.472),(.212,.545),(.190,.580),(.140,.602),(0,.608)],K,n=32,xf=TR(0,0,z));m.lathe([(.07,.612),(.075,.620),(0,.625)],Y,n=22,xf=TR(0,0,z))
    for k in range(20):a=k/20*6.2832;m.push(TR(sin(a)*.142,.606,z+cos(a)*.142,ry=a));m.box(0,0,0,.011,.007,.070,PLB,bev=0);m.pop()
    m.pipe([(.10,.40,z-.24),(.16,.39,z-.31),(.30,.36,z-.32),(.42,.34,z-.30)],.022,M('iron',hx('#8a7768'),uv=3,metal=.8),n=9,sm=4);m.cyl((.40,.345,z-.30),(.60,.345,z-.28),.050,M('iron',hx('#7b6d60'),uv=3,metal=.8),n=16,bev=.01)
    m.box(-.02,.56,z+.26,.34,.13,.16,Y,bev=.035,seg=2);m.cyl((-.08,.62,z+.26),(-.08,.65,z+.26),.034,PLB,n=14,bev=.004)
    for s in(-1,1):
        swheel(m,s*(W/2+.055),.15,z-.28,.15,.075,s,'#2f3235');swheel(m,s*(W/2+.055),.19,z+.33,.19,.085,s,'#2f3235');m.box(s*.42,.285,z+.38,.055,.075,.12,GALV,bev=.008)
    # torba
    BG=M('fabric',hx('#33383a'),uv=2.2,jit=0)
    def bag(u,v):
        a=u*2*pi;p=.45;c=math.copysign(abs(cos(a))**p,cos(a));s=math.copysign(abs(sin(a))**p,sin(a));w=.40+.05*sin(v*pi);h=.17*(.72+.45*v)*(1 if v<.98 else .96);return(s*w*(1+.02*sin(v*18)),.36+.16*v+c*h*(1+.025*sin(s*9+v*7)),z+.40+.46*v)
    m.sheet(bag,36,9,BG,smooth=70,scale=(2,.5));m.P[-1]['ds']=True;m.extrude([bag(i/36,1)[:2] for i in range(36)],.012,BG,TR(0,0,z+.86),bev=.004);m.pipe([bag(i/36,.0) for i in range(36)],.011,K,n=6,closed=True);m.pipe([bag(i/36,1) for i in range(36)],.010,K,n=6,closed=True);m.pipe([(-.12,.70,z+.62),(-.10,.76,z+.62),(.10,.76,z+.62),(.12,.70,z+.62)],.010,PLB,n=6,sm=3)
    handle(m,.42,z+.38,.30,.285);gy,gz=people.GRIP[1],people.GRIP[2];m.pipe([(-.20,gy-.030,gz-.045),(0,gy-.034,gz-.052),(.20,gy-.030,gz-.045)],.006,CASTR('#c8261d'),n=6)
    m.box(0,gy-.075,gz-.14,.30,.10,.05,K,rx=.55,bev=.018,seg=2);[m.cyl((x,gy-.035,gz-.115),(x,gy-.012,gz-.10),.012,(REDP if k==1 else PLB),n=10) for k,x in enumerate((-.08,0,.08))];m.pipe([(.12,gy-.08,gz-.15),(.24,.70,-.45),(.10,.55,-.95)],.005,PLB,n=5,sm=4);m.pipe([(-.34,.62,-.42),(0,.63,-.41),(.34,.62,-.42)],.011,K,n=7);return m
# --- traktor ---
TG=M('paint',hx('#2c7a34'),uv=1.2,rough=.62,metal=.1,jit=0);TY=M('paint',hx('#f0bd1c'),uv=1.5,rough=.7,jit=0);TK=M('paint',hx('#25282a'),uv=1.6,rough=1,jit=.03);FR=M('iron',hx('#4a4e51'),uv=1.6,metal=.5)
EXT=.9
def lugwheel(R,w,rimc=TY,lug=11,front=False):
    """x ekseninde donen tarla lastigi; dis yuz +x"""
    m=Model(7);X=TR(0,0,0,rz=-pi/2);h=w/2;t=R*.94
    m.lathe([(R*.56,-h*.86),(R*.70,-h),(R*.88,-h*.98),(t,-h*.80),(t+.004,0),(t,h*.80),(R*.88,h*.98),(R*.70,h),(R*.56,h*.86)],RUB.but(uv=2),n=36,xf=X,smooth=60)
    if not front:
        for i in range(lug*2):
            sd=1 if i%2 else -1;a=i/(lug*2)*6.2832;V=[];
            for u,da in((.02,0.),(.36,.10),(.70,.24),(.96,.34)):
                for dz,ro in((-.030,R*.92),(-.022,R*1.0),(.022,R*1.0),(.030,R*.92)):
                    b=a+da*1.0+dz/R*1.15;rr=ro if u<.9 else ro-.022;V.append((sd*u*h,cos(b)*rr,sin(b)*rr))
            F=[[4*i_+j,4*i_+(j+1)%4,4*i_+4+(j+1)%4,4*i_+4+j] for i_ in range(3) for j in range(4)]+[[3,2,1,0],[12,13,14,15]];m.raw(V,F,RUB.but(uv=3,col=hx('#343436')),None,30)
    else:
        for q in(-.62,-.22,.22,.62):m.lathe([(t,(q-.12)*h),(R,(q-.08)*h),(R,(q+.08)*h),(t,(q+.12)*h)],RUB,n=36,xf=X)
    m.lathe([(R*.58,-h*.84),(R*.61,-h*.80),(R*.53,-h*.6),(R*.52,h*.45),(R*.60,h*.80),(R*.585,h*.86),(R*.54,h*.78),(R*.47,h*.30),(R*.30,h*.10),(R*.27,h*.34),(R*.20,h*.40),(0,h*.40)],rimc,n=30,xf=X,smooth=38);m.lathe([(R*.52,-h*.5),(0,-h*.3)],rimc.but(col=hx('#a87f10')),n=24,xf=X)
    m.lathe([(0,h*.40),(R*.12,h*.40),(R*.12,h*.60),(R*.08,h*.70),(0,h*.70)],GALV,n=14,xf=X)
    for i in range(6 if not front else 5):a=i/(6 if not front else 5)*6.2832;m.cyl((h*.14,cos(a)*R*.24,sin(a)*R*.24),(h*.46,cos(a)*R*.24,sin(a)*R*.24),R*.024+.004,GALV,n=6);a+=.5;m.ell(h*.22,cos(a)*R*.40,sin(a)*R*.40,h*.10,R*.10,R*.10,TK,nu=8,nv=5)
    return m
def sect(w,y0,y1,z,p=.5,n=20,top=1.):
    c=[]
    for k in range(n):
        a=k/n*2*pi+pi/n;s=math.copysign(abs(sin(a))**p,sin(a));q=math.copysign(abs(cos(a))**(p if cos(a)<0 else p*top),cos(a));c.append((s*w/2*(1-.10*max(0,q)),(y0+y1)/2+q*(y1-y0)/2,z))
    return c
def tractor():
    m=Model(8);m.nk=.85;z0=-1.05;zf=-3.36
    # sasi
    for s in(-1,1):m.box(s*.24,.50,-1.75,.07,.15,3.4,FR,bev=.012)
    m.box(0,.55,-.25,.50,.26,.95,FR,bev=.03);m.cyl((-.66,.5,-.15),(.66,.5,-.15),.085,FR,n=14);[m.lathe([(.13,-.05),(.16,-.02),(.16,.03),(.10,.06)],FR,n=16,xf=TR(s*.56,.5,-.15,rz=-pi/2*s)) for s in(-1,1)]
    m.box(0,.34,-2.02,1.02,.09,.10,FR,bev=.015);[m.cyl((s*.50,.25,-2.02),(s*.50,.45,-2.02),.045,FR,n=12) for s in(-1,1)];m.cyl((0,.34,-1.92),(0,.34,-2.12),.05,GALV,n=12);m.box(0,.43,-2.02,.16,.16,.12,FR,bev=.012)
    # motor blogu (kaput altindan gorunur)
    m.box(0,.72,-2.15,.44,.34,1.5,M('iron',hx('#555a5d'),uv=2,metal=.6),bev=.02);[m.box(s*.235,.70,-1.75-.16*k,.03,.20,.07,GALV,bev=.006) for s in(-1,1) for k in range(6)]
    [m.pipe([(s*.25,.80,-1.6),(s*.29,.70,-1.9),(s*.27,.64,-2.5)],.018,PLB,n=7,sm=3) for s in(-1,1)]
    # kaput: yumusak kesit loftu
    H=[(-1.10,.80,.76,1.13),(-1.30,.82,.75,1.16),(-1.8,.82,.74,1.17),(-2.4,.80,.73,1.155),(-2.95,.77,.72,1.12),(-3.20,.74,.715,1.08),(-3.32,.69,.72,1.03),(-3.375,.60,.74,.98)]
    m.loft([sect(w,a,b,z,.42,24,1.15) for z,w,a,b in H],TG,smooth=50)
    # kaput cizgileri, sari serit, havalandirma, amblem
    for s in(-1,1):
        m.loft([[(s*(w/2-.012),y0,z),(s*(w/2+.008),y0,z),(s*(w/2+.008),y0+.035+.02*(z<-2.6)*(-2.6-z),z),(s*(w/2-.012),y0+.035+.02*(z<-2.6)*(-2.6-z),z)] for z,w,y0 in((-1.14,.808,.965),(-1.8,.82,.965),(-2.4,.80,.958),(-2.95,.77,.945),(-3.20,.735,.930))],TY,smooth=30)
        for k in range(9):m.box(s*.408,.845,-1.55-k*.075,.010,.12,.040,TK,ry=.25*s,bev=.004)
        m.box(s*.408,.845,-1.85,.006,.15,.73,TK,bev=.01) if 0 else None
        m.box(s*.395,.84,-2.62,.012,.055,.24,TY,bev=.006);m.lathe([(0,0),(.034,0),(.036,.005),(.0,.007)],TY,n=18,xf=TR(s*.408,.905,-2.98,rz=-pi/2*s))
    m.loft([[(-.035+.0,1.166-.0,-1.2),(.035,1.166,-1.2),(.028,1.180,-1.2),(-.028,1.180,-1.2)],[(-.035,1.171,-2.2),(.035,1.171,-2.2),(.028,1.184,-2.2),(-.028,1.184,-2.2)],[(-.03,1.118,-3.05),(.03,1.118,-3.05),(.024,1.130,-3.05),(-.024,1.130,-3.05)]],TG.but(col=hx('#256a2c')),smooth=30)
    # on izgara + farlar
    m.box(0,.845,-3.385,.46,.19,.03,TK,bev=.02,seg=2);[m.box(0,.775+k*.028,-3.402,.42,.010,.012,CHROME if k in(0,5) else GALV,bev=.002) for k in range(6)];m.box(0,.845,-3.402,.012,.17,.014,CHROME,bev=.003)
    for s in(-1,1):
        m.lathe([(0,.0),(.074,.0),(.080,.010),(.078,.030),(.066,.034),(.060,.022)],CHROME,n=22,xf=TR(s*.262,.945,-3.345,rx=-pi/2,rz=0));m.lathe([(0,.026),(.060,.024)],LAMP.but(col=hx('#fff1d0')),n=20,xf=TR(s*.262,.945,-3.345,rx=-pi/2));m.lathe([(0,.03),(.02,.028),(.03,.02)],GLASSM,n=12,xf=TR(s*.262,.945,-3.345,rx=-pi/2))
    m.box(0,.60,-3.46,.98,.12,.07,TK,bev=.03,seg=2);[m.box(s*.30,.60,-3.38,.06,.08,.16,FR,bev=.008) for s in(-1,1)];m.pipe([(-.36,.66,-3.45),(-.36,.84,-3.52),(0,.87,-3.54),(.36,.84,-3.52),(.36,.66,-3.45)],.020,TK,n=9,sm=4)
    # egzoz
    m.cyl((.25,1.10,-2.30),(.25,1.20,-2.30),.030,TK,n=12);m.lathe([(.030,0),(.052,.02),(.054,.05),(.054,.33),(.050,.36),(.030,.38),(.028,.52),(.036,.53),(.030,.53),(.024,.50)],M('iron',hx('#8c8f91'),uv=3,metal=.9),n=18,xf=TR(.25,1.19,-2.30));m.box(.25,1.735,-2.275,.07,.008,.07,FR,rx=.5,bev=0);[m.box(.25+.056*cos(a),1.40,-2.30+.056*sin(a),.010,.24,.010,CHROME,ry=-a,bev=0) for a in(2.2,2.7,3.14,3.6,4.1)]
    # torpido + gostergeler
    m.loft([sect(.74,.62,1.17,-1.12,.35,20),sect(.72,.66,1.22,-.98,.35,20),sect(.62,.80,1.24,-.86,.4,20)],TK,smooth=45)
    m.push(TR(0,1.165,-.868,rx=.55));m.box(0,0,0,.50,.17,.025,TK.but(col=hx('#1b1d1f')),bev=.012,seg=2)
    for k,x in enumerate((-.155,0,.155)):m.lathe([(0,.014),(.048,.014),(.052,.018),(.058,.017),(.058,.0)],CHROME,n=22,xf=TR(x,.012,0,rx=pi/2));m.lathe([(0,.0155),(.048,.0155)],M('paint',hx('#efece0'),uv=3,emis=.12),n=20,xf=TR(x,.012,0,rx=pi/2));m.box(x+.012,.022,.017,.004,.036,.002,REDP,rz=-.6+.5*k,bev=0)
    for x,c in((-.08,'#c22a1e'),(.08,'#e8b21a')):m.cyl((x,-.055,.012),(x,-.055,.024),.010,M('paint',hx(c),uv=3,emis=.2),n=10)
    m.pop();c,t=people.WHEEL['c'],people.WHEEL['tilt'];n=np.array([0,cos(t),sin(t)]);m.cyl((0,1.02,-.98),tuple(c-n*.03),.026,TK,n=12)
    m.pipe([(.30,1.08,-.90),(.36,1.12,-.80),(.40,1.16,-.74)],.008,CHROME,n=6);m.ell(.405,1.168,-.735,.036,.036,.036,REDP,nu=10,nv=7)
    # platform, basamak, pedallar
    for s in(-1,1):
        m.box(s*.42,.505,-.72,.42,.035,.86,TK,bev=.010);[m.box(s*.42,.526,-1.06+k*.075,.36,.008,.018,GALV,bev=0) for k in range(10)];m.box(s*.635,.41,-.72,.03,.16,.74,TG,bev=.01);m.box(s*.66,.30,-.72,.14,.025,.30,TK,bev=.008);[m.box(s*.62,.36,-.72+q*.13,.02,.13,.03,TK,bev=0) for q in(-1,1)]
        m.box(s*.30,.60,-.93,.075,.02,.10,RUBK,rx=.7,bev=.006);m.pipe([(s*.30,.60,-.94),(s*.30,.55,-1.02)],.010,GALV,n=6)
        # camurluk: tekeri saran kalin sac
        def fen(u,v,s=s):
            a=-1.42+u*2.72;x=.545+.50*v;r_=.66+.030*sin(min(1,v*1.02)*pi*.5)-.05*max(0,v-.86)/.14;return(s*x,.5+cos(a)*r_,-.15+sin(a)*r_)
        m.sheet(fen,22,8,TG,thick=.014,smooth=55,scale=(1.8,.5));m.pipe([fen(u/22,1.) for u in range(23)],.010,TG.but(col=hx('#256a2c')),n=6);V=[(s*.548,.62,-.80)]+[fen(u/22,0) for u in range(23)]+[(s*.548,.55,.44)];m.raw([(s*.548,.62,-.18)]+[tuple(p) for p in V],[[0,i+1,i+2] for i in range(len(V)-1)],TG,None,30,ds=True)
        m.box(s*.80,1.02,.42,.13,.075,.05,TK,bev=.012);m.box(s*.80,1.02,.448,.11,.055,.012,M('glass',hx('#d8251a'),uv=2,emis=.55),bev=.004);m.box(s*.86,.905,-.735,.075,.045,.035,M('glass',hx('#ff9a1f'),uv=2,emis=.45),bev=.008)
    # koltuk
    SE=M('leather',hx('#2b2a2a'),uv=3,rough=1.1,jit=0);m.box(0,.73,.0,.46,.30,.52,TK,bev=.03)
    def cush(u,v,o=0):x=(u-.5)*2;y=(v-.5)*2;return(x*.255,.985+.030*(1-x**4)*(1-y**4)+.028*abs(x)**3-.012*cos(y*3)*(1-abs(x)),.03+y*.235)
    secs=[]
    for q,(w,d,y) in enumerate(((.44,.40,.885),(.52,.48,.91),(.54,.50,.955),(.52,.48,.99),(.44,.40,1.008),(.20,.18,1.004))):secs.append([(math.copysign(abs(sin(a))**.5,sin(a))*w/2,y,.03+math.copysign(abs(cos(a))**.5,cos(a))*d/2) for a in[k/24*6.2832+.13 for k in range(24)]])
    m.loft(secs,SE,smooth=80);m.loft([[(math.copysign(abs(sin(a))**.5,sin(a))*w/2,1.22+math.copysign(abs(cos(a))**.5,cos(a))*h/2+(z-.27)*0,z+(math.copysign(abs(cos(a))**.5,cos(a))*h/2)*.20) for a in[k/24*6.2832+.13 for k in range(24)]] for z,w,h in((.235,.30,.22),(.225,.44,.36),(.245,.52,.45),(.29,.53,.46),(.325,.47,.40),(.335,.30,.22))],SE,smooth=80)
    [m.pipe([(s*.262,1.235,.27),(s*.262,1.03,.24)],.006,TY,n=5) for s in(-1,1)];[m.box(0,1.10+k*.075,.232,.34,.006,.010,SE.but(col=hx('#191818')),rx=.2,bev=0) for k in range(4)]
    # arka govde + stop + devrilme bari + ceki demiri
    m.box(0,.80,.40,.92,.36,.20,TG,bev=.045,seg=2);m.box(0,.78,.505,.30,.12,.02,M('paint',hx('#efece2'),uv=2),bev=.006)
    m.box(0,.45,.50,.12,.05,.34,FR,bev=.01);m.lathe([(.022,-.02),(.045,-.02),(.045,.02),(.022,.02)],FR,n=14,xf=TR(0,.45,.68))
    m.pipe([(-.44,.62,.44),(-.44,1.2,.47),(-.44,1.95,.53),(-.36,2.09,.545),(0,2.11,.547),(.36,2.09,.545),(.44,1.95,.53),(.44,1.2,.47),(.44,.62,.44)],.032,TK,n=11,sm=5);m.pipe([(-.43,1.50,.49),(0,1.50,.49),(.43,1.50,.49)],.018,TK,n=8);[m.box(s*.44,.80,.44,.10,.12,.07,FR,bev=.01) for s in(-1,1)]
    m.lathe([(.055,0),(.060,.02),(.045,.035)],TK,n=16,xf=TR(0,2.14,.547));m.lathe([(.044,.03),(.046,.09),(.030,.125),(0,.132)],M('glass',hx('#ff9a1a'),uv=2,emis=.8),n=16,xf=TR(0,2.14,.547))
    # bicme tablasi: uc kubbeli, 3.3 m
    def deck(u,v):
        a=u*2*pi;p=.30;c=math.copysign(abs(cos(a))**p,cos(a));s=math.copysign(abs(sin(a))**p,sin(a));prof=[(1.,.10),(1.,.18),(.99,.225),(.955,.25),(.90,.258),(0,.262)];t=v*5;i=min(4,int(t));f=t-i;r=prof[i][0]*(1-f)+prof[i+1][0]*f;return(s*1.65*(1-(1-r)*.45),prof[i][1]*(1-f)+prof[i+1][1]*f,-2.90+c*(.50+.06*abs(s*1.0)**6)*r)
    m.sheet(deck,80,10,TY,smooth=45,scale=(8.6,.7));m.P[-1]['ds']=True;m.pipe([deck(i/80,0) for i in range(80)],.013,TY.but(col=hx('#b98a0c')),n=6,closed=True)
    for x in(-1.08,0,1.08):
        m.lathe([(.36,.250),(.35,.285),(.30,.305),(.12,.312),(.12,.345),(0,.35)],TY,n=28,xf=TR(x,0,-2.90));m.cyl((x,.345,-2.90),(x,.385,-2.90),.055,GALV,n=12);m.lathe([(0,.385),(.105,.385),(.115,.395),(.095,.405),(.115,.415),(.105,.425),(0,.425)],FR,n=22,xf=TR(x,0,-2.90));[bolt(m,(x+sin(a)*.24,.300,-2.90+cos(a)*.24),(x+sin(a)*.24,.318,-2.90+cos(a)*.24),.012) for a in(.8,2.37,3.94,5.5)]
    m.pipe([(-1.19,.405,-2.90),(-1.08,.405,-3.015),(0,.405,-3.015),(1.08,.405,-3.015),(1.19,.405,-2.90),(1.08,.405,-2.785),(0,.405,-2.785),(-1.08,.405,-2.785)],.012,PLB,n=6,closed=True)
    for s in(-1,1):
        X=TR(s*1.50,.085,-3.46);m.lathe([(0,-.03),(.07,-.03),(.085,-.015),(.085,.015),(.07,.03),(0,.03)],RUBK,n=18,xf=X@rot(rz=pi/2));m.pipe([(s*1.50+.05,.085,-3.46),(s*1.50+.05,.20,-3.46),(s*1.50,.23,-3.42),(s*1.50,.24,-3.34)],.012,FR,n=6,sm=2);m.pipe([(s*.26,.48,-2.42),(s*.42,.38,-2.55),(s*.46,.28,-2.72)],.022,FR,n=8)
    V=[(1.60,.25,-3.15),(1.60,.25,-2.55),(1.94,.13,-2.50),(1.94,.13,-3.20)];m.sheet(lambda u,v:Vector(V[0])*(1-u)*(1-v)+Vector(V[1])*u*(1-v)+Vector(V[2])*u*v+Vector(V[3])*(1-u)*v+Vector((0,.03*sin(v*pi),0)),6,4,RUBK,thick=.012,scale=(.6,.35))
    return m
def steering():
    """direksiyon: orijin merkez, duzlem XZ, normal +y"""
    m=Model(2);R=people.WHEEL['r'];G=M('leather',hx('#1d1d1e'),uv=6);m.pipe([(sin(a/30*6.2832)*R,0,cos(a/30*6.2832)*R) for a in range(30)],.0145,G,n=9,closed=True)
    for k in range(3):a=k*2.0944+pi;m.pipe([(sin(a)*.03,-.012,cos(a)*.03),(sin(a)*R*.6,-.012,cos(a)*R*.6),(sin(a)*R*.97,0,cos(a)*R*.97)],lambda t:.012-.004*t,CHROME,n=7,sm=3)
    m.lathe([(0,-.03),(.036,-.03),(.044,-.012),(.040,.004),(.022,.010),(0,.011)],G,n=20);m.lathe([(0,.0115),(.018,.0115)],TY,n=16);return m
# --- el aletleri: tutus merkezi orijin, -z ileri ---
def t_clipper():
    a=Model(1);S=CHROME.but(uv=6)
    def lev(m,prof,w,t,mat):   # profil: (z,y,genislik)
        m.loft([[(-q*w/2,y-t/2,z),(q*w/2,y-t/2,z),(q*w/2,y+t/2,z),(-q*w/2,y+t/2,z)] for z,y,q in prof],mat,smooth=40)
    lev(a,[(.055,.010,.75),(.04,.0095,.98),(.0,.010,1.),(-.06,.0125,1.),(-.12,.013,.98),(-.158,.013,.95)],.026,.0032,S)       # alt kol
    a.loft([[(-.0125,.0116,-.152),(.0125,.0116,-.152),(.0125,.0145,-.152),(-.0125,.0145,-.152)],[(-.0128,.0125,-.170),(.0128,.0125,-.170),(.0128,.0165,-.170),(-.0128,.0165,-.170)],[(-.0128,.0205,-.176),(.0128,.0205,-.176),(.0128,.0212,-.1745),(-.0128,.0212,-.1745)]],S,smooth=20)
    a.box(0,.0165,-.03,.010,.002,.055,STEEL,bev=0);a.cyl((0,.008,.040),(0,.030,.040),.0045,S,n=12,bev=.001)
    b=Model(1);lev(b,[(.050,.0165,.8),(.035,.018,1.),(-.02,.0225,1.),(-.09,.0275,1.),(-.14,.029,.98),(-.156,.0285,.95)],.026,.0030,S);b.loft([[(-.0125,.027,-.152),(.0125,.027,-.152),(.0125,.0302,-.152),(-.0125,.0302,-.152)],[(-.0128,.0255,-.168),(.0128,.0255,-.168),(.0128,.0295,-.168),(-.0128,.0295,-.168)],[(-.0128,.0214,-.1755),(.0128,.0214,-.1755),(.0128,.0222,-.174),(-.0128,.0222,-.174)]],S,smooth=20)
    b.cyl((0,.006,-.128),(0,.052,-.128),.0042,S,n=12,bev=.001);b.cyl((0,.050,-.128),(0,.0545,-.128),.0068,S,n=14,bev=.0015)
    lev(b,[(-.142,.0425,.62),(-.132,.0445,.80),(-.110,.0440,.86),(-.07,.0475,.92),(-.02,.0560,.98),(.022,.0640,1.),(.040,.0655,.92),(.048,.0650,.7)],.025,.0030,S);[b.box(0,.0592+k*.0011*1.0,-.004+k*.0055,.017,.0013,.0018,STEEL,rx=-.17,bev=0) for k in range(8)]
    return [(a,None),(b,dict(pv=[0,.018,.04],ax='x',open=.045))]
def t_scissors():
    O=M('paint',hx('#e8701a'),uv=5,rough=.7);out=[]
    for s in(-1,1):
        m=Model(2);y=.020+s*.0022
        P=[(-.0045*s,.030),(-.0125*s,.0),(-.0135*s,-.03),(-.0115*s,-.10),(-.0045*s,-.175),(.0002*s,-.196),(.0030*s,-.175),(.0055*s,-.10),(.0075*s,.0),(.0095*s,.030)]
        m.extrude([(x,-z) for x,z in(P if s>0 else P[::-1])],.0032,BLADE,TR(0,y,-.115,rx=-pi/2),bev=.0008)
        c=(s*.034,.052);ov=[(c[0]+.0235*sin(a)*(1.+.10*s*sin(a)),y,c[1]-.115+.0+.034*cos(a)+.115-.0) for a in[k/22*6.2832 for k in range(22)]]
        ov=[(p[0],p[1],p[2]-.050) for p in ov];m.pipe(ov,.0068,O,n=9,closed=True)
        m.loft([[(x-w,y-.0048,z),(x+w,y-.0048,z),(x+w,y+.0048,z),(x-w,y+.0048,z)] for x,w,z in((s*.004,.0085,-.098),(s*.008,.0088,-.075),(s*.015,.0085,-.050),(s*.022,.0080,-.030))],O,smooth=60)
        if s>0:m.cyl((0,.013,-.115),(0,.0275,-.115),.0070,BRASS,n=16,bev=.0015);m.box(0,.0280,-.115,.0105,.0012,.0016,BLACKI,bev=0)
        out.append((m,dict(pv=[0,.02,-.115],ax='y',open=-s*.28)))
    return out
def t_shears():
    out=[];Z=-.07
    for s in(-1,1):
        m=Model(3);y=.020+s*.0032;W_=M('wood',hx('#b8763c'),uv=4,rough=.75)
        P=[(-.012*s,.03),(-.030*s,.0),(-.036*s,-.06),(-.034*s,-.20),(-.022*s,-.32),(-.004*s,-.392),(.0045*s,-.392),(.0085*s,-.30),(.0100*s,-.10),(.014*s,.03)]
        m.extrude([(x,-z) for x,z in(P if s>0 else P[::-1])],.0045,BLADE,TR(0,y,-.27+Z,rx=-pi/2),bev=.0014);m.extrude([(x*.55-.006*s,-z*.86-.006) for x,z in(P[1:7] if s>0 else P[1:7][::-1])],.0052,STEEL,TR(0,y+s*.0005,-.27+Z,rx=-pi/2),bev=.001)
        m.pipe([(s*.004,y,-.27+Z+.01),(s*.012,.02,-.19+Z),(s*.032,.02,-.10+Z),(s*.040,.02,-.04+Z)],lambda t:.0095-.001*t,STEEL,n=9,sm=4);m.cyl((s*.0385,.02,-.055+Z),(s*.0425,.02,-.020+Z),.0142,GALV,.0148,n=14)
        m.pipe([(s*.0425,.02,-.022+Z),(s*.046,.02,.04+Z),(s*.050,.02,.10+Z),(s*.055,.02,.155+Z)],lambda t:.0145+.0042*sin(t*pi)+.003*t,W_,n=14,sm=4);m.ell(s*.0555,.02,.158+Z,.036,.036,.022,W_,nu=12,nv=7)
        m.cyl((s*.020,.02,-.115+Z),(s*.006,.02,-.105+Z),.0085,RUBK,n=10)
        if s>0:m.cyl((0,.006,-.27+Z),(0,.036,-.27+Z),.0135,GALV,n=6,bev=.002);m.cyl((0,.034,-.27+Z),(0,.0395,-.27+Z),.008,BRASS,n=12)
        out.append((m,dict(pv=[0,.02,-.27+Z],ax='y',open=-s*.30)))
    return out
