"""The black rocks: python3 rocks.py -> data/isle/rocks.bin
Each is a block of lava broken along its joints: flat faces, steps where slabs have come away, cracks, corners worn round by the sea."""
import os,sys,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from clay import *;from pack import Pack
def rock(seed,size,faces=15,step=.10,wear=.022,h=.034,flat=.25,cells=(.62,.42,.62),tilt=.25,extra=None,crack=.035,lo_cut=-.55):
    """size: half its length, height, width. step: how far slabs stand proud. wear: how round the sea has made the edges"""
    r=np.random.default_rng(seed);S=A(*size);m=.22;f=Field(-S*A(1.12,1,1.12)-m,S*1.12+m,h);p=f.pts()
    # bent a little, so no face is a perfect plane
    w=np.stack([fbm(p*.9+7.1*k,2,seed*5+k) for k in range(3)],-1)*.10;q=p+w
    d=np.full(p.shape[:3],-9.,np.float32)
    for i in range(faces):                    # the block itself: cut by planes from all round
        n=nrm(r.normal(size=3)*A(1,.75,1));
        if n[1]<-.3:n[1]*=-1
        sup=float(np.sqrt(((n*S)**2).sum()));d=smax(d,q@n-sup*r.uniform(.74,.98),wear)
    top=nrm(A(r.uniform(-.2,.2),1,r.uniform(-.2,.2)));d=smax(d,q@top-S[1]*r.uniform(1-flat,1),wear*.7);d=smax(d,-(q[...,1])-S[1]*.98,.03)
    # the joints: three families of cracks, nearly square to each other, cut it into blocks; each block stands a little in or out
    a=r.uniform(0,3.14);t=r.uniform(-tilt,tilt,2);X=nrm(A(np.cos(a),t[0],np.sin(a)));Y=nrm(A(-t[0],1,t[1]));Z=nrm(np.cross(X,Y));Y=np.cross(Z,X)
    for lev,(k,am) in enumerate([(1,1),(.46,.42)]):
        g=[];e=[];o=[]
        for ax,c,j in ((Y,cells[1],1),(X,cells[0],0),(Z,cells[2],2)):
            u=(q@ax)/(c*k)+.35*fbm(p*(1.1/k)+11*j,2,seed*3+j+9*lev)+(((np.sin(g[0]*37.7+j*5.1+seed)*4375.85)%1)*.9 if g else 0);i=np.floor(u);jit=.0;g.append(i.astype(np.int64));e.append(np.minimum(u-i,1-(u-i))*c*k);o.append((u-i-.5)*c*k)
        hs=lambda a,b,c:(np.sin(g[0]*a+g[1]*b+g[2]*c+seed*3.3+lev*17)*43758.5453)%1;H=hs(127.1,311.7,74.7);d=d+(.44,.36)[lev]*sum((hs(*v)-.5)*w for v,w in zip(((269.5,183.3,51.9),(91.7,37.3,219.1),(17.1,241.9,133.7)),o))      # every block broken off at its own slant
        edge=np.minimum(np.minimum(e[0],e[1]),e[2]);d=d+am*step*(H-.35)*np.clip(edge/(.015*k),0,1)**.6;d=np.maximum(d,-9);d=d+am*crack*np.exp(-(edge/(.012+.012*k))**2)*np.clip(fbm(p*2.3,2,seed+40)*1.6+.55,0,1)
    if extra is not None:d=extra(d,p,q,r)
    # what weather and water did: scooped hollows, a skin of small lumps
    d=d+.035*np.maximum(fbm(p*2.1,3,seed+20),0)*S.min()*1.6+.014*(np.abs(fbm(p*4.6,3,seed+30))-.2)+.012*np.abs(fbm(p*12,2,seed+33));f.F=d.astype(np.float32)
    P,N,Q=f.skin(2);m=P[:,1]>lo_cut*S[1]*1.6;P,N,Q=keep(P,N,Q,m);P,N,Q=whole(P,N,Q);ao=f.shade(P,N,(.03,.08,.18,.35));T=tris(Q,P);return P,N,T,ao
def whole(P,N,Q):                             # crumbs that hang in the air are swept away
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    a=np.r_[Q[:,0],Q[:,1],Q[:,2]];b=np.r_[Q[:,1],Q[:,2],Q[:,3]];_,l=cc(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(P),)*2),directed=False);return keep(P,N,Q,l==np.bincount(l).argmax())
def seat(d,p,q,r):
    """the drummer's: a place to sit (its top at y=0, round x=0), a shelf for his feet and the stand in front"""
    x,y,z=p[...,0],p[...,1],p[...,2];n=fbm(p*3.1,3,5)
    d=smax(d,y-(.005+.012*n+.05*np.clip(np.hypot(x+.05,z)-.32,0,1)*(1+n)),.03)                       # flat where he sits
    shelf=np.maximum(np.maximum(.165+.05*n-x,-(y+.392+.012*n+.10*np.clip(np.abs(z)-.62,0,1)*(1+n))),-1);d=smax(d,-shelf,.035);return d
if __name__=='__main__':
    K=Pack()
    R=dict(stack=dict(seed=5,size=(.95,1.25,.85),faces=17,cells=(.7,.5,.7)),slab=dict(seed=12,size=(1.45,.55,1.05),faces=15,cells=(.8,.3,.8),step=.09),wedge=dict(seed=23,size=(1.05,.95,.8),faces=12,tilt=.55,step=.13),
           ledge=dict(seed=31,size=(1.25,.9,1.15),faces=18,cells=(.75,.32,.7),step=.15),cobble=dict(seed=44,size=(.9,.68,.8),faces=14,h=.062,step=.07,wear=.12),reef=dict(seed=52,size=(1.9,.42,.95),faces=16,cells=(.6,.26,.6),step=.12,h=.04))
    only=sys.argv[1:]
    for k,o in R.items():
        if only and k not in only:continue
        P,N,T,ao=rock(**o);K.add(k,P,N,T,ao=ao)
        P,N,T,ao=rock(**{**o,'h':o.get('h',.034)*2.1});K.add(k+' far',P,N,T,ao=ao)      # the same stone for far away, and for its shadow
    # the drummer's is modelled round him, so its block is lifted out of the middle
    def seat_rock():
        r=lambda d,p,q,g:seat(d,p,q,g);global rock
        S=dict(seed=71,size=(1.75,1.0,1.35),faces=17,cells=(.7,.33,.66),step=.12,wear=.03,h=.036)
        import clay
        o=A(.35,-.72,.05)
        return S,o
    S,o=seat_rock()
    P,N,T,ao=rock(extra=lambda d,p,q,r:seat(d,p+o,q+o,r),lo_cut=-.5,**S);K.add('seat',P+o,N,T,ao=ao);P,N,T,ao=rock(extra=lambda d,p,q,r:seat(d,p+o,q+o,r),lo_cut=-.5,**{**S,'h':.075});K.add('seat far',P+o,N,T,ao=ao)
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../data/isle');os.makedirs(d,exist_ok=True);K.save(os.path.join(d,'rocks.bin'))
