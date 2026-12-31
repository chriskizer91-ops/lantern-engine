"""the brain of still 13 for a camera that backs away from it: signals run, the picture opens onto more cells.
   python3 brain.py prep     once: paints the cells as scenes/brain/shot.py does, adds what brain_prep.py found outside the frame → data/parts/P8/brain/S.npz
   B=Brain(); B.light(L, T, blur=1.) → linear light at 960 x 402; L µm from the knot"""
import sys,os,math,numpy as np;HERE='/home/user/lantern-engine/one_drop';BD=HERE+'/data/parts/P8/brain/';sys.path.append(HERE);import film
def prep(thin):
    argv=sys.argv;sys.argv=['shot.py','1','p8',f'thin={thin}'];sys.path[:0]=[HERE+'/scenes/brain'];src=open(HERE+'/scenes/brain/shot.py').read();a,b=src.index('from prep import *'),src.index("say('patches',len(S['P'])/1e6)");src=src[a:b]
    G={};PU=[]
    i=src.index('def paint(');src=src[:i]+"pulse=PULSE\n"+src[i:]
    def PULSE(b,P,n,size,seed,rr=(.12,.9)):                                                                             # do not paint the passing signals: write down where they are
        S0=G['swc'](b);x,y,z=G['CAM'].see(S0[:,:3]);m=np.where((np.abs(z-G['ZF'])<9)&(x>40)&(x<1920-40)&(y>30)&(y<804-30)&(S0[:,3]>rr[0])&(S0[:,3]<rr[1])&(np.hypot(x-960,y-402)>230))[0]
        if len(m) and n:
            for i,s in zip(np.random.default_rng(seed+b).choice(m,n),np.random.default_rng(b).uniform(*size,n)):PU.append((b,int(i),s,.55 if rr[1]>1 else 1.))
        return 0.
    G['PULSE']=PULSE;src=src.replace("Z.append(dict(P=c['P'][m],N=c['N'][m]","CROWDZ=len(Z);Z.append(dict(P=c['P'][m],N=c['N'][m]");src=src.replace("S=pack(Z);del Z","IDS=np.concatenate([np.full(len(z['P']),k,np.int16) for k,z in enumerate(Z)]);S=pack(Z);del Z");exec(src,G);S=G['S'];W0=np.zeros(len(S['P']),np.uint8);say=G['say'];say('inside',len(W0)/1e6)
    # which patches belong to which cell (for the signals): the order of shot.py is main, six neighbours
    cell=G['IDS'];first=[G['MAIN'],11134,11009,13842,35663,46077,24867]
    # ---- the outside
    PAL=G['PAL'];size=G['size'];warm=G['warm'];paint=G['paint'];o=np.load(BD+'out.npz');L=[S];cells=[cell]
    KP={11134:(.36,0,.44),11009:(.7,.03,.42),13842:(.6,.02,.40),35663:(.6,.03,.4),46077:(.6,.02,.42),24867:(.6,.02,.42),10016:(.2,-.05,.5),10729:(.22,-.05,.5),17605:(.22,-.05,.5),12521:(.18,-.05,.5)};AX=dict(zip(G['AXON'],zip((1.3,.8,1.,.6,.9,.7,.8),(.6,.4,.5,.62,.45,.5,.4))))
    for b in np.unique(o['b']):
        m=o['b']==b;c={k:o[k][m] for k in('P','N','a','r')};c['den']=np.zeros(m.sum(),np.uint8);c['hin']=np.zeros(m.sum(),bool);b=int(b)
        if b==G['MAIN']:z=paint(c,1.25,.14,.72,warm(c['P']))
        elif b in KP:z=paint(c,*KP[b])
        else:
            ax=G['far_right'](c);u,v,zz=G['CAM'].see(c['P']);k,h1=AX.get(b,(.7,.45));u0=np.clip((u-1500)/500,0,1);z=paint(c,.75*k*ax*np.exp(-np.maximum(u-2400,0)/1200.),-.05,h1);z['r']=(z['r']*ax).astype(np.float32);q=ax>0;z={kk:vv[q] for kk,vv in z.items()}
        L.append(z);cells.append(np.full(len(z['P']),first.index(b) if b in first else 99,np.int16))
    c=np.load(BD+'crowd.npz');c={k:c[k] for k in c};n=len(c['ids']);rg=np.random.default_rng(4);ids0=np.load(HERE+'/data/brain/set/crowd.npz')['ids'];B=np.exp(rg.normal(-.2,.9,n))*(rg.random(n)<.6)*.06;rg=np.random.default_rng(4);B0=np.exp(rg.normal(-.2,.9,len(ids0)))*(rg.random(len(ids0))<.6)*.06;B[np.searchsorted(c['ids'],ids0)]=B0                         # the cells of still 13 keep their brightness
    h=size(c['r']);e=B[c['cell']]*(.12+.88*c['tr']/255.)*(.2+h)*np.interp(c['z']-220,[-60,-12,10,60,200,400],[.3,1,1,.8,.6,.5])*(1+2*np.clip(1-(c['r']-.1)/.3,0,1));bt=c['bt']/255.;e=e*(1+2.5*bt)*np.minimum(1,.45/np.maximum(c['r'],.1));e=e*(1-np.exp(-1.2*np.minimum(c['r'],.5)))/(1-np.exp(-1.2*np.minimum(c['r'],.16)))
    x,y,z=G['CAM'].see(c['P']);u=x*(1920/G['CAM'].f)*220/1920;isold=np.isin(c['ids'],ids0)[c['cell']];e=e*(1+3*np.clip((1920/2/G['CAM'].f*220-70-u)/14,0,1))*c['w']*np.where(isold,1.,1.6);m=e>1e-5
    L.append(dict(P=c['P'][m],N=c['N'][m],a=c['a'][m],r=np.minimum(c['r'],.16)[m],heat=(np.clip(.05+.3*h+.26*bt,0,1)*255).astype(np.uint8)[m],emi=e[m].astype(np.float32)));cells.append(np.full(m.sum(),99,np.int16))
    S=G['pack'](L);cell=np.concatenate(cells);say('all',len(cell)/1e6);g,go,gs=G['shine'](S,PAL)
    swc={f'swc{b}':G['swc'](b) for b in {p[0] for p in PU}};np.savez(BD+('S.npz' if thin<=4 else 'S_thin.npz'),**S,cell=cell,pal=PAL,g=g,go=np.asarray(go),gs=gs,PU=np.array(PU),first=np.array(first),HUB=G['HUB'],thin=thin,**swc);say('saved',PU)
    import resource;say('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
if __name__=='__main__' and sys.argv[1]=='prep':prep(int(sys.argv[2]) if len(sys.argv)>2 else 3)
class Brain:
    def __init__(s,scale=None):
        sys.path[:0]=[p for p in(HERE,HERE+'/scenes/brain') if p not in sys.path];import lens,cam as CM
        s.lens,s.CM=lens,CM;z=np.load(BD+('S.npz' if os.path.exists(BD+'S.npz') else 'S_thin.npz'));s.S={k:z[k] for k in('P','N','a','r','heat','emi')};s.pal=z['pal'];s.G=(z['g'],z['go'],float(z['gs']));s.scale=film.W/1920 if scale is None else scale;s.HUB=z['HUB'];cell=z['cell'];first=list(z['first']);s.ways=[];s.idx={}
        for b,node,size,amp in z['PU']:
            S0=z[f'swc{int(b)}'];s.ways.append((int(b),)+s.way(S0,int(node))+(size,amp))
        # more signals than in the still: they start once we are on our way back
        rg=np.random.default_rng(5);main=[w for w in s.ways];cells=sorted({w[0] for w in main});s.more=[]
        for i in range(26):
            b=cells[int(rg.integers(len(cells)))] if i>9 else int(first[0]);S0=z[f'swc{b}'] if f'swc{b}' in z else None
            if S0 is None:continue
            m=np.where((S0[:,3]>.15)&(S0[:,3]<1.6)&(np.linalg.norm(S0[:,:3]-s.HUB,axis=1)>25))[0];n=int(rg.choice(m));s.more.append((b,)+s.way(S0,n)+(rg.uniform(1.6,3.2),rg.uniform(.5,1.),220.4+4.5*rg.random(),1 if rg.random()<.7 else -1))
        for b in cells:s.idx[b]=np.where(cell==first.index(b))[0]
    @staticmethod
    def way(S0,n):
        """the road through node n: to the root one way, along the longest branch the other. → points, length along, where n is"""
        par=S0[:,4].astype(int);N=len(par);el=np.where(par>=0,np.linalg.norm(S0[:,:3]-S0[np.maximum(par,0),:3],axis=1),0.);deep=np.zeros(N);best=np.full(N,-1);depth=np.zeros(N)
        order=[];kids=[[] for _ in range(N)]
        for i,p in enumerate(par):
            if p>=0:kids[p].append(i)
        st=[i for i in range(N) if par[i]<0]
        while st:i=st.pop();order.append(i);st+=kids[i]
        for i in order[::-1]:
            p=par[i]
            if p>=0 and deep[i]+el[i]>deep[p]:deep[p]=deep[i]+el[i];best[p]=i
        up=[n]
        while par[up[-1]]>=0:up.append(par[up[-1]])
        dn=[]
        i=best[n]
        while i>=0:dn.append(i);i=best[i]
        p=S0[(up[::-1]+dn),:3].astype(float);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);return p,l,float(l[len(up)-1])
    SPEED=13.                                                                                                           # µm a second
    def signals(s,T):
        """places where a signal is just now: (cell, point, size, strength)"""
        o=[];at=lambda p,l,x:np.array([np.interp(x,l,p[:,k]) for k in range(3)]) if 0<=x<=l[-1] else None
        for i,(b,p,l,x0,size,amp) in enumerate(s.ways):
            q=at(p,l,x0+(1 if i%3 else -1)*s.SPEED*(T-219.8)*(.8+.1*i%.5));o+=[(b,q,size,amp)] if q is not None else []
        for b,p,l,x0,size,amp,t0,d in s.more:
            q=at(p,l,x0+d*s.SPEED*1.3*(T-t0-1.));k=amp*min(max((T-t0)/.7,0),1);o+=[(b,q,size,k)] if q is not None and k>0 else []
        return o
    def light(s,L,T,soft=0.,dim=1.):
        """soft: how far out of focus the knot is, radius in pixels of the picture (0 as in the still). dim: all of the light"""
        C=s.CM.CAM;Z=s.CM.ZF;c=s.CM.Cam(s.CM.AIM-C.R[2]*L,s.CM.AIM,C.R[1],s.CM.FOV);S=dict(s.S);e=S['emi'].copy();h_=S['heat'].copy()
        for b,q,size,amp in s.signals(T):
            i=s.idx[b];d=((S['P'][i]-q)**2).sum(1);k=d<9*size*size;i=i[k];w=amp*np.exp(-d[k]/size**2);e[i]=e[i]*(1+4*w);h_[i]=np.clip(h_[i]+255*.45*w,0,255).astype(np.uint8)
        S['emi']=(e*dim).astype(np.float32);S['heat']=h_;k=L/Z;ap=c.f*s.CM.AP/C.f*k;u=soft/(ap/L*s.scale);zf=L/(1+u);I,al,n=s.lens.look(c,S,s.G,s.pal,zf,ap,cuts=[L-3,L+3,L+14],far=L+360,scale=s.scale,rim=.35,mu=.6,lit=.5,fres=.6,deep=22.*k**1.2+3.*(L-zf),floor=.05,veil=.25,occ=.45,kspec=.05,kc=(.62,.42,.80),kdif=.05);return I
