"""Doku katmanları: her biri 512x512, kenarları birleşen renk + yükseklik (kabartma) haritası.
Çıktı: renk atlası (webp) ve yükseklik atlası (webp, gri). Oyun bunları doku dizisine açar, normali yükseklikten hesaplar."""
import numpy as np,cv2,sys,json
from scipy.spatial import cKDTree
S=512;rng=np.random.default_rng(7)
yy,xx=np.mgrid[0:S,0:S]/S
def fnoise(beta=2.,lo=1,hi=256,ax=1.,ay=1.,seed=None):
    r=np.random.default_rng(seed) if seed is not None else rng
    f=np.fft.fft2(r.standard_normal((S,S)));fy=np.fft.fftfreq(S)*S*ay;fx=np.fft.fftfreq(S)*S*ax
    k=np.hypot(*np.meshgrid(fx,fy));k[0,0]=1;a=k**(-beta/2)*(k>=lo)*(k<=hi);a[0,0]=0
    n=np.real(np.fft.ifft2(f*a));return n/n.std()
def n01(n,k=.25):return np.clip(.5+n*k,0,1)
def worley(cnt,seed,k=2,jit=None,ax=1.,ay=1.):
    r=np.random.default_rng(seed);p=r.random((cnt,2)) if jit is None else jit
    q=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]);t=cKDTree(q*[ax,ay]);g=np.stack([xx,yy],-1).reshape(-1,2)*[ax,ay]
    d,i=t.query(g,k=k);return d.reshape(S,S,k),(i%len(p)).reshape(S,S,k)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mixc(a,b,t):return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def gray(v,c=(1,1,1)):return v[...,None]*np.asarray(c,float)
def warp(n,dx,dy):
    X=((xx+dx)%1*S).astype(np.float32);Y=((yy+dy)%1*S).astype(np.float32)
    p=np.pad(n,((0,2),(0,2)),mode='wrap').astype(np.float32);return cv2.remap(p,X,Y,cv2.INTER_LINEAR)
L=[] # (ad, dogrusal renk 0..1 (ortalama ~.5), yukseklik 0..1, kabartma gucu, puruz taban, puruz egim)
def add(name,c,h,st,r0,r1):
    c=np.clip(c,0,1);h=(h-h.min())/(np.ptp(h)+1e-9);L.append((name,c,h,st,r0,r1))
def chips(cnt,seed,rmin,rmax,mask=1):
    r=np.random.default_rng(seed);m=np.zeros((S*2,S*2),np.uint8);im=np.zeros((S,S),np.uint8)
    for _ in range(cnt):
        x,y=r.integers(0,S,2);a,b=r.uniform(rmin,rmax,2);an=r.uniform(0,180)
        for ox in(-S,0,S):
            for oy in(-S,0,S):cv2.ellipse(im,(int(x+ox),int(y+oy)),(max(1,int(a)),max(1,int(b))),an,0,360,int(r.integers(120,256)),-1,cv2.LINE_AA)
    return cv2.GaussianBlur(im,(3,3),0)/255.
# 0 boya: hafif portakal kabugu, cok az leke
o=fnoise(1.2,40,160);v=.5*(1+.02*fnoise(2.4,1,12)+.012*o);add('paint',gray(v),o*.6+.8*fnoise(2.5,2,20),.10,.34,.1)
# 1 ahsap: damar v yonunde, budaklar
def wood(seed,contrast,cA,cB,crack=.0):
    r=np.random.default_rng(seed);u=xx.copy();w=.022*fnoise(3,1,6,ax=1.2,ay=2.5,seed=seed)
    for _ in range(3):
        kx,ky=r.random(2);dx=(xx-kx+.5)%1-.5;dy=((yy-ky+.5)%1-.5)*.35;d=np.hypot(dx,dy);w+=np.sign(dx)*.05*np.exp(-(d/.055)**2)*1.
    ring=np.sin((u+w)*2*np.pi*9)+.5*np.sin((u+w*1.3)*2*np.pi*23+1)
    fib=fnoise(1.1,8,256,ax=1.,ay=18,seed=seed+1);fib2=fnoise(1.6,4,120,ax=1,ay=10,seed=seed+2)
    t=np.clip(.5+.2*ring+.13*fib+.12*fib2,0,1);kn=np.zeros((S,S));r=np.random.default_rng(seed)
    r.random()
    c=mixc(cA,cB,np.clip((t-.5)*contrast+.5,0,1));c*=(1+.05*fnoise(2.5,1,5,seed=seed+3))[...,None]
    pores=ss(1.5,2.6,fnoise(.7,20,256,ax=1,ay=22,seed=seed+4));c*=(1-.35*pores)[...,None]
    h=t*.5+.12*fib-.5*pores
    if crack:
        k=ss(.9,1.8,fnoise(1.4,5,90,ax=1,ay=26,seed=seed+5));c*=(1-.55*crack*k)[...,None];h=h-crack*k
    return c,h
