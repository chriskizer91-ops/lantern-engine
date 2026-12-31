"""sparks too small for the picture maker to catch: the sun mirrored and bent in every small bead of dew, and the round lights the lens makes of far glints.
   each spark is worked out exactly (size of the bead, angle, how much water mirrors) and its light sent through the lens opening, past the petals that are in the way.
   python3 glints.py drop|flower [coarse] → data/flower/r/<what>_glints.npy, to be added to the picture"""
import sys,json,pickle,numpy as np,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/scenes/flower'];D=H+'/data/flower'
import grow as G,far,dew;from plant import unit
from numba import njit
import bpy;from mathutils.bvhtree import BVHTree;from mathutils import Vector
a=dict(x.split('=') for x in sys.argv[2:] if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));what=sys.argv[1];C='coarse' in sys.argv;P=pickle.load(open(D+('/plant_c.pkl' if C else '/plant.pkl'),'rb'));SP=pickle.load(open(D+'/dew.pkl','rb'))['spark'];OFF=np.array(json.load(open(D+'/off.json')));SUN=G.SUN;E=7.5*np.array([1.,.68,.38])
W,HH=1920,804;pit=math.radians(gf('pitch',3.));look=np.array([0,math.cos(pit),-math.sin(pit)]);dist,high,ap,foc=(160.,8.2,gf('ap',2.2),160-gf('front',2.2)) if what=='drop' else (600.,150.,gf('ap',11.),600.)
eye=-look*dist;X=np.array([1.,0,0]);U=np.cross(X,look);f=dist/(high/HH)                                              # pixels per unit of slope
parts=[q for k in('corolla','bud','thread','anther','knob','ovary') for q in P[k]]+[m for _,m in P['stem']]+[q[1] for q in P['leaf']];T=[];V=[];n=0
for m in parts:T.append(dew.tris(m)+n);V.append(m['v']);n+=len(m['v'])
V=[v+OFF for v in V];q=P['leaf'][1][1]
for X_,R_,sc in far.sprig(SUN):T.append(dew.tris(q)+n);V.append((q['v']-q['v'].mean(0))@R_.T*sc+X_);n+=len(q['v'])                                   # the leaves that throw shade
V=np.concatenate(V);T=np.concatenate(T);tree=BVHTree.FromPolygons(V.tolist(),T.tolist());rng=np.random.default_rng(3)
I=np.zeros((HH,W,3))
def fres(ci,n=1.333):st=np.sqrt(1-ci*ci)/n;ct=np.sqrt(1-st*st);return .5*(((ci-n*ct)/(ci+n*ct))**2+((n*ci-ct)/(n*ci+ct))**2)
def send(Q,In,N,lens=False):
    """light of strength In (n,3) from the points Q through N places of the lens, onto the picture"""
    r=ap*np.sqrt(rng.random((len(Q),N)));t=rng.uniform(0,2*np.pi,(len(Q),N));L=eye+r[...,None]*(np.cos(t)[...,None]*X+np.sin(t)[...,None]*U);d=L-Q[:,None];d2=(d**2).sum(-1);z=((Q[:,None]-L)@look);k=foc/z;h=L+(Q[:,None]-L)*k[...,None];rel=h-eye;zz=rel@look;x=W/2+(rel@X)/zz*f+rng.normal(0,.35,k.shape);y=HH/2-(rel@U)/zz*f+rng.normal(0,.35,k.shape);w=In[:,None]*(f*f/d2)[...,None]/N
    if lens:                                                                                                             # a real lens: a slightly brighter rim, and towards the corners the barrel cuts the round light to an oval
        q=r/ap;X0,Y0=W/2+((Q-eye)@X)/((Q-eye)@look)*f,HH/2-((Q-eye)@U)/((Q-eye)@look)*f;cx,cy=(X0-W/2)/960*.62,-(Y0-HH/2)/960*.62;a_=q*np.cos(t)+cx[:,None],q*np.sin(t)+cy[:,None];w=w*((.86+.42*q**6)*(np.hypot(*a_)<1.17))[...,None]
    ok=(x>-2)&(x<W+1)&(y>-2)&(y<HH+1);i,j=np.where(ok);see=np.array([tree.ray_cast(Vector(q),Vector(v),dd)[0] is None for q,v,dd in zip((Q[i]+unit(d[i,j])*.012).tolist(),unit(d[i,j]).tolist(),(np.sqrt(d2[i,j])*.999).tolist())]) if len(i) else np.zeros(0,bool);i,j=i[see],j[see];x,y=x[i,j]-.5,y[i,j]-.5;x0,y0=np.floor(x).astype(int),np.floor(y).astype(int);fx,fy=x-x0,y-y0
    for a_,b_,c in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):m=(x0+a_>=0)&(x0+a_<W)&(y0+b_>=0)&(y0+b_<HH);np.add.at(I,(y0[m]+b_,x0[m]+a_),(w[i,j]*c[:,None])[m])
