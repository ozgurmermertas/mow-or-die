import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from glb import *
for p in sys.argv[1:]:
    g=GLB(p);j=g.j
    print('=====',os.path.basename(p)[:50],len(g.bin))
    print(' nodes',len(j.get('nodes',[])),'meshes',len(j.get('meshes',[])),'mats',[(m.get('name'),'tex' if 'baseColorTexture' in m.get('pbrMetallicRoughness',{}) else [round(x,2) for x in m.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3]],[round(x,2) for x in m.get('emissiveFactor',[0,0,0])]) for m in j.get('materials',[])][:14])
    print(' skins',[(len(s['joints'])) for s in j.get('skins',[])],'images',[(i.get('name'),i.get('mimeType')) for i in j.get('images',[])])
    for a in j.get('animations',[]):
        tmax=max(float(g.acc(sm['input']).max()) for sm in a['samplers'])
        print('  anim',a.get('name'),'ch',len(a['channels']),'dur',round(tmax,2))
    for mi,m in enumerate(j.get('meshes',[])[:40]):
        tot=0;tri=0;mn=np.full(3,1e9);mx=-mn
        for pr in m['primitives']:
            P=g.acc(pr['attributes']['POSITION']);tot+=len(P);tri+=(len(g.acc(pr['indices'])) if 'indices' in pr else len(P))//3
            mn=np.minimum(mn,P.min(0));mx=np.maximum(mx,P.max(0))
        print('  mesh',mi,m.get('name'),'prims',len(m['primitives']),'v',tot,'tri',tri,'attrs',sorted(m['primitives'][0]['attributes'].keys()),'bb',np.round(mn,3),np.round(mx,3))
    roots=j['scenes'][j.get('scene',0)]['nodes']
    def walk(n,d):
        nd=j['nodes'][n]
        if d<3 or 'mesh' in nd: print('   '+' '*d,n,nd.get('name'),'mesh' in nd and ('mesh%d'%nd['mesh']) or '', 'skin' in nd and 'skin' or '', [round(x,3) for x in nd.get('scale',[])], [round(x,2) for x in nd.get('translation',[])],[round(x,2) for x in nd.get('rotation',[])])
        for c in nd.get('children',[]):
            if d<1 or 'mesh' in j['nodes'][c] or j['nodes'][c].get('children') and d<2: walk(c,d+1)
    for r in roots: walk(r,0)
