"""living plants. the ferns, grasses, foxgloves, heather ... of a wood near one place move: a breathing wind, gusts that run through them as a wave, a rustle where something small hides,
   tips that part and swing back where somebody runs unseen, stems that make room for a head. and they can stop dead: the wood holds its breath.

   s=Sway(w,(x,z),radius,clumps=[clump('fern',(x,z),4,seed)],clear=[(x,z,r)])      once per shot (about 1 s; the wood itself is not built again and its light stays as it is)
   show(w,T,him,far=[s.mesh(T,wind=.5,shakes=[(x,z,.25,1.,t0)],push=[(place,radius)],stop=None)])      each picture, before the picture is painted

   How it is done: the plants are not copied. Their faces are taken out of the fixed wood's search tree and put into a small one of their own, and their corners are moved where they are, in the
   painter's memory. So they keep the stuff they are made of, their bounced light, their shadows, and with no wind the picture is the same to the last bit. mesh() therefore gives an EMPTY (v,f): it
   has already moved the wood. A picture that never asks for mesh() gets every plant back in its old place (w.mood(), the first thing film.picture does, sees to that)."""
import math,ctypes as ct,numpy as np
import pit,pine as PN
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A=np.array;D=pit.D;f4=np.float32
def ss(a,b,x):k=np.clip((x-a)/(b-a),0.,1.);return k*k*(3-2*k)
NONE=lambda:(np.zeros((0,12),f4),np.zeros((0,3),np.uint32))
#            how far the tips give way, how fast it swings back and forth (per second), how long it goes on swinging (seconds), how much its leaves tremble
KIND=dict(fern=(1.0,1.9,.50,1.),bracken=(.85,1.8,.50,1.),shield=(.9,2.8,.40,.8),grass=(1.25,2.3,.45,.6),rush=(1.05,2.2,.45,.5),tuft=(1.2,3.0,.32,.5),foxglove=(.42,1.15,.80,.8),rosette=(.22,2.4,.35,.5),
          heather=(.55,2.4,.42,.5),berry=(.55,2.2,.45,1.),bramble=(.42,1.6,.55,1.),sapling=(.20,1.25,.65,.0),seedling=(.55,2.6,.42,.0),sorrel=(.8,3.0,.36,.8),strawberry=(.7,3.0,.36,.8),violet=(.7,3.0,.36,.8),
          wintergreen=(.45,3.0,.34,.5),club=(.35,3.0,.32,.0),watercress=(.8,2.4,.42,.9),sprout=(.7,3.4,.32,.6))
RIDERS=('dew','ant','beetle','fly','damselfly','snail','woodlouse','seed')          # small things that may sit on a leaf: they go with it
K=9                                                                                 # joints in every stem
# ================================================================ the painter's memory
_sig=lambda n,r,*a:(lambda f:(setattr(f,'restype',r),setattr(f,'argtypes',a),f)[2])(getattr(D,n))
_vp,_ui,_sz,_i=ct.c_void_p,ct.c_uint,ct.c_size_t,ct.c_int
_geo=_sig('rtcGetGeometry',_vp,_vp,_ui);_buf=_sig('rtcSetSharedGeometryBuffer',None,_vp,_i,_ui,_i,_vp,_sz,_sz,_sz);_cg=_sig('rtcCommitGeometry',None,_vp);_cs=_sig('rtcCommitScene',None,_vp);_ns=_sig('rtcNewScene',_vp,_vp);_ng=_sig('rtcNewGeometry',_vp,_vp,_i);_qs=_sig('rtcSetSceneBuildQuality',None,_vp,_i);_qg=_sig('rtcSetGeometryBuildQuality',None,_vp,_i);_ud=_sig('rtcSetGeometryUserData',None,_vp,_vp);_at=_sig('rtcAttachGeometryByID',None,_vp,_vp,_ui);_de=_sig('rtcDetachGeometry',None,_vp,_ui);_re=_sig('rtcReleaseGeometry',None,_vp);_in=_sig('rtcSetGeometryInstancedScene',None,_vp,_vp);_tr=_sig('rtcSetGeometryTransform',None,_vp,_ui,_i,_vp);_up=_sig('rtcUpdateGeometryBuffer',None,_vp,_i,_ui);_err=_sig('rtcGetDeviceError',_i,_vp);_rs=_sig('rtcReleaseScene',None,_vp)
OUT=np.uint32(0xffffffff)
class _Stage:
    """one wood's arrays as the painter holds them (wood.cpp, struct World), and the two search trees: what stands and what moves"""
    WHERE=dict(P=(3,f4,3,'v'),N=(6,f4,3,'v'),C=(9,f4,3,'v'),U=(12,f4,2,'v'),Ed=(15,f4,9,'v'),F=(21,np.uint32,3,'f'),fm=(24,np.uint16,1,'f'),fuv=(30,f4,1,'f'),tc=(312,np.uint8,1,'f'))
    @staticmethod
    def of(w):
        if not hasattr(w,'_stage'):w._stage=_Stage(w)
        return w._stage
    def __init__(s,w):
        s.w=w;s.at=w.w.value;q=s.q=(ct.c_uint64*340).from_address(s.at);s.nv,s.nf,s.ns=int(q[33]),int(q[34]),int(q[35]);ok=s.nv>=len(w.raw[0]) and s.nf==w.count
        for n,(k,t,m,by) in s.WHERE.items():ok=ok and q[k+1]-q[k]==((s.nv if by=='v' else s.nf)*m+(4 if n=='P' else 0))*np.dtype(t).itemsize          # if wood.cpp's World ever changes, say so here instead of writing somewhere else
        assert ok,'sway.py: the painter keeps its arrays in another order than it used to (struct World in wood.cpp)'
        s.dev,s.top,s.stat=q[0],q[1],q[2];s.mv=s.mf=0;s.keep={};s.owner=None;s.want=False;s.scene=s.inst=None;s.views();mood,commit=w.mood,w.commit
        def mood_(*a,**k):s.want=True;return mood(*a,**k)          # a new picture begins: the plants go home, unless somebody moves them
        def commit_():
            if s.want and s.owner is not None:s.owner.home()
            s.want=False;return commit()
        w.mood,w.commit=mood_,commit_
        s.root=np.full((s.nf,2),1e9,f4);big=('giant','pine','snag','boulder','brook','bridge','stump','mound','lean','poolstone','perch','ground');r=A([(p['x'],p['z']) if 'x' in p and not any(b in p['piece'] for b in big) else (1e9,1e9) for p in w.pieces],f4);s.root=r[w.facepiece]          # as in pit.ready: what stands on a hole goes with it
    def views(s):
        for n,(k,t,m,by) in s.WHERE.items():
            c=(s.nv+s.mv if by=='v' else s.nf+s.mf)*m;v=np.frombuffer((ct.c_char*(c*np.dtype(t).itemsize)).from_address(s.q[k]),t);setattr(s,n,v.reshape(-1,m) if m>1 else v)
    def grow(s,v,f):
        """room for v more corners and f more faces at the end of every array (the sizes the painter itself goes by stay as they were)"""
        if s.owner is not None:s.owner.lay(s.owner.rest,s.owner.nrest);s.owner.still=True;s.owner=None
        for n,(k,t,m,by) in s.WHERE.items():
            old=getattr(s,n);z=np.dtype(t).itemsize;new=np.zeros((len(old)+(v if by=='v' else f))*m+16,t);new[:old.size]=old.ravel();size=s.q[k+1]-s.q[k];s.q[k]=new.ctypes.data;s.q[k+1]=s.q[k+2]=new.ctypes.data+size;s.keep[n]=new
        a,b=s.nv+s.mv,s.nf+s.mf;s.mv+=v;s.mf+=f;s.root=np.concatenate([s.root,np.full((f,2),1e9,f4)]);s.views();return a,b
    def put(s,o):
        """this one's plants move from now on, everybody else's stand. o.moving, o.gone: numbers of faces"""
        if s.owner is o:return
        if s.owner is not None:s.owner.lay(s.owner.rest,s.owner.nrest);s.owner.still=True
        fix=np.array(s.F[:s.nf],np.uint32);fix[o.moving[o.moving<s.nf]]=OUT;fix[o.gone]=OUT;go=np.full((s.nf+s.mf,3),OUT,np.uint32);go[o.moving]=s.F[o.moving]
        for g,(a,b) in enumerate(((0,s.ns),(s.ns,s.nf))):G=_geo(s.stat,g);_buf(G,0,0,0x5003,fix.ctypes.data,a*12,12,b-a);_cg(G)
        _cs(s.stat);S=_ns(s.dev);_qs(S,1);n=s.nf+s.mf
        for g,(a,b) in enumerate(((0,n if s.mf else s.ns),(s.ns,s.nf))):G=_ng(s.dev,0);_buf(G,1,0,0x9003,s.P.ctypes.data,0,12,s.nv+s.mv);_buf(G,0,0,0x5003,go.ctypes.data,a*12,12,b-a);_ud(G,s.at);_qg(G,1);_cg(G);_at(S,G,g);_re(G)          # planted faces lie behind the last fixed one and belong to the first group: solid
        s.q[2]=S;D.pit_ready(s.w.w,n,np.ascontiguousarray(s.root,f4).ctypes.data_as(_vp));s.q[2]=s.stat          # the same question at every hit as in the fixed wood: holes, gaps in the leaves, blocks
        I=_ng(s.dev,121);_in(I,S);M=(ct.c_float*12)(1,0,0,0,0,1,0,0,0,0,1,0);_tr(I,0,0x9134,M);_cg(I)
        if s.scene is not None:_de(s.top,1)
        _at(s.top,I,1);old=s.scene,s.inst;s.scene,s.inst,s.idx,s.owner=S,I,(fix,go),o
        if old[0] is not None:_re(old[1]);_rs(old[0])
        assert _err(s.dev)==0
    def moved(s):
        for g in(0,1):G=_geo(s.scene,g);_up(G,1,0);_cg(G)
        _cs(s.scene);_cg(s.inst)
