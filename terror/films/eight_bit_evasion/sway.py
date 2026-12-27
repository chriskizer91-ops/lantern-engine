"""living plants. the ferns, grasses, foxgloves, heather ... of a wood near one place move: a breathing wind, gusts that run through them as a wave, a rustle where something small hides,
   tips that part and swing back where somebody runs unseen, stems that make room for a head. and they can stop dead: the wood holds its breath.

   s=Sway(w,(x,z),radius,clumps=[clump('fern',(x,z),4,seed,curls=False)],clear=[(x,z,r)])      once per shot (2 to 5 s; the wood itself is not built again and its light stays as it is)
   show(w,T,him,far=[s.mesh(T,wind=.5,shakes=[shake(x,z,.28,1.,at=t0)],push=None,stop=None)])      each picture, before the picture is painted

   a gust:                 wind=dict(strength=.5,gusts=[(t,1.)])      it reaches the middle (x,z) at t and rolls on as a wave; the stems swing back past their place and settle. there are no gusts unless you write them
   somebody in the ferns:  shakes=[shake(x,z,.28,.7,at=t0)]           six shoves on the song's six ticks
   somebody runs unseen:   shakes=[runs([(t0,x0,z0),(t1,x1,z1)])]
   her head comes up:      push=peep(head,c,s,out=(t_up,t_down))      once per shot. head(t) gives (middle of her head, eye, eye, nose)
   the wood holds its breath: stop=t  or stop=(from,until)            all swing up to rest, nod once, and are still .6 s later. hard=True: frozen where they are
   his blade of grass:     line=behind(P0,eye,ground=w.y); blade(line,eye,T,of=s,wind=the same wind,breath=breathing(T),stop=the same stop)

   How it is done: the plants are not copied. Their faces are taken out of the fixed wood's search tree and put into a small one of their own, and their corners are moved where they are, in the
   painter's memory. So they keep the stuff they are made of, their bounced light, their shadows, and with no wind the picture is the same to the last bit. mesh() therefore gives an EMPTY (v,f): it
   has already moved the wood. A picture that never asks for mesh() gets every plant back in its old place. Ask for it in the same picture, before or inside show()."""
import math,contextlib,ctypes as ct,numpy as np
import pit,pine as PN
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A=np.array;D=pit.D;f4=np.float32
def ss(a,b,x):k=np.clip((x-a)/(b-a),0.,1.);return k*k*(3-2*k)
NONE=lambda:(np.zeros((0,12),f4),np.zeros((0,3),np.uint32))
#            how far the tips give way, how fast it swings back and forth (per second), how long it goes on swinging (seconds), how much its leaves tremble
KIND=dict(fern=(1.0,1.9,.50,1.),bracken=(.85,1.8,.50,1.),shield=(.9,2.8,.40,.8),grass=(1.25,2.3,.45,.6),rush=(1.05,2.2,.45,.5),tuft=(1.2,3.0,.32,.5),foxglove=(.46,1.25,.80,1.),rosette=(.22,2.4,.35,.5),
          heather=(.55,2.4,.42,.5),berry=(.55,2.2,.45,1.),bramble=(.42,1.6,.55,1.),sapling=(.20,1.25,.65,.0),seedling=(.55,2.6,.42,.0),sorrel=(.8,3.0,.36,.8),strawberry=(.7,3.0,.36,.8),violet=(.7,3.0,.36,.8),
          wintergreen=(.45,3.0,.34,.5),club=(.35,3.0,.32,.0),watercress=(.8,2.4,.42,.9),sprout=(.7,3.4,.32,.6))
RIDERS=('dew','ant','beetle','fly','damselfly','snail','woodlouse','seed')          # small things that may sit on a leaf: they go with it
TICKS=(.0,.075,.15,.22,.295,.37)                                                    # the six quick ticks of the song (kit8.SIX)
NT,DT=56,1/28                                                                       # how far back the stems remember the air: 2 seconds
CHEEK=1.08                                                                          # a body bends a stem no further than this (60 degrees): it rests against her cheek
NWAY=12                                                                             # ways a stem can lean, for the walls
K=9                                                                                 # joints in every stem
# ================================================================ the painter's memory
_sig=lambda n,r,*a:(lambda f:(setattr(f,'restype',r),setattr(f,'argtypes',a),f)[2])(getattr(D,n))
_vp,_ui,_sz,_i=ct.c_void_p,ct.c_uint,ct.c_size_t,ct.c_int
_geo=_sig('rtcGetGeometry',_vp,_vp,_ui);_buf=_sig('rtcSetSharedGeometryBuffer',None,_vp,_i,_ui,_i,_vp,_sz,_sz,_sz);_cg=_sig('rtcCommitGeometry',None,_vp);_cs=_sig('rtcCommitScene',None,_vp);_ns=_sig('rtcNewScene',_vp,_vp);_ng=_sig('rtcNewGeometry',_vp,_vp,_i);_qs=_sig('rtcSetSceneBuildQuality',None,_vp,_i);_qg=_sig('rtcSetGeometryBuildQuality',None,_vp,_i);_ud=_sig('rtcSetGeometryUserData',None,_vp,_vp);_at=_sig('rtcAttachGeometryByID',None,_vp,_vp,_ui);_de=_sig('rtcDetachGeometry',None,_vp,_ui);_re=_sig('rtcReleaseGeometry',None,_vp);_in=_sig('rtcSetGeometryInstancedScene',None,_vp,_vp);_tr=_sig('rtcSetGeometryTransform',None,_vp,_ui,_i,_vp);_up=_sig('rtcUpdateGeometryBuffer',None,_vp,_i,_ui);_err=_sig('rtcGetDeviceError',_i,_vp);_rs=_sig('rtcReleaseScene',None,_vp)
OUT=np.uint32(0xffffffff);HARD=(PN.BRK,PN.WOD,PN.STO,PN.HBARK,PN.DUFF);LOOSE=('twig','cone','barkflake','acorn','resin','pebbles','needles','seed','moss','velvet','lichen','liverwort')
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
        s.dev,s.top,s.stat=q[0],q[1],q[2];s.mv=s.mf=0;s.keep={};s.owner=None;s.want=False;s.scene=s.inst=None;s.views();mood,commit,shot=w.mood,w.commit,w.shot;s.fresh=False
        # a new picture begins after one was painted, or when film.picture sets the light. then the plants go home, unless somebody moves them. (fresh: moved, but not in the picture yet: a scene may still set its own light in between)
        def mood_(*a,**k):s.want=s.want or not s.fresh;return mood(*a,**k)
        def shot_(*a,**k):s.want=True;s.fresh=False;return shot(*a,**k)
        def commit_():
            if s.want and s.owner is not None:s.owner.home()
            s.want=s.fresh=False;return commit()
        w.mood,w.commit,w.shot=mood_,commit_,shot_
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
    def leave(s):
        """the wood as it was built: nothing planted in it, nothing taken away, nothing moves"""
        s.owner.lay(s.owner.rest,s.owner.nrest);s.owner.still=True;s.owner=None;s.held=fix=np.array(s.F[:s.nf],np.uint32)
        for g,(a,b) in enumerate(((0,s.ns),(s.ns,s.nf))):G=_geo(s.stat,g);_buf(G,0,0,0x5003,fix.ctypes.data,a*12,12,b-a);_cg(G)
        _cs(s.stat)
        if s.scene is not None:_de(s.top,1);_re(s.inst);_rs(s.scene);s.scene=s.inst=None
        _cs(s.top);assert _err(s.dev)==0
    def survey(s,ask):
        """asks the painter while nothing is there but ground, stone and wood (no plants, no twigs): ask() may call s.w.probe"""
        L=s.w.pieces;small=A([q['piece'] in KIND or q['piece'] in RIDERS or q['piece'] in LOOSE for q in L]);ok=np.isin(s.fm[:s.nf],HARD)&~small[s.w.facepiece]|(A([q['piece']=='ground' for q in L])[s.w.facepiece]);only=np.where(ok[:,None],s.F[:s.nf],OUT).astype(np.uint32);now=s.idx[0] if s.owner is not None else np.array(s.F[:s.nf],np.uint32)
        def lay(x):
            for g,(a,b) in enumerate(((0,s.ns),(s.ns,s.nf))):G=_geo(s.stat,g);_buf(G,0,0,0x5003,x.ctypes.data,a*12,12,b-a);_cg(G)
            _cs(s.stat)
        lay(only);out=s.scene is not None
        if out:_de(s.top,1)
        _cs(s.top)
        try:return ask()
        finally:
            lay(now);s.held=now
            if out:_at(s.top,s.inst,1)
            _cs(s.top)
    def ground(s,x0,z0,nx,nz,h):
        """how high the bare ground is, under stones and roots"""
        X,Z=np.meshgrid(x0+np.arange(nx)*h,z0+np.arange(nz)*h,indexing='ij');X,Z=X.ravel(),Z.ravel();H=np.full(nx*nz,np.nan);t=np.full(nx*nz,3.);todo=np.arange(nx*nz)
        for _ in range(30):
            o=s.w.probe(np.c_[X[todo],t[todo],Z[todo]],(0,-1,0));hit=o[:,6]>=0;ok=hit&(o[:,7]==PN.DUFF);H[todo[ok]]=o[ok,1];go=hit&~ok;t[todo[go]]=o[go,1]-.004;todo=todo[go]
            if not len(todo):break
        b=np.isnan(H);H[b]=-9.;return H.reshape(nx,nz).astype(f4)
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
        low=base[:,1]-roots[cp,1]<.075*scale[cp];dv=np.diff(mid,axis=0);dv/=np.linalg.norm(dv,axis=1,keepdims=True)+1e-9;tn=np.r_[0,np.arccos(np.clip((dv[1:]*dv[:-1]).sum(1),-1,1)),0];tn[ra]=0;tn[rb-1]=0;turned=np.add.reduceat(tn,ra);roll=lng&(turned>3.6)&(length>.03)&np.isin(kinds[cp],('fern','bracken','shield'))          # a young fern shoot, still rolled up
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
        for c in range(nc):
            if par[c]>=0:roll[c]|=roll[par[c]]
        s.curl=roll[lab][one]          # one yes or no for each corner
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
        hc=home[lab];isg=~chain[hc];vg=num[hc[isg]];r=p[isg]-s.gb[vg];s.gl=np.zeros(s.ng);np.maximum.at(s.gl,vg,np.linalg.norm(r,axis=1));s.gd=np.stack([np.bincount(vg,r[:,k],s.ng) for k in range(3)],1).astype(float);s.gd/=np.linalg.norm(s.gd,axis=1,keepdims=True)+1e-9;s.gw=np.zeros(s.ng);np.maximum.at(s.gw,vg,np.linalg.norm(r-(r*s.gd[vg]).sum(1)[:,None]*s.gd[vg],axis=1));s.gw=np.minimum(s.gw*.75,.05).astype(f4);s.gl,s.gd=s.gl.astype(f4),s.gd.astype(f4);nl=np.zeros(max(s.nc,1));ok=s.gp>=0;np.maximum.at(nl,s.gp[ok],s.gl[ok]);s.wide=(nl*.55).astype(f4)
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
    c=np.cross(d,F);l=np.linalg.norm(c,axis=-1,keepdims=True);q=(d*F).sum(-1,keepdims=True);q=np.where(q<0,q/(1-1.8*np.minimum(q,0)),q);return c/(l+1e-9)*np.arctan2(l,1+q)          # one that points right into the wind holds against it, else it would whirl round
