"""the foxes that move: the cub (33 cm to the tips of her ears) and her mother (four times as big). one skeleton, one soft body, hair that is rooted in the skin and goes where the skin goes.
   the face is the face of the sleeping cub (cub.py): same head, cheeks, nose, brows, ears, the same sleeping lashes. new: eyes that look and blink, a mouth that opens, a neck, a body with legs that stay where they are put.

   fox=Fox('cub',ground=w.y)            # or 'mother'. ground(x,z): how high the ground is there (or a number, or None: flat, as high as `at`)
   v,f=fox.pose(at,yaw,**STAND)         # like Cub.pose: goes into show(things=[(v,f)])
   v,f=fox.pose(**fox.trot(T,...))      # what moves gives at and yaw too

   poses    STAND SIT CROUCH(play bow) STALK POUNCE TUCK LAND LIE CHIN SNIFF CURLED, and K_(knob=...) for your own; {**SIT,'jaw':.7} changes one
   between  change(T,(t,pose),(t,pose)...) with little steps · flow(T,...) without stopping · fox.laid(at,yaw,CURLED) on uneven ground
   her face    open 0..1 · smile 0..1 (cheeks and lower lids up; 1: laughing, eyes shut in two arcs) · jaw tongue brow gaze · open=0,smile=.5: smiles in her sleep · ready faces to mix in: STARTLED CURIOUS · seen=the lens, when she is seen from the side
   on her way  fox.trot fox.walk fox.run fox.sneak (T,way,yaw,t0=,to=(t1,metres)) · fox.pounce(T,t0,a,b,land=) · wiggle(T)
   the mother  fox.getup(u) · fox.stood(at,yaw) how to go on from there · fox.lower(u,at,yaw,to)
   him on her  fox.rider(fn,T,at,yaw,to=the lens) gives his whole Pose for show(him): he holds on to her real skin with hands and feet and comes a little late. on='head': at the edge of her brow · stiff, for stills: ride(P,fox.saddle(...)) or ride(P,fox.crown(...,fore=1))
   last     lag(fn,T) tail and ears come after · living(d,T) breath, blinks, ears · breathing(T) asleep
   where    fox.nose fox.eyes fox.face (at,yaw,**knobs). another size: fox.size=4.6 right after making her

   lengths are in the cub's metres and grow with size (the mother's 1 cm is 4 cm). angles in radians. yaw 0 looks at the camera (+z), +90 degrees looks to +x. of two (ears, eyes) and of four (front, front, hind, hind) the one at -x comes first."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../engine']
import numpy as np
from terror import _cones,_ball,rot,seg,_smin
from cub import _parts
A=np.array;FURK,EYEK,PLAINK=15,16,0
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((np.asarray(x,float)-a)/(b-a),0.,1.))
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
NW=6                             # how many bones may carry one place on the skin
H0=A([-.088,.121,.056])          # the middle of the old cub's head
RUST,CREAM,SOCK=A([.596,.123,.022]),A([.807,.605,.385]),A([.050,.024,.016])
def _under(c):
    """the skin between the hairs: the colour of the fur there, as dark as it is down at the roots"""
    k=np.clip(np.asarray(c)[...,2:3]/.30,0,1);return c*(SKIN*(1-k)+SKINW*k)
SKIN,SKINW,DULL=A([.112,.088,.100]),A([.22,.19,.17]),2.5          # under rust, under white; so rough that the sun leaves no grey sheen on it
# ---------------------------------------------------------------- how the two are built
KIND=dict(cub=dict(size=1.,leg=1.,long=1.,girth=1.,neck=1.,head=1.,tail=.255,fat=1.,hairs=36000,face=1.,sides=4,parts=4,fur=1.),
          mother=dict(size=4.,leg=1.34,long=1.22,girth=1.10,neck=1.45,head=.90,tail=.330,fat=1.08,hairs=104000,face=1.8,sides=3,parts=3,fur=.92,calm=.24))
B=['pelvis','loin','back','chest','neck','head']+[f'{n}{s}' for s in 'lr' for n in('arm','fore','hand')]+[f'{n}{s}' for s in 'lr' for n in('thigh','shin','hock','foot')]+[f'tail{k}' for k in range(5)]+['earl','earr','jaw']
BI={n:i for i,n in enumerate(B)}
UP=[-1,0,1,2,3,4]+[q for _ in 'lr' for q in(3,None,None)]+[q for _ in 'lr' for q in(0,None,None,None)]+[0]+[None]*4+[5,5,5];UP=[i-1 if q is None else q for i,q in enumerate(UP)]          # which bone hangs on which
class Rest:
    """the skeleton, standing. J: joints"""
    def __init__(s,k):
        dy=.102*(k['leg']-1);g=k['girth'];L=k['long'];s.k=k;s.dy=dy;J=s.J={};s.L=L
        J['pelvis']=A([0,.128+dy,-.030-.052*L]);J['loin']=A([0,.133+dy,-.030-.018*L]);J['back']=A([0,.135+dy,-.030+.017*L]);J['chest']=A([0,.135+dy,-.030+.056*L]);z=J['chest'][2]
        J['neck']=A([0,.146+dy,z+.022]);J['head']=J['neck']+A([0,.038,.030])*k['neck'];s.hs=k['head'];s.H=J['head']+A([0,.030,.032])*s.hs         # H: the middle of the head
        for sg,c in((-1,'l'),(1,'r')):
            q=k['leg'];J['arm'+c]=A([sg*.032*g,.026+.102*q,z+.018]);J['fore'+c]=A([sg*.036*g,.026+.052*q,z+.006]);J['hand'+c]=A([sg*.034*g,.024,z+.024]);J['toe'+c]=A([sg*.034*g,.0,z+.036])
            y=J['pelvis'];J['thigh'+c]=A([sg*.031*g,.024+.100*q,y[2]+.000]);J['shin'+c]=A([sg*.040*g,.034+.050*q,y[2]+.021]);J['hock'+c]=A([sg*.037*g,.004+.040*q,y[2]-.022]);J['foot'+c]=A([sg*.037*g,.016,y[2]-.010]);J['ball'+c]=A([sg*.037*g,.0,y[2]+.000])
        s.t0=J['pelvis']+A([0,.012,-.042]);s.td=unit(A([0,-.10,-1.]));s.tl=k['tail']*A([.17,.20,.21,.21,.21])
        p=s.t0
        for i in range(5):J[f'tail{i}']=p;p=p+s.td*s.tl[i]
        J['tailend']=p;s.paw=A([J['toel'],J['toer'],J['balll'],J['ballr']]);s.paw[:,1]=0
        s.hipy=J['pelvis'][1];s.chy=J['chest'][1]
    def shape(s,X):
        """how far a place is from her skin"""
        J=s.J;g=s.k['girth'];el=lambda c,r:(np.linalg.norm((X-c)/r,axis=1)-1)*min(r);sm=_smin;P,L,M,C=J['pelvis'],J['loin'],J['back'],J['chest'];l=s.L
        d=el(P+[0,-.002,-.004],A([.047*g,.050*g,.050]));d=sm(d,el((L+M)/2+[0,-.008*g,0],A([.045*g,.047*g,.058*l])),.03);d=sm(d,el(C+[0,-.006,.004],A([.047*g,.054*g,.049])),.03)
        d=sm(d,seg(X,J['neck']+[0,-.006,-.006],s.H+A([0,-.012,-.022])*s.hs,.047*g,.047*s.hs),.035)
        for sg,c in((-1,'l'),(1,'r')):
            a,b,h,t=J['arm'+c],J['fore'+c],J['hand'+c],J['toe'+c];leg=np.minimum(seg(X,a,b,.023*g,.0185*g),seg(X,b,h,.0185*g,.0150*g));f=el(t+[0,.0125,-.003],A([.0185*g,.0135,.0215]));f=np.minimum(f,np.min([el(t+[o*.0095*g,.0095,.013-.0035*abs(o)],A([.0068*g,.0090,.0105])) for o in(-1,0,1)],0)+0)
            d=sm(d,sm(leg,f,.008),.014)
            a,b,h,t,q=J['thigh'+c],J['shin'+c],J['hock'+c],J['ball'+c],J['foot'+c];leg=np.minimum(seg(X,a,b,.034*g,.0225*g),np.minimum(seg(X,b,h,.0225*g,.0145*g),seg(X,h,q,.0145*g,.0150*g)));f=el(t+[0,.0125,-.001],A([.0190*g,.0135,.0225]));f=np.minimum(f,np.min([el(t+[o*.0100*g,.0095,.016-.0035*abs(o)],A([.0070*g,.0090,.0105])) for o in(-1,0,1)],0));leg=sm(leg,el(a+A([sg*.002,-.016,.002]),A([.026*g,.040,.036])),.02)
            d=sm(d,sm(leg,f,.008),.014)
        u=np.clip(((X-s.t0)@s.td)/s.k['tail'],0,1);r=np.interp(u,[0,.12,.3,.55,.75,.9,1.],A([.0150,.0190,.0290,.0365,.0345,.0230,.0070])*s.k['fat']);d=sm(d,(np.linalg.norm(X-s.t0-(u*s.k['tail'])[:,None]*s.td,axis=1)-r)*.9,.012);return d
SEG=lambda s:[(s.J['pelvis']+[0,0,-.02],s.J['loin'],.047),(s.J['loin'],s.J['back'],.045),(s.J['back'],s.J['chest'],.045),(s.J['chest'],s.J['neck']+[0,-.004,-.006],.048),(s.J['neck'],s.J['head'],.045),(s.J['head'],s.H,.050)]+[q for c in 'lr' for q in((s.J['arm'+c],s.J['fore'+c],.0205),(s.J['fore'+c],s.J['hand'+c],.0165),(s.J['hand'+c],s.J['toe'+c]+[0,.010,.012],.015))]+[q for c in 'lr' for q in((s.J['thigh'+c],s.J['shin'+c],.028),(s.J['shin'+c],s.J['hock'+c],.0185),(s.J['hock'+c],s.J['foot'+c],.015),(s.J['foot'+c],s.J['ball'+c]+[0,.010,.016],.015))]+[(s.J[f'tail{k}'],s.J[f'tail{k+1}'] if k<4 else s.J['tailend'],.022) for k in range(5)]
def _few(w):
    """keep the strongest bones only, without a jump where one drops out"""
    i=np.argsort(-w,1)[:,:NW+1];w=np.take_along_axis(w,i,1);w=np.maximum(w[:,:NW]-w[:,NW:],0)+1e-9;return i[:,:NW],w/w.sum(1,keepdims=True)
def _skin(kind):
    """the skin, meshed once, and which bones carry it (heat that spreads over the skin from the nearest bone). kept in fox_<kind>.npz"""
    f=f'{HERE}/fox_{kind}.npz';R=Rest(KIND[kind]);key=repr(sorted((a,b) for a,b in KIND[kind].items() if a not in('size','hairs','face','sides','parts','fur')))+'v10'
    if os.path.exists(f):
        z=np.load(f)
        if str(z['key'])==key:return R,z['v'].astype(np.float64),z['n'].astype(np.float64)/127.,z['f'].astype(np.int64),z['i'].astype(np.int64),z['w'].astype(np.float64)/255.
    from skimage.measure import marching_cubes;from scipy.sparse import coo_matrix,diags;from scipy.sparse.linalg import splu
    h=.0027;lo=A([-.085,-.006,R.J['tailend'][2]-.02]);hi=A([.085,R.H[1]+.05,R.H[2]+.05]);n=((hi-lo)/h).astype(int);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;d=np.concatenate([R.shape(g) for g in np.array_split(G,20)]).reshape(n);v,q,_,_=marching_cubes(d.astype(np.float32),0.,spacing=(h,)*3);v=v+lo;e=.0015;g=unit(np.stack([R.shape(v+x)-R.shape(v-x) for x in np.eye(3)*e],1));S=SEG(R)
    D=np.stack([seg(v,a,b,r,r) for a,b,r in S],1);T=np.stack([seg(v,a,b,0,0) for a,b,r in S],1);D[:,5]+=.012
    for c,sg in(('l',-1),('r',1)):
        o=v[:,0]*sg<0
        for m in('arm','fore','hand','thigh','shin','hock','foot'):D[o,BI[m+c]]+=1
        for m,lo_ in(('arm',-.034),('thigh',-.026)):y0=R.J[m+c][1];D[:,BI[m+c]]+=.05*ss(lo_,lo_+.034,v[:,1]-y0)+.03*ss(.020,.008,v[:,0]*sg)          # the back belongs to the trunk, not to the legs
    near=D.argmin(1);dist=np.maximum(T[np.arange(len(v)),near],.006)
    E=v[q];W=[]
    for a in range(3):b,c=(a+1)%3,(a+2)%3;x,y=E[:,b]-E[:,a],E[:,c]-E[:,a];W.append((q[:,b],q[:,c],np.clip((x*y).sum(1)/(np.linalg.norm(cross(x,y),axis=1)+1e-14)*.5,.02,8.)))
    I=np.concatenate([w[0] for w in W]);K=np.concatenate([w[1] for w in W]);X=np.concatenate([w[2] for w in W]);m=len(v);La=coo_matrix((np.r_[X,X],(np.r_[I,K],np.r_[K,I])),shape=(m,m)).tocsr();La=diags(np.asarray(La.sum(1)).ravel())-La;ar=np.zeros(m);fa=np.linalg.norm(cross(E[:,1]-E[:,0],E[:,2]-E[:,0]),axis=1)/6;[np.add.at(ar,q[:,k],fa) for k in range(3)]
    Hh=ar*.30/dist**2;lu=splu((La+diags(Hh)).tocsc());P=np.zeros((m,len(S)));P[np.arange(m),near]=1;w=np.clip(lu.solve(P*Hh[:,None]),0,None)
    z=[R.J[n][2] for n in('loin','back','chest')];wd=(z[2]-z[0])*.55;c=np.stack([ss(-wd,wd,v[:,2]-a) for a in z],1);tr=w[:,:4].sum(1);w[:,:4]=np.stack([1-c[:,0],c[:,0]-c[:,1],c[:,1]-c[:,2],c[:,2]],1).clip(0)*tr[:,None]          # the back bends evenly
    i,w=_few(w)
    g_=f'{f[:-4]}.{os.getpid()}.npz';np.savez_compressed(g_,key=key,v=v.astype(np.float32),n=np.round(g*127).astype(np.int8),f=q.astype(np.uint16 if m<65535 else np.uint32),i=i.astype(np.uint8),w=np.round(w*255).astype(np.uint8));os.replace(g_,f);return _skin(kind)
# ---------------------------------------------------------------- turning things
def cross(a,b):
    if a.ndim==1 and b.ndim==1:x,y,z=a.tolist();u,v,w=b.tolist();return A([y*w-z*v,z*u-x*w,x*v-y*u])
    return np.cross(a,b)
def quat(R):
    """from a turned frame (3x3) to four numbers"""
    m=R;t=m[0,0]+m[1,1]+m[2,2]
    if t>0:s=math.sqrt(t+1)*2;q=[.25*s,(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s]
    elif m[0,0]>m[1,1] and m[0,0]>m[2,2]:s=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2;q=[(m[2,1]-m[1,2])/s,.25*s,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s]
    elif m[1,1]>m[2,2]:s=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2;q=[(m[0,2]-m[2,0])/s,(m[0,1]+m[1,0])/s,.25*s,(m[1,2]+m[2,1])/s]
    else:s=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2;q=[(m[1,0]-m[0,1])/s,(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,.25*s]
    q=A(q);return q/np.linalg.norm(q)
def qmul(a,b):
    w,x,y,z=a[...,0],a[...,1],a[...,2],a[...,3];W,X,Y,Z=b[...,0],b[...,1],b[...,2],b[...,3];return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def frame(a,b,side):
    """a frame along a bone: its second axis runs along it, its first stays as near to `side` as it can"""
    y=unit(b-a);x=unit(side-y*(side@y));return np.stack([x,y,cross(x,y)],1)
def axis(u,a):
    u=u/np.linalg.norm(u);K=A([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
def bend(a,c,l1,l2,to,out,low=-9.,rad=0.):
    """the joint between a and c. `to`: which way it points; if it would go into the ground (low+rad) it swings out to the side instead. longer than the leg: the leg stretches a little"""
    d=c-a;L=np.linalg.norm(d)+1e-9;Lm=(l1+l2)*.998;k=Lm*.07;st=L/(Lm-k*math.exp(-(L-Lm+k)/k)) if L>Lm-k else 1.;l1,l2=l1*st,l2*st;u=d/L;x=(l1*l1-l2*l2+L*L)/(2*L);x=np.clip(x,-l1,l1);h=math.sqrt(max(l1*l1-x*x,0.));m=a+u*x;e=unit(to-u*(to@u));v=cross(u,e);v=v*(1 if v@out>=0 else -1);p=m+e*h;g=low+rad
    if p[1]<g and h>1e-5:
        R_=math.hypot(e[1],v[1])
        if R_>1e-6:
            f=math.atan2(v[1],e[1]);ac=math.acos(np.clip((g-m[1])/(h*R_),-1,1));up_=(f-ac)%(2*math.pi);dn=(-f-ac)%(2*math.pi);k=float(ss(0,.5,dn));t=min(up_,.75)*k-min(dn,.75)*(1-k);p=m+(e*math.cos(t)+v*math.sin(t))*h;p=A([p[0],max(p[1],g),p[2]])
    return p,st
# ---------------------------------------------------------------- hair
def _onskin(V,N,F,n,r,w=None):
    ar=np.linalg.norm(cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
    if w is not None:ar=ar*w
    k=r.choice(len(F),n,p=ar/ar.sum());b=r.dirichlet([1,1,1],n);return k,b,(V[F[k]]*b[:,:,None]).sum(1),unit((N[F[k]]*b[:,:,None]).sum(1))
def _dye(c,r):
    """the cub's own way of colouring a hair: darker at the root, light at the tip"""
    w=r.random(len(c))[:,None];return c*A([.60,.62,.7])*(.75+.5*w),np.clip(c*A([1.25,1.55,1.7])+A([.05,.035,.02])*w*np.clip(c[:,:1]*3,0,1),0,.92)