c,h=wood(11,1.0,(.33,.27,.21),(.66,.60,.54));add('wood',c,h,.55,.62,.12)
c,h=wood(23,1.3,(.28,.255,.225),(.70,.67,.62),.8);add('oldwood',c,h,.9,.78,.12)
# 3 fircali celik
b=fnoise(.6,10,256,ax=1,ay=40);sc=ss(2.2,3.4,fnoise(.8,6,256,ax=1.,ay=30));add('steel',gray(.5*(1+.05*b+.06*fnoise(2.4,1,16)-.12*sc)),b*.5-sc,.10,.30,.22)
# 4 dokme/eski metal
a=fnoise(1.5,6,200);ru=ss(.9,2.0,fnoise(2.2,2,90));c=mixc((.5,.5,.5),(.42,.24,.13),ru*.75)*(1+.08*a)[...,None];add('iron',c,a+ru*1.2,.32,.52,.2)
# 5 kiremit: 6 sutun x 6 sira, ters U
cols,rows=6,6;fy=yy*rows;row=np.floor(fy).astype(int);ty=fy-row;fx=xx*cols;col=np.floor(fx).astype(int);tx=fx-col
prof=np.sqrt(np.clip(1-((tx-.42)/.42)**2,0,1))*(tx<.84)+0.12*np.cos((tx-.92)/.08*np.pi/2)*(tx>=.84)*0
lip=np.clip(ty,0,1);h=prof*.62+lip*.38-(ty>.965)*.5
idr=np.random.default_rng(5).random((rows,cols))[row%rows,col%cols];idg=np.random.default_rng(6).random((rows,cols))[row%rows,col%cols]
c=mixc((.60,.27,.155),(.78,.42,.26),np.clip(idr*.9+.1*fnoise(2,2,60),0,1));mos=ss(.5,1.9,fnoise(2.2,2,70)+(1-ty)*.4-prof*.5);c=c*(1-.30*mos)[...,None]+np.array((.10,.13,.06))*(.45*mos)[...,None]
c*=(.50+.50*ss(.0,.45,prof+.12))[...,None]*(1-.6*(ty>.955)-.25*np.exp(-ty*9))[...,None]*(1+.07*fnoise(1.3,20,256))[...,None];add('rooftile',c,h+.02*fnoise(1.5,10,200),1.0,.72,.1)
# 6 siva
g=fnoise(1.4,14,200);t=np.maximum(fnoise(2.2,4,40),-.3);add('plaster',gray(.5*(1+.045*fnoise(2.6,1,8)+.03*g),(1,.99,.975)),g*.5+t*.6,.38,.88,.06)
# 7 dogal tas
d,i=worley(9,3);a=fnoise(2.0,2,220);cr=ss(.03,.0,np.abs(fnoise(2.6,2,40,seed=77))*.6);sp=chips(500,4,1,3);add('stone',mixc((.40,.385,.36),(.62,.60,.555),n01(a,.22))*(1-.35*cr+.10*sp*np.sign(fnoise(1,2,40)))[...,None]*(1+.06*fnoise(.8,60,256))[...,None],a*.6-cr*1.5+.2*fnoise(1,30,256),.55,.80,.1)
# 8 tugla: 4x8, saSirtma
bw,bh=4,10;r_=np.floor(yy*bh).astype(int);bx=xx*bw+.5*(r_%2);ci=np.floor(bx).astype(int)%bw;fx=bx-np.floor(bx);fyb=yy*bh-r_
e=fnoise(1.9,6,90)*.004;m=np.minimum(np.minimum(fx,1-fx)*S/bw,np.minimum(fyb,1-fyb)*S/bh)/S+e*.5;b=ss(.006,.012,m);idd=np.random.default_rng(9).random((bh,bw))[r_%bh,ci]
c=mixc((.42,.19,.13),(.66,.34,.23),np.clip(idd+.12*fnoise(1.6,6,200),0,1));c=c*b[...,None]+np.array((.55,.52,.48))*(1-b)[...,None]*(1+.06*fnoise(1,30,256))[...,None];add('brick',c*(1+.05*fnoise(1,30,256))[...,None],b+.15*fnoise(1.3,10,256)*.5,.75,.85,.08)
# 9 toprak
d,i=worley(700,12);peb=ss(.018,.006,d[...,0])*(np.random.default_rng(2).random(700)[i[...,0]]>.86);a=fnoise(1.9,3,256);c=mixc((.20,.135,.085),(.46,.33,.215),n01(a,.2));c=c*(1-peb)[...,None]+np.array((.44,.37,.29))*peb[...,None];add('soil',c,a*.55+peb*1.6+.3*fnoise(1.1,30,256),.95,.94,.05)
# 10 bicilmis cim: kisa yaprak darbeleri
def turf(seed,n,lmin,lmax,cols,base):
    r=np.random.default_rng(seed);im=np.ones((S,S,3),np.float32)*np.array(base,np.float32);hh=np.zeros((S,S),np.float32)
    for k in range(n):
        x,y=r.integers(0,S,2);an=r.uniform(0,2*np.pi);l=r.uniform(lmin,lmax);z=k/n;c=np.array(cols[r.integers(len(cols))])*(.45+.65*z)*r.uniform(.85,1.15)
        for ox in(-S,0,S):
            for oy in(-S,0,S):
                p=(int((x+ox)*8),int((y+oy)*8));q=(int((x+ox+np.cos(an)*l)*8),int((y+oy+np.sin(an)*l)*8))
                if max(p[0],q[0])<-80 or min(p[0],q[0])>S*8+80 or max(p[1],q[1])<-80 or min(p[1],q[1])>S*8+80:continue
                cv2.line(im,p,q,tuple(float(v) for v in c),2,cv2.LINE_AA,3);cv2.line(hh,p,q,float(.2+.8*z),2,cv2.LINE_AA,3)
    return im.astype(float),hh.astype(float)