# ================================================================ plants, taken apart into stems and leaves
def _pieces(st,w,I0,pc0,ids):
    """for the plants called ids: number of each corner in the painter's arrays, which plant, its faces, and what the page wrote beside each corner (how far along its stem or leaf)"""
    P,N,C,U,R=w.raw;o=np.argsort(w.facepiece,kind='stable');a=np.searchsorted(w.facepiece[o],np.arange(len(w.pieces)+1));V,Fa,W,L,b=[],[],[],[],0;o0=np.argsort(pc0,kind='stable');a0=np.searchsorted(pc0[o0],np.arange(len(w.pieces)+1))
    for j,i in enumerate(ids):
        f=o[a[i]:a[i+1]];q=I0[o0[a0[i]:a0[i+1]]]                       # the same faces in the same order, before and after the loader doubled a few corners
        g=st.F[f];lo,hi=int(g.min()),int(g.max())+1;src=np.zeros(hi-lo,np.int64);src[(g-lo).ravel()]=q.ravel();used=np.zeros(hi-lo,bool);used[(g-lo).ravel()]=True;k=np.cumsum(used)-1;V.append(np.flatnonzero(used)+lo);W.append(src[used]);Fa.append((f,k[g-lo]+b));L.append(np.full(used.sum(),j));b+=int(used.sum())
    return np.concatenate(V),np.concatenate(W),np.concatenate(L),np.concatenate([f for f,_ in Fa]),np.concatenate([g for _,g in Fa])
