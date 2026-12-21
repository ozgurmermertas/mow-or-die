import sys,os,io,json,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bakelib import *;from skin import *
from PIL import Image
blob=bytearray();META={'m':{},'t':{},'c':{}}
def put(arr):
    b=np.ascontiguousarray(arr).tobytes()
    while len(blob)%4: blob.append(0)
    o=len(blob);blob.extend(b);return [o,len(b)]
def idx(I):
    I=np.asarray(I)
    return (put(I.astype(np.uint16)),16) if I.max()<65536 else (put(I.astype(np.uint32)),32)
def n8(N): return np.concatenate([np.clip(np.round(N*127),-127,127),np.zeros((len(N),1))],1).astype(np.int8)
def colored(name,m,bright=1.0):
    C=m['C'].copy();C[:,:3]=np.clip(C[:,:3]*bright,0,1)
    io_,bits=idx(m['I'])
    mn=m['P'].min(0);mx=m['P'].max(0)
    META['m'][name]=dict(k='c',p=put(m['P'].astype(np.float32)),n=put(n8(m['N'])),c=put(np.round(C*255).astype(np.uint8)),i=io_,ib=bits,cnt=int(len(m['I'])),bb=[*map(float,np.round(mn,4)),*map(float,np.round(mx,4))])
    print(name,'v',len(m['P']),'tri',len(m['I'])//3,'bb',np.round(mn,2),np.round(mx,2))
def textured(name,m,texmap):
    order=np.argsort(m['M'].reshape(-1,3)[:,0],kind='stable');I=m['I'].reshape(-1,3)[order];Mt=m['M'].reshape(-1,3)[order][:,0]
    parts=[]
    for mid in np.unique(Mt):
        w=np.where(Mt==mid)[0];parts.append(dict(t=texmap[int(mid)],s=int(w[0]*3),c=int(len(w)*3)))
    io_,bits=idx(I.reshape(-1));mn=m['P'].min(0);mx=m['P'].max(0)
    META['m'][name]=dict(k='t',p=put(m['P'].astype(np.float32)),n=put(n8(m['N'])),u=put(m['UV'].astype(np.float32)),i=io_,ib=bits,parts=parts,bb=[*map(float,np.round(mn,4)),*map(float,np.round(mx,4))])
    print(name,'v',len(m['P']),'tri',len(I),'parts',len(parts))
def dilate_rgba(im,thr=40,it=24):
    a=np.asarray(im.convert('RGBA')).astype(np.float64);rgb=a[:,:,:3].copy();known=a[:,:,3]>thr
    rgb[~known]=0
    for _ in range(it):
        if known.all(): break
        acc=np.zeros_like(rgb);cnt=np.zeros(known.shape)
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            acc+=np.roll(rgb*known[:,:,None],(dy,dx),(0,1));cnt+=np.roll(known,(dy,dx),(0,1))
        new=(~known)&(cnt>0);rgb[new]=acc[new]/cnt[new][:,None];known|=new
    if known.any(): rgb[~known]=rgb[known].mean(0)
    return Image.fromarray(np.concatenate([rgb,a[:,:,3:4]],2).astype(np.uint8),'RGBA')
def tex(name,im,size,fmt,dilate=False):
    if size: im=im.resize((size,size) if isinstance(size,int) else size,Image.LANCZOS)
    if dilate: im=dilate_rgba(im)
    b=io.BytesIO()
    if fmt=='jpg': im.convert('RGB').save(b,'JPEG',quality=86);mime='image/jpeg'
    else: im.save(b,'PNG');mime='image/png'
    META['t'][name]='data:%s;base64,%s'%(mime,base64.b64encode(b.getvalue()).decode());print('tex',name,len(b.getvalue()))
def rawimg(g,i):
    im=g.j['images'][i];bv=g.j['bufferViews'][im['bufferView']];o=bv.get('byteOffset',0)
    return Image.open(io.BytesIO(g.bin[o:o+bv['byteLength']]))
def ground(m,sink=0.0):
    mn=m['P'].min(0);mx=m['P'].max(0);m['P']-=np.array([(mn[0]+mx[0])/2,mn[1]+sink,(mn[2]+mx[2])/2]);return m

# ---------- trees ----------
g=GLB(up('Trees'))
tex('bark',rawimg(g,1),256,'jpg');tex('leaf',rawimg(g,2).convert('RGBA'),512,'png',True)
mats={i:('bark' if 'Bark' in m['name'] else 'leaf') for i,m in enumerate(g.j['materials'])}
for k,n in enumerate(mesh_nodes(g)):
    m=static_node(g,n);xz=m['P'][m['P'][:,1]<m['P'][:,1].min()+.3][:,[0,2]].mean(0);m['P'][:,0]-=xz[0];m['P'][:,2]-=xz[1];m['P'][:,1]-=m['P'][:,1].min()+.05
    textured('tree%d'%k,m,mats)
# ---------- flowers ----------
g=GLB(up('Flowers'));tex('flower',rawimg(g,0).convert('RGBA'),512,'png',True)
k=0
for n in mesh_nodes(g):
    if 'Clump' not in g.j['nodes'][n]['name']: continue
    m=static_node(g,n);m['P'][:,1]-=m['P'][:,1].min();textured('flower%d'%k,m,{0:'flower'});k+=1
# ---------- rocks ----------
g=GLB(up('Rock_Medium'));tex('rockm',rawimg(g,0),512,'jpg')
textured('rock0',xform(ground(static_node(g,mesh_nodes(g)[0]),.12),s=.55),{0:'rockm'})
g=GLB(up('Rock_Large'));m=xform(ground(static_node(g,mesh_nodes(g)[0]),.1),s=.36);lum=m['C'][:,:3].mean(1,keepdims=True);m['C'][:,:3]=np.clip((lum*.8+m['C'][:,:3]*.2)*np.array([.95,.98,1.05])*1.25,0,1);colored('rock1',m)
g=GLB(up('Rock_by'));colored('rock2',xform(ground(static_node(g,mesh_nodes(g)[0]),.04),s=1.6),1.5)
# ---------- classic weapons ----------
GUN=RYm(np.pi/2)
def gun(name,f,length):
    g=GLB(ZG+f);m=static_node(g,mesh_nodes(g)[0]);ext=m['P'][:,0].max()-m['P'][:,0].min();s=length/ext
    muzzle=[0.0,float(np.percentile(m['P'][m['P'][:,0]>m['P'][:,0].max()-ext*.05][:,1],50)*s),float(-m['P'][:,0].max()*s)]
    colored(name,xform(m,GUN,s),1.7);META['m'][name]['mz']=muzzle
gun('pistol','Pistol.glb',.21);gun('revolver','Revolver.glb',.27);gun('smg','Submachine Gun.glb',.52);gun('shotgun','Shotgun.glb',.98);gun('ar','Assault Rifle.glb',.92);gun('sniper','Sniper Rifle.glb',1.22)
BL=np.array([[0,0,-1.],[1,0,0],[0,-1,0]]);SC=np.array([[-1.,0,0],[0,0,-1],[0,-1,0]]);SK=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
def blade(name,m,R,length,shift=0.0,bright=1.3):
    ext=m['P'][:,1].max()-m['P'][:,1].min();m['P'][:,1]-=shift*ext;colored(name,xform(m,R,length/ext),bright)
g=GLB(up('Knife'));blade('knife',static_node(g,mesh_nodes(g)[0]),BL,.32,bright=2.0)
g=GLB(up('Cleaver'));blade('cleaver',static_node(g,mesh_nodes(g)[0]),BL,.40,.03)
g=GLB(up('Scythe'));blade('scythe',static_node(g,mesh_nodes(g)[0]),SC,1.55,bright=1.8)
m,_=load_obj('/home/claude/raw/z_c3822260-Sickle_by_J-Toastie_-_InQGR6t3yY/Sickle.obj');blade('sickle',m,SK,.46,.16,1.5)
# ---------- laser weapons (Quaternius sci-fi): forward -Z ----------
def laser(name,m,length,bright=1.6):
    P=m['P'];z0,z1=P[:,2].min(),P[:,2].max();s=length/(z1-z0)
    front=P[P[:,2]<z0+.04*(z1-z0)];mz=[float(np.median(front[:,0])*s),float(np.median(front[:,1])*s),float(z0*s)]
    colored(name,xform(m,None,s),bright);META['m'][name]['mz']=mz
for name,pat,L in [('lpistol','10e5a8fe-Pistol',.24),('pulse','Long_Pistol_Small',.3),('magnum','Long_Pistol.glb',.38),('raygun','Ray_Gun',.29),('lightning','Lightning_Gun',.44),('lrifle','2d108941-Rifle',.78),('rail','b88fbe8c-Sniper_Rifle',1.05)]:
    g=GLB(up(pat));laser(name,static_node(g,mesh_nodes(g)[0]),L)
g=GLB(up('Scifi_Smg'));m=merge([static_node(g,n,True) for n in mesh_nodes(g)]);m['P'][:,0]-=.2;laser('lsmg',xform(m,GUN),.5,1.3)
# ---------- throwables ----------
g=GLB(up('Hand_Grenade'));m=ground(static_node(g,mesh_nodes(g)[0]));colored('grenade',xform(m,s=.13/(m['P'][:,1].max())),1.1)
g=GLB(up('Molotov'));m=ground(static_node(g,mesh_nodes(g)[0]));colored('molotov',xform(m,s=.26/(m['P'][:,1].max())),1.1)
g=GLB(up('Landmine'));m=ground(static_node(g,mesh_nodes(g)[0]));colored('mine',xform(m,s=.42/(m['P'][:,0].max()-m['P'][:,0].min())),2.2)
# ---------- mimic (static, faces -Z) ----------
g=GLB(up('Mimic'));m=ground(static_node(g,mesh_nodes(g)[0]));colored('mimic',xform(m,RYm(np.pi),1.55/m['P'][:,1].max()),1.6)
# ---------- grass clumps atlas ----------
A=Image.open(up('3487a30d'));A=np.asarray(A).astype(np.float32);A=(A/A.max()*255).astype(np.uint8)
DIF=np.asarray(Image.open(up('2abba540')).resize((4096,4096),Image.LANCZOS));DRY=np.asarray(Image.open(up('f6cd94b3')).convert('RGB'))
CL=[(824,3054,2010,3600),(2432,3110,3360,3480),(2376,3534,3240,4050),(144,3574,824,3990),(984,3622,2040,4005)]
atl=Image.new('RGBA',(1024,768),(0,0,0,0))
for i,(a,b,c,d) in enumerate(CL+[CL[1]]):
    src=DRY if i==5 else DIF
    al=(A[b:d,a:c]>110).astype(np.uint8)*255
    tile=Image.fromarray(np.dstack([src[b:d,a:c],al]),'RGBA').resize((512,256),Image.LANCZOS)
    t=np.asarray(tile).copy();t[:,:,3]=np.where(t[:,:,3]>110,255,0);t[-2:,:,3]=0;t[:2,:,3]=0
    atl.paste(Image.fromarray(t,'RGBA'),((i%2)*512,(i//2)*256))
tex('grass',atl,None,'png',True)
# ---------- fx atlas (lasers, bursts, flame) ----------
FX=Image.open(up('5811f9bf')).convert('RGB');sx=FX.width/2473
def crop(b):
    a=np.asarray(FX.crop(tuple(int(v*sx) for v in b))).astype(np.float32);h,w=a.shape[:2]
    border=np.concatenate([a[:4].reshape(-1,3),a[-4:].reshape(-1,3),a[:,:4].reshape(-1,3),a[:,-4:].reshape(-1,3)]);bg=np.percentile(border,75,0)+6
    v=np.clip(a-bg,0,255);lum=v.max(2,keepdims=True);v=v*np.clip((lum-10)/30,0,1)*1.35
    yy,xx=np.mgrid[0:h,0:w];e=np.minimum(np.minimum(xx,w-1-xx)/(w*.06),np.minimum(yy,h-1-yy)/(h*.1));v*=np.clip(e,0,1)[:,:,None]
    return Image.fromarray(np.clip(v,0,255).astype(np.uint8))
beams=[(170,180,900,340),(1090,160,1830,310),(80,480,900,660),(1060,420,1820,700),(90,800,890,1060),(1020,780,1830,1080),(120,1160,890,1360),(1020,1110,1830,1370)]
bursts=[(1960,170,2360,470),(1990,560,2300,960),(1930,1000,2370,1390)]
fx=Image.new('RGB',(1024,1024))
for i,b in enumerate(beams): fx.paste(crop(b).resize((512,128),Image.LANCZOS),(0,i*128))
for i,b in enumerate(bursts): fx.paste(crop(b).resize((256,256),Image.LANCZOS),(512+(i%2)*256,(i//2)*256))
fl=crop((80,480,900,660)).rotate(90,expand=True).resize((120,250),Image.LANCZOS);fx.paste(fl,(768+68,256+3))
yy,xx=np.mgrid[0:256,0:256];r=np.hypot(xx-127.5,yy-127.5)/128;glow=np.clip(1-r,0,1)**2
fx.paste(Image.fromarray((np.dstack([glow,glow,glow])*255).astype(np.uint8)),(512,512))
ring=np.exp(-((r-.78)/.07)**2);fx.paste(Image.fromarray((np.dstack([ring,ring,ring])*255).astype(np.uint8)),(768,512))
# smoke puff (soft noisy)
rng=np.random.default_rng(3);n=np.zeros((256,256))
for oc in (8,16,32,64):
    g_=rng.random((oc,oc));n+=np.asarray(Image.fromarray((g_*255).astype(np.uint8)).resize((256,256),Image.BICUBIC))/255/ (oc/8)
n/=n.max();sm=np.clip(1-r,0,1)**1.5*n;fx.paste(Image.fromarray((np.dstack([sm,sm,sm])*255).astype(np.uint8)),(512,768))
fx.save('/home/claude/prev/fx.png');tex('fx',fx,None,'jpg')
# ---------- characters ----------
def character(name,pat,height,ref,clips,hips,face=np.pi,floaty=False):
    r=Rig(GLB(up(pat)));C,I=r.static()
    P0,_=r.skinned(r.pose(ref,0));s=height/(P0[:,1].max()-P0[:,1].min());y0=P0[:,1].min()
    R=RYm(face);frames=[];info={}
    for cname,anim,nf,loop in clips:
        d=r.dur(anim);ts=[d*k/nf for k in range(nf)] if loop else [d*k/(nf-1) for k in range(nf)]
        h0=r.joint_pos(r.pose(anim,0),hips);h1=r.joint_pos(r.pose(anim,d),hips)
        info[cname]=dict(s=len(frames),n=nf,d=round(float(d),3),loop=loop,travel=round(float(np.linalg.norm((h1-h0)[[0,2]])*s),3))
        for t in ts:
            P,N=r.skinned(r.pose(anim,t))
            if loop:
                drift=(h1-h0)*(t/d);P=P-np.array([drift[0],0,drift[2]])-np.array([h0[0],0,h0[2]])
            else: P=P-np.array([h0[0],0,h0[2]])
            P[:,1]-=y0;frames.append(((P@R.T)*s,N@R.T))
    allP=np.concatenate([f[0] for f in frames]);mn=allP.min(0);mx=allP.max(0);c=(mn+mx)/2;h=(mx-mn)/2*1.001
    fr=[]
    for P,N in frames:
        rec=np.zeros(len(P),dtype=[('p','<i2',3),('n','i1',4),('pad','<i2')]);rec['p']=np.round((P-c)/h*32767);rec['n']=n8(N);fr.append(put(rec))
    io_,bits=idx(I)
    META['c'][name]=dict(fr=fr,c=put(np.round(C*255).astype(np.uint8)),i=io_,ib=bits,cnt=int(len(I)),nv=int(len(C)),bc=[*map(float,c)],bh=[*map(float,h)],clips=info)
    print(name,'v',len(C),'frames',len(frames),info,'bb',np.round(mn,2),np.round(mx,2))
character('zombie','Zombie',1.9,'T-Pose',[('walk','Walk2',12,True),('attack','Attack',8,False),('die','Die',8,False)],'Hips')
character('skel','Skeleton',1.8,'Idle',[('walk','Walk',10,True),('attack','Attack',5,False),('die','Death',6,False)],'Root')
character('demon','Demon',1.25,'Flying_Idle',[('walk','Flying_Idle',10,True),('dash','Fast_Flying',8,True),('attack','Punch',7,False),('die','Death',6,False)],'Root')
while len(blob)%4: blob.append(0)
open('/home/claude/game/assets.js','w').write('window.ASSET_META='+json.dumps(META,separators=(',',':'))+';\nwindow.ASSET_B64="'+base64.b64encode(bytes(blob)).decode()+'";\n')
print('blob',len(blob),'js',os.path.getsize('/home/claude/game/assets.js'))