class Fox:
    def __init__(s,kind='cub',ground=None,hairs=None,seed=3):
        k=dict(KIND[kind]);s.kind=kind;s.k=k;s.size=k['size'];s.ground=ground;s.R,V,N,F,wi,ww=_skin(kind);s.G=[];r=np.random.default_rng(seed);R=s.R;s.nv=0
        s._body(V,N,F,wi,ww,hairs or k['hairs'],r);s._head(r);s._close()
    # .......................................................... building
    def _add(s,o,f,root,bone,w=None,per=1,tag=0,soft=None,nm=None):
        """o: vertices (n*per,12) in the standing pose; every `per` of them hang on one root. bone: which bones (n,4) or one"""
        o=np.asarray(o,np.float32);n=len(o)//per;bone=np.broadcast_to(np.asarray(bone).reshape(-1,1),(n,NW)) if np.ndim(bone)<2 else bone
        if w is None:w=np.tile(np.eye(NW)[0],(n,1))
        s.G.append(dict(o=o,f=np.asarray(f)+s.nv,root=np.asarray(root,np.float64).reshape(n,3),b=bone.astype(np.int64),w=w,per=per,tag=np.broadcast_to(tag,n),soft=soft,nm=np.zeros((n,3)) if nm is None else nm));s.nv+=len(o)
    def _hair(s,p,d,L,rad,bd,col,tip,bone,w=None,tag=0,r=None,rough=.42,n=None,m=None,nm=None):
        n=n or s.k['sides'];m=m or s.k['parts'];sd=unit(cross(d,r.normal(size=d.shape)));g,f=_cones(p,d,sd,L,rad,bd,col,tip,rough,FURK,n,m);s._add(g,f,p,bone,w,(m+1)*n,tag,soft=(np.repeat(np.linspace(0,1,m+1)**2,n)[None]*L[:,None]).astype(np.float32),nm=nm)
    def _region(s,p):
        """what colour the fur has here (standing pose)"""
        J=s.R.J;R=s.R;g=s.k['girth'];r=np.random.default_rng(8);n=len(p);j=(r.random(n)-.5);x,y,z=p.T;c=np.tile(RUST,(n,1));mix=lambda k,to:c*(1-k[:,None])+to*k[:,None]
        tail=((p-R.t0)@R.td)/s.k['tail'];ist=(z<R.t0[2]-.004)&(tail>.03)
        # white: throat, chest, belly
        low=J['chest'][1]-y;ven=(p-J['neck'])@A([0,-.61,.79]);ch=ss(.004,.020,ven+j*.008)*ss(-.004,.012,z-J['chest'][2]-.006-.35*np.clip(-low,-.02,.03)+j*.010)*ss(.046*g,.030*g,np.abs(x)+j*.010+.016*ss(.000,.030,-low))*(y>.05+R.dy*.9);be=ss(.026*g,.036*g,low+j*.008)*ss(.032*g,.020*g,np.abs(x)+j*.008)*(y>.050+R.dy*.85)
        c=mix(np.clip(np.maximum(ch,be),0,1)*(~ist),CREAM);c=mix(ss(.000,.014,-y+R.J['pelvis'][1]-.040+j*.01)*ss(-.010,.010,-(z-J['pelvis'][2])-.030)*(~ist)*.0,CREAM)
        # dark socks
        q=s.k['leg'];leg=(y<.074*q)&~ist;top=np.where(z>J['back'][2]-.02,.055,.046)*q;c=mix(ss(.012,-.008,y-top+j*.016)*leg,SOCK)
        # the tail: rust, a few dark hairs, white tip
        c=mix(ss(.57,.70,tail+j*.14)*ist,CREAM);return c,tail,ist
    def _body(s,V,N,F,wi,ww,n,r):
        J=s.R.J;q=s.k['fur'];c,_,_=s._region(V);o=np.zeros((len(V),12),np.float32);o[:,:3]=V-N*.0012;o[:,3:6]=N;o[:,6:9]=_under(c);o[:,9]=DULL;s._add(o,F,V,wi,ww)
        hs=s.R.hs;FC=V[F].mean(1);inn=np.linalg.norm((FC-s.R.H)/(A([.080,.072,.072])*hs),axis=1)<.93;y=FC[:,1];paw=ss(.05,.02,y);k,b,p,nm=_onskin(V,N,F,n,r,np.where(inn,0,1.)*(1+1.1*paw)*(1+.8*ss(J['pelvis'][2]-.03,J['loin'][2],FC[:,2])*ss(J['chest'][2]+.03,J['back'][2],FC[:,2])*ss(-.03,.0,y-J['back'][1])));W=(np.eye(len(B))[wi[F[k]]]*ww[F[k]][:,:,:,None]*b[:,:,None,None]).sum((1,2));i,w=_few(W);c,tail,ist=s._region(p);x,y,z=p.T;legw=W[:,6:20].sum(1);front=W[:,6:12].sum(1);low=ss(.075,.045,y);dn=A([0,-1.,-.10]);bk=A([0,-.22,-1.]);ta=s.R.td
        comb=bk*(1-legw)[:,None]+dn*legw[:,None]+A([0,-.35,0])*ss(.02,.045,np.abs(x))[:,None]*(~ist)[:,None];ch=ss(-.002,.018,z-J['chest'][2])*(1-low);comb=comb*(1-ch[:,None])+(A([0,-1.,-.28])+np.stack([x*6,0*x,0*x],1))*ch[:,None];comb[ist]=ta+np.stack([0*x,0*x,0*x],1)[ist];foot=ss(.030,.016,y);comb=comb*(1-foot[:,None])+A([0,-.25,.6])*foot[:,None]
        tp=(ist*ss(.80,.93,tail))[:,None];comb=comb-nm*(comb*nm).sum(1,keepdims=True)*(1-tp);comb=unit(comb);out=np.where(ist,.42-.34*ss(.70,.95,tail),np.where(y<.05,.30,.50))[:,None];d=unit(nm*out+comb*.88+r.normal(size=(n,3))*.15)
        L=.0165*(1-legw)+.0125*legw;L=L*(1-low)+.0068*low;L=L*(1-foot)+.0040*foot;L=np.where(ist,np.interp(tail,[0,.15,.4,.8,1.],[.014,.020,.027,.028,.030]),L);wh=(c[:,2]>.2)&~ist;L=np.where(wh&(ch>.3),.0215,L);L=np.where(wh&(ch<=.3)&(y>.05),.0125,L);L=L*(.7+.6*r.random(n))*q
        col,tip=_dye(c,r);dk=(~wh)&(~ist)&(y>.07)&(r.random(n)<.12);tip=np.where(dk[:,None],c*.35,tip);sw=c[:,0]<.2;tip=np.where(sw[:,None],c*2.2+A([.018,.012,.010])*r.random(n)[:,None],tip)
        s._hair(p,d,L,(.00055+.00035*r.random(n))*(.85 if s.kind=='mother' else 1.),nm*-.32+A([0,-.12,0])+r.normal(size=(n,3))*.12,col,tip,i,w,0,r,nm=nm)
    def _head(s,r):
        """the old cub's head, lifted out as it is"""
        V,N,C,F,L=_parts();N=unit(N);hs=s.R.hs;to=lambda p:(p-H0)*hs+s.R.H;s.to=to;m=np.isin(L,(2,3,4,5,6,7));ix=np.cumsum(m)-1;F=ix[F[m[F].all(1)]];V,N,C,L=V[m],N[m],C[m],L[m];hb=BI['head'];q=s.k['face']
        o=np.zeros((len(V),12),np.float32);o[:,:3]=to(V-N*.0015);o[:,3:6]=N;o[:,6:9]=_under(C);o[:,9]=DULL;nose=L==6;o[nose,6:9]=[.012,.010,.012];o[nose,9]=.16;o[nose,:3]=to(V[nose])
        def chin(p,l):
            x,y,z=(p-H0).T;k=ss(-.0365,-.0425,y)*ss(.010,.040,z)*ss(.062,.036,np.abs(x))*(l==2);n=len(p);b=np.tile([hb,BI['jaw']]+[hb]*(NW-2),(n,1));return b,np.stack([1-k,k]+[0*k]*(NW-2),1),k
        bb,bw,_=chin(V,L);s._add(o,F,to(V),bb,bw,tag=np.where(np.isin(L,(3,7)),L,0))
        n=int(27000*q);lf=L[F[:,0]];k,b,p,nm=_onskin(V,N,F,n,r,(lf!=6)*1.+(lf==7)*1.5);c=(C[F[k]]*b[:,:,None]).sum(1);l=lf[k];from scipy.spatial import cKDTree;keep=np.ones(n,bool)
        for g in(2,3,4,5):
            a=L==g;d,i=cKDTree(V[a]).query(p+nm*.004);keep&=~((((p+nm*.004-V[a][i])*N[a][i]).sum(1)<-.003)&(l!=g)&(d<.05))
        for e in EYES:keep&=(np.linalg.norm(p-e-H0,axis=1)>ER*1.02)|(l==7)
        jaw=np.linalg.norm((p-H0-JAW)/A([.019,.012,.024]),axis=1)<1.;keep&=~(jaw&(l==4)&(nm[:,1]<-.75));bb,bw,ck=chin(p,l);keep&=~((l==2)&(p[:,1]-H0[1]<-.030)&(p[:,1]-H0[1]>-.0405)&(p[:,2]-H0[2]>.035)&(np.abs(p[:,0]-H0[0])<.024));bb,bw=bb[keep],bw[keep];p,nm,c,l=p[keep],nm[keep],c[keep],l[keep].copy();n=len(p);own=l!=7;a=L==7;d_,i_=cKDTree(V[a]).query(p);m=(l==2)&(d_<.0046);c[m]=C[a][i_[m]];l[m]=7
        lg=A([0,0,.010,.013,.005,.0045,0,.0085,0])[l]*(.7+.6*r.random(n))*(1 if q<1.5 else .9);comb=(p-A([-.09,.105,.175]))/.09;comb=comb-nm*(comb*nm).sum(1,keepdims=True);comb/=np.linalg.norm(comb,axis=1,keepdims=True)+1e-6;d=unit(nm*.55+comb*.85+r.normal(size=(n,3))*.16);col,tip=_dye(c,r)
        s._hair(to(p),d,lg*hs,(.00055+.00035*r.random(n))*hs*(1 if q<1.5 else .8),nm*-.35+A([0,-.12,0])+r.normal(size=(n,3))*.12,col,tip,bb,bw,np.where(np.isin(l,(3,7)),l,0),r,nm=nm)
        s._ears(r);s._whisk(r);s._corners(V,N,C,F,L,p[own],hb)
    def _corners(s,V,N,C,F,L,p,hb):
        """the forehead is bare in the corner between eye, brow and nose: a few hairs there. and under the brows too: those grow out only when a brow is lifted off the place it covers (hid)"""
        from scipy.spatial import cKDTree
        r=np.random.default_rng(12);big=s.kind=='mother';hs=s.R.hs;G=F[L[F[:,0]]==2];k,b,q,n=_onskin(V,N,G,60000,r);x,y,z=(q-H0).T;e=np.min([np.linalg.norm(q-E-H0,axis=1) for E in EYES],0);k=(z>.02)&(np.abs(x)>.004)&(np.abs(x)<.072)&(y>-.022)&(y<.044)&(cKDTree(p).query(q)[0]>(.0014 if big else .0017))&((e>ER*1.005)|(y>.0115));q,n,e=q[k],n[k],e[k]
        def over(l):          # which of them have a part of the kinds l over them
            T=V[F[np.isin(L[F[:,0]],l)]];a,u,v=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];o=np.zeros(len(q),bool)
            for i,(c,d) in enumerate(zip(q+n*.0004,n)):h=np.cross(d,v);t=(u*h).sum(1);t=np.where(np.abs(t)<1e-14,1e-14,t);w=c-a;f=(w*h).sum(1)/t;j=np.cross(w,u);g=(j@d)/t;m=(v*j).sum(1)/t;o[i]=((f>=0)&(g>=0)&(f+g<=1)&(m>0)&(m<.05)).any()
            return o
        fast=~over((3,4,5));q,n,e=q[fast],n[fast],e[fast];hid=over((7,))|(e<ER*1.005);keep=[];t=cKDTree(q);gone=np.zeros(len(q),bool)
        for i in range(len(q)):          # evenly, not in heaps
            if not gone[i]:keep.append(i);gone[t.query_ball_point(q[i],.00085 if big else .00105)]=True
        q,n,hid,e=q[keep],n[keep],hid[keep],e[keep];s.hidmin=np.where((e[hid]>ER*.95)&(np.abs(q[hid,0]-H0[0])<.031),.65,1e-3).astype(np.float32);c=RUST;cb=(q-A([-.09,.105,.175]))/.09;cb=unit(cb-n*(cb*n).sum(1,keepdims=True));d=unit(n*.55+cb*.85+r.normal(size=q.shape)*.16)
        for k in(~hid,hid):
            m=int(k.sum());col,tip=_dye(np.tile(c,(m,1)),r);s.hid0=sum(len(g['root']) for g in s.G);s._hair(s.to(q[k]),d[k],.0085*(.7+.6*r.random(m))*(.9 if big else 1)*hs,(.00055+.00035*r.random(m))*hs*(.8 if big else 1),n[k]*-.35+A([0,-.12,0])+r.normal(size=(m,3))*.12,col,tip,hb,None,0,r,nm=n[k])
    def _ears(s,r):
        to,hs=s.to,s.R.hs;s.ear=[]
        for sg,bn in((-1,'earl'),(1,'earr')):
            base,tip=H0+A([sg*.0435,.048,-.013]),H0+A([sg*.0640,.127,-.013]);ax=tip-base;h=np.linalg.norm(ax);ax/=h;fw=A([sg*.10,.10,1.]);fw=unit(fw-ax*(fw@ax));x=cross(ax,fw);s.ear.append((to(base-ax*.006),ax,fw,x,h*hs));nu,nv=15,13;u=np.linspace(-1,1,nu);v=np.linspace(-.10,1,nv);UU,VV=np.meshgrid(u,v);v1=np.clip(VV,0,1);w=.034*(1-v1**1.7)*(1+.25*np.sin(v1*3.1));P=(base+ax*(VV*h)[...,None]+x*(UU*w)[...,None]+fw*((UU**2*w*.62)-.012*np.sin(v1*3.14)-.004)[...,None]).reshape(-1,3);i=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:-1].ravel();F=np.concatenate([np.stack([i,i+1,i+nu],1),np.stack([i+1,i+nu+1,i+nu],1)]);Nn=np.zeros_like(P);fn=cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);[np.add.at(Nn,F[:,k],fn) for k in range(3)];Nn=unit(Nn);Nn*=np.sign((Nn@fw).mean())
            for side,cc in((1,A([.62,.36,.24])),(-1,A([.50,.11,.025]))):
                o=np.zeros((len(P),12),np.float32);o[:,:3]=to(P+Nn*side*.0012);o[:,3:6]=Nn*side;dk=np.clip((v1.ravel()-(.62 if side>0 else .30))/.3,0,1)[:,None];o[:,6:9]=cc*(1-dk*(.95 if side<0 else .55));o[:,9]=.7;s._add(o,F,to(P),BI[bn],tag=10)
                n=int((2600 if side<0 else 1500)*(1 if s.k['face']<1.5 else 1.8));k,b,p,nn=_onskin(P,Nn,F,n,r);nn=nn*side;vv=((p-base)@ax/h);d=unit(nn*.45+ax*.75+(x*np.sign((p-base)@x)[:,None])*.25+r.normal(size=(n,3))*.18);dk=np.clip((vv-(.55 if side>0 else .25))/.3,0,1)[:,None];c=(A([.45,.09,.02]) if side<0 else A([.75,.62,.48]))*(1-dk*(.96 if side<0 else .35));L=(.008 if side<0 else .013*np.clip(1.1-vv,.25,1)+.003)*(.7+.6*r.random(n));s._hair(to(p),d,L*hs,np.full(n,.00055*hs),nn*-.2,c,np.clip(c*1.5,0,.95),BI[bn],None,10,r,.45)
    def _whisk(s,r):
        """a fan on each side, from a little up to a little down, rooted in two rows, bent down at their ends"""
        big=s.kind=='mother';m=5 if big else 7;n=2*m;sg=np.repeat([-1,1],m);k=np.tile(np.linspace(-1,1,m),2);row=np.tile(np.arange(m)%2,2);p=H0+A([.0,-.014,.102])+np.stack([sg*(.0195+.0055*row),-.0010-.0055*k,-.004-.005*row],1);a=-.10-.43*k+r.normal(size=n)*.035;d=unit(np.stack([sg*np.cos(a),np.sin(a),.30-.16*row+.05*r.normal(size=n)],1));hs=s.R.hs;s.wh0=sum(len(g['root']) for g in s.G);s._hair(s.to(p),d,(.050+.012*r.random(n)-.010*np.abs(k))*hs,np.full(n,(.00019 if big else .00030)*hs),np.tile(A([0,-.30,-.10]),(n,1)),np.tile(A([.55,.5,.45]),(n,1)),np.tile(A([.9,.88,.85]),(n,1)),BI['head'],None,0,r,.3,4,8)
    def _close(s):
        """everything in one row, ready to be moved quickly"""
        q=s.G;s.root=np.concatenate([g['root'] for g in q]);s.b=np.concatenate([g['b'] for g in q]);s.w=np.concatenate([g['w'] for g in q]).astype(np.float32);s.tag=np.concatenate([g['tag'] for g in q]);s.nm=np.concatenate([g['nm'] for g in q]).astype(np.float32);s.V0=np.concatenate([g['o'] for g in q]);s.F0=np.concatenate([g['f'] for g in q]).astype(np.uint32);a=v=0;s.runs=[]
        for g in q:n=len(g['root']);p=g['per'];off=(g['o'][:,:3].reshape(n,p,3)-g['root'][:,None].astype(np.float32));s.runs.append((slice(a,a+n),slice(v,v+n*p),p,off,g['o'][:,3:6].reshape(n,p,3).copy(),g['soft']));a+=n;v+=n*p
        s.nm_=s.runs[0][4][:,0].astype(float);s.sad={};del s.G;s.er=[]
        for bn,(o,ax,fw,x,h) in zip(('earl','earr'),s.ear):m=np.flatnonzero(s.b[:,0]==BI[bn]);m=m[s.tag[m]==10];s.er.append((m,np.clip((s.root[m]-o)@ax/h,0,1)))
        s.brow=np.flatnonzero(s.tag==7);s.browx=1-1.7*np.clip((np.abs(s.root[s.brow,0]/s.R.hs)-.026)/.016,0,1);s.cheek=np.flatnonzero(s.tag==3);s.cheekx=np.sign(s.root[s.cheek,0])[:,None]*A([.0016,0,0])
        X=(s.root-s.R.H)/s.R.hs;s.puff=X[s.cheek]-np.stack([np.sign(X[s.cheek,0])*.054,-.010+0*s.cheek,.040+0*s.cheek],1)          # cheeks blown up grow from their middle
        # the brow patches slide over the forehead and take the fur round them along: which roots, how much, how far out (-1 at the nose end .. 1), and their hairs' colours, light and as the fur is
        m=np.flatnonzero((s.b[:,0]==BI['head'])&(np.abs(X[:,0])<.075)&(X[:,1]>-.005)&(X[:,1]<.068)&(X[:,2]>.018)&np.isin(s.tag,(0,7)));wn=2*(5 if s.kind=='mother' else 7);m=m[(m<s.wh0)|(m>=s.wh0+wn)];x,y=X[m,0],X[m,1];c=np.where(x[:,None]<0,A([.0272,.0283]),A([.0327,.0243]));t=(np.abs(x)-c[:,0])/.013;d=np.hypot((np.abs(t)-1).clip(0)*.013,y-c[:,1]);w=np.where(s.tag[m]==7,1.,np.exp(-(np.maximum(d-.003,0)/.012)**2)*ss(.0,.010,np.abs(x)));k=w>.01;s.bf=(m[k],w[k],np.clip(t[k],-1.4,1.4),X[m[k]])
        q=np.zeros(len(s.V0),bool)
        for a,v,p,*_ in s.runs:
            if p>1:q[v]=np.repeat(s.tag[a]==7,p)
        s.browv=np.flatnonzero(q);c=s.V0[s.browv,6:9];s.browc=(c,c*np.float32(RUST/A([.820,.450,.186])))
        i=np.flatnonzero(np.isin(s.b[:,0],[BI[f'tail{k}'] for k in range(5)]));d=s.root[i]-s.R.t0;u=d@s.R.td/s.k['tail'];s.tailr=(i,d-(u*s.k['tail'])[:,None]*s.R.td,u)
        # where the breath goes, and how much each root belongs to the trunk
        J=s.R.J;c=(J['back']+J['chest'])/2+A([0,-.012,0]);s.br=(np.exp(-(((s.root-c)/A([.07,.07,.085*s.R.L]))**2).sum(1))*np.isin(s.b[:,0],(0,1,2,3)))[:,None]*(s.root-c-A([0,.03,0]))
        zp,zc=J['pelvis'][2],J['chest'][2];c=(J['pelvis']+J['chest'])/2;d=s.root-c;W=np.zeros((len(s.root),len(B)),np.float32);[np.add.at(W,(np.arange(len(W)),s.b[:,j]),s.w[:,j]) for j in range(NW)];tr=W[:,:4].sum(1);k=ss(zp-.06,zp-.01,s.root[:,2])*ss(zc+.055,zc+.01,s.root[:,2])*(tr+W[:,4]+.6*(W[:,BI['thighl']]+W[:,BI['thighr']]+W[:,BI['arml']]+W[:,BI['armr']]));s.pl=np.stack([d[:,0]*.36,d[:,1]*.34,0*d[:,2]],1)*k[:,None]
        s.bl=np.stack([np.exp(-(((s.root-(J['arm'+c]*A([.80,1,1])+A([0,.026,-.004])))/A([.017,.030,.026]))**2).sum(1))*ss(J['back'][1]-.02,J['back'][1]+.02,s.root[:,1]) for c in 'lr'],1)*np.isin(s.b[:,0],(2,3,4,BI['arml'],BI['armr']))[:,None];fr=W[:,[i for i in range(4,len(B)) if FORE[i]]].sum(1);s.lz=np.zeros((len(s.root),3));s.lz[:,2]=tr*np.clip(s.root[:,2]-zp,0,zc-zp)+fr*(zc-zp)
        r=np.random.default_rng(1);m=620 if s.k['face']<1.5 else 900;s.lid=[(r.random(m),r.random(m),r.normal(size=(m,3))) for _ in range(4)];s.lash=[(np.repeat(np.linspace(-1,1,22),6)+r.normal(size=132)*.02,r.normal(size=(132,3))) for _ in range(2)];m=620 if s.k['face']<1.5 else 1000;s.jr=(r.random(m),r.random(m),r.normal(size=(m,3)));s.Fx=None
