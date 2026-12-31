"""the bright spot the drop throws: sunlight followed ray by ray through the water, red, green and blue bent each by its own amount.
   python3 caustic.py [coarse] → data/flower/maps/caustic<i>.npy: how many times brighter than plain sunlight, on the skin of trumpet i"""
import sys,json,pickle,numpy as np,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/scenes/flower'];D=H+'/data/flower'
import grow as G,dew
from plant import unit
from scipy.ndimage import map_coordinates,gaussian_filter,spline_filter
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
C='coarse' in sys.argv;P=pickle.load(open(D+('/plant_c.pkl' if C else '/plant.pkl'),'rb'));F=np.load(D+'/drop_field.npz');h=float(F['h']);x0=np.array(F['x0']);psi=gaussian_filter(F['psi'].astype(float),.7);co=spline_filter(psi,3)
def val(q):return map_coordinates(co,((q-x0)/h).T,order=3,prefilter=False,mode='nearest')
def nrm(q):e=.02;return unit(np.stack([val(q+np.eye(3)[i]*e)-val(q-np.eye(3)[i]*e) for i in range(3)],-1))      # points into the water
S=G.SUN;d0=-S;b1=unit(np.cross(d0,[0,0,1.]));b2=np.cross(b1,d0);rng=np.random.default_rng(5);n=int(360000 if not C else 200000);R=2.9;c=-np.array(json.load(open(D+'/off.json')))+[0,0,.35]
M=P['corolla'];tr=[dew.tris(m) for m in M];off=np.cumsum([0]+[len(m['v']) for m in M]);V=np.concatenate([m['v'] for m in M]);T=np.concatenate([t+o for t,o in zip(tr,off)]);who=np.concatenate([np.full(len(t),i) for i,t in enumerate(tr)]);UV=np.concatenate([m['uv'] for m in M]);IN=np.concatenate([m['inner'] for m in M]);print('tree',len(T));tree=BVHTree.FromPolygons(V.tolist(),T.tolist())
near=np.linalg.norm(V[T].mean(1)-P['place'][0]['tip'],axis=1)<7;T0=T[(who==0)&near];tip=BVHTree.FromPolygons(V.tolist(),T0.tolist())
q=rng.uniform(-R,R,(n,2));area=4*R*R/n;o=c-d0*4+q[:,:1]*b1+q[:,1:]*b2;t=np.zeros(n);hit=np.zeros(n,bool)
for _ in range(90):s=val(o+d0*t[:,None]);hit=np.abs(s)<2e-4;t=t+np.where(hit,0,np.clip(-s*.9,-.05,.35))                             # up to the water
hit&=t<7.8;p0=(o+d0*t[:,None])[hit];N=nrm(p0);print('rays that meet the drop',hit.sum(),'of',n)
bad=np.array([tree.ray_cast(Vector(a),Vector(S.tolist()),60)[0] is not None for a in (p0-N*.02)[:].tolist()]);print('in the shadow of petals',bad.mean())
out={}
for ch,ior in enumerate((1.3312,1.3340,1.3390)):
    k=~bad;p=p0[k];n1=N[k];ci=-(d0*-n1*-1).sum(1) if False else (d0*n1).sum(1);eta=1/ior;st=eta*eta*(1-ci**2);ct=np.sqrt(1-st);d=eta*d0+(ct-eta*ci)[:,None]*n1;fr=lambda ci,ct,a,b:.5*(((a*ci-b*ct)/(a*ci+b*ct))**2+((a*ct-b*ci)/(a*ct+b*ci))**2);w=1-fr(ci,ct,1,ior)
    t=np.full(len(p),.05)
    for _ in range(70):s=val(p+d*t[:,None]);t=t+np.clip(s*.9,-.05,.35)
    e=p+d*t[:,None];n2=nrm(e);ci2=-(d*n2).sum(1);st2=ior**2*(1-ci2**2);ok=(st2<1)&(np.abs(val(e))<2e-3)&(ci2>0);j=np.where(ok)[0];ok[j]&=np.array([tip.ray_cast(Vector(a),Vector(b),c_)[0] is None for a,b,c_ in zip(p[j].tolist(),d[j].tolist(),(t[j]-.02).tolist())])
    ct2=np.sqrt(1-st2[ok]);w=w[ok]*(1-fr(ci2[ok],ct2,ior,1));g=ior*d[ok]+(ior*ci2[ok]-ct2)[:,None]*n2[ok]*1.;g=unit(g);e=e[ok]-n2[ok]*.02;print('channel',ch,'go through',ok.mean(),'light kept',w.mean())
    for a,b,ww in zip(e.tolist(),g.tolist(),w.tolist()):
        r=tree.ray_cast(Vector(a),Vector(b),40)
        if r[0] is None:continue
        tri=T[r[2]];A=V[tri];v0=A[1]-A[0];v1=A[2]-A[0];v2=np.array(r[0])-A[0];d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;den=d00*d11-d01*d01
        if abs(den)<1e-14:continue
        y=(d11*d20-d01*d21)/den;z=(d00*d21-d01*d20)/den;i=int(who[r[2]]);u=UV[tri[0]]*(1-y-z)+UV[tri[1]]*y+UV[tri[2]]*z;out.setdefault(i,[]).append((u[0],u[1],ch,ww*area,IN[tri[0]],*r[0]))
for i,L in out.items():
    L=np.array(L);print('trumpet',i,'light',L[:,3].sum().round(3),'mean place',L[:,5:].mean(0).round(2),'spread',L[:,5:].std(0).round(2),'inner side',L[:,4].mean().round(2))
    W_,H_=691,1600;I=np.zeros((H_,W_,3));px=13.8*G.K/W_*32*G.K/H_
    np.add.at(I,((L[:,1]*H_).astype(int).clip(0,H_-1),(L[:,0]*W_).astype(int).clip(0,W_-1),L[:,2].astype(int)),L[:,3]/px);print('  brightest',gaussian_filter(I,(1.3,1.3,0)).max(),'suns')
    if L[:,3].sum()<.2:continue
    mm=H_/(32*G.K);b=lambda s:gaussian_filter(I,(s*mm,s*mm,0));J=.55*b(.035)+.28*b(.14)+.17*b(.5);import OpenEXR;OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':J[::-1].astype(np.float16)}).write(f'{D}/maps/caustic{i}.exr')
pickle.dump({i:(float(np.array(L)[:,3].sum()),float(np.array(L)[:,4].mean())) for i,L in out.items() if np.array(L)[:,3].sum()>=.2},open(D+'/maps/caustic.pkl','wb'))
