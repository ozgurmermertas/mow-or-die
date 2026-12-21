import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bakelib import *;from skin import *
M={}
for nm in ['Lightning_Gun','Long_Pistol_Small','Long_Pistol.glb','10e5a8fe-Pistol','Ray_Gun','2d108941-Rifle','b88fbe8c-Sniper_Rifle']:
    g=GLB(up(nm));M[nm]=static_node(g,mesh_nodes(g)[0])
g=GLB(up('Scifi_Smg'));M['smg']=merge([static_node(g,n,True) for n in mesh_nodes(g)])
for nm in ['Hand_Grenade','Molotov','Landmine']:
    g=GLB(up(nm));M[nm]=static_node(g,mesh_nodes(g)[0])
g=GLB(up('Mimic'));M['mimic']=static_node(g,mesh_nodes(g)[0])
preview(M,'/home/claude/prev/new.png',cell=200)
r=Rig(GLB(up('Demon')));C,I=r.static();D={}
for a in ['Flying_Idle','Fast_Flying','Punch','Death','Headbutt']:
    P,N=r.skinned(r.pose(a,r.dur(a)*.3));D[a+' root %s'%np.round(r.joint_pos(r.pose(a,0),'Root'),2)]=dict(P=P,C=C)
preview(D,'/home/claude/prev/demon.png',cell=240)