class _Body:
    """where every corner hangs. joints: K per stem, then one for each leaf. a corner lies between two joints (i0,i1,u) and keeps its place beside the stem while the stem bends"""
    def __init__(s,P,t,role,src,plant,tri,kinds,roots,scale):
        """P corners · t how far along (0..1) · role 1: a needle · src corner's number before doubling · tri faces · roots (plants,3)"""
        n=int(src.max())+1;first=np.full(n,-1);first[src[::-1]]=np.arange(len(src))[::-1];u=np.flatnonzero(first>=0);small=np.full(n,-1);small[u]=np.arange(len(u));one=small[src]          # corners that were doubled count once
        p,tt,pl=P[first[u]].astype(float),t[first[u]].astype(float),plant[first[u]];e=one[tri];m=len(u);nc,lab=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(m,m)),False);fst=np.full(nc,m);np.minimum.at(fst,lab,np.arange(m));o=np.argsort(fst);rk=np.empty(nc,int);rk[o]=np.arange(nc);lab=rk[lab];fst=fst[o]          # parts, in the order the page made them: a stem always before what grows on it
        cp=pl[fst];key=lab*20001+np.round(np.clip(tt,-1,1.01)*9000).astype(int)+9000;uk,row=np.unique(key,return_inverse=True);nr=len(uk);cnt=np.bincount(row,minlength=nr);mid=np.stack([np.bincount(row,p[:,k],nr) for k in range(3)],1)/cnt[:,None];rc=uk//20001;ra=np.searchsorted(rc,np.arange(nc));rb=np.searchsorted(rc,np.arange(nc),'right')
        step=np.r_[0,np.linalg.norm(np.diff(mid,axis=0),axis=1)];step[ra]=0;run=np.cumsum(step);arc=run-run[ra][rc];length=arc[rb-1];rows=rb-ra;cen=np.stack([np.bincount(lab,p[:,k],nc) for k in range(3)],1)/np.bincount(lab,minlength=nc)[:,None]
        ball=tt[fst]>.99;reach=np.zeros(nc);np.maximum.at(reach,lab,np.linalg.norm(p-p[fst][lab],axis=1));lng=(rows>1)&~ball;stem=lng&(cnt[ra]>1)&(cnt[rb-1]>1);spike=lng&(rows==2)&(cnt[ra]>1)&(cnt[rb-1]==1)          # a stem has a ring at both ends, a leaf ends in a point
        base=np.where(lng[:,None],mid[ra],cen)
        low=base[:,1]-roots[cp,1]<.075*scale[cp]
        # what each part grows on: the nearest stem that was there before it (small unpointed things: the nearest thing of any sort)
        par=np.full(nc,-1);pos=np.zeros(nc);so=np.argsort(pl[fst],kind='stable')
        den=[];di=np.flatnonzero(stem|lng)                              # places all along the middle of every stem and leaf, 4 mm apart
        for c in di:
            a,b=ra[c],rb[c];l=arc[a:b];k=max(int(length[c]/.004),1)+1;q=np.linspace(0,l[-1],k);den.append((np.full(k,c),q,np.stack([np.interp(q,l,mid[a:b,j]) for j in range(3)],1)))
        dc=np.concatenate([d[0] for d in den]);dq=np.concatenate([d[1] for d in den]);dp=np.concatenate([d[2] for d in den]);s.high=np.zeros(len(roots))
        for g in range(len(roots)):
            C=np.flatnonzero(cp==g);y=p[pl==g,1];s.high[g]=y.max()-roots[g,1];z=dc[(m0:=cp[dc]==g)];zq,zp=dq[m0],dp[m0];good=stem[z]|(spike[z]&(zq>.6*length[z]))
            for some,cand in((C[lng[C]],good),(C[~lng[C]],None)):
                if not len(some):continue
                if cand is not None:cc,cq,cx=z[cand],zq[cand],zp[cand]
                else:v=np.flatnonzero(pl==g);cc,cq,cx=np.r_[z,lab[v]],np.r_[zq,arc[row[v]]],np.concatenate([zp,p[v]])
                if not len(cc):continue
                kk=min(40,len(cc));d,i=cKDTree(cx).query(base[some],kk);d,i=d.reshape(len(some),-1),i.reshape(len(some),-1);bad=cc[i]>=some[:,None];d=np.where(bad,9.,d);j=d.argmin(1);h=np.arange(len(some));fine=(d[h,j]<.022*scale[g])|((d[h,j]<9)&~low[some]);par[some[fine]]=cc[i[h,j]][fine];pos[some[fine]]=cq[i[h,j]][fine]
        needle=role[first[u]][fst]==1
        chain=np.zeros(nc,bool);lev=np.zeros(nc,int);home=np.arange(nc);where=np.zeros(nc)          # home: the stem or leaf it hangs together with; where: at which length of the parent stem
        for c in range(nc):                                            # (parents come first, so one pass is enough)
            q=par[c]
            if q>=0 and par[q]<0 and low[c] and lng[c] and (pos[c]<.008 or base[c,1]-roots[cp[c],1]<.012*scale[cp[c]]):q=par[c]=-1          # it comes out of the earth beside another one
            if q<0:
                chain[c]=length[c]>.030 and lng[c] and not needle[c]
                if not chain[c]:where[c]=-1
            elif chain[q]:
                chain[c]=((stem[c] and length[c]>.055) or (lng[c] and length[c]>.085)) and not needle[c];lev[c]=lev[q]+1;where[c]=pos[c]
                if chain[c] and lev[c]>3:chain[c]=False
            else:home[c]=home[q]
        # the joints
        ci=np.flatnonzero(chain);s.nc=len(ci);num=np.full(nc,-1);num[ci]=np.arange(s.nc);X=np.zeros((s.nc,K,3))
        for j,c in enumerate(ci):
            a,b=ra[c],rb[c];q=np.linspace(0,length[c],K)
            for k in range(3):X[j,:,k]=np.interp(q,arc[a:b],mid[a:b,k])
        gi=np.flatnonzero(~chain&(home==np.arange(nc)));s.ng=len(gi);num[gi]=np.arange(s.ng);s.X=X.astype(f4);s.L=np.maximum(length[ci],1e-4).astype(f4);s.lev=lev[ci];pc_=par[ci];s.par=np.where(pc_>=0,num[pc_],-1);s.ps=np.where(pc_>=0,where[ci]/np.maximum(length[np.maximum(pc_,0)],1e-4),0).clip(0,1).astype(f4);s.plant=cp[ci];s.kind=kinds[s.plant]
        gp=par[gi];s.gb=base[gi].astype(f4);s.gp=np.where(gp>=0,num[np.maximum(gp,0)],-1);s.gs=np.where(gp>=0,where[gi]/np.maximum(length[np.maximum(gp,0)],1e-4),0).clip(0,1).astype(f4);s.gplant=cp[gi]
        # how long and which way each leaf (with everything on it) points
        hc=home[lab];isg=~chain[hc];vg=num[hc[isg]];r=p[isg]-s.gb[vg];s.gl=np.zeros(s.ng);np.maximum.at(s.gl,vg,np.linalg.norm(r,axis=1));s.gd=np.stack([np.bincount(vg,r[:,k],s.ng) for k in range(3)],1);s.gd/=np.linalg.norm(s.gd,axis=1,keepdims=True)+1e-9;s.gw=np.zeros(s.ng);np.maximum.at(s.gw,vg,np.linalg.norm(r-(r*s.gd[vg]).sum(1)[:,None]*s.gd[vg],axis=1));s.gw=np.minimum(s.gw*.75,.05).astype(f4);s.gl,s.gd=s.gl.astype(f4),s.gd.astype(f4);nl=np.zeros(max(s.nc,1));ok=s.gp>=0;np.maximum.at(nl,s.gp[ok],s.gl[ok]);s.wide=(nl*.55).astype(f4)
        # every corner's place between two joints
        c1=chain[lab];k=np.clip(arc[row]/np.maximum(length[lab],1e-9),0,1)*(K-1);i=np.minimum(k.astype(int),K-2);i0=np.where(c1,num[lab]*K+i,s.nc*K+num[hc]);i1=np.where(c1,i0+1,i0);uu=np.where(c1,k-i,0.);back=one;s.i0,s.i1,s.u=i0[back].astype(np.int32),i1[back].astype(np.int32),uu[back].astype(f4)[:,None];J=np.concatenate([s.X.reshape(-1,3),s.gb]);s.r=(P-(J[s.i0]*(1-s.u)+J[s.i1]*s.u)).astype(f4)
        d=X[:,-1]-X[:,0];s.d=(d/(np.linalg.norm(d,axis=1,keepdims=True)+1e-9)).astype(f4);s.parts=(nc,int(stem.sum()))
    def join(s,o):
        """two gardens become one"""
        a,b,n=s.nc,s.ng,len(s.high);fix=lambda i:np.where(i<o.nc*K,i+a*K,i-o.nc*K+(a+o.nc)*K+b).astype(np.int32);mine=lambda i:np.where(i<a*K,i,i+o.nc*K).astype(np.int32);s.i0,s.i1=np.r_[mine(s.i0),fix(o.i0)],np.r_[mine(s.i1),fix(o.i1)]
        for k in('u','r','X','L','lev','ps','kind','gb','gs','gl','gd','gw','wide','d','high'):setattr(s,k,np.concatenate([getattr(s,k),getattr(o,k)]))
        for k,m in(('par',a),('gp',a),('plant',n),('gplant',n)):q=getattr(o,k);setattr(s,k,np.concatenate([getattr(s,k),np.where(q>=0,q+m,-1)]))
        s.nc+=o.nc;s.ng+=o.ng;return s
def _turn(w,v):
    """v turned about w, by as much as w is long"""
    x,y,z=w[...,0],w[...,1],w[...,2];q=x*x+y*y+z*z;h=np.sqrt(q)+1e-9;a=np.sin(h)/h;b=(1-np.cos(h))/(q+1e-12);X,Y,Z=v[...,0],v[...,1],v[...,2];cx,cy,cz=y*Z-z*Y,z*X-x*Z,x*Y-y*X;o=np.empty(np.broadcast_shapes(w.shape,v.shape),np.result_type(w,v));o[...,0]=X+a*cx+b*(y*cz-z*cy);o[...,1]=Y+a*cy+b*(z*cx-x*cz);o[...,2]=Z+a*cz+b*(x*cy-y*cx);return o
def _lean(d,F):
    """a stem that points along d in a force F: which way and how far it gives (it never goes past the way the force blows)"""
    c=np.cross(d,F);l=np.linalg.norm(c,axis=-1,keepdims=True);return c/(l+1e-9)*np.arctan2(l,1+(d*F).sum(-1,keepdims=True))
def _noise(x,seed=0):
    """soft random line, -1..1"""
    i=np.floor(x);f=x-i;h=lambda n:np.modf(np.abs(np.sin(n*127.1+seed*311.7+1.3))*43758.5453)[0]*2-1;f=f*f*(3-2*f);return h(i)*(1-f)+h(i+1)*f
# ================================================================ what can happen to them
def clump(kind,place,n=5,seed=1,wide=None,size=1.,wood=None,turn=None):
    """n plants of one kind, copied from the wood to a new place (x,z), standing close together: Sway(w,...,clumps=[clump('fern',(.9,2.2),4,3)]). wide: how far apart they stand (metres, half across); wood='C': take them from another wood"""
    return dict(kind=kind,place=tuple(place),n=n,seed=seed,wide=wide,size=size,wood=wood,turn=turn)
def runs(points,radius=.17,strength=1.,after=.10):
    """somebody runs through the plants, unseen: points=[(time,x,z),...] in the order she gets there. goes into shakes=[...]. the tips part before her and swing back behind her. after: how long she is (seconds until she has passed)"""
    return dict(way=A(points,float),r=radius,s=strength,after=after)
def body(vf,grow=.012,top=None):
    """a ball round something that comes up between the plants, for push=[...]: body(fox(...)). top: only its upper part (metres from the top)"""
    v=(vf[0] if isinstance(vf,(tuple,list)) else vf)[:,:3].astype(float)
    if top is not None:v=v[v[:,1]>v[:,1].max()-top]
    c=np.median(v,0);return c,float(np.percentile(np.linalg.norm(v-c,axis=1),66))+grow
def view(place,cam_,r=.07,reach=1.):
    """keeps the way from the lens to a face free: for push=[...]. place: the middle between the eyes, r: how much round it must be seen. cam_: what cam() gave, or the place of the lens. stems that stand in the way bow down toward the lens. reach: how far the way is kept free (1: up to the lens)"""
    a=A(place,float);e=A(cam_,float)[:3];return a,a+(e-a)*reach*.93,r,max(r*(1-reach*.93),.006)