def _noise(x,seed=0):
    """soft random line, -1..1"""
    i=np.floor(x);f=x-i;h=lambda n:np.modf(np.abs(np.sin(n*127.1+seed*311.7+1.3))*43758.5453)[0]*2-1;f=f*f*(3-2*f);return h(i)*(1-f)+h(i+1)*f
# ================================================================ what can happen to them
def clump(kind,place,n=5,seed=1,wide=None,size=1.,wood=None,turn=None,curls=True):
    """n plants of one kind, copied from the wood to a new place (x,z), standing close together: Sway(w,...,clumps=[clump('fern',(.9,2.2),4,3)]). wide: how far apart they stand (metres, half across); wood='C': take them from another wood. curls=False: without the young shoots that are still rolled up (they like to sit on an eye like a monocle: leave them out where a face comes up)"""
    return dict(curls=curls,kind=kind,place=tuple(place),n=n,seed=seed,wide=wide,size=size,wood=wood,turn=turn)
def shake(x,z,r=.28,strength=1.,at=0.,ticks=None):
    """a rustle that begins at the time `at`: something small sits or turns in there. ticks: when each little shove comes, seconds after `at` (default: the song's six quick ticks, TICKS). ticks=(0,): one single shove. three ferns one after the other, further and further away: strength 1, .7, .45"""
    return (x,z,r,strength,at,tuple(ticks) if ticks is not None else TICKS)
_stopped=lambda stop:tuple(stop) if isinstance(stop,(tuple,list)) else (stop,None)
def _still(stop):
    """how much air there is at time t (1 as always, 0 none) when the wood holds its breath"""
    t0,t1=_stopped(stop);return lambda t:1-ss(t0-.03,t0+.10,t)+(ss(t1,t1+.8,t) if t1 is not None else 0.)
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
class _Room(list):
    """bodies and clear views; axis: the middle of the eyes and of the head, places that do not wander, so that no stem changes its mind which side it opens to"""
    axis=None
def peep(head,lens,of,out=None,r=.115,eye=.034,nose=.028,top=None,soft=.075):
    """a head that comes up between the leaves, for push=: head(t) gives (middle of the head, eye, eye, nose) in the world at time t.
       the leaves open only as far as she fills them, and rest against her cheeks; and the straight way from each eye (and the nose) to the lens is free from just before the eyes come over the leaves until both are under them again.
       lens: cam() or its place · of: the Sway · out=(from,until): between these times her eyes are free, however high the leaves are (give it whenever you know the times; without it the way opens when her eyes are about to come over the leaves, and in high ferns that may be never) · r: how big the head is, half across (fox cub .115) · eye, nose: how much round them stays free · top: how high the leaves close (height in the world; default of.leaves(x,z)) · soft: larger = the leaves open earlier and more gently"""
    e=A(lens,float)[:3];memo={};was={}
    def at(k):          # (k: hundredths of a second)
        if k not in was:
            was[k]=[A(q,float) for q in head(k/100)]
            while len(was)>600:was.pop(next(iter(was)))
        return was[k]
    at_y=lambda t:A([max(at(int(i))[1][1],at(int(i))[2][1]) for i in t])
    def push(t):
        k=round(t*100)
        if k not in memo:
            m,a,b,n=(A(q,float) for q in head(t));g=round(t*10);far=[(at((g+j)*10),1+math.cos(math.pi*((g+j)/10-t)/.75)) for j in range(-7,8)] if out is None or None in out else [(at(round((out[0]+(out[1]-out[0])*j/6)*100)),1.) for j in range(7)];y=of.leaves(m[0],m[2]) if top is None else top;z=y if top is not None else y-.16*(y-of.w.y(m[0],m[2]));o=_Room();h=A([(x[1][1]+x[2][1])/2 for x,_ in far]);h=np.maximum(h-h.max()+.05,1e-5)*A([max(x,1e-6) for _,x in far]);o.axis=[(A(x)*h[:,None]).sum(0)/h.sum() for x in([(x[1]+x[2])/2 for x,_ in far],[x[0] for x,_ in far])];q=float(np.clip((m[1]+r-(y-.7*r))/(1.5*r),0,1));up=max(max(at(k+j)[1][1],at(k+j)[2][1]) for j in(-3,0,3,6));nose_up=max(at(k+j)[3][1] for j in(-3,0,3,6))          # opened in time, not by how high she is: what will look over the leaves in a moment has a free way now
            here=out is not None and (out[0] is None or t>=out[0]-.01) and (out[1] is None or t<=out[1]+.01)
            if here:q=max(q,.8)
            if q>0:o.append((m,r*q**.6))
            v=1. if here else ss(z-.012,z+.004,up) if out is None else 0.
            v2=1. if here else ss(z-.012,z+.004,nose_up) if out is None else 0.;P_=[];far_=lambda x,Q,d:all(np.linalg.norm(x[1]-q_[1])+np.linalg.norm(x[2]-q_[2])>d for q_ in Q)          # the way is opened for everywhere her face goes while she is out (without out=: in the quarter of a second around now): a stem that has bowed out of the way stays down until she has gone, and does not swing up through her look in between
            if here and None not in out and out[1]-out[0]<=4:
                if 'way' not in memo:
                    t_=np.arange(round(out[0]*100),round(out[1]*100)+6,6);y_=at_y(t_);g=of.w.y(m[0],m[2]);g+=max(.03,(y_.max()-g)*.5);t_=t_[y_>g];d=.045          # (not for the first moment when she is still deep in the leaves: they would have to lie flat for it, and stay so)
                    while True:
                        P_=[]
                        for i in t_:
                            if far_(at(i),P_,d):P_.append(at(i))
                        if len(P_)<=8:break
                        d*=1.3
                    memo['way']=P_,g
                P_,g=memo['way'];P_=P_+([[m,a,b,n]] if max(a[1],b[1])>g and far_([m,a,b,n],P_,.03) else [])
            elif v>0 or v2>0:
                floor=of.w.y(m[0],m[2])+.03 if out is not None else z-.012
                for j in(0,-8,8,-16,16,-24,24):
                    i=k+j if out is None else int(round(np.clip(k+j,-1e9 if out[0] is None else out[0]*100,1e9 if out[1] is None else out[1]*100)));x=at(i) if j or i!=k else [m,a,b,n]
                    if max(x[1][1],x[2][1])>floor and far_(x,P_,.045):P_.append(x)
            for x in P_:
                    if v>0:o+=[view(x[1],e,eye*(.5+.5*v)),view(x[2],e,eye*(.5+.5*v))]
                    if v2>0 and nose:o.append(view(x[3],e,nose*(.5+.5*v2)))
            memo[k]=o
            while len(memo)>400:memo.pop(next(q_ for q_ in memo if q_!='way'))
        return memo[k]
    push.soft=soft;return push
