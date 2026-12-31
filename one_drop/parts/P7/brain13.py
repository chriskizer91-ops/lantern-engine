"""the nerve cells of still 13 for a moving camera, and for the time when they are still threads of the web.
   python3 brain13.py prep [thin]     once, through heavy.py (3 GB): paints every cell as scenes/brain/shot.py does and writes down where the middle line of its branch is → data/parts/P7/brain.npz
   B=Brain(scale); B.light(Lb, …) → linear light with the still's exposure already in it, and how much of what lies behind shines through"""
import os,sys,math,time,numpy as np,ctypes as C
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[HERE,ONE];CACHE=ONE+'/data/parts/P7';FILE=CACHE+'/brain.npz'
LOOK=dict(exposure=0.,contrast=1.45,colour=1.05,bloom=.08,vignette=.1);GAIN=2**.95
from numba import njit,prange
def prep(thin):
    argv=sys.argv;sys.argv=['shot.py','1','p7',f'thin={thin}'];sys.path.insert(0,ONE+'/scenes/brain');src=open(ONE+'/scenes/brain/shot.py').read();a,b=src.index('from prep import *'),src.index("\nc=get(MAIN);Z=[paint(");G={};exec(src[a:b],G);sys.argv=argv;g=lambda k:G[k]
    np_=np;MAIN,paint,get,pulse,opt,swc,cKDTree,say,D=[G[k] for k in('MAIN','paint','get','pulse','opt','swc','cKDTree','say','D')];warm=G['warm'];CAM=G['CAM'];ZF=G['ZF'];AIM=G['AIM'];HUB=G['HUB'];size=G['size'];Z=[];PU=[]
    def along(S,src):
        """distance along the branches from node src"""
        par=S[:,4].astype(int);n=len(S);el=np.where(par>=0,np.linalg.norm(S[:,:3]-S[np.maximum(par,0),:3],axis=1),0.);import scipy.sparse as sp;from scipy.sparse.csgraph import dijkstra;k=par>=0;M=sp.coo_matrix((np.maximum(el[k],1e-4),(np.where(k)[0],par[k])),shape=(n,n)).tocsr();return dijkstra(M,directed=False,indices=src)
    def mid(P,b):
        """nearest point on the middle line of cell b, and the node beside it"""
        S=swc(b);X=G['line'](b)[0].astype(np.float32);par=S[:,4].astype(int);j=cKDTree(X).query(P,workers=2)[1];best=X[j].copy();bd=((P-best)**2).sum(1);n=len(X)
        ch=np.full(n,-1);ch[par[par>=0]]=np.where(par>=0)[0];tg=X[np.where(par>=0,par,ch)]-X;tg=tg[j].copy()
        for q in(par[j],ch[j]):
            k=q>=0;a=X[j[k]];d=X[q[k]]-a;t=np.clip(((P[k]-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);y=a+t[:,None]*d;e=((P[k]-y)**2).sum(1);u=e<bd[k];w=np.where(k)[0][u];best[w]=y[u];bd[w]=e[u];tg[w]=d[u]
        tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;best+=tg*(np.random.default_rng(b).uniform(-.6,.6,len(P))*np.minimum(np.sqrt(bd),3.))[:,None].astype(np.float32)      # spread along the branch, so that a thin branch is an unbroken line
        return best,j
    def add(z,c,grp,A,s,bead=None,w=None):
        """z painted (without signals), A middle line, s order in which it lights up"""
        n=len(z['P']);z=dict(z);z['o']=(z['P']-A).astype(np.float32);z['P']=A.astype(np.float32);z['grp']=np.full(n,grp,np.uint8);z['s']=np.broadcast_to(np.asarray(s,np.float32),n).copy();z['bead']=np.zeros(n,np.uint8) if bead is None else (np.clip(bead,0,1)*255).astype(np.uint8);z['w']=np.zeros(n,np.uint8) if w is None else (np.clip(w,0,1)*255).astype(np.uint8);Z.append(z)
    def pulses(b,n,size_,seed,rr=(.12,.9),amp=1.):
        """where shot.py puts the passing signals of cell b"""
        S0=swc(b);x,y,z=CAM.see(S0[:,:3]);m=np.where((np.abs(z-ZF)<9)&(x>40)&(x<1920-40)&(y>30)&(y<804-30)&(S0[:,3]>rr[0])&(S0[:,3]<rr[1])&(np.hypot(x-960,y-402)>230))[0]
        if not len(m) or not n:return
        for i,s in zip(np.random.default_rng(seed+b).choice(m,n),np.random.default_rng(b).uniform(*size_,n)):PU.append((b,int(i),s,amp))
    S0=swc(MAIN);hub=584;L=along(S0,hub);c=get(MAIN);A,j=mid(c['P'],MAIN);add(paint(c,1.25,.14,.72,warm(c['P']),cyt=.03,shade=.5,skin=1.2),c,0,A,L[j]);pulses(MAIN,2,(1.5,2.5),1);say('main')
    for b,k,h0,h1 in [(11134,.36,0,.44),(11009,.7,.03,.42),(13842,.6,.02,.40),(35663,.6,.03,.4),(46077,.6,.02,.42),(24867,.6,.02,.42)]:
        c=get(b);bd=np.clip((c['r']-.32)/.45,0,1);A,j=mid(c['P'],b);S=swc(b);x,y,z=CAM.see(S[:,:3].astype(float));src=int(np.argmin(np.hypot(x-960,y-402)+4*np.abs(z-ZF)+200*(S[:,3]<.6)));L=along(S,src)
        add(paint(c,k,h0+(0 if b==11134 else .28*{11009:.62,24867:.5}.get(b,1.)*bd*bd*(3-2*bd)),h1),c,1 if b==11134 else 2,A,L[j]);pulses(b,2,(1.2,2.6),1)
        if b==11134:pulses(b,2,(3.,4.5),4,(1.1,4.),.55)
    for b,k in [(10016,.2),(10729,.22),(17605,.22),(12521,.18)]:c=get(b);A,j=mid(c['P'],b);add(paint(c,k,-.05,.5),c,3,A,np.random.default_rng(b).random())
    far_right=lambda c:(lambda ax:(ax*ax*(3-2*ax)).astype(np.float32))(np.clip((CAM.see(c['P'])[0]-1290)/260,0,1))
    for i,b in enumerate(G['AXON']):c=get(b);ax=far_right(c);m=ax>0;c={q:v[m] for q,v in c.items()};z=paint(c,.75*(1.3,.8,1.,.6,.9,.7,.8)[i]*ax[m],-.05,(.6,.4,.5,.62,.45,.5,.4)[i]);z['r']=z['r']*ax[m];add(z,c,4,c['P']-c['N']/127.*np.minimum(c['r'],3)[:,None],0.)
    say('arms');rs=np.random.default_rng(8);som=np.load(D+'/somas.npy');BIGS=(537004,10112,11551,10403,10284,16606,15422);SO=[]
    for b,x,y,dz in som:
        b=int(b);c=get(b)
        if not len(c['P']) or (b not in BIGS and rs.random()>.5):continue
        k=float(np.exp(rs.normal(-.1,.6)))*(1.3 if dz>40 else 0. if dz<-16 else .42);l=np.linalg.norm(c['P']-G['SL'][b],axis=1)
        if b in BIGS:ax=far_right(c);m=(l<16)|(ax>0);c={q:v[m] for q,v in c.items()};l=l[m];k=k*np.clip((16-l)/8,0,1)+.75*ax[m]
        fade=np.maximum(np.clip((16-l)/8,0,1),ax[m]) if b in BIGS else 1.;hs=float(rs.normal(.30,.055))*float(np.interp(dz,[-14,-13,12,60,150],[.55,1,1,.8,.6]));z=paint(c,k*.33,.1,.3,ball=(hs*np.exp(-(np.maximum(l-2.2,0)/2.2)**2)).astype(np.float32));z['r']=(z['r']*fade).astype(np.float32)
        near=np.clip((9-l)/4,0,1)[:,None];A=G['SL'][b]*near+(c['P']-c['N']/127.*np.minimum(c['r'],3)[:,None])*(1-near);add(z,c,5 if b not in BIGS else 6,A,np.where(l<16,np.random.default_rng(b).random(),2.),bead=near[:,0]);SO.append((*G['SL'][b],float(np.median(z['emi'][l<4])) if (l<4).any() else 0,np.random.default_rng(b).random()))
    c=G['load']('crowd');n=len(c['ids']);rg=np.random.default_rng(4);B=np.exp(rg.normal(-.2,.9,n))*(rg.random(n)<.6)*.06;w=c['den']/255.*np.clip(c['tr']/128.-.3,0,1);h=size(c['r']);e0=B[c['cell']]*(.12+.88*c['tr']/255.)*(.2+h)*np.interp(c['z']-ZF,[-60,-12,10,60,200,400],[.3,1,1,.8,.6,.5])*(1+2.*np.clip(1-(c['r']-.1)/.3,0,1));bt=c['bt']/255.;e0=e0*(1+2.5*bt)*np.minimum(1,.45/np.maximum(c['r'],.1))
    u=CAM.see(c['P'])[0]*(1920/CAM.f)*ZF/1920;e0=e0*(1+3.*np.clip((960/CAM.f*ZF-70-u)/14,0,1));e0=e0*(1-np.exp(-1.2*np.minimum(c['r'],.5)))/(1-np.exp(-1.2*np.minimum(c['r'],.16)));m=e0>0
    # signals: brightness was (1+8w) and heat +.5w. kept apart, so that they can arrive last
    U=np.random.default_rng(12).random(n)[c['cell']];add(dict(P=c['P'][m],N=c['N'][m],a=c['a'][m],r=np.minimum(c['r'],.16)[m],heat=(np.clip(.05+.3*h+.26*bt,0,1)*255).astype(np.uint8)[m],emi=e0[m].astype(np.float32)),None,7,(c['P']-c['N']/127.*c['r'][:,None])[m],U[m],bead=bt[m],w=w[m]);say('crowd',m.sum()/1e6);del c
    K=('P','o','N','a','r','heat','emi','grp','s','bead','w');S={k:np.concatenate([z[k] for z in Z]) for k in K};del Z;T=dict(S,P=S['P']+S['o']);say('patches',len(S['P'])/1e6);g_,o_,st_=G['shine'](T,G['PAL']);say('light grid');S['o']=S['o'].astype(np.float16)
    lines={f'swc{b}':swc(b) for b in {p[0] for p in PU}};np.savez(FILE,**S,pal=G['PAL'],grid=g_.astype(np.float32),go=np.asarray(o_),gs=st_,R=CAM.R,AIM=AIM,HUB=HUB,f=CAM.f,AP=G['AP'],PU=np.array(PU),SO=np.array(SO),main=MAIN,**lines);import resource;say('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,'file',os.path.getsize(FILE)/1e6)
class _Cam(C.Structure):_fields_=[('R',C.c_float*9),('eye',C.c_float*3)]+[(k,C.c_float) for k in 'f W H zf ap z0 z1 mu rim body lit spec gloss fres veil deep occ bmax floor'.split()]+[('key',C.c_float*3),('kc',C.c_float*3)]+[(k,C.c_float) for k in('kspec','kgloss','kdif')]
class _Grid(C.Structure):_fields_=[(k,C.c_int) for k in('nx','ny','nz')]+[('o',C.c_float*3),('h',C.c_float),('g',C.c_void_p)]
_p=lambda a:None if a is None else a.ctypes.data_as(C.c_void_p)
@njit(cache=True,parallel=True)
def _now(A,o,a,r,emi,heat,w,k,g,sig,P2,a2,r2,e2,h2):
    """every patch at this moment: k how thick its branch is (share of the full), g how much light it has"""
    for i in prange(len(a)):
        q=k[i]
        for c in range(3):P2[i,c]=A[i,c]+q*o[i,c]
        a2[i]=a[i]*q*q;r2[i]=r[i]*max(q,.45);v=w[i]/255.*sig;e2[i]=emi[i]*g[i]*(1+8.*v);h2[i]=min(255,int(heat[i]+127*v))
class Brain:
    def __init__(s,scale=.5,file=FILE):
        z=np.load(file);th=int(os.environ.get('BRAIN_THIN','1'));s.t={k:(z[k][::th] if k in('P','o','N','a','r','heat','emi','grp','s','bead','w') and th>1 else z[k]) for k in z};s.t['a']=s.t['a']*np.float32(th);s.t={k:np.ascontiguousarray(v) if np.ndim(v) else v for k,v in s.t.items()};s.S=scale;s.w,s.h=round(1920*scale),round(804*scale);t=s.t;n=len(t['a']);t['o']=t['o'].astype(np.float32);s.lib=C.CDLL(HERE+'/liblens7.so');s.lib.render.restype=C.c_long;s.b=[np.empty((n,3),np.float32),np.empty(n,np.float32),np.empty(n,np.float32),np.empty(n,np.float32),np.empty(n,np.uint8)];s.one=np.ones(n,np.float32);s.n=n;s.gh=None
    def light(s,Lb,k=None,g=None,open_=1.,signals=1.,warp=None,extra=None,shine=1.):
        """Lb: camera to the middle, micrometres (220 = still). k, g per patch. open_: how far the lens is open (0 everything sharp). warp: displacements in 1920-pixels every 16 px. extra(b): last changes to the arrays. shine: how much the bright branches already light up their neighbours"""
        t=s.t;S=s.S;P,a,r,e,h=s.b;_now(t['P'],t['o'],t['a'],t['r'],t['emi'],t['heat'],t['w'],s.one if k is None else k,s.one if g is None else g,signals,P,a,r,e,h)
        if extra is not None:extra(P,e,h)
        R=t['R'].astype(float);eye=t['AIM']-R[2]*Lb;ap=float(t['AP'])*Lb/220*open_;far=580.;Q=dict(mu=.6,rim=.35,body=1.,lit=.5,spec=.35,gloss=50,fres=.6,veil=.25,deep=22.,occ=.45,bmax=130*S,floor=.05);key=np.array([-.55,.6,.35]);key/=np.linalg.norm(key);key=(key*np.array([1,1,-1]))@R
        cam=_Cam((C.c_float*9)(*R.ravel()),(C.c_float*3)(*eye),float(t['f'])*S,s.w,s.h,Lb,ap*S,4,far,*[Q[q] for q in 'mu rim body lit spec gloss fres veil deep occ bmax floor'.split()],(C.c_float*3)(*key),(C.c_float*3)(.62,.42,.80),.05,60,.05);G=np.ascontiguousarray(t['grid']*np.float32(shine),np.float32);gr=_Grid(*G.shape[:3],(C.c_float*3)(*t['go']),float(t['gs']),G.ctypes.data)
        s.lib.ghost(_p(s.gh))
        if warp is None:s.lib.bend(None,0,0,C.c_float(16))
        else:W=np.ascontiguousarray(warp*S,np.float32);s.lib.bend(_p(W),W.shape[1],W.shape[0],C.c_float(16*S))
        out=np.zeros((s.h,s.w,3),np.float32);al=np.ones((s.h,s.w),np.float32);E=[4,Lb-3,Lb+3,Lb+14,far]
        for z0,z1 in list(zip(E[:-1],E[1:]))[::-1]:cam.z0,cam.z1=z0,z1;o=np.zeros_like(out);q=np.ones_like(al);s.lib.render(C.byref(cam),C.byref(gr),C.c_long(s.n),_p(P),_p(t['N']),_p(a),_p(r),_p(h),_p(e),_p(t['pal']),_p(o),_p(q),None);out=out*q[...,None]+o;al*=q
        return out*np.float32(GAIN),al
if __name__=='__main__':
    if sys.argv[1]=='prep':prep(int((sys.argv+['2'])[2]))
    else:
        import film,cv2;t=time.time();B=Brain(float(sys.argv[2]));print('load',time.time()-t,B.n/1e6);P='/tmp/claude-0/s/325160146313/scratchpad/P7/'
        for name,q in(('13',dict()),('sharp',dict(open_=0.)),('thin',dict(open_=0.,k=np.full(B.n,.2,np.float32)))):t=time.time();c=time.process_time();I,al=B.light(220.,**q);print(name,round(time.time()-t,2),'cpu',round(time.process_time()-c,2));o=film.look(I,**LOOK);cv2.imwrite(P+f'b_{name}.png',o[...,::-1])
        o=cv2.imread(P+'b_13.png');o=cv2.resize(o,(960,402),interpolation=cv2.INTER_AREA);q=film.still('13_brain_cells');print('mean',o.reshape(-1,3).mean(0),q.reshape(-1,3).mean(0),'difference',np.abs(o.astype(float)-q).mean());cv2.imwrite(P+'b_cmp.png',np.vstack([o,q]))
        import resource;print('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