class Sway:
    def __init__(s,w,center=(0.,2.),radius=2.4,kinds=tuple(KIND),clumps=(),clear=(),seed=0):
        """center (x,z), radius: the plants that move. clumps: from clump(). clear: [(x,z,r)] no plants there at all in this shot"""
        s.w=w;st=s.st=_Stage.of(w);d=w.dir;I0=np.fromfile(d+'i.u32',np.uint32).reshape(-1,3);pc0=np.fromfile(d+'piece.u16',np.uint16);U0=w.raw[3];here=np.zeros(len(w.pieces),bool);here[np.unique(w.facepiece)]=True;s.center=A(center,float);s.radius=radius;s.seed=seed;L=w.pieces
        can=[i for i,q in enumerate(L) if here[i] and q['piece'] in KIND and not q['far']];out=[i for i in can if any(math.hypot(L[i]['x']-x,L[i]['z']-z)<r for x,z,r in clear)];ids=[i for i in can if i not in set(out) and L[i]['piece'] in kinds and math.hypot(L[i]['x']-center[0],L[i]['z']-center[1])<radius];s.ids=ids;mark=np.zeros(len(L),bool);mark[out]=True;s.gone=np.flatnonzero(mark[w.facepiece])
        if s.gone.size:                                     # drops and beetles on a plant that is not there go too
            v=np.unique(st.F[s.gone]);t=cKDTree(st.P[v]);ri=[i for i,q in enumerate(L) if here[i] and q['piece'] in RIDERS and any(math.hypot(q['x']-x,q['z']-z)<r+.5 for x,z,r in clear)]
            if ri:
                r,i=t.query(A([[L[k]['x'],L[k]['y']-PN.DROP_Y[w.letter],L[k]['z']] for k in ri]));mark[[k for k,q in zip(ri,r) if q<.015]]=True;s.gone=np.flatnonzero(mark[w.facepiece])
        parts=[];s.b=None;s.plants=[(L[i]['piece'],L[i]['x'],L[i]['z']) for i in ids]
        if ids:
            v,src,pl,f,tri=_pieces(st,w,I0,pc0,ids);root=A([[L[i]['x'],L[i]['y']-PN.DROP_Y[w.letter],L[i]['z']] for i in ids]);uq,sm=np.unique(src,return_inverse=True);s.b=_Body(st.P[v],U0[src][:,1],w.raw[4][src],sm,pl,tri,A([L[i]['piece'] for i in ids]),root,A([L[i]['scale'] for i in ids]));parts.append((v,f))
        new=[s._plant(c,I0,pc0,U0) for c in clumps]
        if new:
            v0,f0=st.grow(sum(len(q['P']) for q in new),sum(len(q['F']) for q in new));s.new=[]
            for q in new:
                a,b=len(q['P']),len(q['F'])
                for n in('P','N','C','U'):getattr(st,n)[v0:v0+a]=q[n]
                st.F[f0:f0+b]=(q['F']+v0).astype(np.uint32);st.fm[f0:f0+b]=q['fm'];st.fuv[f0:f0+b]=q['fuv'];st.root[f0:f0+b]=q['root'];s.new.append((v0,v0+a));parts.append((np.arange(v0,v0+a),np.arange(f0,f0+b)));v0+=a;f0+=b
        s.v=np.concatenate([a for a,_ in parts]) if parts else np.zeros(0,int);s.moving=np.concatenate([b for _,b in parts]) if parts else np.zeros(0,int)
        s._riders(here,mark);s.rest=st.P[s.v].copy();s.nrest=st.N[s.v].copy();s._ready();st.put(s)
    # ------------------------------------------------ planting
    def _plant(s,c,I0,pc0,U0):
        w,st=s.w,s.st;r=np.random.default_rng(c['seed']*7919+len(s.plants));kind=c['kind'];foreign=c['wood'] and c['wood']!=w.letter
        if foreign or not any(q['piece']==kind and not q['far'] for q in w.pieces):               # from another wood: the same stuff, straight out of its file
            for l in ([c['wood']] if c['wood'] else [x for x in 'ABC' if x!=w.letter]):
                _,J,P,N,C,U,R,I,pc=PN.raw(l);lst=J['list'];cand=[i for i,q in enumerate(lst) if q['piece']==kind and not q['far']]
                if cand:break
            assert cand,kind+' grows in none of the woods'
        else:P,N,C,U,R=w.raw;I,pc=I0,pc0;lst=w.pieces;cand=[i for i,q in enumerate(lst) if q['piece']==kind and not q['far']]
        stuff={0:PN.LEA,1:PN.NEE,2:PN.BRK,3:PN.WOD,4:PN.STO,5:PN.MOS,6:PN.FUN,7:PN.FLO,9:PN.DEW}
        wide=c['wide'] if c['wide'] is not None else dict(fern=.17,bracken=.16,foxglove=.13,heather=.12,berry=.15,sapling=.4,bramble=.3,tuft=.055,sorrel=.05,grass=.07,rush=.07,shield=.09).get(kind,.08)*math.sqrt(c['n']);V=[];Fa=[];M=[];src=[];pl=[];root=[];sc=[];b=0;ph=r.random()*6.28
        for k in range(c['n']):
            i=cand[int(r.integers(len(cand)))];q=lst[i];a,e=q['first'],q['first']+q['count'];d=wide*math.sqrt((k+.25)/c['n']) if c['n']>1 else 0.;an=ph+k*2.39996+.5*r.random();x,z=c['place'][0]+d*math.cos(an),c['place'][1]+d*math.sin(an);y=w.y(x,z)-.004;t=r.random()*6.28 if c['turn'] is None else c['turn'];g=c['size']*(.88+.24*r.random());cs,sn=math.cos(t),math.sin(t);T=A([[cs,0,sn],[0,1,0],[-sn,0,cs]]);o=P[a:e]-A([q['x'],q['y']-(PN.DROP_Y[w.letter] if P is w.raw[0] else 0.),q['z']])
            V.append((o@T.T*g+[x,y,z],N[a:e]@T.T,C[a:e],U[a:e],R[a:e]));f=I[pc==i].astype(np.int64)-a;Fa.append(f+b);src.append(np.arange(a,e)-a+b);pl.append(np.full(e-a,k));root.append([x,y,z]);sc.append(q['scale']*g);b+=e-a;s.plants.append((kind,x,z))
        P1,N1,C1,U1,R1=[np.concatenate([q[j] for q in V]) for j in range(5)];F1=np.concatenate(Fa);t=U1[:,1].copy();uv=U1.astype(f4);bk=np.isin(R1,(2,3));uv[bk]=np.stack([U1[bk,0]*.02,P1[bk,1]],1)/.62;a,b_,c_=(P1[F1[:,k]] for k in range(3));x,y,z=(uv[F1[:,k]] for k in range(3));ar=np.linalg.norm(np.cross(b_-a,c_-a),axis=1);root=A(root);pl=np.concatenate(pl)
        o=_Body(P1.astype(f4),t,R1,np.concatenate(src),pl,F1,A([kind]*c['n']),root,A(sc));s.b=o if s.b is None else s.b.join(o)
        return dict(P=P1,N=N1/(np.linalg.norm(N1,axis=1,keepdims=True)+1e-9),C=C1,U=uv,F=F1,fm=A([stuff.get(int(k),PN.LEA) for k in range(12)],np.uint16)[R1[F1[:,0]]],fuv=np.sqrt(np.abs((y[:,0]-x[:,0])*(z[:,1]-x[:,1])-(y[:,1]-x[:,1])*(z[:,0]-x[:,0]))/(ar+1e-14)),root=root[pl[F1[:,0]]][:,[0,2]])
    def _light(s):
        """how much light bounces about where the planted ones stand: what the wood's own corners nearby have"""
        st=s.st
        for a,b in getattr(s,'new',[]):
            p=st.P[a:b];c=p.mean(0);r=np.linalg.norm(p-c,axis=1).max()+.45;q=st.P[:st.nv];k=np.flatnonzero((np.abs(q[:,0]-c[0])<r)&(np.abs(q[:,2]-c[2])<r)&(np.abs(q[:,1]-c[1])<r));lit=np.isin(st.fm[:st.nf],(PN.DEW,PN.WAT,PN.AMB));bad=np.zeros(st.nv,bool);bad[st.F[:st.nf][lit].ravel()]=True;k=k[~bad[k]];d,i=cKDTree(q[k]).query(p,24);g=1/(d+.03)**2;st.Ed[a:b]=(st.Ed[k][i]*g[...,None]).sum(1)/g.sum(1)[:,None]
        s.lit=s.w.now
    def _riders(s,here,mark):
        """a drop hangs on a leaf, an ant sits on a stem: they go with it"""
        st,w=s.st,s.w
        if not len(s.v):return
        L=w.pieces;R=[i for i,q in enumerate(L) if here[i] and not mark[i] and q['piece'] in RIDERS and math.hypot(q['x']-s.center[0],q['z']-s.center[1])<s.radius+.5]
        if not R:return
        t=cKDTree(st.P[s.v]);x=A([[L[i]['x'],L[i]['y']-PN.DROP_Y[w.letter],L[i]['z']] for i in R]);d,n=t.query(x);b=s.b;Fp=w.facepiece;s.riders=[]
        for i,q,k in zip(R,d,n):
            if q>.012 or x[R.index(i),1]-w.y(x[R.index(i),0],x[R.index(i),2])<.012:continue
            f=np.flatnonzero(Fp==i);v=np.unique(st.F[f]);J=s._J();a=J[b.i0[k]]*(1-b.u[k])+J[b.i1[k]]*b.u[k];b.i0=np.r_[b.i0,np.full(len(v),b.i0[k])];b.i1=np.r_[b.i1,np.full(len(v),b.i1[k])];b.u=np.r_[b.u,np.full((len(v),1),b.u[k,0],f4)];b.r=np.r_[b.r,(st.P[v]-a).astype(f4)];s.v=np.r_[s.v,v];s.moving=np.r_[s.moving,f];s.riders.append((L[i]['piece'],i))
    def _J(s):return np.concatenate([s.b.X.reshape(-1,3),s.b.gb])
    # ------------------------------------------------ moving
    def _ready(s):
        b=s.b
        if b is None:return
        r=np.random.default_rng(s.seed+5);n=b.nc;s.z=np.linspace(0,1,K,dtype=f4);k=A([KIND[q] for q in b.kind],float).reshape(-1,4);sub=b.lev>0;ref=np.maximum.reduceat(b.L,np.flatnonzero(np.r_[True,np.diff(b.plant)>0]))[np.cumsum(np.r_[0,np.diff(b.plant)>0])] if n else b.L          # the longest stem of the plant
        s.flex=(k[:,0]*np.clip(b.L/ref,.25,1)**.6*np.where(sub,np.where(np.isin(b.kind,('sapling','foxglove')),.9,.45),1.)*r.uniform(.78,1.22,n)).astype(f4);s.f=(k[:,1]*np.clip(b.L/ref,.3,1)**-.35*r.uniform(.88,1.12,n)).astype(f4);s.tau=(k[:,2]*r.uniform(.85,1.15,n)).astype(f4);s.ph=r.uniform(0,6.28,n).astype(f4);s.lag=(.07+.10*np.clip(b.L/.5,0,1.5)).astype(f4);s.own=r.normal(size=(n,3)).astype(f4)*[1,.3,1];s.own/=np.linalg.norm(s.own,axis=1,keepdims=True)
        s.mid=b.X[:,int(K*.6)];g=b.ng;q=A([KIND[x][3] for x in b.kind] or [0.])[np.maximum(b.gp,0)] if n else np.zeros(g);s.trem=(np.where((b.gp>=0)&(b.gl>.012),q,0.)*r.uniform(.6,1.3,g)*np.clip(b.gl/.04,.4,1.2)).astype(f4);s.gf=(3.1*np.clip(.05/np.maximum(b.gl,.01),.5,2.2)**.4*r.uniform(.85,1.2,g)).astype(f4);s.gph=r.uniform(0,6.28,g).astype(f4);up=np.cross(b.gd,[0,1.,0]);up/=np.linalg.norm(up,axis=1,keepdims=True)+1e-6;s.nod=(up+b.gd*r.uniform(-.5,.5,(g,1))).astype(f4);
        s.memo={};s.levels=[np.flatnonzero(b.lev==l) for l in range(int(b.lev.max())+1)] if n else []
        # nothing goes into the earth: each corner's own floor
        x0,z0=s.rest[:,0].min()-.3,s.rest[:,2].min()-.3;h=.05;nx,nz=int((s.rest[:,0].max()+.3-x0)/h)+2,int((s.rest[:,2].max()+.3-z0)/h)+2;H=A([[s.w.y(x0+i*h,z0+j*h) for j in range(nz)] for i in range(nx)],f4);s.floor=(H,x0,z0,h);gy=s._ground(s.rest);s.low=np.where(s.rest[:,1]<gy+.004,s.rest[:,1]-gy-.0005,.003).astype(f4)
    def _ground(s,p):
        H,x0,z0,h=s.floor;u=np.clip((p[:,0]-x0)/h,0,H.shape[0]-1.001);v=np.clip((p[:,2]-z0)/h,0,H.shape[1]-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j;return (H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
    def _wind(s,wind):
        if wind is None or wind is False:return None
        q=dict(strength=.5,dir=(1.,.25),gusts='auto',speed=1.5,breath=1.)
        if isinstance(wind,dict):q.update(wind)
        elif isinstance(wind,(tuple,list,np.ndarray)):q.update(dir=tuple(wind[:2]),strength=float(wind[2]) if len(wind)>2 else math.hypot(*wind[:2]))
        else:q['strength']=float(wind)
        d=A([q['dir'][0],0,q['dir'][-1]],float);q['d']=d/np.linalg.norm(d);return q
    def _blow(s,T,q,x):
        """how hard it blows at time T (any shape) at places x (…,3): a slow breath, and gusts that travel with the wind"""
        d=q['d'];a=x[...,0]*d[0]+x[...,2]*d[2]-(s.center[0]*d[0]+s.center[1]*d[2]);c=-x[...,0]*d[2]+x[...,2]*d[0];p=T-a/q['speed']+.16*_noise(c*1.7+a*.6,3)+.05*_noise(c*5+a*3,8)          # the front of a gust is not a straight line
        g=q['breath']*(.13+.075*np.sin(2*math.pi*.19*p+.6*_noise(c*.8,4))+.035*np.sin(2*math.pi*.43*p+1.+c))
        if isinstance(q['gusts'],str):n=_noise(p/2.6,21)*.65+_noise(p/1.1,22)*.35;g=g+.85*ss(.05,.85,n)
        else:
            for t,*k in q['gusts']:u=p-t;g=g+(k[0] if k else 1.)*np.where(u<0,np.exp(-(u/.26)**2),np.exp(-(np.maximum(u,0)/.62)**1.6))          # comes quickly, lets go slowly
        return g*q['strength']
    def _force(s,T,Tw,wind,shakes,i=None):
        """what every stem feels at time T: at each joint the air (it bends the tips) and what shoves it down between the leaves (it bends a stem from lower down), (n,K,6), and how excited its leaves are"""
        b=s.b;n=b.nc;F=np.zeros((n,K,6),f4);buzz=np.zeros(n,f4);z=s.z[None]
        if wind:
            t=Tw-s.lag[:,None]*z;g=s._blow(t,wind,b.X.astype(f4)).astype(f4);now=s._blow(Tw,wind,s.mid).astype(f4);swing=.30*np.sin(2*math.pi*s.f[:,None]*t+s.ph[:,None])*g;F[...,:3]+=(g+swing)[...,None]*wind['d'][None,None].astype(f4);side=.16*np.sin(2*math.pi*s.f[:,None]*.77*t+s.ph[:,None]*2)*g;F[...,:3]+=side[...,None]*A([-wind['d'][2],0,wind['d'][0]],f4);buzz+=now*.55
        for e in shakes:
            if isinstance(e,dict):f,k=s._passing(T,e)
            else:f,k=s._rustle(T,e)
            F+=f;buzz+=k
        return F,buzz
    def _rustle(s,T,e):
        """something small moves in there: four quick shoves this way and that, each stem swings at its own speed until it is quiet again"""
        x,z,r,S,t0=e;b=s.b;F=np.zeros((b.nc,K,6),f4);buzz=np.zeros(b.nc,f4)
        if T<=t0 or T>t0+4:return F,buzz
        d=np.hypot(b.X[:,:6,0]-x,b.X[:,:6,2]-z).min(1);w=1-ss(.45*r,1.25*r,d);k=np.flatnonzero(w>0)
        if not len(k):return F,buzz
        q=np.random.default_rng(int(abs(t0)*1000)+17);a0=q.uniform(0,6.28);delay=(d[k]*.10)[:,None]+s.lag[k,None]*.55*s.z[None]
        for j,(o,amp) in enumerate(((0.,.75),(.10,1.),(.23,.8),(.37,.45))):
            a=a0+j*2.3;v=A([math.cos(a),0,math.sin(a)]);u=T-t0-o-delay;h=np.where(u>0,np.exp(-np.maximum(u,0)/s.tau[k,None])*np.sin(2*math.pi*s.f[k,None]*1.25*np.maximum(u,0)),0.);F[k]+=(h[...,None]*(v*.75+s.own[k,None]*.55)*(amp*S*w[k])[:,None,None]).astype(f4)@np.concatenate([np.eye(3)*.42,np.eye(3)*.30],1).astype(f4)
        u=T-t0-d[k]*.1;buzz[k]+=S*w[k]*np.where(u>0,ss(0,.08,u)*np.exp(-np.maximum(u-.35,0)/.30),0.);return F,buzz*1.1
    def _passing(s,T,e):
        """she runs by: the stems lean away and forward as she comes, and swing back when she has gone"""
        W=e['way'];b=s.b;t=np.linspace(W[0,0],W[-1,0],max(int((W[-1,0]-W[0,0])*90),2));px=_smooth(t,W[:,0],W[:,1]);pz=_smooth(t,W[:,0],W[:,2]);vx,vz=np.gradient(px,t),np.gradient(pz,t);F=np.zeros((b.nc,K,6),f4);buzz=np.zeros(b.nc,f4);r=e['r'];q=(s.mid[:,[0,2]]+b.X[:,0][:,[0,2]])/2;near=np.flatnonzero((q[:,0]>px.min()-r*3)&(q[:,0]<px.max()+r*3)&(q[:,1]>pz.min()-r*3)&(q[:,1]<pz.max()+r*3))
        if not len(near):return F,buzz
        dx,dz=q[near,0:1]-px[None],q[near,1:2]-pz[None];dd=np.hypot(dx,dz);j=dd.argmin(1);h=np.arange(len(near));d=dd[h,j];w=1-ss(.55*r,1.9*r,d);ok=(w>0);near,j,h,d,w=near[ok],j[ok],h[ok],d[ok],w[ok]
        if not len(near):return F,buzz
        v=np.stack([vx[j],0*j,vz[j]],1);sp=np.linalg.norm(v,axis=1,keepdims=True)+1e-6;v=v/sp;n=np.stack([dx[h,j],0*d,dz[h,j]],1)/(d[:,None]+.03);come=np.clip(2.0*r/sp[:,0],.10,.45);u=T-t[j][:,None]-s.lag[near,None]*.6*s.z[None];a=e['after'];u2=np.maximum(u-a,0);ta,om=s.tau[near,None]*1.0,2*math.pi*s.f[near,None];g=np.where(u<a,ss(-come[:,None],.02,u),np.exp(-u2/ta)*(np.cos(om*u2)+np.sin(om*u2)/(om*ta)))
        F[near,:,3:]=(g[...,None]*((n*1.05+v*.75+s.own[near]*.12)*(w*e['s'])[:,None])[:,None]).astype(f4);u=T-t[j];buzz[near]=e['s']*w*np.where(u<0,ss(-.16,0,u),np.exp(-np.maximum(u,0)/.32));return F,buzz*.6
    def _give(s,F):
        b=s.b;o=_lean(b.d[:,None],F[...,:3]*s.flex[:,None,None])*(s.z[None,:,None]**1.35)
        if np.any(F[...,3:]):o=o+_lean(b.d[:,None],F[...,3:]*np.sqrt(s.flex)[:,None,None])*(.42+.58*s.z[None,:,None])*np.where(b.lev>0,.35,1.)[:,None,None]
        return o.astype(f4)
    def _bend(s,F,balls=(),given=None):
        """from pushes to joints: turned stem by stem, so every stem keeps its length. gives the places of the joints and how each is turned. balls: bodies the stems make room for. given: how far each stem makes room, if that is known already"""
        b=s.b;X=b.X;n=b.nc;J=np.empty((n,K,3),f4);W=np.empty((n,K,3),f4);own=s._give(F);Ps=.45+.55*s.z;s.room=np.zeros((n,3),f4)
        for L in s.levels:
            q=b.par[L];base=X[L,0].copy();w0=np.zeros((len(L),3),f4);k=q>=0
            if k.any():base[k],w0[k]=s._on(J,W,q[k],b.ps[L][k],X[L][k,0])
            w=w0[:,None]+own[L];d=X[L,1:]-X[L,:-1];go=lambda w,i=slice(None):np.concatenate([base[i,None],base[i,None]+np.cumsum(_turn((w[:,1:]+w[:,:-1])*.5,d[i]),1)],1);at=go(w)
            if given is not None:
                i=np.flatnonzero(np.any(given[L],1))
                if len(i):w[i]+=given[L[i]][:,None]*Ps[None,:,None].astype(f4);at[i]=go(w[i],i)
            elif len(balls):
                far=(at[:,-1]-at[:,0])*[1,0,1]+(X[L,-1]-X[L,0])*[1,0,1];far/=np.linalg.norm(far,axis=1,keepdims=True)+.02;arc=s.z*b.L[L][:,None];i,turn=s._make_room(at,far,arc,np.minimum(b.wide[L],.05)+.004,balls,lambda w1,i:go(w[i]+w1[:,None]*Ps[None,:,None],i),2.0)
                if len(i):w[i]+=(turn[:,None]*Ps[None,:,None]).astype(f4);at[i]=go(w[i],i);s.room[L[i]]=turn
            W[L]=w;J[L]=at
        return J,W
    @staticmethod
    def _miss(x,ball):
        """how far a place lies outside a body (negative: inside), and the way out. a body is (from,to,radius there,radius here)"""
        a,c,ra,rc=ball;ab=c-a;t=np.clip(((x-a)@ab)/(ab@ab+1e-9),0,1);v=x-(a+t[...,None]*ab);return np.linalg.norm(v,axis=-1)-(ra+(rc-ra)*t),v,t
    def _make_room(s,at,far,arc,wide,balls,go,most,steps=16,flat=True):
        """at (n,k,3): joints of stems. far: the way each leans by itself. every stem has ONE way out, and is turned that way by the smallest angle that clears all bodies: so it can never flip from side to side. gives which ones, and the turn"""
        n=len(at);out=np.zeros((n,3));need=np.zeros(n);skin=np.clip((arc-.015)/.07,0,1)          # the foot of a stem may stand under the body
        for ball in balls:
            m,v,t=s._miss(at,ball);pen=np.maximum(wide[:,None]-m,0)*skin;k=np.flatnonzero(pen.max(1)>0)
            if not len(k):continue
            a,c,ra,rc=ball;ab=(c-a);l=np.linalg.norm(ab);rr=max(ra,rc);way=(v[k,0]*.45+v[k,at.shape[1]//2]*.55)/rr*1.5+far[k]*.75
            if l>.02:along=ab/l;side=(v[k]*pen[k][...,None]).sum(1)/(pen[k].sum(1)[:,None]+1e-9);way=side/rr*1.3+along*1.0+far[k]*.25          # a clear view: what stands in it goes down toward the lens, and to the side it is on
            if flat:way[:,1]=0
            p=pen[k].max(1);out[k]+=way*p[:,None];need[k]=np.maximum(need[k],p)
        i=np.flatnonzero(need>0)
        if not len(i):return i,out[i]
        l=np.linalg.norm(out[i],axis=1,keepdims=True);w=out[i]/(l+1e-6)
        if flat:ax=np.stack([w[:,2],0*w[:,0],-w[:,0]],1)
        else:ax=np.cross(at[i,-1]-at[i,0],w);ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-6
        A_=np.linspace(0,most,steps);D_=np.empty((len(i),steps))
        for j,a in enumerate(A_):
            x=go((ax*a).astype(f4),i) if a else at[i];D_[:,j]=np.min([((s._miss(x,ball)[0]-wide[i,None])*skin[i]+(1-skin[i])*.02).min(1) for ball in balls],0)
        free=D_>=0;j=free.argmax(1);h=np.arange(len(i));p_=np.maximum(j-1,0);d0,d1=D_[h,p_],D_[h,j];ang=np.where(j>0,A_[p_]+(A_[1]-A_[0])*np.clip(-d0/(d1-d0+1e-9),0,1),0.);none=~free.any(1);ang=np.where(none,A_[D_.argmax(1)],ang);return i,ax*ang[:,None]          # the first angle that is free. if none is: where it is least in the way
    def _on(s,J,W,q,ps,at):
        """where a place `at` on stem q (0..1 along it) has got to"""
        k=ps*(K-1);i=np.minimum(k.astype(int),K-2);u=(k-i)[:,None];X=s.b.X;c=X[q,i]*(1-u)+X[q,i+1]*u;w=W[q,i]*(1-u)+W[q,i+1]*u;return (J[q,i]*(1-u)+J[q,i+1]*u+_turn(w,at-c)).astype(f4),w.astype(f4)
    @staticmethod
    def _balls(push):
        """(place,radius) or (from,to,radius) or (from,to,radius there,radius here)"""
        o=[]
        for p in push or ():
            if p is None or p[2 if len(p)>2 else 1]<=0:continue
            a=A(p[0],float);o.append((a,A(p[1],float) if len(p)>2 else a,float(p[2] if len(p)>2 else p[1]),float(p[3] if len(p)>3 else p[-1])))
        return o
    def _leaves(s,J,W,Wl,T,buzz,balls,given=None):
        b=s.b;s.leafroom=np.zeros((b.ng,3),f4);g=b.gb.copy();w=np.zeros((b.ng,3),f4);k=np.flatnonzero(b.gp>=0)
        if len(k):
            q=b.gp[k];g[k],w0=s._on(J,W,q,b.gs[k],b.gb[k])
            if Wl is not None:c=b.gs[k]*(K-1);i=np.minimum(c.astype(int),K-2);u=(c-i)[:,None];late=Wl[q,i]*(1-u)+Wl[q,i+1]*u;w0=w0+np.clip((late-w0)*.9,-.35,.35)          # a leaf comes after its stem
            a=buzz[q]*s.trem[k];t=np.sin(2*math.pi*s.gf[k]*T+s.gph[k])*.8+np.sin(2*math.pi*s.gf[k]*1.62*T+s.gph[k]*1.7)*.35;w[k]=w0+(s.nod[k]*(.42*np.tanh(a*1.1)*t)[:,None])
        if given is not None:w+=given
        elif len(balls):
            tip=_turn(w,b.gd*b.gl[:,None]).astype(f4);at=np.stack([g,g+tip*.55,g+tip],1);far=tip/(b.gl[:,None]+1e-6)*.3;i,turn=s._make_room(at,far,np.repeat(b.gl[:,None],3,1)*[0,.55,1]+[.0,.06,.09],b.gw+.003,balls,lambda w1,i:np.stack([g[i],g[i]+_turn(w1,tip[i])*.55,g[i]+_turn(w1,tip[i])],1),1.9,9,False);w[i]+=turn.astype(f4);s.leafroom[i]=turn          # (turns add up well enough for leaves this small)
        return g,w
    def pose(s,T,wind=.5,shakes=(),push=(),stop=None,soft=.11,only=False):
        """the corners and their directions at time T, without touching the wood"""
        b=s.b;W0=s._wind(wind);Tw=T
        if stop is not None:
            t0,t1=(stop if isinstance(stop,(tuple,list)) else (stop,None));h=.16;hold=lambda t:t if t<t0 else t0+h*(lambda x:x-x**3+x**4/2)(min((t-t0)/h,1.));Tw=hold(T)          # time itself runs out in five pictures: nothing jumps, everything stays as it is
            if t1 is not None and T>t1:Tw=hold(t1)+(lambda x:h*3*(x**3-x**4/2) if x<1 else h*1.5+(T-t1-h*3))((T-t1)/(h*3))
        old,new=(list(shakes),[]) if stop is None else ([e for e in shakes if (e['way'][0,0] if isinstance(e,dict) else e[4])<t0],[e for e in shakes if (e['way'][0,0] if isinstance(e,dict) else e[4])>=t0]);dl=.075
        F,bz=s._force(Tw,Tw,W0,old)
        for e in new:f,k=(s._passing if isinstance(e,dict) else s._rustle)(T,e);F+=f;bz+=k
        late=None
        if W0 or shakes:
            F2,_=s._force(Tw-dl,Tw-dl,W0,old)
            for e in new:F2+=(s._passing if isinstance(e,dict) else s._rustle)(T-dl,e)[0]
        if callable(push):
            balls=s._balls(push(T));gs,gl=s._ahead(T,wind,shakes,push,stop,soft/2)
            if gs is None:balls=[]
        else:balls=s._balls(push);gs=gl=None
        J,W=s._bend(F,balls,gs)
        if W0 or shakes:late=W+s._give(F2)-s._give(F)
        g,wg=s._leaves(J,W,late,Tw if not new else T,bz,balls,gl)
        if only:return s.room,s.leafroom
        Q=np.concatenate([J.reshape(-1,3),g]);w=np.concatenate([W.reshape(-1,3),wg]).astype(f4);i,j,u=b.i0,b.i1,b.u;k=1-u;w=w[i]*k+w[j]*u;p=Q[i]*k+Q[j]*u+_turn(w,b.r);n=_turn(w,s.nrest)
        for ball in balls:                               # what still pokes a little way out of the body lies down on it (what is deep inside is hidden by it)
            a,c,ra,rc=ball
            if ra!=rc:continue
            near=np.flatnonzero((np.abs(p-(a+c)/2)<ra+np.abs(c-a)/2+.01).all(1));q=p[near];m,v,t=s._miss(q,ball);e=np.maximum(-m,0);e=e*(1-ss(.008,.026,e));l=m+ra;p[near]=q+(v*(e/(l+1e-6))[:,None]).astype(f4)
        y=s._ground(p)+s.low;d=p[:,1]<y;p[d,1]=y[d];return p.astype(f4),n.astype(f4)
    def _ahead(s,T,wind,shakes,push,stop,d,h=2):
        """how far every stem and leaf makes room at time T, when the bodies are known at all times (push is a function of time): never less than it must, but it begins before the body is there and lets go after it, softly.
           (the greatest need within h steps, then a soft average over h steps: like a limiter for sound)"""
        j0=T/d;js=range(int(math.ceil(j0-2*h)),int(math.floor(j0+2*h))+1);G={}
        for j in js:
            q=push(j*d);key=(j,d,repr(s._balls(q)),repr(wind),repr(shakes),repr(stop));got=s.memo.get(key)
            if got is None:
                got=s.pose(j*d,wind,shakes,list(q or ()),stop,only=True) if len(s._balls(q)) else (None,None);s.memo[key]=got
                while len(s.memo)>60:s.memo.pop(next(iter(s.memo)))
            G[j]=got
        if all(g[0] is None for g in G.values()):return None,None
        o=[]
        for w in(0,1):
            z=np.zeros_like(next(g[w] for g in G.values() if g[0] is not None));V={j:z if g[0] is None else g[w] for j,g in G.items()};L={j:np.linalg.norm(v,axis=1) for j,v in V.items()};k=[j for j in js if abs(j-j0)<=h+1e-9];c=A([1+math.cos(math.pi*(j-j0)/(h+.5)) for j in k]);c=c/c.sum();size=sum(a*np.max([L[i] for i in range(j-h,j+h+1) if i in L],0) for a,j in zip(c,k));way=sum((1+math.cos(math.pi*(j-j0)/(2*h+.5)))*v for j,v in V.items());l=np.linalg.norm(way,axis=1);o.append((way*(size/(l+1e-6)*ss(0,.02,l))[:,None]).astype(f4))
        return o
    def lay(s,p,n):s.st.P[s.v]=p;s.st.N[s.v]=n
    def home(s):
        if len(s.v) and not s.still:s.lay(s.rest,s.nrest);s.st.moved();s.still=True
    still=True
    def mesh(s,T,wind=.5,shakes=(),push=(),stop=None,soft=.11):
        """moves the plants to where they are at time T (seconds) and gives an empty mesh for show(far=[...]).
           wind: how strong (0 nothing, .5 a soft day, 1 a windy one), or (dx,dz) or (dx,dz,strength), or dict(strength=,dir=(dx,dz),speed= metres a second,breath=0..1,gusts='auto' | [(time it reaches the middle, how strong)])
           shakes: [(x,z,radius,strength,time)] a rustle that starts at that time and dies away; runs([(t,x,z),...]) somebody runs through
           push: a function of time that gives a list of bodies the stems make room for: lambda t:[body(fox_at(t)),view(eyes_at(t),camera)]. so they part softly before she is there. each body (place,radius) or (from,to,radius). a plain list works too, but then nothing is softened between two pictures
           soft: how early the stems begin to part and how late they let go (seconds, about twice this)
           stop: a time, or (from,until): everything stands still in the middle of its movement"""
        s.st.put(s)
        if s.b is None:return NONE()
        if getattr(s,'new',None) and getattr(s,'lit',None)!=s.w.now:s._light()
        s.lay(*s.pose(T,wind,shakes,push,stop,soft));s.st.moved();s.still=False;s.st.want=False;return NONE()
def _smooth(t,T,X):
    from scipy.interpolate import PchipInterpolator as Q
    return Q(T,X)(t) if len(T)>2 else np.interp(t,T,X)
# ================================================================ the one blade of grass he hides behind
def behind(P,eye,high=.17,near=.12,ground=None):
    """where the blade must stand so that, seen from the camera (eye), it runs up exactly between his eyes: the line for blade(). high: how far it reaches above them, near: how far in front of him (0..1 of the way to the camera). ground: w.y"""
    from terror8 import EYE
    eye=A(eye,float);m=(P.out(P.body(EYE[0]))+P.out(P.body(EYE[1])))/2;p=m+(eye-m)*near;g=ground(p[0],p[2]) if ground else P.at[1];return [(p[0]+.016,g-.01,p[2]),(p[0]-.004,g+.12,p[2]),(p[0]+.0045,p[1]+.02,p[2]),(p[0]-.022,p[1]+high,p[2]+.01)]
def breathing(T,every=2.4,seed=0.):
    """in through the nose, slowly, and out: -1 (in) .. 1 (out). for blade(breath=)"""
    u=(T/every+seed)%1.;return float(-.55*math.sin(math.pi*u/.55)**2 if u<.55 else math.sin(math.pi*((u-.55)/.45)**.62)**1.5)
def blade(line,eye,T=0.,sway=.3,breath=0.,hold=None,letgo=None,nudge=(),stop=None,size=.52,shine=.02,wide=.0145,wind=(1.,.2),f=2.1,down=.40):
    """one thin blade of grass, its broad side to the camera, like act5.stalk but alive -> (v,f) for show(things=[...]).
       line: four places: the root, two that pull, the tip (behind(P,eye) finds them) · sway: how much it wavers by itself · breath: -1 he breathes in, it leans to him; 1 out, it bows away from him, toward the camera (breathing(T)) ·
       hold=(place,how much 0..1): his claw holds it there · letgo: the time he lets go: it whips back, past its place, and swings out · nudge=[(time,(x,z),how hard)] · stop: a time; it stands quite still from then on"""
    if stop is not None and T>stop:h=.16;T=stop+h*(lambda x:x-x**3+x**4/2)(min((T-stop)/h,1.))
    a,b,c,d=(A(q,float) for q in line);n=17;u=np.linspace(0,1,90)[:,None];q=a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];z=np.linspace(0,1,n);X=np.stack([np.interp(z*l[-1],l,q[:,k]) for k in range(3)],1);up=X[-1]-X[0];up/=np.linalg.norm(up);e=A(eye,float);om=2*math.pi*f
    def bend(W):
        J=X.copy();J[1:]=X[0]+np.cumsum(_turn((W[1:]+W[:-1])*.5,X[1:]-X[:-1]),0);return J
    F=np.zeros((n,3));lag=T-.16*z;D_=A([wind[0],0,wind[1]]);D_/=np.linalg.norm(D_)
    if sway:F+=sway*((.10+.16*np.sin(2*math.pi*.31*lag)+.07*np.sin(2*math.pi*.83*lag+1.))[:,None]*D_+(.06*np.sin(2*math.pi*.47*lag+2.))[:,None]*A([-D_[2],0,D_[0]]))
    if breath:g=(e-X[n//2])*[1,0,1];g/=np.linalg.norm(g);q=A([-g[2],0,g[0]])*(np.sign((X[-1]-X[0])@A([-g[2],0,g[0]])) or 1.);F+=(g*.34+q*(.50*ss(.52,1.,z))[:,None])*breath+(q*.05+g*.03)*(np.sin(2*math.pi*6.*(T-.12*z))*z)[:,None]*max(breath,0)          # above his eyes it also bows to the side it hangs to, and his breath makes it shiver
    for t,k,s_ in nudge:v=np.maximum(lag-t,0);k=A([k[0],0,k[-1]],float);F+=(s_*np.exp(-v/down)*np.sin(om*v))[:,None]*k/np.linalg.norm(k)
    W=_lean(up[None],F)*(z[:,None]**1.3)
    if hold is not None and hold[1]>0:
        to=A(hold[0],float);Ph=(.30+.70*z)[:,None];go=np.zeros(3);sh=min(np.linalg.norm(to-X[0])/l[-1]*1.015,1.)
        for _ in range(14):
            J=bend(W*(1-hold[1])+Ph*go);y=A([np.interp(sh,z,J[:,k]) for k in range(3)]);arm=y-J[0];go=go+np.cross(arm,to-y)/((arm@arm)*(.30+.35*sh)+1e-6)*.8
        k=np.ones(n)*hold[1]
        if letgo is not None:v=np.maximum(T-letgo-.03*z,0);k=hold[1]*np.exp(-v/down)*(np.cos(om*1.25*v)+np.sin(om*1.25*v)/(om*1.25*down))
        W=W*(1-np.clip(k,0,1))[:,None]+Ph*go*k[:,None]
    J=bend(W);from scipy.interpolate import CubicSpline;m=49;t=np.linspace(0,1,m);path=CubicSpline(z,J)(t);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    v=e-path;v/=np.linalg.norm(v,axis=1,keepdims=True);w0=np.cross(tg,v);w0/=np.linalg.norm(w0,axis=1,keepdims=True)+1e-9;nn=np.cross(w0,tg);hw=wide*size*(.62+.38*np.sin(np.pi*np.minimum(t*1.25+.12,1)))*np.clip((1.02-t)/.42,.02,1)**.9;o=np.zeros((3*m,12),f4)
    for k,(x,lift) in enumerate(((-1,0.),(0,-.30),(1,0.))):o[k::3,:3]=path+w0*(x*hw)[:,None]+nn*(lift*hw)[:,None];nv=nn-w0*(x*.45);o[k::3,3:6]=nv/np.linalg.norm(nv,axis=1,keepdims=True)
    col=A([.060,.185,.022])*(1-t[:,None])+A([.30,.50,.060])*t[:,None];o[:,6:9]=np.repeat(col,3,0);o[1::3,6:9]*=1.35;o[:,9]=.38;o[:,10]=shine*np.repeat(.35+.65*t,3);o[:,11]=1;i=np.arange(m-1)*3;return o,np.concatenate([np.stack([i,i+1,i+3],1),np.stack([i+1,i+4,i+3],1),np.stack([i+1,i+2,i+4],1),np.stack([i+2,i+5,i+4],1)]).astype(np.uint32)
