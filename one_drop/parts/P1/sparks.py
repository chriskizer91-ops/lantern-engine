"""the small lights of P1 that must be drawn fresh for every frame: the sun mirrored and bent in every bead of dew, the round lights of far glints.
   python3 sparks.py       works out once which beads see the sun, and from which distances the lens sees them → data/parts/P1/sparks.npz  (the sums are those of scenes/flower/glints.py)"""
import sys,os,json,pickle,math,numpy as np;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/parts/P1',H];OUT=H+'/data/parts/P1/';import path as WAY
MI=np.array([-1.,1,1]);unit=lambda a:np.asarray(a,float)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9);E=7.5*np.array([1.,.68,.38]);DS=np.geomspace(160,2600,9)
def fres(ci,n=1.333):st=np.sqrt(1-ci*ci)/n;ct=np.sqrt(1-st*st);return .5*(((ci-n*ct)/(ci+n*ct))**2+((n*ci-ct)/(n*ci+ct))**2)
def eye_mm(c):return (c['eye']-WAY.DROP)*1000*MI
def places(c,R,nn,ca,v,SUN,free):
    """where on each bead the light comes from, and how much: mirrored, bent"""
    h=unit(v+SUN);on=np.clip(((h*nn).sum(1)-ca-.05)/.12,0,1);Q=c+R[:,None]*h*1.02;ci=np.clip((h*v).sum(1),0,1);S=on*(R**2/4*fres(ci))
    th=np.arccos(np.clip((-SUN*v).sum(1),-1,1));i_=np.radians(np.linspace(1,89.5,900));de=2*(i_-np.arcsin(np.sin(i_)/1.333));ii=np.interp(th,de,i_);good=np.clip((de.max()*.995-th)/.05,0,1)*free;rr=np.arcsin(np.sin(ii)/1.333);dth=2*(1-np.cos(ii)/(1.333*np.cos(rr)));sig=np.sin(ii)*np.cos(ii)/np.maximum(np.sin(th),.02)/np.maximum(dth,1e-3)*(1-fres(np.cos(ii)))**2
    side=unit(-SUN-(-SUN*v).sum(1)[:,None]*v);Q2=c+R[:,None]*(side*np.sin(ii)[:,None]*1.02+v*np.cos(ii)[:,None]);return Q,S,Q2,R**2*sig*good
def prepare():
    sys.path.insert(0,H+'/scenes/flower');import grow as G,far,dew;import bpy;from mathutils.bvhtree import BVHTree;from mathutils import Vector
    D=H+'/data/flower';P=pickle.load(open(D+'/plant_c.pkl','rb'));SP=pickle.load(open(D+'/dew.pkl','rb'))['spark'];OFF=np.array(json.load(open(D+'/off.json')));SUN=G.SUN
    parts=[q for k in('corolla','bud','thread','anther','knob','ovary') for q in P[k]]+[m for _,m in P['stem']]+[q[1] for q in P['leaf']];T=[];V=[];n=0
    for m in parts:T.append(dew.tris(m)+n);V.append(m['v']+OFF);n+=len(m['v'])
    q=P['leaf'][1][1]
    for X_,R_,sc in far.sprig(SUN):T.append(dew.tris(q)+n);V.append((q['v']-q['v'].mean(0))@R_.T*sc+X_);n+=len(q['v'])
    V=np.concatenate(V);T=np.concatenate(T);tree=BVHTree.FromPolygons(V.tolist(),T.tolist());c=SP[:,:3]+OFF;R=SP[:,3];nn=SP[:,4:7];ca=SP[:,7];free=ca<-.9;look=unit(np.array([0,math.cos(WAY.PIT),-math.sin(WAY.PIT)]));print('beads',len(c))
    ever=np.zeros(len(c),bool)
    for d in DS:v=unit(-look*d-c);_,a,_,b=places(c,R,nn,ca,v,SUN,free);ever|=(a+b)>0
    ever&=(c@look<200);c,R,nn,ca,free=[x[ever] for x in(c,R,nn,ca,free)];lit=np.array([tree.ray_cast(Vector(q),Vector(SUN.tolist()),700)[0] is None for q in(c+R[:,None]*(nn*np.where(free,0,1)[:,None]*.6+SUN*1.1)).tolist()]);c,R,nn,ca,free=[x[lit] for x in(c,R,nn,ca,free)];print('may shine',len(ever),ever.sum(),'lit',lit.sum())
    vis=np.zeros((len(DS),len(c)),np.float32);X=np.array([1.,0,0]);U=np.cross(X,look);g=np.random.default_rng(2)
    for i,d in enumerate(DS):
        eye=-look*d;ap=np.interp(math.log(d),[math.log(160),math.log(600)],[2.2,11.])
        for j in range(5):
            a=j*2.4;r=ap*math.sqrt((j+.5)/5);L=eye+X*r*math.cos(a)+U*r*math.sin(a);v=unit(L-c);Q,a1,Q2,b1=places(c,R,nn,ca,v,SUN,free);Q=np.where((b1>a1)[:,None],Q2,Q);dd=np.linalg.norm(L-Q,axis=1);vis[i]+=np.array([tree.ray_cast(Vector(q),Vector(u),x)[0] is None for q,u,x in zip((Q+v*.012).tolist(),v.tolist(),(dd*.999).tolist())])/5
        print('from',round(d),'seen',vis[i].mean(),flush=True)
    k=vis.max(0)>0;np.savez(OUT+'sparks.npz',c=c[k],R=R[k],nn=nn[k],ca=ca[k],free=free[k],vis=vis[:,k],SUN=SUN);print('kept',k.sum())