# ---------------------------------------------------------------- the face
ER=.0185;RL=ER*1.065                 # the eyeball, and the lids over it
EYES=[A([-.0345,.0115,.0583]),A([.0345,.0115,.0583])]          # seen from the middle of the head
HINGE,JAW=A([0,-.030,.024]),A([0,-.0355,.0560])
_skull=lambda x,y:.0765*np.sqrt(np.clip(1-(x/.0845)**2-(y/.0760)**2,.02,1))          # how far in front the forehead is, there
_snout=lambda x,y:.066+.0315*np.sqrt(np.clip(1-(x/.034)**2-((y+.015)/.026)**2,0,1))
_COMB=A([-.002,-.016,.119])
def _grid(n,m,off=0):i=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None]).ravel()+off;return np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)])
def _tube(e,rr,col,rough,n=6):
    tg=unit(np.gradient(e,axis=0));u=unit(cross(tg,A([0,.1,1.])));w=cross(tg,u);an=np.arange(n)/n*2*np.pi;m=len(e);g=np.zeros((n*m,12),np.float32);g[:,:3]=np.concatenate([e+(u*np.cos(q)+w*np.sin(q))*rr[:,None] for q in an]);g[:,3:6]=np.concatenate([u*np.cos(q)+w*np.sin(q) for q in an]);g[:,6:9]=col;g[:,9]=rough;i=np.arange(m-1);return g,np.concatenate([np.concatenate([np.stack([j*m+i,j*m+i+1,(j+1)%n*m+i],1),np.stack([j*m+i+1,(j+1)%n*m+i+1,(j+1)%n*m+i],1)]) for j in range(n)])
def _iris(p):
    """amber: gold in the middle, a dark rim, fine threads. p: places on a ball that looks to +z"""
    th=np.arctan2(np.hypot(p[:,0],p[:,1]),p[:,2]);an=np.arctan2(p[:,1],p[:,0]);fb=.5+.5*np.sin(an*41+3*np.sin(an*11))*np.sin(an*23+1.7);c=np.tile(A([.030,.014,.008]),(len(p),1));k=lambda a,b:np.clip((b-th)/(b-a),0,1)[:,None];q=np.clip((th-.49)/.40,0,1)[:,None];ir=(A([.66,.33,.045])*(1-q)+A([.42,.150,.014])*q)*(.80+.36*fb[:,None]);c=c*(1-k(.88,.94))+ir*k(.88,.94);return c*(1-k(.475,.505))+A([.004,.003,.003])*k(.475,.505)
_EB=_ball(A([0,0,0.]),1.,(1,1,1),.10,PLAINK,56);_EB[0][:,6:9]=_iris(_EB[0][:,:3].astype(float))
def _look(pupil,white):
    """the colours of the eyeball with the pupil so many times as wide, and white 0..1: the gold ring gets smaller and pale yellow-white shows all round it"""
    p=_EB[0][:,:3].astype(float);r=np.hypot(p[:,0],p[:,1]);th=np.arctan2(r,p[:,2]);pu=min(.49*pupil,.80);ir=max(.91+.50*max(pupil-1,0)-.27*white,pu+.10);t=np.interp(th,[0,pu,ir,3.2],[0,.49,.91,3.2]);q=np.sin(t)/np.maximum(r,1e-9);c=_iris(np.stack([p[:,0]*q,p[:,1]*q,np.cos(t)],1));k=(np.clip((th-ir-.045)/.035,0,1)*min(1.,white*1.25))[:,None];return c*(1-k)+A([.74,.60,.30])*k
def _lids(op,smile,squint,soft,sg):
    """the two edges of the lids over the round of the eye: functions of x (-1..1 across it), y -1..1; and how closed (cl), how flat (fl) it all is"""
    cl=1-min(op,1.);c=math.sin(-.40+1.86*op);w=soft*float(ss(.0,.22,op)*ss(1.02,.72,op));kk=float(ss(.64,1.,cl));b=max(smile,.85*squint)*(1-kk*(1-float(ss(.60,1.,smile))));lift=-1.12+1.50*b**.72;meet=float(ss(.74,1.,smile))
    def low(x):          # the lower lid: comes up to meet a closing eye, or rises as an arch when she smiles
        a=-1.12*(1-cl*cl)+cl*cl*(-.44+.42*x*x);return np.maximum(a,lift-(.22+.36*b)*x*x-.05*b*x*sg)
    def up(x):           # the upper lid: round and heavy when sleepy, its outer corner lowest; asleep it hangs in a bow
        y=(c+.13*w-(.46*c+.52*w)*x*x-.17*w*x*sg*(1-.35*x*sg))*(1-kk)+(-.40+.42*x*x)*kk;return np.maximum(y*(1-meet)+low(x)*meet,low(x)+.012)
    return up,low,cl,max(kk,float(ss(.80,1.,smile))),b
def _face(s,o):
    """what changes with every look: two eyes with lids and lashes, the lower jaw, the inside of the mouth, the tongue. gives v,f (f counts from 0)"""
    q=o.q;V,F,b=[],[],0;hs=s.R.hs;Rh=o.Rh;out=lambda x:o.out(o.hw(x));tn=lambda n:(n@Rh.T)@o.Y.T;big=s.kind=='mother';thin=.8 if big else 1.
    def add(g,f):
        nonlocal b;g=np.array(g,np.float32);g[:,3:6]=tn(g[:,3:6].astype(float));g[:,:3]=out(g[:,:3].astype(float));V.append(g);F.append(np.asarray(f)+b);b+=len(g)
    gx,gy=np.clip(o.gaze,-1.15,1.15);smile=float(np.clip(q['smile'],0,1));sq=float(np.clip(q['squint'],0,1));sm=float(np.clip(q['soft'],0,1));wd_=float(np.clip(q['wide'],0,1));slp=float(np.clip(q['sleep'],0,1));pk=float(q['pupil']);eye_=None if pk==1 and wd_==0 else _look(pk,float(ss(.35,1.,wd_)))
    for j,E in enumerate(EYES):
        sg=-1 if j==0 else 1;op=float(np.clip(q['open'][j]*(1-s.k.get('calm',0.)*(1-wd_))*(1+.12*wd_),0,1.08));pop=wd_*float(ss(.35,.9,op));E=E+A([sg*.0022,.0006,.0042])*pop;kp=1+.10*pop;up,low,cl,fl,bs=_lids(op,smile,sq,sm,sg)
        G=rot(gx*.40*(1+.40*max(0.,sg*gx))+sg*(o.wide[j]+.10*pop),-gy*.34);g=_EB[0].copy()
        if eye_ is not None:g[:,6:9]=eye_
        p=g[:,:3].astype(float)@G.T;hy=min(.42,max(float(up(-.28))-.17,-.30));hl=np.linalg.norm(p-unit(A([-.28,hy,.86])*(1-wd_)+A([-.17,.20,.95])*wd_),axis=1)*(1+.45*wd_);h2=np.linalg.norm(p-A([.30,-.34,.89]),axis=1);k=np.clip((.185-hl)/.03,0,1)[:,None]*float(ss(.12,.32,op));k2=np.clip((.085-h2)/.03,0,1)[:,None]*.35;g[:,6:9]=(g[:,6:9]*(1-k2)+A([.8,.7,.5])*k2)*(1-k)+A([.95,.95,.9])*k;g[:,:3]=p*ER*kp+E-A([0,0,.0140])*fl;g[:,3:6]=g[:,3:6]@G.T;g[:,9]=s.shine;add(g,_EB[1])
        edge=lambda u,y:np.arcsin(np.clip(y(np.sin(u))/np.maximum(np.cos(u),1e-3),-1,1))
        def on(u,f,r=RL,h=.0006):          # a place on the lid: over the eyeball, or (closed) flat on the face
            P=np.stack([np.sin(u),np.sin(f)*np.cos(u),np.cos(f)*np.cos(u)],-1)*r*kp+E
            if fl>0:P=P*(1-fl)+np.stack([P[...,0],P[...,1],_skull(P[...,0],P[...,1])+h],-1)*fl
            return P
        def nrm(u,f):
            n=np.stack([np.sin(u),np.sin(f)*np.cos(u),np.cos(f)*np.cos(u)],-1)
            if fl>0:P=on(u,f);n=unit(n*(1-fl)+unit(P/A([.0845,.0760,.0765])**2)*fl)
            return n
        def dye(P,wh):          # the lower lid has the colour of the cheek under it; at the line itself it is rust, so that no white patch is left between the lids
            if not wh:return np.tile(RUST,(len(P),1))
            y=(P[:,1]-E[1])/RL;x=(P[:,0]-E[0])*sg/RL;k=(1-ss(-.55,.05,y-low((P[:,0]-E[0])/RL)*0+.30*x*x-.22*x)*float(ss(.66,.95,smile)))*float(ss(.0,.25,bs))*(1-float(ss(.55,.95,cl))*(1-bs));return RUST*(1-k[:,None])+CREAM*k[:,None]
        for w in(0,1):
            ua=np.linspace(-1.5,1.5,24);e0=edge(ua,low if w else up);t=np.linspace(0,1,14)[:,None];fa=(e0+(1.57-e0)*t if w==0 else e0+(-1.57-e0)*t);uu=np.broadcast_to(ua,fa.shape);P=on(uu.ravel(),fa.ravel());g=np.zeros((len(P),12),np.float32);g[:,:3]=P;g[:,3:6]=nrm(uu.ravel(),fa.ravel());g[:,6:9]=_under(dye(P,w));g[:,9]=DULL;add(g,_grid(14,24))
            a1,a2,rn=s.lid[j*2+w];u=np.arcsin(np.clip((a1-.5)*1.99,-1,1));e0=edge(u,low if w else up);f=e0+((1.52 if w==0 else -1.52)-e0)*a2;P=on(u,f);nr=nrm(u,f);dn=A([0,1. if w==0 else -1.,0])+np.stack([np.sin(u)*.7,0*u,0*u],1);dn=unit(dn-nr*(nr*dn).sum(1,keepdims=True));d=nr*.42+dn*.8
            lie=np.maximum(fl,(.95*ss(-.35,.35,np.sin(u)*sg+.55*(a2-.25)) if w==0 else 0*u))[:,None];cb=(P-_COMB)/.09;cb=unit(cb-nr*(cb*nr).sum(1,keepdims=True));d=d*(1-lie)+(nr*(.40+.15*fl)+cb*.85)*lie          # closed, and always beside the eye: its hair lies like the hair of the forehead
            d=unit(d+rn*.16);sd=unit(cross(d,rn+.01));n=len(P);k=np.abs(rn[:,:1]*7)%1.;k1=np.abs(rn[:,1]*7)%1.;sc=dye(P,w);c0=sc*A([.60,.62,.7])*(.75+.5*k);c1=np.clip(sc*A([1.25,1.55,1.7])+A([.05,.035,.02])*k,0,.92);L=(.0052+.0015*rn[:,0].clip(-1,1)+.0042*lie[:,0])*(1-fl)+(.0100*(.7+.6*k1))*fl;L[1::2]*=1-.8*fl;g,ff=_cones(P,d,sd,L*(.9 if big else 1.),(.0006*(1-fl)+(.00055+.00035*k[:,0])*fl)*thin,nr*-.33,c0,c1,.42,FURK,3,3);add(g,ff)
        # the lash line: asleep it is the old arc, laughing the same arc the other way up
        def line(u,y,z=.0012):
            x=np.sin(u*1.42);P=on(u*1.42,edge(u*1.42,y),RL+z)
            if fl>0:lx=sg*.0355+u*.0195;ly=E[1]+RL*y(u);P=P*(1-fl)+np.stack([lx,ly,_skull(lx,ly)+.0078+.0012*(1-u*u)+.0012*u*sg],1)*fl          # shut: it lies on the fur, round the side of the head
            return P
        u=np.linspace(-1,1,26);t=np.linspace(0,1,26);t=t if sg>0 else t[::-1];nose=np.clip(t*(8*fl+2.2*(1-fl)),.12,1);ends=np.clip((1-t)*8,.15,1);add(*_tube(line(u,up),.0017*(.42+(.88+.75*slp)*fl)*(1-.45*pop)*np.minimum(nose,ends),A([.012,.008,.008])*fl+A([.045,.016,.008])*(1-fl),.35+1.1*fl))
        rim=float(ss(.04,.35,bs)*(1-ss(.85,1.,fl)))
        if rim>.02:add(*_tube(line(u,low,.0006),.0009*rim*np.minimum(np.clip(t*6,.1,1),ends),A([.030,.016,.010]),.45))
        uu,rn=s.lash[j];n=len(uu);P=line(uu,up,.0010)+rn*.0004;a=np.minimum(edge(uu*1.40,up)-.22,1.35)*(1-fl)-.62*fl;d=unit(np.stack([uu*.8,np.sin(a),np.cos(a)],1)+rn*.12);sd=unit(cross(d,rn+.01));tt=np.clip((uu*sg+1)/2,0,1);g,ff=_cones(P,d,sd,(.0040+(.0035+.0015*slp)*fl)*(1-.6*pop)*(np.clip(.35+1.6*tt,0,1)*(1-fl)+fl),np.full(n,.00060+(.0001+.0004*slp)*fl),np.tile(A([0,.5,.1]),(n,1)),np.tile(A([.010,.007,.007]),(n,1)),np.tile(A([.02,.012,.01]),(n,1)),.3,FURK,3,3);add(g,ff)
    # the mouth. the upper lip runs under the snout from cheek to cheek and its corners go up when she smiles; the lower jaw hangs between the same two corners
    jw=float(np.clip(q['jaw'],0,1.1));tg=float(np.clip(q['tongue'],0,1));am=max(float(ss(0,.35,smile)),float(ss(0,.18,jw)))
    if am<.01:return np.concatenate(V),np.concatenate(F)
    th=jw*.62;Rj=rot(0,th);J=lambda x:HINGE+A([0,-.004,-.001])*jw+(np.asarray(x)-HINGE)@Rj.T;m=33;t=np.linspace(-1,1,m);sn,cs=np.sin(t*np.pi/2),np.cos(t*np.pi/2);ab=np.abs(sn)
    def lip(e):x=(.0310+.0050*smile)*sn;y=-.0350+(.0050+.0150*smile-.002*jw)*ab**2.6-.0015*smile*np.sin(ab*np.pi);return np.stack([x,y,np.maximum(_snout(x,y),_skull(x,y)+.0012)+e],1)
    U=lip(.0002);ln=lip(.0034*(1-float(ss(.05,.25,jw))));tp=np.clip((1-np.abs(t))*9,.25,1);add(*_tube(ln,.00125*am*tp,A([.020,.010,.010]),.45))
    ph=np.linspace(0,1,8)[:,None];add(*_tube(A([0,-.0275,.1040])*(1-ph)+(ln[m//2])*ph+A([0,0,.0012])*np.sin(ph*np.pi),np.full(8,.0011*am),A([.020,.010,.010]),.45))
    if jw>.004:
        w=float(ss(0,.22,jw));c=ss(.60,1.,np.abs(t))[:,None];rim=J(np.stack([(.0200+.0070*w)*sn,-.0360-.0*cs,.0500+.0320*cs],1));Lw=U*c+rim*(1-c);inn=A([0,-.0400-.014*jw,.050]);T_=np.linspace(0,1,9);P=np.stack([(U*(1-x)+Lw*x)*(1-math.sin(math.pi*x)**.7*.45)+(inn*.8+(U*(1-x)+Lw*x)*.2)*math.sin(math.pi*x)**.7*.45 for x in T_])
        def sheet(P,towards,col,rough):
            n0=unit(cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));n0*=np.where((n0*towards).sum(-1,keepdims=True)<0,-1,1);g=np.zeros((P.size//3,12),np.float32);g[:,:3]=P.reshape(-1,3);g[:,3:6]=n0.reshape(-1,3);g[:,6:9]=col;g[:,9]=rough;add(g,_grid(P.shape[0],P.shape[1]));return n0
        dk=np.repeat(np.sin(np.pi*T_)**.6,m)[:,None];sheet(P,A([0,.25,1.])[None,None],A([.150,.018,.020])*(1-dk*.86),.40)
        # the jaw: from the lip round the chin back to the throat, short hair combed away from the mouth
        bot=J(np.stack([(.0150+.0060*w)*sn,-.0420-.0060*w+0*cs,.0360+.0190*cs],1));mid=J(np.stack([(.0200+.0085*w)*sn,-.0385-.0105*w+0*cs,.0500+.0335*cs],1));mid=(U-A([0,.004,.004]))*c+mid*(1-c);bot=(U-A([0,.008,.012]))*c+bot*(1-c);S=np.linspace(0,1,8)[:,None,None];P=Lw*(1-S)**2+2*mid*S*(1-S)+bot*S*S;ax=unit(Lw-J(A([0,-.036,.045])))+A([0,-.9,.1]);sheet(P,ax[None],CREAM*A([.50,.50,.55]),.6)
        a1,a2,rn=s.jr;i=np.clip((a1*(m-1)).astype(int),0,m-2);fr=(a1*(m-1)-i)[:,None];at=lambda C:C[i]*(1-fr)+C[i+1]*fr;x=a2[:,None]**1.1;l0,m0,b0=at(Lw),at(mid),at(bot);p=l0*(1-x)**2+2*m0*x*(1-x)+b0*x*x;ds=unit((m0-l0)*(1-x)+(b0-m0)*x);dt=unit(at(np.gradient(Lw,axis=0)));nm=unit(cross(ds,dt));nm*=np.where((nm*at(ax)).sum(1,keepdims=True)<0,-1,1);d=unit(nm*.38+ds*.9+rn*.13);sd=unit(cross(d,rn+.01));k=a1[:,None]*0+np.abs(rn[:,:1]).clip(0,1);n=len(p);L=(.0024+.0034*a2)*(.7+.6*np.abs(rn[:,1]).clip(0,1))*w;g,ff=_cones(p,d,sd,L,np.full(n,.00055*thin),nm*-.3,CREAM*A([.60,.62,.7])*(.75+.5*k),np.clip(CREAM*A([1.25,1.55,1.7])+A([.05,.035,.02])*k,0,.92),.42,FURK,3,3);add(g,ff)
        add(*_tube(Lw+A([0,.0003,.0003]),.0010*w*np.clip((1-np.abs(t))*5,.2,1),A([.045,.014,.013]),.40))
        # the tongue lies in the jaw; only its tip comes over the edge
        g,f=_ball(A([0,0,0.]),1.,A([.62,.13,.14]),.22,PLAINK,30);x=g[:,:3].astype(float);z=np.repeat(np.linspace(1,0,31),61);x=np.stack([x[:,0],x[:,1],2*z-1],1);sc=1/np.maximum(np.hypot(x[:,0],x[:,1]),1e-6);sc[:61]=0;x[:,0]*=sc;x[:,1]*=sc;ov=np.clip(z-.70,0,1);wd=(.0125+.004*w)*np.sqrt(np.clip(1-(np.clip(z-.60,0,1)/.40)**2,.0,1))*np.clip(z*4,0,1)**.5+1e-5;sx=x[:,0];P=np.stack([sx*wd,-.0352+.0026*x[:,1]*np.sqrt(np.clip(1-(np.clip(z-.60,0,1)/.40)**2,.0,1))-.0013*np.exp(-(sx/.20)**2)*np.clip(x[:,1]*3,0,1)*np.clip((.92-z)*6,0,1)+.0030*np.sin(np.pi*np.clip(z*1.1,0,1))+.0016*sx*sx-.075*tg*ov**2,.0400+(.0420+.0100*tg)*z-.012*tg*ov],1);P=A([0,-.0375,.046])+(P-A([0,-.0375,.046]))*max(w,.02);g[:,:3]=J(P);h=31;K=P.reshape(h,-1,3);n0=unit(cross(np.gradient(K,axis=0),np.gradient(K,axis=1))+1e-12);n0*=np.where((n0*(K-K.mean(1,keepdims=True))).sum(-1,keepdims=True)<0,-1,1);g[:,3:6]=n0.reshape(-1,3)@Rj.T;add(g,f)
    return np.concatenate(V),np.concatenate(F)
Fox._face=_face;Fox.shine=.10
Fox.to_in=lambda s,o,x:o.hw(x)
# ---------------------------------------------------------------- what can be moved
def K_(**k):
    """a pose: every knob there is, at rest, changed by what you say. all numbers or small arrays, so keys() can go from one pose to another.
    body   hip, front: how high the bottom and the chest are (1 standing, 0 on the belly) · crouch 0..1 · lift: off the ground, metres · turn: the body on its paws · shift (x,z) · bend: sideways, 2.45 is curled up · arch: + round back, - hollow · pitch (+ nose down) roll twist · squash stretch · long plump: as when asleep · breath 0..1 · ruffle 0..1 · wind (x,y,z) · elbow 0..1: the elbows stick out to the side (low on the ground) · blade: the two shoulder blades push up (.008 is much)
    head   neck (yaw,nod) · head (yaw,nod,tilt): nod + is down · level 0..1: the neck keeps its angle to the horizon while the back rocks · look=point (in the world) and much 0..1 · ears 0 up .. 1 flat · earturn · eartip · open 0..1 · gaze (x,y) -1..1 · smile 0..1: cheeks and lower lids come up, the corners of the mouth too, at 1 the eyes are shut with joy · soft 1: half closed lids are round and kind (0 straight, cross) · squint · brow · jaw 0..1 · tongue 0..1 · whiskers (0 for wide shots) · wide 0..1: the eye as round as it can be, white all round · pupil: times as wide · browlift 0..1 · browtilt + inner ends up · brows 0..1 how pale they are · cheeks 0..1 blown up · sleep 0..1: brows dark, lid line thick · seen=where the lens is: in profile the eye turns a little toward it
    tail   tail: up + or down - · tailcurl: the tip up · tailside: whole tail to her +x side · tailbend: round her · wag · tails: five pieces (side, up) · taillay: places (x,z) in the world it lies along, on the ground · tailfree 0..1 lets go of them · tailfull 0..1 thick in the middle, pointed at the end
    paws   paws: four offsets from where they stand · pawturn · toe (+ on her toes) · hock 0..1: sits on the whole foot · free 1: the paw hangs on the body, not on the ground · world (x,y,z,yaw) and hold 0..1: the paw stays there whatever the body does"""
    o=dict(turn=0.,shift=(0,0),lift=0.,plump=0.,long=1.,height=1.,crouch=0.,hip=1.,front=1.,pitch=0.,roll=0.,bend=0.,arch=0.,twist=0.,squash=1.,stretch=1.,breath=.3,ruffle=0.,wind=(0,0,0),elbow=0.,blade=(0,0),
           neck=(0,0),head=(0,0,0),level=0.,follow=0.,much=1.,ears=(0,0),earturn=(0,0),eartip=(0,0),open=(1,1),gaze=(0,0),smile=0.,soft=1.,squint=0.,brow=0.,browlift=0.,browtilt=0.,brows=1.,sleep=0.,wide=0.,pupil=1.,cheeks=0.,jaw=0.,tongue=0.,whiskers=1.,
           tail=0.,tailside=0.,tailcurl=0.,tailbend=0.,wag=0.,tails=np.zeros((5,2)),taillay=np.zeros((6,2)),tailfree=0.,tailfull=0.,paws=np.zeros((4,3)),free=(0,0,0,0),toe=(0,0,0,0),pawturn=(0,0,0,0),hock=(0,0),world=np.zeros((4,4)),hold=(0,0,0,0))
    o.update(_fix(k));return {n:A(v,float) if np.ndim(v) else v for n,v in o.items()}
def _curve(P,n=16):
    """a soft line through the places P"""
    P=A(P,float);P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-5]] if len(P)>1 else P
    if len(P)<3:return P if len(P)<2 else P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    Q=np.concatenate([2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]);u=np.linspace(0,1,n,endpoint=False)[:,None];o=[.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3) for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:])];return np.concatenate([*o,P[-1:]])
