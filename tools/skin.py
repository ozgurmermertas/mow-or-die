import numpy as np
from glb import *
from bakelib import srgb,gloss_of
class Rig:
    def __init__(s,g):
        s.g=g;j=g.j;s.nodes=j['nodes']
        s.T=[np.array(n.get('translation',[0,0,0]),float) for n in s.nodes]
        s.R=[np.array(n.get('rotation',[0,0,0,1]),float) for n in s.nodes]
        s.S=[np.array(n.get('scale',[1,1,1]),float) for n in s.nodes]
        s.anims={}
        for a in j.get('animations',[]):
            ch=[]
            for c in a['channels']:
                sm=a['samplers'][c['sampler']]
                ch.append((c['target']['node'],c['target']['path'],g.acc(sm['input']).reshape(-1).astype(float),g.acc(sm['output']).astype(float),sm.get('interpolation','LINEAR')))
            s.anims[a['name'].split('|')[-1]]=ch
    def dur(s,name): return max(c[2].max() for c in s.anims[name])
    def pose(s,name,t):
        T=[x.copy() for x in s.T];R=[x.copy() for x in s.R];S=[x.copy() for x in s.S]
        for node,path,ti,out,interp in s.anims.get(name,[]):
            if interp=='CUBICSPLINE': out=out.reshape(len(ti),3,-1)[:,1]
            if t<=ti[0]: v=out[0]
            elif t>=ti[-1]: v=out[-1]
            else:
                k=np.searchsorted(ti,t)-1;f=(t-ti[k])/max(ti[k+1]-ti[k],1e-9)
                a,b=out[k],out[k+1]
                if interp=='STEP': v=a
                elif path=='rotation':
                    if np.dot(a,b)<0: b=-b
                    v=a*(1-f)+b*f;v=v/np.linalg.norm(v)
                else: v=a*(1-f)+b*f
            if path=='translation': T[node]=v
            elif path=='rotation': R[node]=v
            elif path=='scale': S[node]=v
        W={}
        def rec(n,M):
            m=M@compose(T[n],R[n],S[n]);W[n]=m
            for c in s.nodes[n].get('children',[]): rec(c,m)
        for r in s.g.j['scenes'][s.g.j.get('scene',0)]['nodes']: rec(r,np.eye(4))
        return W
    def skinned(s,W):
        g=s.g;j=g.j;Ps=[];Ns=[]
        for ni,n in enumerate(s.nodes):
            if 'mesh' not in n or 'skin' not in n: continue
            sk=j['skins'][n['skin']];ibm=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
            SM=np.array([W[jn]@ibm[k] for k,jn in enumerate(sk['joints'])])
            for pr in j['meshes'][n['mesh']]['primitives']:
                P=g.acc(pr['attributes']['POSITION']).astype(float);N=g.acc(pr['attributes']['NORMAL']).astype(float)
                J=g.acc(pr['attributes']['JOINTS_0']).astype(int);Wt=g.acc(pr['attributes']['WEIGHTS_0']).astype(float);Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-9)
                M=np.einsum('vk,vkab->vab',Wt,SM[J])
                Ph=np.concatenate([P,np.ones((len(P),1))],1)
                Ps.append(np.einsum('vab,vb->va',M,Ph)[:,:3]);Nn=np.einsum('vab,vb->va',M[:,:3,:3],N);Ns.append(Nn/np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9))
        return np.concatenate(Ps),np.concatenate(Ns)
    def static(s):
        g=s.g;j=g.j;Cs=[];Is=[];base=0
        for ni,n in enumerate(s.nodes):
            if 'mesh' not in n or 'skin' not in n: continue
            for pr in j['meshes'][n['mesh']]['primitives']:
                cnt=j['accessors'][pr['attributes']['POSITION']]['count']
                UV=g.acc(pr['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in pr['attributes'] else np.zeros((cnt,2))
                mat=j['materials'][pr['material']];pb=mat.get('pbrMetallicRoughness',{});f=np.array(pb.get('baseColorFactor',[1,1,1,1])[:3])
                if 'baseColorTexture' in pb:
                    im=np.asarray(g.image(j['textures'][pb['baseColorTexture']['index']]['source']),float)/255;h,w=im.shape[:2]
                    col=im[np.clip((UV[:,1]%1)*h,0,h-1).astype(int),np.clip((UV[:,0]%1)*w,0,w-1).astype(int)]*srgb(f)
                else: col=np.tile(srgb(f),(cnt,1))
                Cs.append(np.concatenate([col,np.full((cnt,1),.05)],1));Is.append(g.acc(pr['indices']).reshape(-1).astype(np.int64)+base);base+=cnt
        return np.concatenate(Cs),np.concatenate(Is)
    def mat_ids(s):
        g=s.g;j=g.j;out=[]
        for n in s.nodes:
            if 'mesh' not in n or 'skin' not in n: continue
            for pr in j['meshes'][n['mesh']]['primitives']:
                cnt=j['accessors'][pr['attributes']['POSITION']]['count'];out.append(np.full(cnt,pr['material']))
        return np.concatenate(out)
    def joint_pos(s,W,name):
        for i,n in enumerate(s.nodes):
            if name.lower() in (n.get('name') or '').lower(): return W[i][:3,3]