_Z=None
def beads(I,c,T,scale=1.,shift=None):
    """adds the light of all beads to the picture I (linear light, the units of the flower scene)"""
    global _Z
    if _Z is None:
        if not os.path.exists(OUT+'sparks.npz'):return I
        z=np.load(OUT+'sparks.npz');n=len(z['c']);r=np.random.default_rng(6);_Z={k:z[k] for k in z.files};_Z['f']=r.uniform(.12,.5,(n,2));_Z['p']=r.uniform(0,6.28,(n,2));_Z['u']=r.random(n)
    Z=_Z;h,w=I.shape[:2];eye=eye_mm(c);d=c['d']*1000;v=unit(eye-Z['c']);Q,a,Q2,b=places(Z['c'],Z['R'],Z['nn'],Z['ca'],v,Z['SUN'],Z['free']);x=np.interp(math.log(np.clip(d,DS[0],DS[-1])),np.log(DS),np.arange(len(DS)));i=min(int(x),len(DS)-2);vis=Z['vis'][i]*(1-x+i)+Z['vis'][i+1]*(x-i)
    s=np.sin(T*6.283*Z['f'][:,0]+Z['p'][:,0])*.6+np.sin(T*6.283*Z['f'][:,1]*1.7+Z['p'][:,1])*.4;tw=np.exp(.62*s-.08)+2.2*(Z['u']>.93)*np.clip(s-.55,0,1)/.45                       # dew never quite holds still
    f=w/2/c['tan'];Rm=np.stack([-c['R'][0]*MI,c['R'][1]*MI,c['R'][2]*MI])
    import kit
    for q,S in((Q,a),(Q2,b)):
        k=S*vis>0;q=q[k];p=(q-eye)@Rm.T;z=p[:,2];X=w/2-p[:,0]/z*f;Y=h/2-p[:,1]/z*f;L=(S[k]*vis[k]*tw[k])[:,None]*E*(f*f/(z*z))[:,None]*scale;blur=c['ap']*1000*np.abs(1/(c['foc']*1000)-1/z)*f;ok=(X>-20)&(X<w+20)&(Y>-20)&(Y<h+20)&(z>1);X,Y,L,blur=X[ok],Y[ok],L[ok],blur[ok]
        if shift is not None:sx,sy=shift(X,Y);X=X+sx;Y=Y+sy
        kit.splat(I,X,Y,L,np.sqrt(.55**2+(blur*.5)**2))
    return I
GL=None
def rounds(I,c,far,drift=0):
    """the round lights: far wet leaves that catch the sun, as an open lens draws them. drawn into the picture behind the flower"""
    h,w=I.shape[:2];eye=eye_mm(c);f=w/2/c['tan'];Rm=np.stack([-c['R'][0]*MI,c['R'][1]*MI,c['R'][2]*MI])
    for q,r,col,k,g in far:   # e_: how soft the edge is
        p=(q-eye)@Rm.T;z=p[2];X=w/2-p[0]/z*f;Y=h/2-p[1]/z*f;b=c['ap']*1000*abs(1/(c['foc']*1000)-1/z)*f;m=max(1.2,b)
        if not(-m<X<w+m and -m<Y<h+m) or g<=0:continue
        L=np.array(col)*k*math.pi*r*r*f*f/z/z*g;x0,x1,y0,y1=max(0,int(X-m-2)),min(w,int(X+m+3)),max(0,int(Y-m-2)),min(h,int(Y+m+3))
        if x1<=x0 or y1<=y0:continue
        yy,xx=np.mgrid[y0:y1,x0:x1];dx=(xx+.5-X)/m;dy=(yy+.5-Y)/m;q_=np.hypot(dx,dy);cx=(X-w/2)/(w/2)*.62;cy=(Y-h/2)/(w/2)*.62;e_=1/max(1.2,2*r/z*f);D=np.clip((1-q_)*m*e_+.5,0,1)*(.86+.42*np.minimum(q_,1)**6)*np.clip((1.17-np.hypot(dx+cx,dy+cy))*m*.8+.5,0,1);I[y0:y1,x0:x1]+=(D/(math.pi*m*m)*1.0)[...,None]*L
    return I
if __name__=='__main__':prepare()