def _six(v):
    """any number of places (x,z) as six, evenly along the same line: so that every pose has the same number"""
    v=A(v,float).reshape(-1,np.shape(v)[-1])[:,[0,-1]]
    if len(v)<2:return np.repeat(v,6,0)
    c=_curve(v);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];x=np.linspace(0,l[-1],6);return np.stack([np.interp(x,l,c[:,k]) for k in(0,1)],1)
def _fix(k):
    o={}
    for n,v in k.items():
        if n in('open','ears','earturn','eartip','hock') and np.ndim(v)==0:v=(v,v)
        if n in('free','toe','hold','pawturn') and np.ndim(v)==0:v=(v,)*4
        if n=='taillay' and np.shape(v)!=(6,2):v=_six(v)
        o[n]=A(v,float) if np.ndim(v) else v
    return o
_p=lambda x,y,z,X,Y,Z:[(-x,y,z),(x,y,z),(-X,Y,Z),(X,Y,Z)]          # paws, as steps away from where they stand in STAND: out, up, forward (both front, both hind)
STAND=K_(tail=-.85,tailcurl=1.5,neck=(0,-.05))
SIT=K_(hip=.16,front=1.03,shift=(0,.020),arch=.55,paws=_p(-.003,0,-.012,.014,0,.066),hock=1.,neck=(0,.30),tail=.3,tailcurl=.0,tailbend=1.7,tailside=.35)
CROUCH=K_(hip=1.09,front=.24,shift=(0,.002),arch=.05,paws=_p(.008,0,.062,.006,0,-.004),neck=(0,-.55),head=(0,-.12,0),tail=.95,tailcurl=.7,ears=-.12)          # the play bow: chest down, bottom up
STALK=K_(elbow=.5,hip=.59,front=.33,arch=.15,shift=(0,.002),paws=_p(.004,0,.028,.010,0,.030),neck=(0,.35),head=(0,-.05,0),tail=.0,tailcurl=.25,ears=.12,hock=.3)          # flat to the ground, before the jump
POUNCE=K_(lift=.05,pitch=-.20,arch=-.35,stretch=1.08,free=1.,paws=_p(.002,.052,.078,.004,.050,-.105),toe=(.3,.3,.5,.5),neck=(0,-.1),head=(0,.12,0),tail=.15,tailcurl=.3,ears=.45,eartip=.3)
TUCK=K_(lift=.07,pitch=.15,arch=.75,free=1.,paws=_p(.002,.050,-.012,.004,.050,.050),toe=(.6,.6,.2,.2),neck=(0,-.1),head=(0,.18,0),tail=.45,tailcurl=.3,ears=.3)          # everything gathered under her
LAND=K_(hip=1.14,front=.26,shift=(0,.004),squash=.93,arch=.15,paws=_p(.006,0,.030,.008,0,.052),neck=(0,-.35),head=(0,.05,0),tail=.75,tailcurl=.2,ears=.25,open=.8)
LIE=K_(hip=.14,front=.27,shift=(0,-.004),arch=.1,paws=_p(-.004,0,.066,.020,0,.058),hock=1.,neck=(0,-.18),tail=.2,tailbend=1.9,tailside=.5)          # like a sphinx
SNIFF=K_(front=.60,hip=1.0,shift=(0,.008),arch=.15,paws=_p(.004,0,.018,.002,0,0),neck=(0,1.05),head=(0,.62,0),tail=-.55,tailcurl=.7,ears=-.1)
CURLED=K_(turn=-1.98,shift=(.012,-.046),hip=.05,front=.10,bend=2.6,roll=.55,plump=1.5,long=1.38,paws=[(-.022,0,-.032),(-.062,0,-.012),(.085,0,.095),(-.080,0,.100)],hock=1.,pawturn=(-.7,-.5,-2.6,-2.2),neck=(-.25,.69),head=(.85,.12,0),tail=-.5,tailside=.52,tailbend=2.27,tailcurl=-.1,open=0.,sleep=1.,breath=.4)          # asleep, a closed ring: the head on the tail
# ready faces, to be mixed into any pose: {**FX.SIT,**FX.CURIOUS}
STARTLED=_fix(dict(open=1.,wide=1.,pupil=.5,brow=1.,browlift=1.,browtilt=.6,cheeks=.8,ears=.55,earturn=.3,ruffle=.95,smile=0.,squint=0.,sleep=0.))          # somebody hugs her: eyes round and all white about the gold, brows up, ears half back, cheeks blown up, every hair on end. not angry
CURIOUS=_fix(dict(open=1.,wide=.35,pupil=1.33,brow=.3,browlift=.55,browtilt=-.85,smile=.35,squint=0.,ears=-.12,sleep=0.))          # what is he doing there? big pupils, level brows, a small smile
class Rig:pass
FORE=A([0. if n[:-1] in('thigh','shin','hock','foot','tail') else 1. for n in B])          # what is carried forward when the trunk grows longer
def _rig(s,at=(0,0,0),yaw=0.,size=None,look=None,ground=None,trunk=False,seen=None,**kn):
    """from the knobs to the bones. everything is worked out in her own small world (at the origin, looking to +z, size 1) and put in its place at the end"""
    q={**STAND,**_fix(kn)};R=s.R;J=R.J;o=Rig();o.q=q;size=s.size if size is None else size;ground=s.ground if ground is None else ground;at=A(at,float)
    if len(at)==2:at=A([at[0],ground(*at) if callable(ground) else (ground or 0.),at[1]])
    Y=rot(yaw);turn=q['turn'];T=rot(turn);o.at,o.size,o.Y=at,size,Y
    # squash: flat and wide, or tall and thin. stretch: long
    sq,st=q['squash'],q['stretch'];wide=1+(1-sq)*.45;S=T@np.diag([wide/math.sqrt(st),sq/math.sqrt(st),wide*st])@T.T;Si=np.linalg.inv(S);o.S=S
    # the ground under her
    if callable(ground):
        n=11;ex=.46;g=np.linspace(-ex,ex,n);h=ground(at[0],at[2]);H=np.zeros((n,n))
        for i,a in enumerate(g):
            for j,b in enumerate(g):w=Y@A([a,0,b])*size+at;H[i,j]=(ground(w[0],w[2])-h)/size
        def gl(x,z,n=n,ex=ex,H=H):
            u=np.clip((np.asarray(x)+ex)/(2*ex)*(n-1),0,n-1.001);v=np.clip((np.asarray(z)+ex)/(2*ex)*(n-1),0,n-1.001);i=u.astype(int);j=v.astype(int);a,b=u-i,v-j;return (H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
        XX,ZZ=np.meshgrid(g,g,indexing='ij');cc=T@A([0,0,(J['pelvis'][2]+J['chest'][2])/2])+A([q['shift'][0],0,q['shift'][1]]);wt=np.exp(-((XX-cc[0])**2+(ZZ-cc[2])**2)/.16**2);M_=np.stack([np.ones(n*n),XX.ravel(),ZZ.ravel()],1)*wt.ravel()[:,None]**.5;pl=np.linalg.lstsq(M_,H.ravel()*wt.ravel()**.5,rcond=None)[0];plane=lambda x,z,pl=pl:pl[0]+pl[1]*x+pl[2]*z
    else:gl=lambda x,z:np.zeros(np.shape(x));plane=lambda x,z:0.
    o.gl=gl
    # the trunk: pelvis, loin, back, chest share the bend, the arch and the twist
    K=(-.5,-.1667,.1667,.5);nm=('pelvis','loin','back','chest');lg=q['long'];st3=[(J[nm[i+1]]-J[nm[i]])*A([1,1,lg]) for i in range(3)]
    def chain(pt):
        Rb=[rot(q['bend']*k,pt+q['arch']*k,q['roll']+q['twist']*k) for k in K];p=[A([0,0,0.])]
        for i in range(3):p.append(p[-1]+Rb[i]@st3[i])
        return Rb,p
    cr=(1-.55*q['crouch'])*q['height'];mid=(J['pelvis']+J['chest'])/2;c=T@A([0,0,mid[2]])+A([q['shift'][0],0,q['shift'][1]]);f=T@A([0,0,1.]);hl=(J['chest'][2]-J['pelvis'][2])/2*lg;lw=.046*s.k['girth'];hy=lw+(R.hipy-lw)*q['hip']*cr+plane(*(c-f*hl)[[0,2]]);cy=lw+(R.chy-lw)*q['front']*cr+plane(*(c+f*hl)[[0,2]])
    pt=-math.asin(np.clip((cy-hy)/(2*hl),-.97,.97));Rb,p=chain(pt)
    for _ in range(5):          # how much she has to lean so that hip and chest are as high as asked
        e=(p[3]-p[0])[1]-(cy-hy);d=(chain(pt+.01)[1][3][1]-p[3][1])/.01;pt=float(np.clip(pt-e/(d if d<-.02 else -.02),-1.45,1.45));Rb,p=chain(pt)
    ch=p[3]-p[0];yw=math.atan2(ch[0],ch[2]);Q=T@rot(0,q['pitch'])@rot(-yw);c[1]=(hy+cy)/2+q['lift'];o.mid=c;p=[Q@(x-(p[0]+p[3])/2)+c for x in p];Rb=[Q@r for r in Rb];Q=T@rot(0,pt+q['pitch'],q['roll']);o.Q=Q
    if trunk:o.p,o.Rb=p,Rb;return o
    M=np.zeros((len(B),3,3));O=np.zeros((len(B),3));C0=np.zeros((len(B),3))
    def put(n,Rn,pn,r0=None,R0=None):i=BI[n];M[i]=Rn if R0 is None else Rn@R0.T;O[i]=pn;C0[i]=J[n] if r0 is None else r0
    for n,r,x in zip(nm,Rb,p):put(n,r,x)
    Rp,Rc=Rb[0],Rb[3]
    # neck and head. the head keeps itself level: it does not nod with every step of the body
    nb=p[3]+Rc@(J['neck']-J['chest']);fc=Rc[:,2]+Rc[:,1]*.0;hd=math.atan2(fc[0],fc[2]) if math.hypot(fc[0],fc[2])>.15 else turn;hy_,hn,ht=q['head'];ny,nn=q['neck'];nn=nn+q['level']*math.asin(np.clip(Rc[1,2],-1,1));gz=A(q['gaze'],float)
    def neck(ny,nn):Rn=Rc@rot(ny,nn);return Rn,nb+Rn@(J['head']-J['neck'])
    Rn,hp=neck(ny,nn);hc=J['head'];toH=R.H-J['head'];lk=None
    if look is not None and q['much']>0:
        tg=Si@(Y.T@(A(look,float)-at)/size);m=q['much'];y0,n0=ny+hy_,hn
        for _ in range(3):
            v=tg-(hp+rot(hd+ny+hy_,hn,ht)@(toH+A([0,-.006,.03])));wy=(math.atan2(v[0],v[2])-hd+math.pi)%(2*math.pi)-math.pi;wn=-math.atan2(v[1],math.hypot(v[0],v[2]));cy_=float(np.clip(wy,-1.75,1.75));cn=float(np.clip(wn,-1.0,1.15));ty=y0+(cy_-y0)*m;tn=n0+(cn-n0)*m;nyy=q['neck'][0]+(ty*.42-q['neck'][0])*m;ny,hy_,hn=nyy,ty-nyy,tn;Rn,hp=neck(ny,nn)
        gz=gz+A([np.clip((wy-ty)/.5,-1,1),np.clip(-(wn-tn)/.5,-1,1)])*m
    Rh=rot(hd+ny+hy_,hn,ht)
    if q['follow']:u_,_,v_=np.linalg.svd(Rh*(1-q['follow'])+(Rc@rot(ny+hy_,hn,ht))*q['follow']);Rh=u_@v_
    put('neck',Rn,nb);put('head',Rh,hp);o.Rh,o.hp,o.gaze=Rh,hp,gz;o.H=hp+Rh@toH;o.wide=(0.,0.)
    if seen is not None:v=Rh.T@(Si@(Y.T@(A(seen,float)-at)/size)-o.H);a=math.atan2(v[0],v[2]);o.wide=tuple(.24*float(ss(.75,1.30,k*a)) for k in(-1,1))
    hw=lambda x:hp+(np.asarray(x)*R.hs+toH)@Rh.T;o.hw=hw;th=q['jaw']*.62;put('jaw',Rh@rot(0,th),hw(HINGE+A([0,-.004,-.001])*q['jaw']),HINGE*R.hs+R.H)
    for i,(bn,sg) in enumerate((('earl',-1),('earr',1))):
        oe,ax,fw,x,h=s.ear[i];b=q['ears'][i];E=axis(fw,-sg*(.95*np.clip(b,0,1.3)))@axis(x,-.80*b)@axis(ax,sg*(q['earturn'][i]+.35*np.clip(b,0,1)));put(bn,Rh@E,hp+Rh@(oe-J['head']),oe)
    # paws, then legs
    W=np.zeros((4,3));yp=np.zeros(4);fr=q['free'];tl=0.
    for i in range(4):
        pw=q['paws'][i]*A([s.k['girth'],s.k['leg'],s.k['leg']]);a=R.paw[i]+pw;W[i]=a+A([0,gl(a[0],a[2]),0]);yp[i]=q['pawturn'][i]
        W[i]=Si@W[i]
        if fr[i]>0:e=c+Q@(R.paw[i]+pw-mid);W[i]=W[i]*(1-fr[i])+e*fr[i]
        if q['hold'][i]>0:h=q['hold'][i];e=Si@(Y.T@(q['world'][i][:3]-at)/size);d=(q['world'][i][3]-yaw-yp[i]+math.pi)%(2*math.pi)-math.pi;W[i]=W[i]*(1-h)+e*h;yp[i]+=d*h
    o.stretch=np.ones(4);o.W=W
    for i,(c_,sg) in enumerate((('l',-1),('r',1),('l',-1),('r',1))):
        g=float(gl(W[i][0],W[i][2]));up=W[i][1]-g*Si[1,1];X=(Rc if i<2 else Rp)[:,0];sd=X*sg;auto=.75*ss(.004,.040,up)*(1-fr[i])
        if i<2:
            a0,b0,h0,t0=(J[n+c_] for n in('arm','fore','hand','toe'));a=p[3]+Rc@(a0-J['chest']);d=Rc.T@(W[i]-a);a=a+Rc@A([0,.10*np.clip(d[1]+.10,-.05,.08),np.clip((d[2]-.018)*.34,-.024,.022)]);v=W[i]-a;an=math.atan2(-(v@f),-v[1]);Rw=rot(yp[i],q['toe'][i]+auto+fr[i]*.55*np.clip(an,-1.6,1.6));h=W[i]+Rw@(h0-t0);l1,l2=np.linalg.norm(b0-a0),np.linalg.norm(h0-b0);b,o.stretch[i]=bend(a,h,l1,l2,cross(X,unit(h-a))*(1-.75*q['elbow'])+sd*(.18+q['elbow']),sd,g,.012)
            for n,x,y,u,w in(('arm',a,b,a0,b0),('fore',b,h,b0,h0)):put(n+c_,frame(x,y,X),x,u,frame(u,w,A([1.,0,0])))
            put('hand'+c_,Rw,h,h0)
        else:
            a0,b0,h0,q0,t0=(J[n+c_] for n in('thigh','shin','hock','foot','ball'));a=p[0]+Rp@(a0-J['pelvis']);d=Rp.T@(W[i]-a);a=a+Rp@A([0,.06*np.clip(d[1]+.10,-.05,.08),np.clip(d[2]*.10,-.008,.008)]);v=W[i]-a;an=math.atan2(-(v@f),-v[1]);Rw=rot(yp[i],q['toe'][i]+auto+fr[i]*.70*np.clip(an,-1.6,1.6));ft=W[i]+Rw@(q0-t0);lm=np.linalg.norm(h0-q0);bk=-rot(yp[i])[:,2]*(1-fr[i])-Rp[:,2]*fr[i];m=unit(a-ft)+bk*.42;m=unit(m);hk=q['hock'][i-2];m=unit(m*(1-hk)+(bk+A([0,.16,0]))*hk);h=ft+m*lm;l1,l2=np.linalg.norm(b0-a0),np.linalg.norm(h0-b0);b,o.stretch[i]=bend(a,h,l1,l2,cross(unit(h-a),X)+sd*.32,sd,g,.014)
            for n,x,y,u,w in(('thigh',a,b,a0,b0),('shin',b,h,b0,h0),('hock',h,ft,h0,q0)):put(n+c_,frame(x,y,X),x,u,frame(u,w,A([1.,0,0])))
            put('foot'+c_,Rw,ft,q0)
    # the tail: each piece turns a little more than the one before, and it never goes into the ground
    t=p[0]+Rp@(R.t0-J['pelvis']);lay=float(np.clip(1-q['tailfree'],0,1)) if np.any(q['taillay']) else 0.;o.lay=lay;C=_lay(s,o,t,at,size,Y,S,Si,ground,q) if lay>0 else None;Mt=Rp;w1,w2,w3,w4,w5=(.55,.25,.15,.05,0),(.02,.13,.25,.30,.30),(.40,.30,.20,.10,0),(.10,.20,.25,.25,.20),(.40,.28,.18,.10,.04);rad=A([.016,.024,.028,.022,.009])*s.k['fat']
    for i in range(5):
        hx=Mt[:,0]*A([1,0,1]);Mt=axis(hx if hx@hx>1e-4 else X,q['tail']*w1[i]+q['tailcurl']*w2[i]+q['tails'][i][1])@rot(-(q['tailside']*w3[i]+q['tailbend']*w4[i]+q['wag']*w5[i]+q['tails'][i][0]))@Mt;d=Mt@R.td;l=R.tl[i];e=t+d*l;lo=float(gl(e[0],e[2]))*Si[1,1]+rad[i];x=e[1]-lo;k=.010;yy=lo+(x if x>4*k else k*math.log1p(math.exp(x/k)) if x>-9*k else 0.)
        if yy-e[1]>1e-6:hz=math.hypot(d[0],d[2]);dy=np.clip((yy-t[1])/l,-.98,.98);hv=A([d[0],0,d[2]])/max(hz,1e-6);d2=hv*math.sqrt(1-dy*dy)+A([0,dy,0]);ax=cross(d,d2);sn=np.linalg.norm(ax);Mt=(axis(ax,math.atan2(sn,d@d2)) if sn>1e-7 else np.eye(3))@Mt
        put(f'tail{i}',Mt,t);t=t+Mt@R.td*l
    if lay>0:
        t=O[BI['tail0']].copy()
        for i,Mt in enumerate(_laytail([M[BI[f'tail{j}']] for j in range(5)],C,t,R,lay,q['tails'],Rp)):put(f'tail{i}',Mt,t);t=t+Mt@R.td*R.tl[i]
    C0[:,2]+=(lg-1)*np.clip(C0[:,2]-J['pelvis'][2],0,2*hl/lg)*FORE;o.M,o.O,o.C0=M,O,C0;o.p,o.Rb=p,Rb;o.out=lambda x:(np.asarray(x)@S.T)@Y.T*size+at;o.turnout=Y;return o
def _lay(s,o,t,at,size,Y,S,Si,ground,q):
    """the line the tail lies along (taillay, places in the world) in her own small world: from her rump down to the ground and then on the ground, as high as the tail is thick. also keeps a fine map of the ground under it"""
    k=s.k;L=k['tail'];g=(lambda x,z:ground(x,z)) if callable(ground) else (lambda x,z:at[1] if ground is None else ground);W=A(q['taillay'],float);w3=np.stack([W[:,0],np.full(6,at[1]),W[:,1]],1);X=((w3-at)@Y)/size;t=S@t;c=_curve(np.concatenate([t[None,[0,2]],X[:,[0,2]]]));e=c[-1]-c[-2];c=np.concatenate([c,c[-1]+unit(e)*np.linspace(.02,1.,12)[:,None]*L]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    x=np.linspace(0,1.25*L,60);c=np.stack([np.interp(x,l,c[:,j]) for j in(0,1)],1);w=(np.stack([c[:,0],0*x,c[:,1]],1)*size)@Y.T+at;h=A([(g(a,b)-at[1])/size for a,_,b in w]);r=np.interp(x/L,[0,.15,.4,.6,.8,1.,1.25],A([.016,.021,.031,.034,.027,.008,.006])*k['fat'])*.80;fall=1-ss(0,.42,x/L);y=np.maximum(h+r,t[1]*fall+(h+r)*(1-fall))
    m=26;lo,hi=c[x<L*1.1].min(0)-.10,c[x<L*1.1].max(0)+.10;ky=(id(ground),W.tobytes(),at.tobytes(),size,Y.tobytes(),lo.round(3).tobytes())
    if getattr(s,'_under',(None,))[0]!=ky:gx,gz=np.linspace(lo[0],hi[0],m),np.linspace(lo[1],hi[1],m);s._under=(ky,A([[(lambda p:(g(p[0],p[2])-at[1])/size)(Y@A([a,0,b])*size+at) for b in gz] for a in gx]),lo,hi)
    _,H,lo,hi=s._under
    def fine(x,z):u=np.clip((x-lo[0])/(hi[0]-lo[0])*(m-1),0,m-1.001);v=np.clip((z-lo[1])/(hi[1]-lo[1])*(m-1),0,m-1.001);i=u.astype(int);j=v.astype(int);a,b=u-i,v-j;return (H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
    o.under=fine;return np.stack([c[:,0],y,c[:,1]],1)@Si.T
def _along(C,p,l):
    """which way a piece of length l has to point from p so that its end lies on the line C again"""
    d=np.linalg.norm(C-p,axis=1);a=int(d.argmin());k=np.flatnonzero(d[a:]>=l);i=a+int(k[0]) if len(k) else len(C)-1
    if i>a:u=(l-d[i-1])/max(d[i]-d[i-1],1e-9);e=C[i-1]+(C[i]-C[i-1])*np.clip(u,0,1)
    else:e=C[-1]
    return unit(e-p)
def _laytail(Mf,C,t,R,lay,tails,Rp):
    """the five pieces of the tail on the line C (lay 1) or part of the way there from where it hangs by itself (Mf). every piece goes round the short way of the piece before it, so nothing flips over"""
    F=[m@R.td for m in Mf];L=[];p=t.copy()
    for i in range(5):
        d=_along(C,p,R.tl[i])
        if i>2:d=unit(rot(-.35*tails[i][0])@d+A([0,max(tails[i][1],0)*(i==4),0]))          # the tip may still move a little
        L.append(d);p=p+d*R.tl[i]
    def turns(D,y0):
        o=[]
        for d in D:y=math.atan2(d[0],d[2]);y=y0+(y-y0+math.pi)%(2*math.pi)-math.pi;o.append((y,math.asin(np.clip(d[1],-1,1))));y0=y
        return A(o)
    a=turns(F,0.);b=turns(L,a[0,0]);x=a*(1-lay)+b*lay;D=[A([math.sin(y)*math.cos(q),math.sin(q),math.cos(y)*math.cos(q)]) for y,q in x]
    def carried(D):          # each frame turned on from the one before, without rolling
        o=[];m=Rp
        for d in D:
            e=m@R.td;ax=cross(e,d);sn=np.linalg.norm(ax);m=(axis(ax,math.atan2(sn,e@d)) if sn>1e-7 else np.eye(3))@m;o.append(m)
        return o
    G=carried(F);o=[]
    for m,g,f,n,d in zip(Mf,G,F,carried(D),D):r=math.atan2(cross(g[:,0],m[:,0])@f,g[:,0]@m[:,0]);o.append(axis(d,r*(1-lay))@n)
    return o
def _dq(M,O,C0,b,w):
    """bones to every root: turned and moved without shrinking (dual quaternions)"""
    qr=np.stack([quat(m) for m in M])
    for i,j in enumerate(UP):          # a bone and the one it hangs on turn the same way round: no tears between them
        if j>=0 and qr[i]@qr[j]<0:qr[i]=-qr[i]
    tr=O-np.einsum('nij,nj->ni',M,C0);qd=.5*qmul(np.concatenate([np.zeros((len(tr),1)),tr],1),qr);qr,qd=qr.astype(np.float32),qd.astype(np.float32);a,d=qr[b],qd[b];k=w[:,:,None];a=(a*k).sum(1);d=(d*k).sum(1);n=1/np.linalg.norm(a,axis=1,keepdims=True);a*=n;d*=n;W,x,y,z=a.T;Rr=np.empty((len(a),3,3),np.float32)
    Rr[:,0,0]=1-2*(y*y+z*z);Rr[:,0,1]=2*(x*y-W*z);Rr[:,0,2]=2*(x*z+W*y);Rr[:,1,0]=2*(x*y+W*z);Rr[:,1,1]=1-2*(x*x+z*z);Rr[:,1,2]=2*(y*z-W*x);Rr[:,2,0]=2*(x*z-W*y);Rr[:,2,1]=2*(y*z+W*x);Rr[:,2,2]=1-2*(x*x+y*y);c=a*A([1,-1,-1,-1],np.float32);return Rr,2*qmul(d,c)[:,1:]
def _pose(s,at=(0,0,0),yaw=0.,**kn):
    """the whole fox, ready to be shown: v (n,12), f"""
    o=_rig(s,at,yaw,**kn);q=o.q;X=s._rest(o)
    op=min(float(np.mean(q['open'])),1.)*(1-s.k.get('calm',0.));br=.0058*q['brow']+.0022*(1-op)+.0020*q['smile']+.0052*q['soft']*float(ss(.02,.25,op)*ss(1.,.62,op))*s.browx
    X[s.brow]+=(np.stack([0*br,br,-.32*br],1)*s.R.hs).astype(np.float32)
    up,tl=.0105*q['browlift']+.0050*q['sleep'],q['browtilt'];grown=s.hidmin
    if up or tl:i,w,t,R0=s.bf;dy=w*(up*(1.12-.35*t*t)-.0055*tl*t);h=i>=s.hid0;grown=grown.copy();j=i[h]-s.hid0;grown[j]=np.maximum(grown[j],np.clip(dy[h]/.0040,0,1));X[i]+=(np.stack([0*dy,dy,_skull(R0[:,0],R0[:,1]+dy)-_skull(R0[:,0],R0[:,1])],1)*s.R.hs).astype(np.float32)
    if q['cheeks']:X[s.cheek]+=((s.puff*A([.24,.20,.14])+np.sign(s.cheekx)*.0030+A([0,-.0012,-.0040]))*q['cheeks']*s.R.hs).astype(np.float32)
    if q['smile']:X[s.cheek]+=((s.cheekx+A([0,.0048,.0012]))*q['smile']*s.R.hs).astype(np.float32)
    if q['tailfull']:i,rv,u=s.tailr;X[i]+=(rv*((np.interp(u,[0,.16,.40,.60,.78,.92,1.],[.80,.86,1.12,1.20,1.0,.70,.55])-1)*q['tailfull'])[:,None]).astype(np.float32)
    Rr,t=_dq(o.M,o.O,o.C0,s.b,s.w);P=np.einsum('nij,nj->ni',Rr,X)+t
    for i,(m,v) in enumerate(s.er):          # the tips of the ears trail behind
        e=q['eartip'][i]
        if e:
            oe,ax,fw,x,h=s.ear[i];oe=o.C0[BI[('earl','earr')[i]]];Mb=o.M[BI[('earl','earr')[i]]];a=-e*v**1.5;K=A([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]);E=np.eye(3)[None]+np.sin(a)[:,None,None]*K+(1-np.cos(a))[:,None,None]*(K@K);r=X[m]-oe;P[m]=(np.einsum('nij,nj->ni',E,r)@Mb.T+o.O[BI[('earl','earr')[i]]]);Rr[m]=np.einsum('ij,njk->nik',Mb,E).astype(np.float32)
    P=P@o.S.T.astype(np.float32);S=s.V0.copy();pale=float(np.clip(q['brows']*(1-.82*q['sleep']),0,1))
    if pale<1:S[s.browv,6:9]=s.browc[0]*pale+s.browc[1]*(1-pale)
    gl=o.gl;lo=gl(P[:,0],P[:,2]).astype(np.float32);eps=.0010
    if o.lay>0:i=s.tailr[0];lo[i]=lo[i]*(1-o.lay)+o.under(P[i,0],P[i,2]).astype(np.float32)*o.lay
    up=np.maximum(lo+eps-P[:,1],0);P[:,1]+=up
    Yt=(o.Y.T*o.size).astype(np.float32);wi=(o.Y.T@A(q['wind'],float)).astype(np.float32);rf=float(q['ruffle']);at_=o.at.astype(np.float32)
    for a,b,per,off,nr,soft in s.runs:
        Rt=np.swapaxes(Rr[a],1,2);V=np.matmul(off,Rt)
        if a.start==s.hid0:V=V*grown[:,None,None]
        if a.start==s.wh0 and q['whiskers']<1:V=V*float(max(q['whiskers'],1e-3))
        if per>1:
            if soft is not None and (rf or np.abs(wi).max()>0):
                k=soft[:,:,None];V=V+k*wi
                if rf:nn=V[:,-1]-V[:,0];V=V+k*(np.einsum('nij,nj->ni',Rr[a],s.nm[a])[:,None]*rf*.9)
            V+=P[a][:,None];g=lo[a][:,None]+.0006;np.maximum(V[:,:,1],g+np.minimum(V[:,:,1]-g,0)*.02,out=V[:,:,1]);S[b,:3]=(V.reshape(-1,3)@Yt)+at_;S[b,3:6]=np.matmul(nr,Rt).reshape(-1,3)@o.Y.T.astype(np.float32)
        else:S[b,:3]=(P[a]+V[:,0])@Yt+at_;S[b,3:6]=np.matmul(nr,Rt).reshape(-1,3)@o.Y.T.astype(np.float32)
    v,f=s._face(o);n=len(S)
    if s.Fx is None or len(s.Fx)!=len(s.F0)+len(f):s.Fx=np.concatenate([s.F0,f+n]).astype(np.uint32)
    return np.concatenate([S,v]),s.Fx
Fox._rig=_rig;Fox.pose=_pose

CHIN=K_(hip=.10,front=.10,shift=(0,-.006),arch=.05,paws=_p(.024,0,.074,.022,0,.058),hock=1.,neck=(0,1.12),head=(0,.03,0),tail=-.2,tailbend=1.9,tailside=.5,ears=.1)          # awake, the chin on the ground between the paws
# ---------------------------------------------------------------- where things are
def _laid(s,at,yaw,base=None,chin=None,**kn):
    """CURLED (or base=CHIN, SNIFF ...) on uneven ground: the neck bends until the nose is as far above the ground under it as it would be on a floor. chin: or as far as you say (her own metres). gives the knobs"""
    q={**STAND,**_fix(CURLED if base is None else base),**_fix(kn)};z=s.size;at=A(at,float);gr=s.ground if callable(s.ground) else (lambda x,z:s.ground or 0.);o=_rig(s,**{**q,'size':1.,'ground':0.});two=(o.hw(A([0,-.019,.110])),o.H);w=[p[1] for p in two];w=w if chin is None else [chin,chin+w[1]-w[0]];b=q['neck'].copy()
    def F(x):o=_rig(s,at,yaw,**{**q,'neck':b+A([0,x])});return min((p[1]-gr(p[0],p[2]))/z-h for p,h in zip((o.out(o.hw(A([0,-.019,.110]))),o.out(o.H)),w))
    lo,hi=-.9,1.3;flo,fhi=F(lo),F(hi)
    for _ in range(14):
        x=(lo+hi)/2;fx=F(x)
        if (fx>0)==(flo>0):lo,flo=x,fx
        else:hi=x
    q['neck']=b+A([0,(lo+hi)/2]);return q
Fox.laid=_laid
def _saddle(s,at=(0,0,0),yaw=0.,deep=.45,level=.4,along=.45,**kn):
    """where he can sit on her back: (place, frame), taken from her real skin, so he goes wherever the skin goes. frame[:,0] to her +x side, [:,1] up out of her back, [:,2] toward her head. deep: how far he sinks into the fur (0 on the tips, 1 on the skin). level: how much he keeps himself upright when her back is steep (0 not at all, 1 quite). along: 0 at her hips, 1 at her shoulders"""
    o=_rig(s,at,yaw,**kn);J=s.R.J;z=J['pelvis'][2]+(J['chest'][2]-J['pelvis'][2])*along;n=s.runs[0][0].stop;k=s.sad.get(along)
    if k is None:X=s.root[:n];d=np.hypot(X[:,0]/.6,X[:,2]-z)+9*(s.nm_[:,1]<.6);k=s.sad[along]=np.argsort(d)[:24]
    Rr,t=s._place(o,k);p=(np.einsum('nij,nj->ni',Rr,s._rest(o,k))+t).mean(0);u=unit(np.einsum('nij,nj->ni',Rr,s.nm_[k].astype(np.float32)).mean(0).astype(float));f=o.Rb[1][:,2]+o.Rb[2][:,2];w=unit(u*(1-level)+A([0,1.,0])*level);f=unit(f-w*(f@w));R=np.stack([cross(w,f),w,f],1);return o.out(p+u*.0135*s.k['fur']*(1-deep)),o.Y@R
Fox._place=lambda s,o,k:_dq(o.M,o.O,o.C0,s.b[k],s.w[k])
def _restpos(s,o,k=slice(None)):q=o.q;return (s.root[k]+s.br[k]*(A([.10,.13,.06])*(q['breath']-.3))+s.pl[k]*q['plump']+s.lz[k]*(q['long']-1)+(s.bl[k]@q['blade'])[...,None]*A([0,1.,-.12])).astype(np.float32)
Fox._rest=_restpos
def _nose(s,at=(0,0,0),yaw=0.,**kn):o=_rig(s,at,yaw,**kn);return o.out(o.hw(A([0,-.019,.110])))
def _eyes(s,at=(0,0,0),yaw=0.,**kn):o=_rig(s,at,yaw,**kn);return [o.out(o.hw(E+A([0,0,ER]))) for E in EYES]
def _middle(s,at=(0,0,0),yaw=0.,**kn):o=_rig(s,at,yaw,**kn);return o.out(o.H)
def _crown(s,at=(0,0,0),yaw=0.,deep=.45,level=.25,back=.012,fore=0.,**kn):
    """the place on top of her head, between the ears: (place, frame), used like saddle. fore 0..1: he comes forward to the edge of her brow, so that his mouth and claws show from below too (rider(on='head') holds on there)"""
    back=round(back-.034*fore,4);deep=deep+(.10-deep)*fore;o=_rig(s,at,yaw,**kn);k=s.sad.get(('h',back))
    if k is None:n=s.runs[0][0].stop;X=s.root[:n];d=np.hypot(X[:,0],X[:,2]-s.R.H[2]+back)+9*((s.nm_[:,1]<.8)|(X[:,1]<s.R.H[1]));k=s.sad['h',back]=np.argsort(d)[:16]
    Rr,t=s._place(o,k);p=(np.einsum('nij,nj->ni',Rr,s._rest(o,k))+t).mean(0);w=unit(o.Rh[:,1]*(1-level)+A([0,1.,0])*level);f=o.Rh[:,2];f=unit(f-w*(f@w));w=unit(w+f*.17*fore);f=unit(f-w*(f@w));return o.out(p+w*(.0100*s.k['fur']*(1-deep)+.0135*fore)),o.Y@np.stack([cross(w,f),w,f],1)
Fox.crown=_crown;Fox.saddle=_saddle;Fox.nose=_nose;Fox.eyes=_eyes;Fox.face=_middle          # face: the middle of her head
def footing(turn=0.,shift=(0,0),kind='cub',out=0.):
    """the four paw steps that make her stand squarely when her body is turned and moved: K_(turn=t,shift=s,paws=footing(t,s,kind),pawturn=t)"""
    R=_REST.setdefault(kind,Rest(KIND[kind]));k=R.k;w=A(R.paw);w[:,0]*=1+out;p=w@rot(turn).T+A([shift[0],0,shift[1]])-R.paw;return p/A([k['girth'],k['leg'],k['leg']])
_REST={}
def ride(P,saddle,size=None):
    """sets him (a Pose from posed(...)) on her back: his up is her back's up. stiff: for a still, or for somebody who only sits. rider() is the one who holds on"""
    at,R=saddle;z=P.size;B=rot(P.yaw).T@(P.R/z);P.at=at;P.R=R@rot(P.yaw)@B*z;return P
def _grip(s,o,x,z,r=.011,head=False):
    """a place on her back (or head) and which way it looks (her own small world). x to her +x side, z from hip to shoulder, as she stands. it glides, it does not go from hair to hair"""
    if head not in s.sad:
        q=s.runs[2 if head else 0];N=q[4][:,0].astype(float);X=s.root[q[0]];J=s.R.J;H=s.R.H;m=(N[:,1]>.15)&(X[:,1]>H[1])&(X[:,2]<H[2]+.066) if head else (N[:,1]>.25)&(X[:,2]>J['pelvis'][2]-.06)&(X[:,2]<H[2])&(X[:,1]>s.R.hipy*.8);m=np.flatnonzero(m);s.sad[head]=(m+q[0].start,X[m],N[m].astype(np.float32))
    m,X,N=s.sad[head];d=(X[:,0]-x)**2+(X[:,2]-z)**2;r=max(r,1.6*math.sqrt(d.min()));k=d<r*r;i=m[k];w=(1-d[k]/r/r)**2;w/=w.sum();c=w@X[k];Rr,t=s._place(o,i);p=w@(np.einsum('nij,nj->ni',Rr,s._rest(o,i))+t)
    M=np.einsum('n,nij->ij',w,Rr);return p+M@A([np.clip(x-c[0],-.01,.01),0,np.clip(z-c[2],-.01,.01)]),unit(np.einsum('nij,nj->ni',Rr,N[k]).T@w)
def _rider(s,fn,T=None,at=(0,0,0),yaw=0.,to=None,turn=0.,hold=1.,along=.50,on='back',size=1.,look=None,late=1.,most=1.25,h=1/40,**kn):
    """him on her back, holding on: his belly in her fur, both hands and both feet on her real skin, wherever it goes. he comes a little late: slips down when her front rises, is shaken off his seat a little when she stops. gives a Pose for show(him).
       fn(t): her knobs at any time (with at and yaw if she travels), T: now. or fn: just the knobs (then nothing is late). to: a place he turns his face to (the lens), turn: or by how much (0 looks over her head, + to her +x side); most: how far he may turn. look: what his eyes look at (default: to). hold 1 lies close on a steep back, 0 sits up. on='head': at the edge of her brow, holding the fur over her eyes (along 0 between the ears, .5, 1 far in front). any of his own knobs too: open gaze smile spike squash jaw tilt"""
    from terror8 import Pose
    f=fn if callable(fn) else (lambda t:fn);T=0. if T is None else T;J=s.R.J;z0,z1=J['pelvis'][2],J['chest'][2];hd=on=='head';zs=s.R.H[2]-.012+.050*along if hd else z0+(z1-z0)*along;n=26 if callable(fn) and late else 1;S=[]
    for i in range(n):
        d=dict(f(T-(n-1-i)*h));a=A(d.pop('at',at),float);y=d.pop('yaw',yaw);o=_rig(s,a,y,**d);p,u=_grip(s,o,0.,zs,head=hd);w=o.Rh[:,2] if hd else unit(o.Rb[1][:,2]+o.Rb[2][:,2]);w=unit(w-u*(w@u));S.append(np.r_[o.out(p),o.Y@u,o.Y@w])
    S=A(S);now=S[-1];P0=now[:3];u=now[3:6];w=now[6:9];r=cross(u,w);L=now.copy()
    if n>1:
        for lo,hi,fr,ze in((0,3,3.4,.34),(3,9,2.6,.45)):          # a soft spring runs after her back
            X=S[:,lo:hi];om=2*math.pi*fr;x,v=X[0].copy(),(X[1]-X[0])/h
            for g in X[1:]:
                for _ in range(3):v=v+(om*om*(g-x)-2*ze*om*v)*h/3;x=x+v*h/3
            L[lo:hi]=x
    k=.62*late;d=(L[:3]-P0)*k;dz,dx,dy=float(np.clip(d@w,-.055,.035)),float(np.clip(d@r,-.030,.030)),float(d@u);u2=unit(u+(unit(L[3:6])-u)*k*1.1);w2=unit(w+(unit(L[6:9])-w)*k*1.1);slope=float(w[1]);st=float(ss(.15,.62,slope));wy=A([0,1.,0])
    up_=unit(u2*(.62-.30*hold*st)+wy*(.38+.30*hold*st)+w2*(.10+.34*st)*hold);dz-=.028*st*hold*size;zf=unit(w2-up_*(w2@up_));xf=cross(up_,zf);ty=turn
    if to is not None:v=A(to,float)-P0;ty=float(np.clip(math.atan2(v@xf,v@zf),-most,most))
    p,_=_grip(s,o,0.,zs+dz/s.size,head=hd);e_=.012;g=lambda x,z:_grip(s,o,x,zs+z,head=hd)[0];lx,lz=[max(float(np.linalg.norm(g(a,b)-g(-a,-b)))/(2*e_),.5) for a,b in((e_,0),(0,e_))];seat=o.out(p)+r*dx*.7+u*(float(np.clip(dy,-.008,.045))+(.0035*s.k['fur']*s.size)*1.0);e={**dict(squash=.93-.05*hold+float(np.clip(dy,-.05,.03))*1.6,lift=-.030-.010*hold,lean=.10+.10*hold,tilt=float(np.clip(-dx*2.2,-.10,.10)),open=1.,gaze=(0.,0.),spike=.75,smile=.8,jaw=0.,wild=0.),**{a:b for a,b in kn.items() if a not in('hands','feet')}}
    P=Pose(at=seat,yaw=0.,size=size,**e);B=np.stack([xf,up_,zf],1)@rot(ty);P.yaw=ty;P.R=B*size;inv=lambda x:(x-P.at)@P.R/size**2
    c,sn=math.cos(ty),math.sin(ty)
    def spot(x,z):          # his own x (side) and z (front) as a place on her skin
        a,b=(x*c+z*sn)*size/s.size/lx,(-x*sn+z*c)*size/s.size/lz;p,u=_grip(s,o,float(np.clip(a,-.040,.040)),float(zs+dz/s.size+b),head=hd);return o.out(p),o.Y@u
    H,F=[],[]
    for sg in(-1,1):          # both hands dig into the fur on the side of her head, the feet are wide apart
        a,m=spot(sg*(.088-.020*hold)-sn*.050*hold,.088+.045*c*hold);H.append(inv(a+m*.010*size));a,m=spot(sg*.092,.040);F.append(inv(a+m*.004*size)-A([0,.012,0]))
    for k,sg in enumerate((-1,1)):          # no longer than his arms are
        a=P.body([sg*.070,.155,.018]);v=H[k]-a;l=np.linalg.norm(v);H[k]=a+v*min(1.,.160/l)
    P.hands=H if 'hands' not in kn else [A(x,float) for x in kn['hands']];P.feet=F if 'feet' not in kn else [A(x,float) for x in kn['feet']]
    lk=look if look is not None else to
    if lk is not None and 'gaze' not in kn:d=(A(lk,float)-P.out(P.body((0,.196,.06))))@P.R/size**2@P.B;d=d/(np.linalg.norm(d)+1e-9);P.gaze=(float(np.clip(math.asin(np.clip(d[0],-1,1))/.55,-1,1)),float(np.clip(math.asin(np.clip(d[1],-1,1))/.50,-1,1)))
    return P
Fox.rider=_rider
# ---------------------------------------------------------------- alive
def lag(fn,T,much=1.,n=40,h=1/50):
    """tail and ears come after the body and swing out. fn(t) gives the knobs (with at and yaw if she travels); returns the knobs at T with the swing added"""
    D=[fn(T-(n-1-i)*h) for i in range(n)];q={**STAND,**_fix(D[-1])};X=[]
    y1=q.get('yaw',0.)
    for d in D:
        d={**STAND,**d};a=A(d.get('at',(0,0,0)),float);y=d.get('yaw',0.);z=d.get('size',D[-1].get('_size',1.))
        a=A([a[0],a[1] if len(a)>2 else 0,a[-1]])/z+rot(y)@A([d['shift'][0],0,d['shift'][1]]);X.append((*(rot(y1).T@a),y+d['turn']-d['bend']*.5,d['lift']+.09*d['hip']*(1-.55*d['crouch'])*d['height']+a[1]*0,d['lift']+.09*d['front']*(1-.55*d['crouch'])*d['height']))
    X=A(X);X[:,3]=np.unwrap(X[:,3]);X[:,4]+=X[:,1];X[:,5]+=X[:,1]
    def slow(x,f,z):          # a soft spring that runs after x
        w=2*math.pi*f;a,v=x[0],(x[1]-x[0])/h
        for u in x[1:]:
            for _ in range(3):v+=(w*w*(u-a)-2*z*w*v)*h/3;a+=v*h/3
        return x[-1]-a
    t=A(q['tails'],float).copy()
    for j,(f,g) in enumerate(zip((5.,4.2,3.5,2.9,2.5),(.25,.35,.45,.5,.5))):t[j,0]+=much*np.clip(g*slow(X[:,3],f,.42)*.75-g*slow(X[:,0],f,.42)*7,-.6,.6);t[j,1]+=much*np.clip(-g*slow(X[:,4],f,.42)*8,-.55,.55)
    q['tails']=t;b=np.clip(slow(X[:,2],4.5,.5)*4.5+slow(X[:,5],4.5,.45)*8,-.5,.9)*much;q['eartip']=q['eartip']+b;q['ears']=q['ears']+.22*b;return q
def living(d,T,much=1.,seed=0.,blink=True):
    """nobody stands still: breath, a blink now and then, an ear that turns, the tip of the tail"""
    d={**STAND,**_fix(d)};r=lambda k,a:np.random.default_rng(int(k*7+seed*13+a)&0xffff).random();d['breath']=d['breath']+.45*much*math.sin(2*math.pi*.55*T+seed);t=A(d['tails'],float).copy();t[:,0]+=A([.0,.03,.06,.09,.12])*much*np.sin(1.5*T+seed-A([0,.3,.7,1.1,1.6]));t[:,1]+=A([0,0,.03,.05,.07])*much*np.sin(1.1*T+2*seed-A([0,.3,.7,1.1,1.6]));d['tails']=t
    k=math.floor((T+seed)/2.9);tb=(k+.2+.6*r(k,1))*2.9-seed
    if blink and np.min(d['open'])>.3:d['open']=d['open']*(1-.97*math.exp(-((T-tb)/.050)**2))
    k=math.floor((T+seed)/2.1);te=(k+.2+.6*r(k,2))*2.1-seed;i=int(r(k,3)>.5);e=A(d['earturn'],float).copy();e[i]+=.55*much*math.exp(-((T-te)/.09)**2)*(1 if r(k,4)>.4 else -.6);e+=.05*much*math.sin(.9*T+seed);d['earturn']=e;h=A(d['head'],float).copy();h+=A([.03*math.sin(.8*T+seed),.02*math.sin(1.1*T+1+seed),.025*math.sin(.6*T+2+seed)])*much;d['head']=h;return d
def breathing(T,every=3.6):
    """asleep: in, a little rest, out slowly"""
    u=(T/every)%1.;return float(ss(0,.38,u)*(1-ss(.46,.95,u)))
# ---------------------------------------------------------------- on her way. every paw that is on the ground stays on its spot
def _way(way,yaw=None):
    if hasattr(way,'at'):return way.at
    a=A(way,float);y=yaw or 0.;f=A([math.sin(y),0,math.cos(y)]);return lambda d:(a+f*d if len(a)>2 else A([a[0]+f[0]*d,a[1]+f[2]*d]),y)
def _steps(s,at,dist,L,off,duty,lift,early,rise=None,lead=(0.,0.),span=None,reach=(0.,0.)):
    """where the four paws are when she has come `dist` far. L: metres per full round of legs. span (d0,d1,p0): she stands at d0 and stands again at d1"""
    R=s.R;z=s.size;W=np.zeros((4,4));toe=np.zeros(4);gr=lambda x,zz,y0:(s.ground(x,zz) if callable(s.ground) else y0);down=np.zeros(4);D0,D1,p0=span or (-1e9,1e9,0.);o0=0. if span is None else D0;ph=(dist-o0)/L+p0
    def spot(i,d,zz=0.,ld=1.):
        p,y=at(d);p=p if len(p)>2 else A([p[0],gr(p[0],p[1],s.ground or 0.),p[1]]);q=rot(y)@((R.paw[i]+A([0,0,zz+lead[i//2]*ld]))*z)+p;return A([q[0],gr(q[0],q[2],p[1]),q[2],y])
    def step(i,n,dt):          # the n-th place paw i stands on, and from where to where she is while it stands there. a paw that would have to step again at the very end stands where it shall stop already
        a=(n-off[i]-p0)*L+o0;b=a+dt*L;last=b>D1-.06*L and a>=D0-1e-9;X=spot(i,D0,0,0) if a<D0-1e-9 else spot(i,D1,0,0) if last else spot(i,(a+b)/2);h=.6*dt*L;return X,(max(a,min(D1-h,b)) if last else a),(max(b,D1+1e-6) if last else min(b,max(D0+h,a)) if a<D0-1e-9 and b<=D1+1e-9 else b)
    for i in range(4):
        dt=duty[i//2];n=math.floor(ph+off[i]);X,b0,e0=step(i,n,dt)
        if dist<b0:n-=1;X,b0,e0=step(i,n,dt)
        if dist<e0:W[i]=X;k=(dist-b0)/(e0-b0);toe[i]=-.22*(1-ss(0,.18,k))+.55*ss(.70,1.,k);down[i]=1
        else:
            X1,e1,_=step(i,n+1,dt);e0,e1=max(e0,D0),min(e1,D1);k=float(np.clip((dist-e0)/max(e1-e0,1e-9),0,1));e=early[i//2];g=k**e[0]/(k**e[0]+(1-k)**e[1]*e[2]);a=dt/2*L/z;now=spot(i,dist,-a+2*a*g);W[i]=now+(X-spot(i,e0,-a))*(1-g)+(X1-spot(i,e1,a))*g;x=reach[i//2]*z*math.sin(math.pi*(k*k if i<2 else k**.5));W[i,0]+=x*math.sin(now[3]);W[i,2]+=x*math.cos(now[3]);h=lift[i//2]*math.sin(math.pi*k**.85)**1.1*z;W[i,1]+=h+(rise[i//2]*z*math.sin(math.pi*k) if rise else 0);toe[i]=.55*(1-ss(0,.5,k))-.22*ss(.55,1.,k)
    return W,toe,down,ph
def go(T,t0,t1,D,soft=.3,t_out=None):
    """metres covered at T when she sets off at t0 and stops at t1, D metres on. soft: seconds to get going, and to stop (t_out: other seconds to stop)"""
    a=min(soft,.45*(t1-t0));b=min(soft if t_out is None else t_out,.45*(t1-t0));I=lambda u:u**3-u**4/2;x=float(np.clip(T,t0,t1))-t0;N=t1-t0;v=D/(N-(a+b)/2);r=lambda x:a*I(x/a) if x<a else x-a/2;q=r(min(x,N-b));return v*(q+(b*(.5-I((N-x)/b)) if x>N-b else 0.))
def _legs(s,T,t0,speed,dist,to,L,p0,half):
    """how far she is, how long her steps are and how much of the gait there is (0 standing, 1 all of it)"""
    if to is None:return (speed*(T-t0) if dist is None else dist),L,None,1.
    t1,D=to[:2];N=max(1,round(D/L*half))/half;L=D/N;d=go(T,t0,t1,D,*to[2:]) if dist is None else dist;return d,L,(0.,D,p0),float(ss(0,.62*L,d)*ss(0,.62*L,D-d))
def _soften(q,k,base):
    if k>=1 and base is None:return q
    b={**STAND,**_fix(base or {})};q=_fix(q)
    for n in q:
        if n not in('at','yaw','world','hold'):q[n]=_mixk(b[n],q[n],k)
    return {**{n:v for n,v in b.items() if n not in q and base},**q}
def _bow(at,dist,z):
    """how the way bends under her"""
    a,b=at(dist-.09*z)[1],at(dist+.09*z)[1];return (b-a+math.pi)%(2*math.pi)-math.pi
def _trot(s,T,way=(0,0,0),yaw=None,speed=.55,t0=0.,dist=None,to=None,base=None,stride=.235,high=.026,bounce=1.,**kn):
    """a springy trot. to=(t1,metres): she stands at t0, sets off, and stands again at t1, that many metres on (to=(t1,metres,soft,soft_out): seconds to get going and to stop); base: the pose she begins and ends in. way: a Path (its .at(metres) gives place and direction), or a start place and yaw for a straight line. dist: how far she has come (else speed*(T-t0)); speed up and slow down as you like, the paws hold. gives at, yaw and all knobs: fox.pose(**fox.trot(T,...))"""
    at=_way(way,yaw);z=s.size;d,L,sp,go_=_legs(s,T,t0,speed,dist,to,stride*z*(s.k['leg']**.8),.25,2);W,toe,_,ph=_steps(s,at,d,L,(0,.5,.5,0),(.50,.50),(high,high*.8),((1.6,1.6,1),(1.6,1.6,1)),span=sp);p,y=at(d);cv=_bow(at,d,z);c2=math.cos(4*math.pi*(ph-.27));s1=math.sin(2*math.pi*(ph-.02));b=bounce;t=np.zeros((5,2))
    for j in range(5):t[j]=[.10*b*math.sin(2*math.pi*(ph-.10-.07*j))*(.5+.2*j),.13*b*math.cos(4*math.pi*(ph-.30-.055*j))*(.4+.25*j)]
    q=dict(at=p,yaw=y,world=W,hold=1.,toe=toe,hip=.98-.080*b*math.cos(4*math.pi*(ph-.25)),front=.96-.075*b*math.cos(4*math.pi*(ph-.235)),lift=.004*b,bend=.13*b*s1+cv*.9,roll=.045*b*math.sin(2*math.pi*(ph+.02))-.10*cv,twist=-.05*b*s1,neck=(.35*cv,-.02+.05*b*c2),head=(.35*cv,.02-.045*b*math.cos(4*math.pi*(ph-.20)),.035*b*s1),tail=-.30,tailcurl=.75,tailside=-.8*cv,tails=t,ears=.10+.05*b*c2,eartip=.12+.16*b*math.cos(4*math.pi*(ph-.33)),breath=.3+.3*math.sin(2*math.pi*ph));q=_soften(q,go_,base);q.update(kn);return q
def _walk(s,T,way=(0,0,0),yaw=None,speed=.28,t0=0.,dist=None,to=None,base=None,stride=.23,high=.020,bounce=1.,heavy=None,**kn):
    """a walk, one paw after the other, with weight in it: chest and bottom go up and down in turn, sink on the side whose leg is in the air, and the shoulder blade over the standing leg pushes up. heavy: how much of all that (mother 1, cub .6). for sneaking: sneak()"""
    at=_way(way,yaw);z=s.size;d,L,sp,go_=_legs(s,T,t0,speed,dist,to,stride*z*(s.k['leg']**.8),.35,2);W,toe,_,ph=_steps(s,at,d,L,(.76,.26,0.,.5),(.575,.63),(high*1.1,high*.9),((1.7,1.7,1),(1.9,1.6,1)),lead=(.004,-.006),span=sp);p,y=at(d);cv=_bow(at,d,z);b=bounce*((1. if s.kind=='mother' else .6) if heavy is None else heavy);C=lambda a,n=1:math.cos(2*math.pi*n*(ph-a));t=np.zeros((5,2))
    for j in range(5):t[j]=[.15*b*C(.62+.075*j)*(.45+.22*j),.07*b*C(.16+.05*j,2)*(.4+.25*j)]
    rp,rc=-.085*C(.32),-.080*C(.53);bl=lambda c:.0075*b*max(0.,c)**1.3
    q=dict(at=p,yaw=y,world=W,hold=1.,toe=toe,hip=.985+.078*b*C(.33,2)+.015*b*C(.45,4),front=.965+.066*b*C(.55,2)+.012*b*C(.66,4),shift=(-.0085*b*C(.43),0),bend=.17*b*C(.20)+cv*.9,roll=b*(rp+rc)/2-.05*cv,twist=b*(rc-rp),arch=.10+.10*b*C(.44,2),blade=(bl(C(.53)),bl(-C(.53))),level=.85,neck=(.3*cv-.07*b*C(.20),.17-.035*b*C(.66,2)),head=(.3*cv+.02*b*C(.20),.05+.025*b*C(.40,2),.035*b*C(.60)),ears=.06+.04*b*C(.36,2),eartip=.10*b*C(.44,2),tail=-.62,tailcurl=.9,tailside=-.8*cv,tails=t,breath=.3+.25*C(.25));q=_soften(q,go_,base);q.update(kn);return q
def _sneak(s,T,way=(0,0,0),yaw=None,speed=.16,t0=0.,dist=None,to=None,base=None,stride=.20,high=.044,wait=.93,paw=1,**kn):
    """flat to the ground and very careful: the head stays quite still in the air, low and far forward, only the shoulder blades go up and down; every second step one front paw waits in the air and the ears come forward. wait 0..1: how long. paw 1 or -1: which one waits, the front paw on her +x side or the other (take the one the lens sees). same arguments as trot; begins and ends in STALK (base=STAND: from standing)"""
    at=_way(way,yaw);z=s.size;h=0. if paw>0 else .5;base=STALK if base is None else base;d,L,sp,go_=_legs(s,T,t0,speed,dist,to,stride*z*(s.k['leg']**.8),.35,1);w=lambda p:p-wait/(2*math.pi)*math.sin(2*math.pi*(p-.50));p0=u=0. if sp is None else .35
    for _ in range(30 if p0 else 0):u+=(p0-w(u))*.5
    u+=d/L;d=L*(w(u)-p0);W,toe,_,ph=_steps(s,at,d,L,((.76+h)%1,(.26+h)%1,h,(.5+h)%1),(.58,.68),(high,high*.45),((1.5,1.5,1),(1.7,1.7,1)),lead=(.014,-.004),span=sp,reach=(.012,0.));p,y=at(d);cv=_bow(at,d,z);C=lambda a,n=1:math.cos(2*math.pi*n*(ph+h-a));st=max(0.,math.cos(2*math.pi*(u-.50)))**2*wait;t=np.zeros((5,2))
    t[:,0]=[.03*math.sin(2*math.pi*(ph-.1*j)) for j in range(5)];t[4,0]+=.55*st*math.sin(2*math.pi*2.3*T);t[3,0]+=.22*st*math.sin(2*math.pi*2.3*T+.7);r=.085*C(.32);bl=lambda c:.0115*max(0.,.35+.65*c)
    q=dict(at=p,yaw=y,world=W,hold=1.,toe=toe,hip=.60+.035*C(.33,2),front=.50,shift=(0.,.004),bend=.10*C(.20)+cv*.9,turn=.05*C(.20),roll=-r*.5-.05*cv,twist=r,arch=.16,blade=(bl(C(.53)),bl(-C(.53))),elbow=.55,neck=(.35*cv,.86),head=(.35*cv,.02,0.),hock=.15,ears=.48-.58*st,earturn=.25*(1-st),tail=-.36,tailcurl=.62,tailside=-.8*cv,tails=t,breath=.12+.1*(1-st));q=_soften(q,go_,base);q.update(kn);return q
def _run(s,T,way=(0,0,0),yaw=None,speed=1.7,t0=0.,dist=None,to=None,base=None,stride=.56,high=1.,**kn):
    """a run in bounds: the hind legs push together, she flies stretched out, lands on her front paws, gathers, and the hind paws land in front of them"""
    at=_way(way,yaw);z=s.size;d,L,sp,go_=_legs(s,T,t0,speed,dist,to,stride*z*(s.k['leg']**.6),.085,1);hi=high;W,toe,down,ph=_steps(s,at,d,L,(.48,.42,.05,-.01),(.22,.30),(.030,.018),((1.0,1.6,.60),(1.75,1.25,1.7)),(.040*hi,.020*hi),(.008,-.026),span=sp,reach=(.020,-.020));u=ph%1.;p,y=at(d);cv=_bow(at,d,z);C=lambda a,n=1:math.cos(2*math.pi*n*(u-a));t=np.zeros((5,2))
    for j in range(5):t[j]=[-.25*cv,.16*C(.60+.07*j)*(.35+.25*j)]
    q=dict(at=p,yaw=y,world=W,hold=1.,toe=toe,lift=(.010+.008*C(.37,2))*hi,hip=.98+.22*hi*C(.62),front=.98+.20*hi*C(.18),arch=.26-.62*C(.36),long=1.055+.105*C(.36),stretch=1.01+.03*C(.37),roll=-.22*cv,bend=cv*1.1,level=.85,neck=(.4*cv,.10),head=(.4*cv,.03-.05*C(.60),0),tail=.12+.24*C(.10),tailcurl=.10,tailside=-.9*cv,tails=t,ears=.44+.16*C(.30),eartip=.30+.30*C(.30),breath=.3+.4*C(.8),open=.95);q=_soften(q,go_,base);q.update(kn);return q
def wiggle(T,t0=0.,much=1.,f=3.1,base=None,**kn):
    """the bottom wiggles before a pounce; head and front paws are quite still. t0: when it begins (it swells up over a third of a second)"""
    b=dict(STALK if base is None else base);k=much*float(ss(0,.35,T-t0));p=2*math.pi*f*(T-t0);x=.0150*k*math.sin(p);tn=x/.054;b['turn']=b['turn']-tn;sh=A(b['shift'],float);b['shift']=sh+A([x*.52,0]);b['roll']=b['roll']+.16*k*math.sin(p-.4);b['bend']=b['bend']+tn*1.1;b['hip']=b['hip']+.07*k*math.cos(2*p);W=A(b['paws'],float).copy();lf=np.maximum(0,A([math.sin(p+.5),-math.sin(p+.5)]));W[2:,1]+=.0080*k*lf;b['paws']=W;t=A(b['tails'],float).copy()
    for j in range(5):t[j,0]+=.34*k*math.sin(p-.9-.55*j)*(.45+.16*j)
    b['tails']=t;b['neck']=A(b['neck'],float)+A([-tn*.05,.05*k]);b.update(kn);return b
Fox.trot=_trot;Fox.walk=_walk;Fox.run=_run;Fox.sneak=_sneak
def _glide(t,x,T):
    """a smooth line through the points that never overshoots (Fritsch and Carlson)"""
    h=np.diff(t);d=np.diff(x,axis=0)/h.reshape(-1,*[1]*(x.ndim-1));n=len(h);i=int(np.clip(np.searchsorted(t,T,'right')-1,0,n-1))
    def m(j):
        if n==1:return d[0]
        if 0<j<n:
            a,b=d[j-1],d[j];w1,w2=2*h[j]+h[j-1],h[j]+2*h[j-1];ok=a*b>0;return np.where(ok,(w1+w2)/(w1/np.where(ok,a,1.)+w2/np.where(ok,b,1.)),0.)
        k=0 if j==0 else n-1;l=1 if j==0 else n-2;a,b=d[k],d[l];e=((2*h[k]+h[l])*a-h[k]*b)/(h[k]+h[l]);e=np.where(e*a<=0,0.,e);return np.where((a*b<0)&(np.abs(e)>3*np.abs(a)),3*a,e)
    u=(T-t[i])/h[i];return _herm(u,x[i],x[i+1],m(i)*h[i],m(i+1)*h[i])
def flow(T,*K):
    """from pose to pose without stopping at each one: flow(T,(t,pose),(t,pose),...). a pose may leave knobs out: then it says nothing about them. (keys() of kit8 works too, it rests at every key)"""
    o={};n=[k for t,d in K for k in d]
    for k in dict.fromkeys(n):
        P=[(t,d[k]) for t,d in K if k in d];t=A([p[0] for p in P],float);x=np.stack([np.asarray(p[1],float) for p in P]);o[k]=x[0] if len(P)==1 or T<=t[0] else x[-1] if T>=t[-1] else _glide(t,x,T)
        if np.ndim(o[k])==0:o[k]=float(o[k])
    return o
def change(T,*K,step=1.):
    """from pose to pose like kit8's keys(), but no paw is dragged over the ground: a paw that has another place in the next pose takes a step, one after the other. change(T,(t,pose),(t,pose),...); she rests between two equal poses. step: how high"""
    K=[(t,{**STAND,**_fix(p)}) for t,p in K]
    if T<=K[0][0]:return dict(K[0][1])
    if T>=K[-1][0]:return dict(K[-1][1])
    i=max(j for j,(t,_) in enumerate(K) if t<=T);(ta,a),(tb,b)=K[i],K[i+1];x=(T-ta)/(tb-ta);e=float(ss(0,1,x));q={n:_mixk(a[n],b[n],e) for n in b};la,lb=np.any(a['taillay']),np.any(b['taillay'])
    if la!=lb:q['taillay']=(a if la else b)['taillay'];q['tailfree']=a['tailfree']*(1-e)+e if la else 1-e+b['tailfree']*e          # she lays it down, or takes it up
    for p,w in enumerate((0.,.24,.36,.12)):          # front l, hind r, front r, hind l
        d=b['paws'][p]-a['paws'][p];t=(b['pawturn'][p]-a['pawturn'][p]+math.pi)%(2*math.pi)-math.pi;y=float(np.clip((x-w)/.60,0,1));k=float(ss(0,1,y));far=np.linalg.norm(d)+.02*abs(t);q['paws'][p]=a['paws'][p]+d*k;q['pawturn'][p]=a['pawturn'][p]+t*k
        if far>.0015 and max(a['free'][p],b['free'][p])<.5:q['paws'][p][1]+=step*min(.020,.003+.35*far)*math.sin(math.pi*y)**1.1;q['toe'][p]+=.35*math.sin(math.pi*y)*min(1,far/.03)
    return q
def _herm(u,a,b,va,vb):return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*va+(-2*u**3+3*u*u)*b+(u**3-u*u)*vb
def _pounce(s,T,t0,a,b,land=None,high=.11,wig=1.,after=None,**kn):
    """a leap from a to b (places on the ground). t0: the hind paws leave the ground. land: the front paws touch b, on the hundredth of a second (default t0+.36). before t0-.45 she lies flat and wiggles (wig=0: no), afterwards she stands in `after` (default STAND) at b. high: how high, in her own metres"""
    z=s.size;land=t0+.36 if land is None else land;F_=land-t0;t=T-t0;g=(lambda p:A([p[0],s.ground(p[0],p[-1]),p[-1]])) if callable(s.ground) else (lambda p:A(p,float) if len(p)>2 else A([p[0],s.ground or 0.,p[1]]));a,b=g(a),g(b);d=b-a;yaw=math.atan2(d[0],d[2]);D=math.hypot(d[0],d[2])/z;after={**STAND,**_fix(after or {})};x0,x1=.045,D-.012;v=(x1-x0)/F_
    x=-.018*float(ss(-.60,-.20,t)) if t<-.17 else _herm((t+.17)/.17,-.018,x0,0,v*.17*.9) if t<0 else x0+v*t if t<F_ else _herm((t-F_)/.20,x1,D,v*.20*.55,0) if t<F_+.20 else D
    base=wiggle(T,t0-1.6,wig*float(1-ss(-.42,-.20,t))) if wig and t<-.18 else dict(STALK)
    low={**STALK,'hip':.44,'front':.24,'squash':.95,'arch':.35,'neck':(0,.30),'tail':-.1};go={**STALK,'hip':1.20,'front':1.46,'arch':-.30,'long':1.08,'neck':(0,-.05),'head':(0,.05,0),'tail':-.55,'tailcurl':.1,'ears':.30,'free':0.,'hock':0.}
    reach={**POUNCE,'lift':0.,'pitch':.10,'arch':.05,'stretch':1.,'long':1.04,'hip':1.16,'front':.90,'paws':_p(.002,.012,.052,.004,.045,-.022),'toe':(-.1,-.1,.6,.6),'tail':.35,'ears':.30,'neck':(0,.05),'head':(0,.18,0)}
    K=[(-.60,STALK),(-.18,low),(0.,go),(F_*.30,{**POUNCE,'lift':0.,'pitch':0.,'hip':1.05,'front':1.38,'stretch':1.02,'long':1.10}),(F_*.62,{**POUNCE,'lift':0.,'pitch':.04,'hip':1.18,'front':1.24,'arch':.30,'long':1.02,'stretch':1.,'paws':_p(.002,.050,.058,.004,.062,-.055),'tail':.25}),(F_*.94,reach),(F_,{**reach,'front':.84,'hip':1.18,'lift':0.}),(F_+.10,{**LAND,'front':.22,'hip':.98,'arch':.30,'free':0.}),(F_+.24,{**LAND,'front':.62,'hip':.62,'arch':.30,'squash':.95,'tail':.35,'free':0.,'neck':(0,-.05)}),(F_+.42,{**after,'hip':after['hip']*1.05,'front':after['front']*1.03}),(F_+.62,after)]
    q=flow(t,*[(u,{**STAND,**_fix(p)}) for u,p in K]) if t>-.18 else {**base,**{n:_mixk(base[n],low[n],float(ss(-.44,-.18,t))) for n in('hip','front','squash','arch','neck','tail')}}
    if 0<t<F_:q['lift']=q['lift']+4*high*(t/F_)*(1-t/F_)
    W=np.zeros((4,4));hold=np.zeros(4);sp=lambda p,i,P:p+rot(yaw)@((s.R.paw[i]+P[i]*A([s.k['girth'],s.k['leg'],s.k['leg']]))*z);SP=A(base['paws'],float) if t<-.18 else A(STALK['paws']);BP=A(after['paws'])
    for i in range(4):
        out,inn=((-.075,F_) if i<2 else (.012,F_+.075+.012*(i==3)));m=(out+inn)/2;e=sp(a,i,SP) if t<m else sp(b,i,BP)
        if callable(s.ground):e[1]=s.ground(e[0],e[2])
        W[i]=[*e,yaw+(0 if t<m else after['pawturn'][i])];hold[i]=(1-ss(out,out+.085,t)) if t<m else ss(inn-.11,inn-.01,t)
    q['free']=np.where((A([-.075,-.075,.012,.012])<t)&(t<A([F_,F_,F_+.08,F_+.08])),1.,0.)*1.;q['world']=W;q['hold']=hold;p=a+d*(x/max(D,1e-6));p[1]=a[1]+(b[1]-a[1])*float(np.clip((x-x0)/(x1-x0),0,1));q.update(at=p,yaw=yaw);q.update(kn);return q
def _mixk(a,b,k):x=np.asarray(a,float)*(1-k)+np.asarray(b,float)*k;return float(x) if x.ndim==0 else x
Fox.pounce=_pounce
# ---------------------------------------------------------------- the mother gets up
def _upright(s,turn=-1.15):
    """how she stands when she has got up from CURLED (same at, same yaw)"""
    R=s.R;ch=A([-.055,0,-.004]) if s.kind=='mother' else A([-.040,0,-.010]);sh=(ch-rot(turn)@A([0,0,R.J['chest'][2]]))[[0,2]];return K_(**{**STAND,'turn':turn,'shift':sh,'paws':footing(turn,sh,s.kind),'pawturn':turn})
def _stood(s,at,yaw,turn=-1.15):
    """at and yaw for STAND (or walk, trot ...) that go on exactly where getup(1) ends"""
    q=_upright(s,turn);p=A(at,float)+rot(yaw)@A([q['shift'][0],0,q['shift'][1]])*s.size
    if callable(s.ground) and len(p)>2:p[1]=s.ground(p[0],p[2])+(at[1]-s.ground(at[0],at[2]))
    return p,yaw+turn
def _rise(s,u,C,E,turn,o0):
    """her trunk while she gets up: the chest goes over the front paws first, then the bottom comes up and swings round behind it. never higher in front than the back can follow in one round line"""
    pc=lambda *P:flow(u,*[(t,{'x':x}) for t,x in P])['x'];q={n:C[n] for n in('turn','shift','lift','height','crouch','pitch','squash','stretch')};q['bend']=pc((.20,C['bend']),(.42,2.10),(.56,1.32),(.70,.40),(.80,-.05),(.88,0.));q['turn']=pc((.24,C['turn']),(.42,C['turn']*.74+turn*.26),(.56,C['turn']*.42+turn*.58),(.70,C['turn']*.13+turn*.87),(.81,turn));q['roll']=pc((.20,C['roll']),(.42,.12),(.55,-.03),(.70,0.));q['plump']=pc((.16,C['plump']),(.40,.60),(.66,0.));q['long']=pc((.30,C['long']),(.62,1.14),(.80,1.03),(.90,1.));q['twist']=0.
    q['front']=pc((.21,C['front']),(.31,.42),(.44,.74),(.56,.86),(.67,.90),(.78,1.02),(.88,1.));q['hip']=pc((.38,C['hip']),(.48,.17),(.56,.38),(.66,.80),(.755,1.07),(.86,1.));q['arch']=pc((.25,C['arch']),(.44,.18),(.58,.42),(.72,.35),(.86,0.))
    # the chest keeps over the front paws; the bottom swings round behind it
    c1=A([E['shift'][0],0,E['shift'][1]])+rot(turn)@A([0,0,s.R.J['chest'][2]]);to=o0+(c1-o0)*float(ss(.26,.66,u))+rot(turn)@A([0,0,1.])*.018*pc((.40,0.),(.60,1.),(.80,0.))
    for _ in range(3):o=_rig(s,trunk=True,size=1.,ground=0.,**q);q['shift']=q['shift']+(to-o.p[3])[[0,2]]
    o.p=[p+(to-o.p[3])*A([1,0,1]) for p in o.p];return q,o
def _getup(s,u,turn=-1.15,shake=1.,asleep=None,**kn):
    """from CURLED (u 0) to standing (u 1), for 3.5 to 6 seconds: eyes, then the head, front paws one by one, a slow blink, a look back at him, weight forward, the bottom comes up, a shake. put it in with the same at and yaw as CURLED. turn: which way her body points when she stands. on slope or plane: the paws find the ground"""
    C=dict(asleep or CURLED);E=_upright(s,turn);u=float(np.clip(u,0,1));k=lambda a,b:float(ss(a,b,u));m=lambda n,a,b:_mixk(C[n],E[n],k(a,b));q={n:m(n,.30,.80) for n in E if not isinstance(E[n],(str,type(None)))};pc=lambda *P:flow(u,*[(t,{'x':x}) for t,x in P])['x']
    o0=_rig(s,trunk=True,**{**C,'size':1.,'ground':0.}).p[3];q.update(_rise(s,u,C,E,turn,o0)[0]);q['hock']=A([pc((.42,1.),(.60,.35),(.74,0.)),pc((.46,1.),(.64,.35),(.76,0.))])
    nn,hd=C['neck'],C['head'];q['neck']=A([pc((.06,nn[0]),(.24,-.05),(.6,.10),(.86,E['neck'][0])),pc((.05,nn[1]),(.13,.42),(.24,-.14),(.40,.16),(.56,.36),(.68,.22),(.82,E['neck'][1]))]);q['head']=A([pc((.08,hd[0]),(.24,.62),(.38,.72),(.47,.92),(.55,.88),(.66,.45),(.88,E['head'][0])),pc((.05,hd[1]),(.14,-.10),(.24,.02),(.50,.10),(.66,.12),(.86,E['head'][1])),pc((.06,hd[2]),(.18,.12),(.32,-.06),(.47,-.10),(.60,0.),(.86,E['head'][2]))])
    o=pc((.02,0.),(.07,.30),(.10,.08),(.17,.66),(.21,.56),(.29,.92),(.350,.92),(.385,.03),(.400,.03),(.445,.95),(.80,.95),(.845,.10*shake+.85*(1-shake)),(.945,.10*shake+.85*(1-shake)),(1.,1.));q['open']=A([o,o]);q['gaze']=A([pc((.24,0.),(.33,-.05),(.41,.15),(.47,.85),(.56,.80),(.63,0.)),pc((.24,0.),(.41,0.),(.47,.18),(.56,.10),(.63,0.))]);q['smile']=pc((.44,0.),(.53,.42),(.66,.36),(.82,.10),(.95,.25),(1.,0.));q['brow']=pc((.10,0.),(.18,.35),(.32,.15),(.48,.5),(.64,.2),(.85,0.));q['sleep']=C.get('sleep',0.)*(1-k(.0,.16))
    q['ears']=A([1,1.])*pc((.0,C['ears'][0]),(.05,.18),(.09,-.05),(.52,.12),(.72,0.),(1.,0.));q['earturn']=A([pc((.0,0.),(.03,.5),(.06,-.1),(.12,0.),(.60,0.),(.65,.4),(.70,0.)),pc((.05,0.),(.08,.55),(.12,0.),(.30,0.),(.36,.75),(.54,.70),(.62,0.))])
    for n,x in(('tail',((.30,C['tail']),(.60,-.55),(.80,-.60),(1.,E['tail']))),('tailside',((.28,C['tailside']),(.62,.30),(.84,0.))),('tailbend',((.24,C['tailbend']),(.42,1.55),(.60,.80),(.86,0.))),('tailcurl',((.40,C['tailcurl']),(.74,.75),(1.,E['tailcurl'])))):q[n]=pc(*x)
    if np.any(C.get('taillay',0)):q['taillay']=C['taillay'];q['tailfree']=max(float(C.get('tailfree',0.)),k(.24,.46))
    q['breath']=pc((0,C['breath']),(.05,1.2),(.14,.2),(.24,.9),(.36,.3),(.5,1.),(.7,.1),(.84,.9),(1.,.3))
    # paws: each goes on its own, the others hold. the hind left stays folded under her until her bottom is off the ground and then goes straight to its place; the hind right first steps to where her bottom comes up
    g,l=s.k['girth'],s.k['leg'];wd=A([g,l,l]);P0,P1=A(C['paws']),E['paws'];W=P0.copy();t0,t1=A(C['pawturn'],float),A(E['pawturn'],float);wr=lambda a:(a+math.pi)%(2*math.pi)-math.pi;pt=t0.copy();toe=np.zeros(4);h=lambda a,b,p=1.2:math.sin(math.pi*float(np.clip((u-a)/(b-a),0,1)))**p
    for i,(a,b,up) in enumerate(((.285,.365,.014),(.365,.450,.022))):e=k(a,b);W[i]=P0[i]+(P1[i]-P0[i])*e;W[i][1]+=up*h(a,b);pt[i]=t0[i]+wr(t1[i]-t0[i])*e;toe[i]=.35*h(a,b)
    a,b=.565,.680;e=k(a,b);W[2]=P0[2]+(P1[2]-P0[2])*e;W[2][1]=.026*h(a,b);pt[2]=t0[2]+wr(t1[2]-t0[2])*e;toe[2]=.4*h(a,b);um,a,b,c,d=.58,.49,.59,.685,.775
    if u>a:
        o_=_rise(s,um,C,E,turn,o0)[1];f=o_.Rb[0][:,2];y=math.atan2(f[0],f[2]);Y=rot(y);S=(o_.p[0]*A([1,0,1])+Y@((s.R.paw[3]-s.R.J['pelvis'])*A([1,0,1])+A([.006,0,.030]))-s.R.paw[3]*A([1,0,1]))/wd;S[1]=0;e=k(a,b);W[3]=P0[3]+(S-P0[3])*e+(Y@A([.015,0,0]))/wd*h(a,b,1.);W[3][1]=.018*h(a,b);y1=t0[3]+wr(y-t0[3]);pt[3]=t0[3]+(y1-t0[3])*e;toe[3]=.4*h(a,b)
        if u>c:e=k(c,d);W[3]=S+(P1[3]-S)*e+(Y@A([.012,0,0]))/wd*h(c,d,1.);W[3][1]=.024*h(c,d);pt[3]=y1+wr(t1[3]-y1)*e;toe[3]=.4*h(c,d)
    q['paws']=W;q['pawturn']=pt;q['toe']=toe
    # the shake runs from the head to the tail
    if shake:
        e=shake*k(.825,.865)*(1-k(.93,.985));ph=2*math.pi*3.1*(u-.83)/.155;w=lambda d:math.sin(ph-d)*e;q['head'][2]+=.30*w(0);q['head'][0]+=.10*w(.4);q['neck'][0]+=.08*w(.5);q['twist']+=.16*w(1.0);q['roll']+=.10*w(1.3);q['ruffle']=.55*e;q['eartip']=A([.55*w(.9),-.55*w(.9)]);q['ears']=q['ears']+.25*e;t=np.zeros((5,2))
        for j in range(5):t[j,0]=.13*w(2.0+.62*j)*(.62+.05*j)
        q['tails']=t;q['squint']=.5*e
    q.update(_fix(kn));return q
Fox.getup=_getup;Fox.upright=_upright;Fox.stood=_stood
def _back(s,u,at=(0,0,0),yaw=0.,deep=.45,level=.4,**kn):
    """the place on her back while she gets up: (place, frame) for him"""
    return _saddle(s,at,yaw,deep,level,**_getup(s,u,**kn))
Fox.back=_back
def _lower(s,u,at,yaw,to,base=None,nod=.42,gap=.004,**kn):
    """she lowers her nose to a point in front of her: u 0 standing, u 1 the tip of her nose is there (gap: her own metres short of it). it comes down first and then forward, slowly. base: the pose she starts from. gives the knobs"""
    b={**STAND,**_fix(base or {})};u=float(np.clip(u,0,1));e=float(ss(0,1,u));z=s.size;to=A(to,float);n0=_nose(s,at,yaw,**b);d=(to-n0)*A([1,0,1]);f=unit(d) if np.linalg.norm(d)>.02*z else rot(yaw)@A([0,0,1.]);tg=to-f*gap*z;pre=tg-f*.030*z+A([0,.022*z,0]);c=n0*.45+pre*.55+A([0,.035*z,0])-f*.0*z;k1=float(ss(0,.80,u));k2=float(ss(.62,1.,u));p=(1-k1)**2*n0+2*k1*(1-k1)*c+k1*k1*pre;p=p+(tg-pre)*k2
    q=dict(b);q['head']=b['head']+A([0,nod*e,0]);q['ears']=b['ears']+A([-.10,-.10])*e;hy=A(b['head'],float);yw=math.atan2(tg[0]-at[0],tg[-1]-at[-1])-yaw-b['turn'];yw=(yw+math.pi)%(2*math.pi)-math.pi;x0=A([b['front']*(1-.42*e),b['shift'][1]+.010*e,b['neck'][1]+1.02*e,b['neck'][0]+.5*np.clip(yw,-.8,.8)*e,hy[0]+.4*np.clip(yw,-.8,.8)*e]);x=x0.copy();sc=A([.35,.03,.6,.5,.6])
    def put(x):r=dict(q);r['front']=float(x[0]);r['shift']=A([b['shift'][0],x[1]]);r['neck']=A([x[3],x[2]]);r['head']=A([x[4],q['head'][1],q['head'][2]]);r['arch']=b['arch']+.22*e;return r
    F=lambda x:np.concatenate([(_nose(s,at,yaw,**put(x))-p)/z*60,(x-x0)/sc*.10])
    for _ in range(7):
        r=F(x);Ja=np.stack([(F(x+np.eye(5)[i]*sc[i]*.01)-r)/(sc[i]*.01) for i in range(5)],1);dx=np.linalg.solve(Ja.T@Ja+np.eye(5)*1e-4,-Ja.T@r);x=x+np.clip(dx/sc,-.6,.6)*sc
        if np.linalg.norm(r[:3])<.02:break
    q=put(x);q.update(_fix(kn));return q
Fox.lower=_lower
