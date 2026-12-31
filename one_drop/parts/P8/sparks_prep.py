"""the flower builder's sparks (sun in every bead of dew, round lights of far wet leaves) as a list instead of a picture, so that they can be drawn afresh for every frame.
   python3 sparks_prep.py  → data/parts/P8/sparks.npz: q place (mm, film way round), s light, far, m (the moth's own), v how much of the lens sees it from 7 places on the way: 1:8 1:31 1:120 | 2:120 2:31 2:8.2 (without moth) | 0:2.5"""
import sys,pickle,numpy as np;from path import *
import keysread
H=HERE;SN=H+'/data/moth/snap';FL=SN+'/code';FD=SN;MI=np.array([-1.,1,1]);STAT=[(1,8.),(1,31.),(1,120.),(2,120.),(2,31.),(2,8.2),(0,2.5)]
src=open(FL+'/glints.py').read().replace("H+'/scenes/flower'",repr(FL)).replace("H+'/data/flower'",repr(FD))
def patch(a,b):
    global src
    assert src.count(a)>=1,a;src=src.replace(a,b,1)
CAM=pickle.load(open(H+'/data/moth/r/whole2_cam.pkl','rb'));C2=pickle.load(open(H+'/data/moth/r/eye2_cam.pkl','rb'))
patch("tree=BVHTree","TREE0=BVHTree.FromPolygons(V.tolist(),T.tolist());V=np.concatenate([V,CAM['V']]);T=np.concatenate([T,CAM['T']+n]);tree=BVHTree")
patch("eye=-look*dist;","eye=EYE0;")
patch("front=((c-eye)@look)>1;xx=(c-eye)@X/((c-eye)@look)*f;yy=(c-eye)@U/((c-eye)@look)*f;front&=(np.abs(xx)<W/2+160)&(np.abs(yy)<HH/2+160)","front=np.ones(len(c),bool)")
patch("c=SP[:,:3]+OFF;","SP=np.concatenate([SP,MS-np.concatenate([OFF,np.zeros(MS.shape[1]-3)])]);IM=np.arange(len(SP))>=len(SP)-len(MS);c=SP[:,:3]+OFF;")
patch("c,R,nn,ca,v=c[front],R[front],nn[front],ca[front],v[front]","")
patch("spread(Q[k],S)","OUT.append((Q[k],S,IM[k],0*k))");patch("spread(Q[g],S)","OUT.append((Q[g],S,IM[free][g],0*g))")
i=src.index("for q,r,col,k in far.glints():");src=src[:i]
sp=CAM['spark'];r=np.random.default_rng(6);sp=sp[r.random(len(sp))<.35].copy();sp[:,3]*=np.exp(r.normal(-.35,.35,len(sp)))
OUT=[];sys.argv=['glints.py','flower'];c0=camh(1,40.);G=dict(__name__='glints',CAM=CAM,MS=sp,OUT=OUT,EYE0=c0['eye']*MI);exec(compile(src,FL+'/glints.py','exec'),G)
far=G['far'].glints();Q=[np.concatenate([o[0] for o in OUT]),np.array([q for q,r,c,k in far])];S=[np.concatenate([o[1] for o in OUT]),np.array([np.array(c)*k*math.pi*r*r for q,r,c,k in far])];m=np.concatenate([np.concatenate([o[2] for o in OUT]),np.zeros(len(far),bool)]);f=np.concatenate([np.zeros(len(Q[0])),[r for q,r,c,k in far]]);Q=np.concatenate(Q);S=np.concatenate(S);print('sparks',len(Q),'moth',m.sum())
Vec=G['Vector'];rng=np.random.default_rng(1);vis=[]
for leg,h_ in STAT:
    c=camh(leg,h_);e=c['eye']*MI;l=c['look']*MI;x=np.cross(l,[0,0,1.]);x/=np.linalg.norm(x);u=np.cross(x,l);t=G['TREE0'] if leg==2 else G['tree'];n=12;a=np.arange(n)*2.39996;rr=np.sqrt((np.arange(n)+.5)/n)*c['ap'];L=e+rr[:,None]*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*u);w=np.zeros(len(Q));fo=c['fov'];z=(Q-e)@l;k=(z>1)&(np.abs((Q-e)@x)<z*math.tan(math.radians(fo/2))*1.25+3)&(np.abs((Q-e)@u)<z*math.tan(math.radians(fo/2))*.42*1.4+3)
    for i in np.where(k)[0]:
        d=L-Q[i];dd=np.linalg.norm(d,axis=1);d/=dd[:,None];w[i]=np.mean([t.ray_cast(Vec((Q[i]+d_*.012).tolist()),Vec(d_.tolist()),float(D_*.999))[0] is None for d_,D_ in zip(d,dd)])
    w[~k]=-1;vis.append(w);print(leg,h_,k.sum(),(w>.3).sum(),flush=True)
np.savez(H+'/data/parts/P8/sparks.npz',q=(Q*MI).astype(np.float32),s=S.astype(np.float32),far=f.astype(np.float32),m=m,v=np.array(vis,np.float32),stat=np.array(STAT))