c,h=turf(3,26000,9,20,[(.26,.50,.10),(.32,.58,.13),(.22,.43,.09),(.42,.60,.18),(.50,.56,.24)],(.13,.14,.06));add('turf',c,cv2.GaussianBlur(h,(3,3),0),.75,.82,.1)
# 11 asfalt
d,i=worley(5200,21);st_=np.random.default_rng(3).random(5200)[i[...,0]];g=ss(.012,.003,d[...,0]);c=gray(.30+.10*st_*g+.035*fnoise(2.4,1,12)+.02*fnoise(.6,60,256),(1,1,1.03));k=np.abs(fnoise(2.7,2,60,seed=5));ck=ss(.035,.0,k)*(fnoise(3,1,4,seed=9)>.3);c*=(1-.45*ck)[...,None];add('asphalt',c,g*(.5+.5*st_)-ck*1.2,.60,.88,.06)
# 12 kumas (dimi orgu)
n=64;wx=np.sin(2*np.pi*xx*n);wy=np.sin(2*np.pi*yy*n);tw=np.sin(2*np.pi*(xx+yy)*n/1.);thr=fnoise(.8,6,256,ax=1,ay=14)*.5+fnoise(.8,6,256,ax=14,ay=1)*.5
h=.5+.28*tw+.12*wx;add('fabric',gray(.5*(1+.10*(h-.5)*2+.05*thr+.05*fnoise(2.5,1,8))),h+.10*thr,.34,.92,.04)
# 13 cuval bezi
n=30;j=.004*fnoise(2,2,30);a_=np.sin(2*np.pi*(xx+j)*n);b_=np.sin(2*np.pi*(yy+j)*n);ov=np.where((np.floor(xx*n*2)+np.floor(yy*n*2))%2>0,np.abs(b_),np.abs(a_));thr=fnoise(1,6,256);add('burlap',mixc((.24,.19,.125),(.66,.565,.41),np.clip(ov*.8+.1+.08*thr,0,1)),ov+.12*thr,.85,.95,.03)
# 14 lastik
a=fnoise(1.1,30,256);add('rubber',gray(.5*(1+.07*a+.10*fnoise(2.4,1,14)+.18*ss(.8,2.4,fnoise(1.8,3,120)))),a,.20,.80,.12)
# 15 deri
d,i=worley(1700,31);e=ss(.0,.006,d[...,1]-d[...,0]);a=fnoise(2,2,60);add('leather',gray(.5*(.84+.16*e)*(1+.09*a)),e*.5+.35*a,.20,.60,.14)
# 16 ten
d,i=worley(4200,41);e=ss(.0,.0045,d[...,1]-d[...,0]);bl=fnoise(2.4,2,24);c=gray(.5*(.955+.045*e)*(1+.02*fnoise(2,4,80)))*np.stack([1+.012*bl,1-.018*bl,1-.02*bl],-1);add('skin',c,e+.2*fnoise(1.6,10,160),.13,.50,.12)
# 17 sac / hasir teli
a=fnoise(.5,14,256,ax=1,ay=26);b=fnoise(1.6,5,60,ax=1,ay=12);add('hair',gray(.5*(1+.22*b*.6+.14*a)),b*.7+a*.4,.60,.55,.2)
# 18 pismis toprak (saksi)
a=fnoise(1.7,3,200);w=ss(.5,2.,fnoise(2.4,2,40));c=mixc((.47,.44,.43),(.55,.54,.535),n01(a,.2))*(1+.18*w)[...,None];add('terracotta',c,a+.2*fnoise(.8,60,256),.24,.84,.06)
# 19 beton
a=fnoise(2.0,2,200);p=chips(260,8,1,3);add('concrete',gray(.5*(1+.07*a-.22*p*(p>.3)),(1,.99,.965)),a*.4-p*1.4,.45,.88,.06)
# 20 yaprak
v=np.abs(((xx*4)%1)-.5);vein=ss(.05,.0,v)+.5*ss(.05,.0,np.abs(((yy*10+v*2.2)%1)-.5)*.6);a=fnoise(1.6,4,120);add('leaf',mixc((.44,.47,.40),(.56,.55,.5),n01(a,.25))*(1+.16*vein)[...,None],-vein+.4*a,.32,.58,.1)
# 21 cam (ince toz)
a=fnoise(2.2,2,60);add('glass',gray(.5*(1+.03*a)),a,.03,.06,.05)
# 22 uzak cayir/orman
a=fnoise(1.8,3,200);d,i=worley(260,55);b=ss(.0,.05,d[...,0]);add('meadow',mixc((.36,.46,.24),(.56,.60,.40),n01(a,.22))*(1-.12*b)[...,None],a-b,.5,.95,.02)
# 23 kabuk/dal karisik (hasir sepet orgu)
n=16;bx=xx*n;by=yy*n*2;alt=(np.floor(by)%2);w=np.abs(np.sin(np.pi*(bx+alt*.5)));s_=np.sqrt(np.clip(1-(2*(by%1)-1)**2,0,1));h=s_*(.45+.55*w);a=fnoise(.7,10,256,ax=16,ay=1);add('wicker',mixc((.20,.14,.075),(.66,.53,.345),np.clip(h*.95+.07*a,0,1)),h,.95,.70,.1)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,1)**(1/2.4)-.055)
if __name__=='__main__':
    out=sys.argv[1];C=6;R=(len(L)+C-1)//C;A=np.zeros((R*S,C*S,3),np.uint8);H=np.zeros((R*S,C*S),np.uint8);meta=[]
    for k,(n,c,h,st,r0,r1) in enumerate(L):
        y,x=divmod(k,C);A[y*S:(y+1)*S,x*S:(x+1)*S]=np.round(srgb(c)*255);H[y*S:(y+1)*S,x*S:(x+1)*S]=np.round(h*255);meta.append([n,st,r0,r1]);print(k,n,'ort',c.mean((0,1)).round(3))
    cv2.imwrite(out+'/tex_c.webp',A[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,82]);cv2.imwrite(out+'/tex_h.webp',H,[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite(out+'/tex_c_prev.jpg',cv2.resize(A[...,::-1],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA));json.dump(dict(cols=C,rows=R,size=S,layers=meta),open(out+'/tex.json','w'))
