"""Yeni modelleri ve dokuları tek dosyaya (models.js) yazar. assets.js'e dokunmaz.
Çalıştır: python3 textures.py out && python3 bake.py out ../../models.js [yalniz,ad,listesi]"""
import sys,base64,pickle,os,time,zlib
from machines import *
from people import *
W_=sys.argv[1];OUT=sys.argv[2];ONLY=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
CA=W_+'/cache.pkl';cache=pickle.load(open(CA,'rb')) if os.path.exists(CA) else {}
def one(m,**k):b=m.build(**k);return dict(P=[b['p']],N=[b['n'][:,:3]],hw=np.zeros(len(b['p'])),t=b['t'],c=b['c'],uv=b['uv'],x=b['x'],i=b['i'],cull=b['cull'])
def crt(s,mat):
    m=Model(int(s*100));m.nk=.8;crate(m,s,mat);return m
def J():   # yapilacaklar
    yield 'shop',lambda:one(shop(),aod=.8,aoK=1.05)
    yield 'sign_en',lambda:one(sign('SHOP'),ground=False,aod=.1)
    yield 'sign_tr',lambda:one(sign('DÜKKAN'),ground=False,aod=.1)
    yield 'crate',lambda:one(crt(.8,PINE),ground=False,aod=.14)
    yield 'smallcrate',lambda:one(crt(.52,OAK),ground=False,aod=.10)
    yield 'fence',lambda:one(fence(2.48375),aod=.4)
    yield 'fence_lo',lambda:one(fence(2.48375,1),aod=.4)
    for k in range(3):yield f'house{k}',lambda k=k:one(house(k),aod=1.4)
    yield 'patio',lambda:one(patio(-6,6,-5,5),aod=.09,ground=.012)
    yield 'curb',lambda:one(curb(),aod=.3)
    yield 'lamp',lambda:one(lamppost(),aod=.3)
    yield 'pushmower',lambda:one(pushmower(),aod=.4)
    yield 'gasmower',lambda:one(gasmower(),aod=.4)
    yield 'tractor',lambda:one(tractor(),aod=.7)
    yield 'wheel_r',lambda:one(lugwheel(.5,.36),ground=False,aod=.2)
    yield 'wheel_f',lambda:one(lugwheel(.3,.24,front=True),ground=False,aod=.15)
    yield 'steering',lambda:one(steering(),ground=False,aod=.08)
    for n,f in(('clipper',t_clipper),('scissors',t_scissors),('shears',t_shears)):
        for i in range(2):yield f'{n}{i}',lambda f=f,i=i:one(f()[i][0],ground=False,aod=.03)
    def Moe():
        s=moe();H=s.H;return s.bake([moepose,breathe,moepose,moepose],exprs=[None,None,H.expr('expression/units/caucasian/mouth-open',.55)+H.expr('expression/units/caucasian/eyebrows-left-up',.4)+H.expr('expression/units/caucasian/eyebrows-right-up',.4),H.expr('expression/units/caucasian/eye-left-closure')+H.expr('expression/units/caucasian/eye-right-closure')])
    yield 'moe',Moe
    yield 'driver',lambda:gardener().bake([drive(q) for q in(0,-1,-.5,.5,1)])
    yield 'body',lambda:gardener(lo=True).bake([walk(k/8) for k in range(8)]+[push(k/8) for k in range(8)]+[walk(.30)],ao=False)
    yield 'arms',lambda:gardener(only='both').bake([push(0,False)],aod=.12)
    yield 'hand_tool',lambda:gardener(only='R0').bake([fphand('tool')],aod=.06)
    yield 'hand_gun',lambda:gardener(only='R0').bake([fphand('gun')],aod=.06)
for n,f in J():
    if n in cache and not(ONLY and n in ONLY):continue
    if ONLY and n not in ONLY and n not in cache:continue
    t=time.time();cache[n]=f();b=cache[n];print(f"{n:12s} kose {len(b['uv']):6d} ucgen {len(b['i'])//3:6d} kare {len(b['P'])} {time.time()-t:.0f}s",flush=True);pickle.dump(cache,open(CA,'wb'))
buf=bytearray();meta={}
def put(b):
    while len(buf)%4:buf.append(0)
    o=len(buf);buf.extend(b);return[o,len(b)]
for n,b in cache.items():
    P=np.stack(b['P']);lo,hi=P.min((0,1)),P.max((0,1));bc=(lo+hi)/2;bh=np.maximum((hi-lo)/2,1e-4);k=P.shape[1];uv=b['uv']-np.floor(b['uv'].min(0));sc=512
    while np.abs(uv).max()*sc>32000:sc//=2
    st=np.zeros(k,np.dtype([('t','i1',4),('c','u1',4),('uv','<i2',2),('x','u1',4)]));st['t']=np.round(np.clip(b['t'],-1,1)*127);st['c']=np.round(np.clip(b['c'],0,1)*255);st['uv']=np.round(uv*sc);st['x']=b['x'];fr=[]
    for q in range(len(P)):
        a=np.zeros(k,np.dtype([('p','<i2',3),('w','<i2'),('n','i1',4)]));a['p']=np.round((P[q]-bc)/bh*32767);a['w']=np.round(np.clip(b['hw'],0,1)*32767);a['n'][:,:3]=np.round(np.clip(b['N'][q],-1,1)*127);fr.append(put(a.tobytes()))
    big=k>65535;meta[n]=dict(s=put(st.tobytes()),f=fr,i=put(b['i'].astype(np.uint32 if big else np.uint16).tobytes()),ib=32 if big else 16,n=len(b['i']),cull=int(b['cull']),k=k,uv=sc,bc=[round(float(v),5) for v in bc],bh=[round(float(v),6) for v in bh])
def shuf(b):return bytes(b)
T=json.load(open(W_+'/tex.json'));b64=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
with open(OUT,'w') as f:
    f.write('/* Blender ile uretilen yeni modeller ve dokular (tools/v2). Insan govdesi: MakeHuman/MPFB temel agi, CC0. */\n');f.write('window.MODEL_META='+json.dumps(meta,separators=(',',':'))+';\nwindow.MODEL_TEX='+json.dumps(dict(T,c=b64(W_+'/tex_c.webp'),h=b64(W_+'/tex_h.webp')),separators=(',',':'))+';\nwindow.MODEL_B64="'+base64.b64encode(zlib.compress(shuf(buf),9)).decode()+'";\n')
print('toplam',len(buf)/1e6,'MB ham;',os.path.getsize(OUT)/1e6,'MB dosya; ucgen',sum(m['n'] for m in meta.values())//3)
