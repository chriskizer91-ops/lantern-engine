"""a skinned animal in numpy"""
import numpy as np,math
from paths import DATA
CL=dict(walk=0,wake=1,look=2,idle=3,alert=4,paw=5)
class Body:
    def __init__(s,role):
        d=np.load(f'{DATA}/elk/{role}.npz');s.P=d['P'].astype(np.float32);s.N=d['N'].astype(np.float32);s.J=d['J'];s.W=d['W'].astype(np.float32);s.F=d['F'];s.I=np.ascontiguousarray(d['I'].astype(np.uint32));s.T=d['T'].astype(np.float32);s.stride=float(d['stride']);s.rack=(s.F[:,1]>.5).astype(np.float32);s.nose=d['nose'];p,_=s.pose([('idle',0,1.)]);s.rest=p;s.top=float(p[:,1].max());g=np.random.default_rng(5)
        a,b,c=(p[s.I[:,k]] for k in range(3));ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);rk=s.rack[s.I[:,0]];w=ar*np.where(rk>.5,3.2,1.);s.smp=None;s.w=w/w.sum();s.g=g
    def mats(s,clip,t):
        c=CL[clip];x=(t%1.)*32 if clip in('walk','idle','alert','paw') else min(max(t,0),.999)*31;i=int(x);f=x-i;j=(i+1)%32 if clip in('walk','idle','alert','paw') else min(i+1,31);return s.T[c,i]*(1-f)+s.T[c,j]*f
    def pose(s,mix):
        M=sum(s.mats(c,t)*w for c,t,w in mix)/sum(w for _,_,w in mix);A=np.einsum('vk,vkab->vab',s.W,M[s.J]);p=np.einsum('vab,vb->va',A[:,:,:3],s.P)+A[:,:,3];n=np.einsum('vab,vb->va',A[:,:,:3],s.N);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return p.astype(np.float32),n.astype(np.float32)
    def sample(s,n):
        g=np.random.default_rng(11);t=g.choice(len(s.I),n,p=s.w);u=g.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];B=np.c_[1-u.sum(1),u];return s.I[t].astype(int),B.astype(np.float32),s.rack[s.I[t,0]],g.random((n,4))