def spread(Q,S):
    """as many places of the lens as the blur of the spark asks for"""
    z=(Q-eye)@look;b=ap*np.abs(z-foc)/z*(1/(high/HH))*dist/foc;n=np.clip(9*np.pi*b*b,30,60000);o=np.argsort(n)
    while len(o):
        k=1
        while k<len(o) and k<400 and n[o[k]]*(k+1)<240000:k+=1
        send(Q[o[:k]],S[o[:k]],int(n[o[k-1]]));o=o[k:]
# ---- beads
c=SP[:,:3]+OFF;R=SP[:,3];nn=SP[:,4:7];ca=SP[:,7];v=unit(eye-c);front=((c-eye)@look)>1;xx=(c-eye)@X/((c-eye)@look)*f;yy=(c-eye)@U/((c-eye)@look)*f;front&=(np.abs(xx)<W/2+160)&(np.abs(yy)<HH/2+160);c,R,nn,ca,v=c[front],R[front],nn[front],ca[front],v[front]
def lit(Q):return np.array([tree.ray_cast(Vector(q),Vector(SUN.tolist()),700)[0] is None for q in (Q+SUN*.012).tolist()])
h=unit(v+SUN);on=(h*nn).sum(1)>ca+.05;Q=c+R[:,None]*h*1.02;ci=(h*v).sum(1);k=np.where(on)[0];k=k[lit(Q[k])];S=E*(R[k]**2/4*fres(ci[k]))[:,None];N=60 if what=='drop' else 24
print('mirrored sparks',len(k));spread(Q[k],S)
# the sun bent through whole drops that hang free
free=np.where(ca<-.9)[0];th=np.arccos(np.clip((-SUN*v[free]).sum(1),-1,1));i_=np.radians(np.linspace(1,89.5,900));def_=2*(i_-np.arcsin(np.sin(i_)/1.333));ii=np.interp(th,def_,i_);good=th<def_.max()*.995;rr=np.arcsin(np.sin(ii)/1.333);dth=2*(1-np.cos(ii)/(1.333*np.cos(rr)));sig=np.sin(ii)*np.cos(ii)/np.maximum(np.sin(th),.02)/np.maximum(dth,1e-3)*(1-fres(np.cos(ii)))**2
side=unit(-SUN-(-SUN*v[free]).sum(1)[:,None]*v[free]);Q=c[free]+R[free][:,None]*(side*np.sin(ii)[:,None]*1.02+v[free]*np.cos(ii)[:,None]);g=np.where(good)[0];g=g[lit(c[free][g]+SUN*R[free][g][:,None])];S=E*(R[free][g]**2*sig[g])[:,None];print('bent sparks',len(g));spread(Q[g],S)
# ---- far glints
B=I.copy();I[:]=0
for q,r,col,k in far.glints():
    u=rng.normal(0,1,(60,3));u=unit(u)*rng.random((60,1))**.5*r;[send((q+u)[i:i+10],np.tile(np.array(col)*k*math.pi*r*r/60,(10,1)),8000 if what=='flower' else 40000,True) for i in range(0,60,10)] if abs((q-eye)@X/((q-eye)@look)*f)<W/2+300 else None
from scipy.ndimage import gaussian_filter
I=B+gaussian_filter(I,(2.4,2.4,0) if what=='drop' else (1.1,1.1,0))
np.save(f'{D}/r/{what}_glints.npy',I.astype(np.float32));print(what,'light added',I.sum((0,1)),'brightest',I.max())