class Sway:
    def __init__(s,w,center=(0.,2.),radius=2.4,kinds=tuple(KIND),clumps=(),clear=(),seed=0,curls=True):
        """center (x,z), radius: the plants that move. clumps: from clump(). clear: [(x,z,r)] no plants there at all in this shot. curls=False: no rolled up fern shoots among the wood's own ferns either"""
        s.w=w;st=s.st=_Stage.of(w)
        if st.owner is not None and not st.owner.still:st.owner.home()          # (the shot before may have left its plants bent: they are measured upright)
        d=w.dir;I0=np.fromfile(d+'i.u32',np.uint32).reshape(-1,3);pc0=np.fromfile(d+'piece.u16',np.uint16);U0=w.raw[3];here=np.zeros(len(w.pieces),bool);here[np.unique(w.facepiece)]=True;s.center=A(center,float);s.radius=radius;s.seed=seed;L=w.pieces
        can=[i for i,q in enumerate(L) if here[i] and q['piece'] in KIND and not q['far']];out=[i for i in can if any(math.hypot(L[i]['x']-x,L[i]['z']-z)<r for x,z,r in clear)];ids=[i for i in can if i not in set(out) and L[i]['piece'] in kinds and math.hypot(L[i]['x']-center[0],L[i]['z']-center[1])<radius];s.ids=ids;mark=np.zeros(len(L),bool);mark[out]=True;s.gone=np.flatnonzero(mark[w.facepiece])
        if s.gone.size:                                     # drops and beetles on a plant that is not there go too
            v=np.unique(st.F[s.gone]);t=cKDTree(st.P[v]);ri=[i for i,q in enumerate(L) if here[i] and q['piece'] in RIDERS and any(math.hypot(q['x']-x,q['z']-z)<r+.5 for x,z,r in clear)]
            if ri:
                r,i=t.query(A([[L[k]['x'],L[k]['y']-PN.DROP_Y[w.letter],L[k]['z']] for k in ri]));mark[[k for k,q in zip(ri,r) if q<.015]]=True;s.gone=np.flatnonzero(mark[w.facepiece])
        parts=[];s.b=None;s.plants=[(L[i]['piece'],L[i]['x'],L[i]['z']) for i in ids]
        if ids:
            v,src,pl,f,tri=_pieces(st,w,I0,pc0,ids);root=A([[L[i]['x'],L[i]['y']-PN.DROP_Y[w.letter],L[i]['z']] for i in ids]);uq,sm=np.unique(src,return_inverse=True);s.b=_Body(st.P[v],U0[src][:,1],w.raw[4][src],sm,pl,tri,A([L[i]['piece'] for i in ids]),root,A([L[i]['scale'] for i in ids]))
            if not curls:k=s.b.curl[tri[:,0]];s.gone=np.r_[s.gone,f[k]];f=f[~k]
            parts.append((v,f))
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
        o=_Body(P1.astype(f4),t,R1,np.concatenate(src),pl,F1,A([kind]*c['n']),root,A(sc))
        if not c['curls']:k=~o.curl[F1[:,0]];F1,y,x,z,ar=F1[k],y[k],x[k],z[k],ar[k]
        s.b=o if s.b is None else s.b.join(o)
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
        # the air: every stem is a small spring. how much it still feels of the air a moment ago (rows: 0, DT, 2 DT ... seconds ago)
        if n:u=np.arange(NT)*DT;om=2*math.pi*s.f*1.02;ta=np.clip(s.tau*1.05,.42,.85);z=s.z[None,:,None]*s.lag[:,None,None];v=u[None,None]-z;h=np.where(v>0,np.exp(-np.maximum(v,0)/ta[:,None,None])*np.sin(om[:,None,None]*np.maximum(v,0)),0.)*(1-ss(NT*DT*.7,NT*DT,u));s.spring=(h/h.sum(2,keepdims=True)).astype(f4);q=r.uniform(0,6.28,(len(b.high)+1,3));s.own_ph=(q[b.plant]+r.normal(size=(n,3))*.45).astype(f4);s.own_f=(r.uniform(.30,.47,len(b.high)+1)[b.plant]).astype(f4)
        # nothing goes into the earth: each corner's own floor is the bare ground, not the stones and roots on it (else a tip that leans over a stone is lifted on top of it and the leaf grows)
        x0,z0=s.rest[:,0].min()-.35,s.rest[:,2].min()-.35;h=.05;nx,nz=int((s.rest[:,0].max()+.35-x0)/h)+2,int((s.rest[:,2].max()+.35-z0)/h)+2
        def ask():s.floor=(s.st.ground(x0,z0,nx,nz,h),x0,z0,h);s._walls()
        s.st.survey(ask);gy=s._ground(s.rest);s.low=np.where(s.rest[:,1]<gy+.004,s.rest[:,1]-gy-.0005,.003).astype(f4);of=np.concatenate([np.repeat(b.plant,K),b.gplant])[b.i0];s.low[A([q[0]=='watercress' for q in s.plants])[of]]-=.06          # (watercress may dip into the water)
    def _walls(s):
        """how far each stem may lean, each way, before it goes into a stone, a root or a trunk: (stems, NW ways). a stem stops there softly instead of being cut in two by the bark"""
        b=s.b;s.lim=np.full((b.nc,NWAY),9.,f4);m=np.flatnonzero((b.lev==0)&(b.L>.04))
        if not len(m):return
        k=A([4,5,6,7,8]);A_=np.linspace(0,1.25,8);X=b.X[m];d=X[:,1:]-X[:,:-1];zp=(s.z**1.35)[None,:,None];wide=b.wide[m][:,None]*.5+.006;free=np.full((len(m),NWAY),True);lim=np.full((len(m),NWAY),9.)
        for j in range(NWAY):
            a=2*math.pi*j/NWAY;ax=A([math.cos(a),0,math.sin(a)]);last=X[:,k]
            for i in range(1,len(A_)):
                w=(ax*A_[i])[None,None]*zp;at=X[:,:1]+np.cumsum(_turn(np.broadcast_to((w[:,1:]+w[:,:-1])*.5,d.shape),d),1);at=at[:,k-1];go=np.flatnonzero(free[:,j])
                if not len(go):break
                p,q=last[go],at[go];v=q-p;l=np.linalg.norm(v,axis=2)+1e-6;o=s.w.probe(p.reshape(-1,3),(v/l[...,None]).reshape(-1,3)).reshape(len(go),len(k),8);t=o[...,6];hit=(t>=0)&(t<l+wide[go])&(o[...,7]!=PN.DUFF);u=np.where(hit,np.clip((t-wide[go])/l,0,1),1.).min(1);x=hit.any(1);lim[go[x],j]=A_[i-1]+(A_[i]-A_[i-1])*u[x];free[go[x],j]=False;last=at
        lim=np.minimum(lim,np.minimum(np.roll(lim,1,1),np.roll(lim,-1,1))*1.25+.03);s.lim[m]=np.maximum(lim,.035)
    def _ground(s,p):
        H,x0,z0,h=s.floor;u=np.clip((p[:,0]-x0)/h,0,H.shape[0]-1.001);v=np.clip((p[:,2]-z0)/h,0,H.shape[1]-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j;return (H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
    def _wind(s,wind):
        if wind is None or wind is False:return None
        q=dict(strength=.5,dir=(1.,.25),gusts=(),speed=1.5,breath=1.,on=np.ones_like)
        if isinstance(wind,dict):q.update(wind)
        elif isinstance(wind,(tuple,list,np.ndarray)):q.update(dir=tuple(wind[:2]),strength=float(wind[2]) if len(wind)>2 else math.hypot(*wind[:2]))
        else:q['strength']=float(wind)
        d=A([q['dir'][0],0,q['dir'][-1]],float);q['d']=d/np.linalg.norm(d);return q
    def leaves(s,x,z,r=.28):
        """how high the leaves close round a place (x,z): the height, in the world, at which something inside comes in sight"""
        b=s.b;d=np.hypot(b.X[:,0,0]-x,b.X[:,0,2]-z);k=np.flatnonzero((d<r)&(b.lev==0)&(b.L>.08))
        return s.w.y(x,z)+.10 if not len(k) else float(np.percentile(b.X[k].max(1)[:,1],38))
    def _blow(s,T,q,x):
        """how hard it blows at time T (any shape) at places x (…,3): a slow breath, and gusts that travel with the wind"""
        d=q['d'];a=x[...,0]*d[0]+x[...,2]*d[2]-(s.center[0]*d[0]+s.center[1]*d[2]);c=-x[...,0]*d[2]+x[...,2]*d[0];p=T-a/q['speed']+.16*_noise(c*1.7+a*.6,3)+.05*_noise(c*5+a*3,8)          # the front of a gust is not a straight line
        g=q['breath']*(.15+.10*np.sin(2*math.pi*.19*p+.6*_noise(c*.8,4))+.05*np.sin(2*math.pi*.43*p+1.+c))
        if isinstance(q['gusts'],str):n=_noise(p/2.6,21)*.65+_noise(p/1.1,22)*.35;g=g+.85*ss(.05,.85,n)
        else:
            for t,*k in q['gusts']:u=p-t+.17;l=k[1] if len(k)>1 else .30;g=g+.88*(k[0] if k else 1.)*ss(-.34,.0,u)*(1-ss(l,l+.29,u))*(1+.10*np.sin(2*math.pi*2.3*u))          # it swells, presses, and lets go: then everything swings back past its place
        return g*q['strength']*q['on'](T)
    def _air(s,T,q):
        """what the stems feel of the wind at T, each as the spring it is: (n,K), and how it blows there now (n)"""
        b=s.b;t=T-np.arange(NT)*DT;x=s.mid.astype(f4);g=s._blow(t[None],q,x[:,None]).astype(f4);on=q['on'](t)*q['strength']*q['breath'];own=(.115*np.sin(2*math.pi*s.own_f[:,None]*t+s.own_ph[:,:1])+.060*np.sin(2*math.pi*s.own_f[:,None]*2.3*t+s.own_ph[:,1:2]))*on;side=(.13*np.sin(2*math.pi*s.own_f[:,None]*1.31*t+s.own_ph[:,2:3]))*on+.10*g*np.sin(2*math.pi*s.f[:,None]*.77*t+s.ph[:,None]*2);g=g*(1+.16*np.sin(2*math.pi*s.f[:,None]*t+s.ph[:,None]))+own
        return np.einsum('nk,nzk->nz',g.astype(f4),s.spring),np.einsum('nk,nzk->nz',side.astype(f4),s.spring),g[:,0]
    def _force(s,T,Tw,wind,shakes,i=None):
        """what every stem feels at time T: at each joint the air (it bends the tips) and what shoves it down between the leaves (it bends a stem from lower down), (n,K,6), and how excited its leaves are"""
        b=s.b;n=b.nc;F=np.zeros((n,K,6),f4);buzz=np.zeros(n,f4);z=s.z[None]
        if wind:
            g,side,now=s._air(Tw,wind);F[...,:3]+=g[...,None]*wind['d'][None,None].astype(f4)+side[...,None]*A([-wind['d'][2],0,wind['d'][0]],f4);buzz+=np.maximum(now,0)*.55+.20*wind['strength']**.5*wind['on'](Tw)          # its leaves are never quite still
        for e in shakes:
            if isinstance(e,dict):f,k=s._passing(T,e)
            else:f,k=s._rustle(T,e if len(e)>5 else (*e,TICKS))
            F+=f;buzz+=k
        return F,buzz
    def _rustle(s,T,e):
        """something small moves in there: a quick shove on every tick, this way and that, tips and leaves answer in the same picture. after the last one each stem swings at its own speed until it is quiet"""
        x,z,r,S,t0,tk=e;b=s.b;F=np.zeros((b.nc,K,6),f4);buzz=np.zeros(b.nc,f4)
        if T<=t0-.06 or T>t0+tk[-1]+3.5:return F,buzz
        d=np.hypot(b.X[:,:6,0]-x,b.X[:,:6,2]-z).min(1);w=1-ss(.45*r,1.25*r,d);k=np.flatnonzero(w>0)
        if not len(k):return F,buzz
        q=np.random.default_rng(int(abs(t0)*1000)+17);a0=q.uniform(0,6.28);n=len(tk);u=T-t0-np.minimum(d[k],.3)[:,None]*.05-s.z[None]*.018;v=np.zeros(u.shape+(3,));h=0.
        for j,o in enumerate(tk):
            a=a0+j*math.pi+q.uniform(-.55,.55);c=A([math.cos(a),0,math.sin(a)]);amp=(1.,.82,1.,.78,.88,1.)[j%6] if j<n-1 else .95;p=u-o-.012;up=np.exp(-(np.minimum(p,0)/.021)**2)          # it arrives on the tick
            if j<n-1:g=up*np.exp(-(np.maximum(p,0)/.052)**2)
            else:f_=s.f[k,None]*1.2;g=up*np.exp(-np.maximum(p,0)/(s.tau[k,None]*.75))*np.cos(2*math.pi*f_*np.maximum(p,0))
            v+=(g*amp)[...,None]*(c*.80+s.own[k,None]*(.42*(-1)**j));y=T-t0-o;h=h+amp*ss(-.02,.02,y)*math.exp(-max(y-.03,0)/(.07 if j<n-1 else .26))
        F[k]=((v*(S*w[k])[:,None,None]).astype(f4))@np.concatenate([np.eye(3)*.46,np.eye(3)*.30],1).astype(f4);buzz[k]+=S*w[k]*h;return F,buzz*1.15
    def _passing(s,T,e):
        """she runs by: the stems lean away and forward as she comes, and swing back when she has gone"""
        W=e['way'];b=s.b;t=np.linspace(W[0,0],W[-1,0],max(int((W[-1,0]-W[0,0])*90),2));px=_smooth(t,W[:,0],W[:,1]);pz=_smooth(t,W[:,0],W[:,2]);vx,vz=np.gradient(px,t),np.gradient(pz,t);F=np.zeros((b.nc,K,6),f4);buzz=np.zeros(b.nc,f4);r=e['r'];q=(s.mid[:,[0,2]]+b.X[:,0][:,[0,2]])/2;near=np.flatnonzero((q[:,0]>px.min()-r*3)&(q[:,0]<px.max()+r*3)&(q[:,1]>pz.min()-r*3)&(q[:,1]<pz.max()+r*3))
        if not len(near):return F,buzz
        dx,dz=q[near,0:1]-px[None],q[near,1:2]-pz[None];dd=np.hypot(dx,dz);j=dd.argmin(1);h=np.arange(len(near));d=dd[h,j];w=1-ss(.55*r,1.9*r,d);ok=(w>0);near,j,h,d,w=near[ok],j[ok],h[ok],d[ok],w[ok]
        if not len(near):return F,buzz
        v=np.stack([vx[j],0*j,vz[j]],1);sp=np.linalg.norm(v,axis=1,keepdims=True)+1e-6;v=v/sp;n=np.stack([dx[h,j],0*d,dz[h,j]],1)/(d[:,None]+.03);come=np.clip(2.0*r/sp[:,0],.10,.45);u=T-t[j][:,None]-s.lag[near,None]*.6*s.z[None];a=e['after'];u2=np.maximum(u-a,0);ta,om=s.tau[near,None]*1.0,2*math.pi*s.f[near,None];g=np.where(u<a,ss(-come[:,None],.02,u),np.exp(-u2/ta)*(np.cos(om*u2)+np.sin(om*u2)/(om*ta)))
        F[near,:,3:]=(g[...,None]*((n*1.05+v*.75+s.own[near]*.12)*(w*e['s'])[:,None])[:,None]).astype(f4);u=T-t[j];buzz[near]=e['s']*w*np.where(u<0,ss(-.16,0,u),np.exp(-np.maximum(u,0)/.32));return F,buzz*.6
    def _give(s,F):
        b=s.b;o=_lean(b.d[:,None],F[...,:3]*s.flex[:,None,None])
        if len(o):          # near a stone or a root it leans less and less that way, and stops before it
            t=o[:,-1];y=(np.arctan2(t[:,2],t[:,0])/(2*math.pi)*NWAY)%NWAY;i=y.astype(int)%NWAY;u=y-np.floor(y);n=np.arange(len(o));L=s.lim[n,i]*(1-u)+s.lim[n,(i+1)%NWAY]*u;a=np.linalg.norm(o,axis=2);o=o/(1+(a/L[:,None])**3)[...,None]**(1/3)
        o=o*(s.z[None,:,None]**1.35)
        if np.any(F[...,3:]):o=o+_lean(b.d[:,None],F[...,3:]*np.sqrt(s.flex)[:,None,None])*(.42+.58*s.z[None,:,None])*np.where(b.lev>0,.35,1.)[:,None,None]
        return o.astype(f4)
    def _bend(s,F,balls=(),given=None):
        """from pushes to joints: turned stem by stem, so every stem keeps its length. gives the places of the joints and how each is turned. balls: bodies the stems make room for. given: how far each stem makes room, if that is known already"""
        b=s.b;X=b.X;n=b.nc;J=np.empty((n,K,3),f4);W=np.empty((n,K,3),f4);own=s._give(F);s.room=np.zeros((n,3),f4)
        for L in s.levels:
            q=b.par[L];base=X[L,0].copy();w0=np.zeros((len(L),3),f4);k=q>=0
            if k.any():base[k],w0[k]=s._on(J,W,q[k],b.ps[L][k],X[L][k,0])
            w=w0[:,None]+own[L];d=X[L,1:]-X[L,:-1];go=lambda w,i=slice(None):np.concatenate([base[i,None],base[i,None]+np.cumsum(_turn((w[:,1:]+w[:,:-1])*.5,d[i]),1)],1);at=go(w)
            if given is not None:
                i=np.flatnonzero(np.any(given[L],1))
                if len(i):w[i]+=s._fold(given[L[i]]);at[i]=go(w[i],i)
            elif len(balls):
                far=(X[L,-1]-X[L,0])*[2,0,2];far/=np.linalg.norm(far,axis=1,keepdims=True)+.02;arc=s.z*b.L[L][:,None];i,turn=s._make_room(at,far,arc,np.minimum(b.wide[L],.05)+.004,balls,lambda w1,i:go(w[i]+s._fold(w1),i),1.9,CHEEK,20,axis=getattr(balls,'axis',None),calm=(go(w0[:,None]+own[L]*0),lambda w1,i:go(w0[i,None]+s._fold(w1),i)))
                if len(i):w[i]+=s._fold(turn);at[i]=go(w[i],i);s.room[L[i]]=turn
            W[L]=w;J[L]=at
        return J,W
    def _fold(s,turn):
        """how a stem that makes room is bent: in its upper two thirds, up to CHEEK. what is more than that (it ducks out of a clear view) begins at the foot"""
        a=np.linalg.norm(turn,axis=1)[:,None];return ((turn/(a+1e-9))[:,None]*(np.minimum(a,CHEEK)*(.16+.84*ss(-.05,.80,s.z))+np.maximum(a-CHEEK,0)*(.8+.2*s.z))[...,None]).astype(f4)
    @staticmethod
    def _miss(x,ball):
        """how far a place lies outside a body (negative: inside), and the way out. a body is (from,to,radius there,radius here)"""
        a,c,ra,rc=ball;ab=c-a;t=np.clip(((x-a)@ab)/(ab@ab+1e-9),0,1);v=x-(a+t[...,None]*ab);return np.linalg.norm(v,axis=-1)-(ra+(rc-ra)*t),v,t
    def _make_room(s,at,far,arc,wide,balls,go,most,cheek=9.,steps=16,flat=True,axis=None,calm=None):
        """at (n,k,3): joints of stems. far: the way each leans by itself (not in the wind: or it would change its mind). every stem has ONE way out that does not depend on how high the body is: so it can never flip from side to side. a body bends it by the smallest angle that clears it, and never further than cheek (then it rests against it). before a clear view it ducks: it goes under the line to the lens, not over it, up to most. gives which ones, and the turn"""
        n=len(at);bodies,views=[q for q in balls if q[2]==q[3]],[q for q in balls if q[2]!=q[3]];groups=[(g,m) for g,m in((bodies,cheek),(views,most)) if g];need=np.zeros(n);out=np.zeros((n,3));skin=np.clip((arc-.015)/.07,0,1)          # the foot of a stem may stand under the body
        still=lambda ball:calm is not None and ball[2]!=ball[3]          # whether a stem stands in a clear view is asked of the stem in still air, a finger's width more: or a breath of wind would make it duck and come up again
        for ball in balls:
            m,v,t=s._miss(calm[0] if still(ball) else at,ball);pen=np.maximum(wide[:,None]+.012*still(ball)-m,0)*skin;p=pen.max(1);need=np.maximum(need,p)
            if not flat:k=np.flatnonzero(p>0);a,c,ra,rc=ball;ab=(c-a);l=np.linalg.norm(ab);rr=max(ra,rc);w=(v[k,0]*.45+v[k,at.shape[1]//2]*.55)/rr*1.5+far[k]*.75;out[k]+=(w if l<.02 else v[k,0]/(np.linalg.norm(v[k,0],axis=1,keepdims=True)+rr*.4)*1.3+ab/l+far[k]*.25)*p[k][:,None]
        i=np.flatnonzero(need>0)
        if not len(i):return i,out[i]
        if flat:
            foot=at[i,0]*[1,0,1];f=far[i]*[1,0,1];w=np.zeros((len(i),3))
            if bodies:c=(np.mean([q[0] for q in bodies],0) if axis is None else axis[1])*[1,0,1];w=(foot-c)/bodies[0][2]*1.1+f*.9
            if views:          # toward the lens and to the side it stands on. one that stands behind her goes back, not over her face
                c=(np.mean([q[0] for q in views],0) if axis is None else axis[0])*[1,0,1];l=np.mean([q[1] for q in views],0)*[1,0,1]-c;l/=np.linalg.norm(l);sd=np.cross([0,1.,0],l);r=views[0][2]*2.2;v=(foot+f*.10)-c;o=(v@sd)/r+(f@sd)*1.1;o=o/(np.abs(o)+.22);k=np.clip((foot-c)@l/.05,-.8,1.);near=ss(3.2,1.4,np.abs(v@sd)/r);w=w*(1-near)[:,None]+near[:,None]*(l*(k*np.where(k>0,.45,1.))[:,None]+sd*(o*1.35)[:,None]+f*.2)
            w/=np.linalg.norm(w,axis=1,keepdims=True)+1e-6;ax=np.stack([w[:,2],0*w[:,0],-w[:,0]],1)
        else:w=out[i]/(np.linalg.norm(out[i],axis=1,keepdims=True)+1e-6);ax=np.cross(at[i,-1]-at[i,0],w);ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-6
        A_=np.linspace(0,most,steps);h=np.arange(len(i));D_=np.full((len(groups),len(i),steps),-9.);ang=np.zeros(len(i));x_=A_[1]
        for j,a in enumerate(A_):
            x=go((ax*a).astype(f4),i) if a else at[i];x_calm=x if calm is None or not views else calm[1]((ax*a).astype(f4),i)
            for q,(g,m) in enumerate(groups):
                if a<=m+1e-6:D_[q,:,j]=np.min([((s._miss(x_calm if still(ball) else x,ball)[0]-wide[i,None]-.012*still(ball))*skin[i]+(1-skin[i])*.02).min(1) for ball in g],0)
        for (g,m),D1 in zip(groups,D_):
            if g is bodies or not flat:free=D1>=0;j=free.argmax(1);p_=np.maximum(j-1,0);d0,d1=D1[h,p_],D1[h,j];a1=np.where(j>0,A_[p_]+x_*np.clip(-d0/(d1-d0+1e-9),0,1),0.);ang=np.maximum(ang,np.where(free.any(1),a1,A_[D1.argmax(1)]))          # the first angle that is free. if none is: where it is least in the way
            else:
                shut=D1<0;l=steps-1-shut[:,::-1].argmax(1);l=np.where(shut.any(1),l,-1);p_=np.clip(l,0,steps-2);d0,d1=D1[h,p_],D1[h,p_+1];a1=np.where(l>=0,A_[p_]+x_*np.clip(-d0/(d1-d0+1e-9),0,1),0.);a1=np.where(l==steps-1,A_[D1.argmax(1)],a1);j=np.clip(np.round(ang/x_).astype(int),0,steps-1);ang=np.where(shut[h,0]|shut[h,j],np.maximum(ang,a1),ang)          # all the way under it
        return i,ax*ang[:,None]
    def _on(s,J,W,q,ps,at):
        """where a place `at` on stem q (0..1 along it) has got to"""
        k=ps*(K-1);i=np.minimum(k.astype(int),K-2);u=(k-i)[:,None];X=s.b.X;c=X[q,i]*(1-u)+X[q,i+1]*u;w=W[q,i]*(1-u)+W[q,i+1]*u;return (J[q,i]*(1-u)+J[q,i+1]*u+_turn(w,at-c)).astype(f4),w.astype(f4)
    @staticmethod
    def _balls(push):
        """(place,radius) or (from,to,radius) or (from,to,radius there,radius here)"""
        o=_Room();o.axis=getattr(push,'axis',None)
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
            tip=_turn(w,b.gd*b.gl[:,None]).astype(f4);at=np.stack([g,g+tip*.55,g+tip],1);far=tip/(b.gl[:,None]+1e-6)*.3;i,turn=s._make_room(at,far,np.repeat(b.gl[:,None],3,1)*[0,.55,1]+[.0,.06,.09],b.gw+.003,balls,lambda w1,i:np.stack([g[i],g[i]+_turn(w1,tip[i])*.55,g[i]+_turn(w1,tip[i])],1),1.9,9.,9,False);w[i]+=turn.astype(f4);s.leafroom[i]=turn          # (turns add up well enough for leaves this small)
        return g,w
    def pose(s,T,wind=.5,shakes=(),push=(),stop=None,soft=None,only=False,hard=False):
        """the corners and their directions at time T, without touching the wood"""
        b=s.b;W0=s._wind(wind);Tw=T;E=Es=1.
        if stop is not None and not hard:          # the air stands still: everything swings up to its own place, one small last nod, and then nothing moves
            t0,t1=_stopped(stop);on=_still(stop)
            if W0:W0['on']=on
            Es=float(1-ss(t0+.26,t0+.62,T));E=float(ss(t1,t1+.4,T)) if t1 is not None and T>=t1 else Es
        elif stop is not None:
            t0,t1=_stopped(stop);h=.16;hold=lambda t:t if t<t0 else t0+h*(lambda x:x-x**3+x**4/2)(min((t-t0)/h,1.));Tw=hold(T)          # time itself runs out in five pictures: nothing jumps, everything stays as it is
            if t1 is not None and T>t1:Tw=hold(t1)+(lambda x:h*3*(x**3-x**4/2) if x<1 else h*1.5+(T-t1-h*3))((T-t1)/(h*3))
        old,new=(list(shakes),[]) if stop is None else ([e for e in shakes if (e['way'][0,0] if isinstance(e,dict) else e[4])<t0],[e for e in shakes if (e['way'][0,0] if isinstance(e,dict) else e[4])>=t0]);dl=.075
        def push_(t,Tn):
            F,bz=s._force(t,t,W0,());F*=E;bz*=E
            for L,q,m in((old,t,Es),(new,Tn,1.)):
                if len(L) and m>0:f,k=s._force(q,q,None,L);F+=f*m;bz+=k*m
            return F,bz
        F,bz=push_(Tw,T)
        late=None;soft=soft or getattr(push,'soft',.11)
        if W0 or shakes:F2,_=push_(Tw-dl,T-dl)
        if callable(push):
            balls=s._balls(push(T));gs,gl=s._ahead(T,wind,shakes,push,stop,soft/2,hard)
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
    def _ahead(s,T,wind,shakes,push,stop,d,hard=False,h=2):
        """how far every stem and leaf makes room at time T, when the bodies are known at all times (push is a function of time): never less than it must, but it begins before the body is there and lets go after it, softly.
           (the greatest need within h steps, then a soft average over h steps: like a limiter for sound)"""
        j0=T/d;js=range(int(math.ceil(j0-2*h)),int(math.floor(j0+2*h))+1);G={}
        for j in js:
            q=push(j*d);key=(j,d,repr(s._balls(q)),repr(wind),repr(shakes),repr(stop),hard);got=s.memo.get(key)
            if got is None:
                got=s.pose(j*d,wind,shakes,q or (),stop,only=True,hard=hard) if len(s._balls(q)) else (None,None);s.memo[key]=got
                while len(s.memo)>60:s.memo.pop(next(iter(s.memo)))
            G[j]=got
        if all(g[0] is None for g in G.values()):return None,None
        o=[]
        for w in(0,1):
            z=np.zeros_like(next(g[w] for g in G.values() if g[0] is not None));V={j:z if g[0] is None else g[w] for j,g in G.items()};L={j:np.linalg.norm(v,axis=1) for j,v in V.items()};k=[j for j in js if abs(j-j0)<=h+1e-9];c=A([1+math.cos(math.pi*(j-j0)/h) for j in k]);c=c/c.sum();size=sum(a*np.max([L[i] for i in range(j-h,j+h+1) if i in L],0) for a,j in zip(c,k));way=sum((1+math.cos(math.pi*(j-j0)/(2*h)))*v for j,v in V.items());l=np.linalg.norm(way,axis=1);o.append((way*(size/(l+1e-6)*ss(0,.02,l))[:,None]).astype(f4))
        return o
    def lay(s,p,n):s.st.P[s.v]=p;s.st.N[s.v]=n
    def home(s):
        if len(s.gone) or np.any(s.moving>=s.st.nf):return s.st.leave()          # (planted clumps belong to the pictures that ask for them, and to no others)
        if len(s.v) and not s.still:s.lay(s.rest,s.nrest);s.st.moved();s.still=True
    still=True
    def mesh(s,T,wind=.5,shakes=(),push=(),stop=None,soft=None,hard=False):
        """moves the plants to where they are at time T (seconds) and gives an empty mesh for show(far=[...]).
           wind: how strong (0 nothing, .5 a soft day, 1 a windy one), or (dx,dz) or (dx,dz,strength), or dict(strength=.5,dir=(dx,dz),speed=1.4 metres a second,breath=0..1,gusts=[(when it reaches the middle, how strong 0..1.4[, how long .30])]). gusts='auto': now and then one by itself, by luck
           shakes: [shake(x,z,radius,strength,at=time)] a rustle on the song's six ticks; [runs([(t,x,z),...])] somebody runs through
           push: what the stems make room for. a head that comes up: peep(...). anything else: a function of time that gives a list of bodies, lambda t:[body(fox_at(t)),view(eyes_at(t),camera)]: so they part softly before it is there. each body (place,radius) or (from,to,radius). a plain list works too, but then nothing is softened between two pictures
           soft: how early the stems begin to part and how late they let go (seconds, about twice this; peep brings its own)
           stop: a time, or (from,until): the wood holds its breath. the wind falls, every plant swings up to its own place with one small nod, and .6 s later nothing moves. hard=True: everything stops within five pictures where it is, leaning"""
        s.st.put(s)
        if s.b is None:s.st.want=False;s.st.fresh=True;return NONE()
        if getattr(s,'new',None) and getattr(s,'lit',None)!=s.w.now:s._light()
        s.lay(*s.pose(T,wind,shakes,push,stop,soft,hard=hard));s.st.moved();s.still=False;s.st.want=False;s.st.fresh=True;return NONE()
def _smooth(t,T,X):
    from scipy.interpolate import PchipInterpolator as Q
    return Q(T,X)(t) if len(T)>2 else np.interp(t,T,X)
# ================================================================ the one blade of grass he hides behind
def behind(P,eye,high=.17,near=.12,ground=None):
    """where the blade must stand so that, seen from the camera (eye), it runs up exactly between his eyes: the line for blade(). high: how far it reaches above them, near: how far in front of him (0..1 of the way to the camera). ground: w.y"""
    from terror8 import EYE
    eye=A(eye,float);m=(P.out(P.body(EYE[0]))+P.out(P.body(EYE[1])))/2;p=m+(eye-m)*near;g=ground(p[0],p[2]) if ground else P.at[1];l=A([(p[0]+.016,g-.01,p[2]),(p[0]-.004,g+.12,p[2]),(p[0]+.0045,p[1]+.02,p[2]),(p[0]-.022,p[1]+high,p[2]+.01)]);u=np.linspace(0,1,200)[:,None];q=l[0]*(1-u)**3+3*l[1]*u*(1-u)**2+3*l[2]*u*u*(1-u)+l[3]*u**3;l[:,0]+=p[0]-np.interp(p[1],q[:,1],q[:,0]);return [tuple(x) for x in l]          # (pushed a hair to the side, so that it is really the middle)
def breathing(T,every=2.4,seed=0.):
    """in through the nose, slowly, and out: -1 (in) .. 1 (out). for blade(breath=). give his body the same number: squash=1.06-.07*breathing(T)"""
    u=(T/every+seed)%1.;return float(-.8*math.sin(math.pi*u/.55)**2 if u<.55 else math.sin(math.pi*((u-.55)/.45)**.62)**1.5)
def _ribbon(path,hw,col,e,rough=.38,shine=0.,keel=.30,kind=1):
    """a leaf along a path (m,3), its broad side to the lens e. hw: half as wide, col: colour, both for each place"""
    m=len(path);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;v=e-path;v/=np.linalg.norm(v,axis=1,keepdims=True);w0=np.cross(tg,v);w0/=np.linalg.norm(w0,axis=1,keepdims=True)+1e-9;nn=np.cross(w0,tg);o=np.zeros((3*m,12),f4)
    for k,(x,lift) in enumerate(((-1,0.),(0,-keel),(1,0.))):o[k::3,:3]=path+w0*(x*hw)[:,None]+nn*(lift*hw)[:,None];nv=nn-w0*(x*.45);o[k::3,3:6]=nv/np.linalg.norm(nv,axis=1,keepdims=True)
    o[:,6:9]=np.repeat(col,3,0);o[1::3,6:9]*=1.35;o[:,9]=rough;o[:,10]=np.repeat(np.broadcast_to(shine,m),3);o[:,11]=kind;i=np.arange(m-1)*3;return o,np.concatenate([np.stack([i,i+1,i+3],1),np.stack([i+1,i+4,i+3],1),np.stack([i+1,i+2,i+4],1),np.stack([i+2,i+5,i+4],1)]).astype(np.uint32)
def _stick(path,r,col,n=8,rough=.4,kind=0):
    """a round thing along a path: a claw, a pine needle"""
    m=len(path);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;a=np.cross(tg,[.13,.31,.94]);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(tg,a);an=np.linspace(0,2*math.pi,n,endpoint=False);nv=(a[:,None]*np.cos(an)[None,:,None]+b[:,None]*np.sin(an)[None,:,None]).reshape(-1,3);o=np.zeros((m*n,12),f4);o[:,:3]=np.repeat(path,n,0)+nv*np.repeat(np.broadcast_to(r,m),n)[:,None];o[:,3:6]=nv;o[:,6:9]=np.repeat(np.broadcast_to(col,(m,3)),n,0);o[:,9]=rough;o[:,11]=kind;i,j=np.meshgrid(np.arange(m-1)*n,np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel();k=(j+1)%n;return o,np.concatenate([np.stack([i+j,i+k,i+n+j],1),np.stack([i+k,i+n+k,i+n+j],1)]).astype(np.uint32)
def _pile(L):
    b=np.cumsum([0]+[len(v) for v,_ in L]);return np.concatenate([v for v,_ in L]).astype(f4),np.concatenate([f+k for (_,f),k in zip(L,b)]).astype(np.uint32)
def _foot(X,L,e,wide,lean,g,q,seed=4):
    """how it grows out of the ground: a pale sheath, two short leaves, and a few dry needles over it"""
    r=np.random.default_rng(seed);p=X[0]+A([0,.01,0]);up=(X[2]-X[0])/np.linalg.norm(X[2]-X[0]);pale=A([.155,.205,.055]);green=A([.075,.200,.026]);o=[];bez=lambda P,m=14:(lambda u:P[0]*(1-u)**3+3*P[1]*u*(1-u)**2+3*P[2]*u*u*(1-u)+P[3]*u**3)(np.linspace(0,1,m)[:,None])
    for s,h,out,fw,wd in((1,.046,.013,.004,1.45),(-1,.058,.056,.022,.80),(1,.050,.078,.012,.74)):          # the sheath, and a leaf to each side
        a=p+g*(.0022 if wd>1 else .0008)-up*.02;c=out+lean*.03*s;P_=bez([a,a+up*(.02+h*.55),a+up*(.02+h*(1.02 if wd<1 else .9))+q*s*c*.35+g*fw*.4,a+up*(.02+h*(.80 if wd<1 else 1.18))+q*s*c+g*fw]);u=np.linspace(0,1,len(P_));o.append(_ribbon(P_,wide*wd*(.55+.45*np.sin(math.pi*np.minimum(u+.25,1)))*np.clip((1.02-u)/.6,.02,1)**.8,pale*(1-u[:,None])+green*u[:,None]*(1.25 if wd<1 else .9),e,.5,0.,.45))
    for k in range(13):          # needles
        a=r.uniform(-.75,.75)+(math.pi if r.random()<.5 else 0);d=q*math.cos(a)+g*math.sin(a);l=r.uniform(.030,.062);c=p+q*r.uniform(-.020,.020)+g*r.uniform(-.004,.020)+A([0,r.uniform(-.001,.0055),0]);t=np.linspace(-.5,.5,6)[:,None];o.append(_stick(c+d*t*l+A([0,1,0])*(t*r.uniform(-.012,.012)-t*t*.012),.00062*(1-.6*np.abs(t[:,0])),A([.455,.211,.064])*r.uniform(.4,1.4),4,.6))
    return o
def blade(line,eye,T=0.,sway=.3,breath=0.,hold=None,letgo=None,nudge=(),stop=None,size=.52,shine=.02,wide=.0145,wind=None,f=2.1,down=.22,of=None,him=None,guard=1.,foot=True,hard=False):
    """one thin blade of grass, its broad side to the camera, like act5.stalk but alive -> (v,f) for show(things=[...]).
       line: four places: the root, two that pull, the tip (behind(P,eye) finds them) · sway: how much it wavers by itself ·
       of=the Sway, wind=the same wind as in its mesh(): the blade feels every gust with the wood around it (it stands between his eyes and leans above and below them) ·
       breath: -1 he breathes in, 1 out (breathing(T)): at his mouth it bows aside, above his eyes the other way, and shivers. 1.5 is more ·
       hold=(place,how much 0..1): his claw holds it there (pinch(P) gives the place, grip() closes the claws round it) · letgo: the time he lets go: it whips back between his eyes, and what is above them swings out · nudge=[(time,(x,z),how hard)] ·
       him: his Pose in this picture, if he moves: then it stays between his eyes where they are now · guard: 1 it never stands before an eye, 0 it is free (nobody stands behind it) ·
       stop: as in mesh(): a time or (from,until) · foot: False: only the bare blade"""
    a,b,c,d=(A(q,float) for q in line);n=33;u=np.linspace(0,1,120)[:,None];q=a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];z=np.linspace(0,1,n);X=np.stack([np.interp(z*l[-1],l,q[:,k]) for k in range(3)],1);L=l[-1];e=A(eye,float)[:3];om=2*math.pi*f
    ye=c[1]-.02;long=min(1.,.20/max(d[1]-ye,.05)+.12);ze=float(np.clip(np.interp(ye,X[:,1],z),.15,.85));E=A([np.interp(ze,z,X[:,k]) for k in range(3)]);g=(e-E)*[1,0,1];g/=np.linalg.norm(g);q=np.cross([0,1.,0],g)          # g: toward the lens. q: to the right in the picture
    above=np.clip((z-ze)/(1-ze),0,1);S,G=np.zeros(n),np.zeros(n);air=_still(stop) if stop is not None and not hard else (lambda t:np.ones_like(t) if np.ndim(t) else 1.);Ek=1.
    if stop is not None:
        t0,t1=_stopped(stop)
        if hard:
            if T>t0 and (t1 is None or T<t1):T=t0+.16*(lambda x:x-x**3+x**4/2)(min((T-t0)/.16,1.))
        else:Ek=float(ss(t1,t1+.4,T)) if t1 is not None and T>=t1 else float(1-ss(t0+.26,t0+.62,T))
    # ---- the air
    lag=T-.13*z;w0=dict(d=A([1.,0,.2])/math.hypot(1,.2))
    if of is not None or isinstance(wind,(int,float,dict)) and wind is not False:
        if of is None:raise ValueError('blade(wind=...) needs of=the Sway')
        w0=of._wind(.5 if wind is None else wind)
        if w0:
            w0['on']=air;dt=1/60;t=T-np.arange(120)*dt;B=of._blow(t,w0,np.broadcast_to(X[0],(120,3)));k=w0['strength']*w0['breath']*air(t);B=B+(.10*np.sin(2*math.pi*.37*t+1.)+.05*np.sin(2*math.pi*.86*t))*k;C=.10*np.sin(2*math.pi*.29*t+2.)*k+.10*B*np.sin(2*math.pi*1.1*t);v=(np.arange(120)*dt)[None]-.10*z[:,None];h=np.where(v>0,np.exp(-np.maximum(v,0)/.42)*np.sin(2*math.pi*1.45*np.maximum(v,0)),0);h/=h.sum(1,keepdims=True);B,C=h@B,h@C;wd=w0['d'];S+=B*(wd@q)-C*(wd@g);G+=B*(wd@g)+C*(wd@q);sway=sway*.35
    elif isinstance(wind,(tuple,list,np.ndarray)):w0=dict(d=A([wind[0],0,wind[-1]],float));w0['d']/=np.linalg.norm(w0['d'])
    if sway:p_=sway*air(lag);m=(.10+.16*np.sin(2*math.pi*.31*lag)+.07*np.sin(2*math.pi*.83*lag+1.))*p_;o=.06*np.sin(2*math.pi*.47*lag+2.)*p_;S+=m*(w0['d']@q)+o;G+=m*(w0['d']@g)
    for t,k,s_ in nudge:v=np.maximum(lag-t,0);k=A([k[0],0,k[-1]],float);k/=np.linalg.norm(k);m=s_*np.exp(-v/max(down,.05)/1.4)*np.sin(om*v);S+=m*(k@q);G+=m*(k@g)
    # ---- he lets go: it whips back between his eyes, and only what is above them swings on
    k=0.;belly=0.
    if hold is not None and hold[1]>0:
        k=float(hold[1]);to=A(hold[0],float);far=float((to-X[0])@q-(E-X[0])@q*np.clip((to[1]-X[0,1])/(E[1]-X[0,1]),0,1))
        if letgo is not None and T>letgo:
            v=T-letgo;k*=float((1-np.clip(v/.078,0,1))**1.35);v=np.maximum(v-.045-.05*above,0);m=np.exp(-v/down)*np.sin(om*v)*np.clip(far/.07,-1.,1.);S-=1.05*m*above**.5;G+=.42*np.abs(np.clip(far/.07,-1.,1.))*np.exp(-v/down)*np.sin(om*1.2*v);belly=.010*float(m[0])
    S,G=np.arctan(1.25*S)*Ek,np.arctan(1.25*G)*Ek
    # ---- turned into how far each bit of it leans: S to the side, G toward the lens. where his eyes are it stays in the gap
    gd=float(np.clip(guard,0,1));cant=z**1.3;ks=S*(gd*above**.75+(1-gd)*cant);kg=G*cant
    y=np.minimum(z/ze,1);wv=np.where(z<ze,1.32*(math.pi*np.cos(math.pi*y)*(1-.6*y)-.6*np.sin(math.pi*y)),-1.66)*(1-.5*np.exp(-((z-ze)*L/.036)**2))/(ze*L)          # an S whose still point is the gap between his eyes: turned by this, it stands one metre aside at the height of his tummy
    if breath:
        br=max(breath,0.);m=(br*(.0125+.0022*math.sin(2*math.pi*6.2*T))-.0065*max(-breath,0.))*air(T)*Ek;ks=ks+wv*m*np.where(z<ze,1.,1.+(1.25*long-.6)*np.minimum(above*3,1));ks=ks+.05*long*br*np.sin(2*math.pi*6.2*(T-.10*z))*above*Ek;kg=kg+(.16*br-.10*max(-breath,0.))*cant*Ek
    ks=ks+wv*belly*(z<ze);bump=2*math.pi/(ze*L)*np.sin(2*math.pi*np.minimum(z/ze,1))*(z<ze)*.5;ks=ks+gd*bump*.013*float(np.interp(ze*.6,z,S))          # his tummy height leans with the wind
    aS,aG=np.cross([0,1.,0],q),np.cross([0,1.,0],g);W=aS*ks[:,None]+aG*kg[:,None]
    def bend(W):
        J=X.copy();J[1:]=X[0]+np.cumsum(_turn((W[1:]+W[:-1])*.5,X[1:]-X[:-1]),0);return J
    if k>0:          # up to his claw it bends, there it has a little kink, and above it the free end stands up again
        sh=min(np.linalg.norm(to-X[0])/L*1.012,1.);Ph=np.where(z<sh,.22+.78*(z/sh)**1.1,1.-.50*ss(sh-.01,sh+.045,z)+.20*ss(sh+.05,1.,z))[:,None];go=np.zeros(3)
        for _ in range(16):
            J=bend(W*(1-k)+Ph*go);y=A([np.interp(sh,z,J[:,i]) for i in range(3)]);arm=y-J[0];go=go+np.cross(arm,to-y)/((arm@arm)*(.30+.35*sh)+1e-6)*.8
        W=W*(1-k)+Ph*go*k
    # ---- the gap: seen from the lens it may move a hair to each side, no more
    if gd>0:
        M=E
        if him is not None:from terror8 import EYE;M=(him.out(him.body(EYE[0]))+him.out(him.body(EYE[1])))/2;r=(M-e);M=e+r*((E-e)@g)/(r@g)
        gap=float((M-E)@q);on=gd*(1-k)**2*(1-ss(.030,.060,abs(gap)));C=np.where(z<ze,.5*math.pi*np.sin(math.pi*np.minimum(z/ze,1)),0.)/(ze*L)          # a push at the height of his eyes that leaves the way it leans there as it is
        for _ in range(3):
            J=bend(W);r=J-e;at=r[:,1]/np.maximum(-(r@g),1e-3);i=np.flatnonzero((at[1:]>=(M-e)[1]/-((M-e)@g))&(at[:-1]<(M-e)[1]/-((M-e)@g)))
            if not len(i) or on<=0:break
            i=i[0];w_=((M-e)[1]/-((M-e)@g)-at[i])/(at[i+1]-at[i]+1e-9);p_=J[i]*(1-w_)+J[i+1]*w_;x=float((p_-M)@q);want=.0020*math.tanh(x/.0020)-.0010*float(np.clip(breath,0,1))*Ek;W=W+aS*(C*(want-x)*on)[:,None]
    J=bend(W);from scipy.interpolate import CubicSpline;m=65;t=np.linspace(0,1,m);path=CubicSpline(z,J)(t);col=A([.060,.185,.022])*(1-t[:,None])+A([.30,.50,.060])*t[:,None];hw=wide*size*(.62+.38*np.sin(np.pi*np.minimum(t*1.25+.12,1)))*np.clip((1.02-t)/.42,.02,1)**.9;sh_=shine*(.35+.65*t)
    if not foot:return _ribbon(path,hw,col,e,.38,sh_)
    x=t*L;hw=hw*(.42+.58*ss(-.004,.050,x));k=(.75*(1-ss(.0,.050,x)))[:,None];col=col*(1-k)+A([.185,.235,.075])*k;dn=path[0]-path[1];dn/=np.linalg.norm(dn);path=np.concatenate([path[:1]+dn*q_ for q_ in(.030,.015)]+[path]);hw,sh_=np.r_[hw[0],hw[0],hw],np.r_[0,0,sh_];col=np.concatenate([col[:1],col[:1],col]);return _pile([_ribbon(path,hw,col,e,.38,sh_)]+_foot(X,L,e,wide*size*.55,float(np.interp(.2,z,S)),g,q))
def pinch(P,hand=1):
    """the place between his claws, in the world: for blade(hold=(pinch(P),1)). hand: 0 his right one (left in the picture), 1 his left one"""
    from terror import claws
    q=claws(P)[hand*6:hand*6+3];o=A(q[0][0]);return P.out(o+np.mean([A(c)-o for _,_,c in q],0)*.80)
@contextlib.contextmanager
def grip(w,P,eye,k=1.,hand=1,at=None):
    """his claws round the blade: one in front of it, two behind it, the tips close together. with grip(w,P,eye,k) as c: show(w,T,P,things=[blade(...),c]). k 0..1: how far they are closed. at: where the blade is (default pinch(P))"""
    from terror import claws
    Q=[[P.out(x) for x in c] for c in claws(P)[hand*6:hand*6+3]];B=pinch(P,hand) if at is None else A(at,float);g=(A(eye,float)[:3]-B)*[1,0,1];g/=np.linalg.norm(g);H=Q[0][0];d=(B-H)*[1,0,1];d/=np.linalg.norm(d)+1e-9;d=d-g*(d@g)*.6;d/=np.linalg.norm(d);z=P.size;first=int(np.argmax([(c[2]-H)@g for c in Q]));o=[];up=A([0,1.,0]);u=np.linspace(0,1,11)[:,None];low=0
    for j,(a,m,t) in enumerate(Q):
        if j==first:m1,t1=B+g*.0125*z-d*.009*z+up*.004*z,B+g*.0035*z+d*.0095*z+up*.001*z
        else:m1,t1=B-g*.0105*z-d*.008*z-up*(.001+.010*low)*z,B-g*.0028*z+d*(.0095-.002*low)*z-up*(.002+.009*low)*z;low+=1
        m,t=m*(1-k)+m1*k,t*(1-k)+t1*k;c=m*2-(a+t)*.5;p=a*(1-u)**2+2*c*u*(1-u)+t*u*u;v=u[:,0];o.append(_stick(p,.0047*z*np.clip(1-v,.03,1)**.9,A([.05,.035,.035])*(1-v[:,None]**.6)+A([.62,.50,.42])*v[:,None]**.6,10,.18,15))
    V=w.him.V0;old=[];i=0
    for kind,_,_,sl,b,_ in w.him.cl:
        if kind!='arm':continue
        if i//3==hand:old.append((sl,V[sl,:3].copy()));V[sl,:3]=b+(V[sl,:3]-b)*.02
        i+=1
    try:yield _pile(o)
    finally:
        for sl,v in old:V[sl,:3]=v
