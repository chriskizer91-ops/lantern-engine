"""let a moving thing (a ship, a witch) wear its own pictures in any place of the light painter"""
import sys;S='/tmp/claude-0/s/342291951561/scratchpad/painter'
from wood import *;from wood import D,p,f32,F;import glb
def mats(w,K,more):
    """K: the place's own materials (list of dicts), more: the thing's"""
    A=K+more;M=(Mat*len(A))()
    for m,q in zip(M,A):
        for k,v in q.items():
            if k in('col','em'):getattr(m,k)[:]=list(v)
            else:setattr(m,k,max(v,0) if k=='kind' else v)
    D.wood_mats(w.w,len(A),M)
class Ship:
    def __init__(s,w,K,file,ntex,emit=1.5):
        J,O,I=glb.read(file);b=dict(kind=PLAIN,map=-1,nrm=-1,bump=-1,cut=0.,col=(1,1,1),em=(0,0,0),rough=.8,spec=.04,trans=0.,bk=0.,grp=-1,shade=1.);more=[];base=len(K);t0=ntex
        for x in I:
            a=cv2.cvtColor(x,cv2.COLOR_BGRA2RGBA if x.shape[2]==4 else cv2.COLOR_BGR2RGBA);a=np.ascontiguousarray(a);D.wood_tex(w.w,a.shape[1],a.shape[0],p(a),0)
        T=lambda i:t0+J['textures'][i]['source']
        for m in J['materials']:
            r=m['pbrMetallicRoughness'];q=dict(b,rough=r.get('roughnessFactor',1.),col=tuple(r.get('baseColorFactor',(1,1,1,1))[:3]))
            if 'baseColorTexture' in r:q['map']=T(r['baseColorTexture']['index'])
            if 'normalTexture' in m:q['nrm']=T(m['normalTexture']['index'])
            if r.get('metallicFactor',1)>.5:q.update(kind=METAL,rough=min(q['rough'],.38))
            if m.get('alphaMode')=='MASK':q['cut']=m['alphaCutoff']
            if m['name'] in('canvas','flag'):q.update(kind=LEAF,trans=.45)
            if m['name']=='gem':q.update(em=(emit,)*3,grp=2,rough=.12)
            more.append(q)
        mats(w,K,more);V,Fc,n=[],[],0
        for o in O:
            v=np.zeros((len(o['p']),12),np.float32);v[:,:3]=o['p'];v[:,3:6]=o['n'];v[:,6:9]=o['c'];v[:,9:11]=o['u'];v[:,11]=100+base+o['mat'];V.append(v);Fc.append(o['f']+n);n+=len(v)
        s.v=np.concatenate(V);s.f=np.concatenate(Fc).astype(np.uint32);s.new=len(I)
    def at(s,pos,yaw=0.,pitch=0.,roll=0.,size=1.):
        c,q=math.cos,math.sin;R=np.array([[c(yaw),0,q(yaw)],[0,1,0],[-q(yaw),0,c(yaw)]])@np.array([[1,0,0],[0,c(pitch),-q(pitch)],[0,q(pitch),c(pitch)]])@np.array([[c(roll),-q(roll),0],[q(roll),c(roll),0],[0,0,1]]);v=s.v.copy();v[:,:3]=(s.v[:,:3]*size)@R.T+np.asarray(pos);v[:,3:6]=s.v[:,3:6]@R.T;return v.astype(np.float32),s.f
