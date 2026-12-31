"""puts the mist and the sunbeams into the photographed wood, and develops it.
   python3 mist.py TAG [NAME] [key=number …]      data/woods/pass_TAG + data/woods/sun.npz → out/NAME.png (or a look in the scratch folder)
   (small runs: first=0 last=13 use only some of the pictures)
   Every beam is worked out: along each line of sight the mist is asked, 170 times, how thick it is there and whether the sun can see it (sun.npz)"""
import numpy as np,cv2,sys,os,glob,math,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from numba import njit,prange;import place as P0
DW='/home/user/lantern-engine/one_drop/data/woods/';T0=time.time()
# one shaft on the flower: shaft extra mist where the light falls on it, sw how wide it is (m), ring how much darker the wood is around it, rw how far out · gap how much of the light in the pale gap is taken away, gx0 gx1 between which columns · fr fg fb fill: soft light of the sky over the stream on the trunks · rim: the sun's edge on the right-hand trunk · corner: shade on the leaves in the lower left corner, which would pull the eye · soft: the brightest a wet leaf may flash · halo hero: glow of the flower, and how much more light its petals get than the rest
# the look of the finished still. thick near low hs wisp: the mist (how thick, how much thinner close to the lens, more of it near the ground, its unevenness) · sun g sunr sung sunb: the sun, how strongly mist throws light forward, its colour · amb ar ag ab: light in the shaded mist · sky sr sg sb: light of the sky on things · air afar: mirror images of the mist in water, near and far · tower tx ty th: his Tower, how dark, degrees to the right, foot under the horizon, how tall
K=dict(near=.18,thick=.0105,low=0.,hs=.75,wisp=1.35,g=.70,sun=68.,beam=1.,amb=.25,sky=.50,scatter=.03,ev=.13,far=95.,att=.35,sunr=1.,sung=.71,sunb=.38,sr=.84,sg=.86,sb=1.28,ar=.50,ag=.43,ab=1.65,tower=.34,tx=6.55,km=2.6,ty=1.6,yaw=28,win=0.,shaft=.12,sw=.12,ring=.75,rw=1.0,gap=.20,gx0=1085,gx1=1400,fill=1.,fr=.80,fg=.84,fb=1.15,rim=.75,corner=.45,soft=1.4,halo=.7,hero=1.5,hg=.62,hb=.30,first=0,last=999,glint=10.,air=1.9,afar=.8,contrast=1.45,colour=1.27,back=1.,bloom=.07,vig=.14,dn=1.)
def grid(k):
    gx,gy,nz=480,201,170;zn=np.concatenate([[0],np.geomspace(1.6,k['far'],nz)]);return gx,gy,nz,zn
@njit(cache=True,fastmath=True)
def _n3(x,y,z,T):
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z));f=x-i;g=y-j;h=z-k;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);o=0.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o+=T[(i+a)&63,(j+b)&63,(k+c)&63]*(f if a else 1-f)*(g if b else 1-g)*(h if c else 1-h)
    return o-.5
@njit(parallel=True,cache=True,fastmath=True)
def march(eye,Rr,fpx,W,H,gx,gy,zn,D,E,X,land,lx0,ly0,ld,T,SX,SY,k,rnd):
    nz=len(zn)-1;V=np.zeros((gy,gx,nz),np.float32);S=np.zeros((gy,gx,nz),np.float32);nm=D.shape[0];dh,dw=D.shape[1:];thick,low,hs,wisp,near,floor=k
    for j in prange(gy):
        for i in range(gx):
            for q in range(nz):
                z0=zn[q];z1=zn[q+1];vs=0.;ss=0.
                for m in range(nm):
                    r0=rnd[(i*7+j*13+q*3+m*17)&4095];r1=rnd[(i*11+j*5+q*29+m*31+77)&4095];r2=rnd[(i*3+j*23+q*7+m*5+991)&4095];x=((i+r0)/gx-.5)*W/fpx;y=(.5-(j+r1)/gy)*H/fpx;z=z0+(z1-z0)*r2;p0=eye[0]+z*(x*Rr[0,0]+y*Rr[1,0]+Rr[2,0]);p1=eye[1]+z*(x*Rr[0,1]+y*Rr[1,1]+Rr[2,1]);p2=eye[2]+z*(x*Rr[0,2]+y*Rr[1,2]+Rr[2,2])
                    a=p0-E[m,0];b=p1-E[m,1];c=p2-E[m,2];u=a*E[m,3]+b*E[m,4]+c*E[m,5];v=a*E[m,6]+b*E[m,7]+c*E[m,8];d=a*E[m,9]+b*E[m,10]+c*E[m,11];px=int(dw/2+u/X*dw);py=int(dh/2-v/X*dw)
                    vs+=1. if(px<0 or px>=dw or py<0 or py>=dh) else(1. if d<D[m,py,px]+.04 else 0.)
                    li=min(max(int((p0-lx0)/ld),0),land.shape[0]-1);lj=min(max(int((p1-ly0)/ld),0),land.shape[1]-1);h=max(p2-land[li,lj],0.)
                    n=_n3(p0*.22,p1*.16,p2*.55,T)+.5*_n3(p0*.55+3,p1*.4,p2*1.3,T)+.25*_n3(p0*1.3,p1*.9+7,p2*3.1,T);t9=min(max((z-4.)/13.,0.),1.);t9=t9*t9*(3-2*t9);ss+=max(0.,thick+low*np.exp(-h/hs))*np.exp(wisp*1.6*n)*(near+(1-near)*t9)
                V[j,i,q]=vs/nm;S[j,i,q]=ss/nm
    return V,S
@njit(parallel=True,cache=True,fastmath=True)
def lay(z,F,T,logz0,dl,z1,W,H):
    """mist between the eye and what each point shows"""
    h,w=z.shape;gy,gx,nz=T.shape;Fo=np.zeros((h,w,3),np.float32);To=np.zeros((h,w),np.float32)
    for y in prange(h):
        v=min(max((y+.5)/h*gy-.5,0.),gy-1.001);j=int(v);b=v-j
        for x in range(w):
            u=min(max((x+.5)/w*gx-.5,0.),gx-1.001);i=int(u);a=u-i;d=z[y,x]
            if d<z1:q=0;c=d/z1;m=-1
            else:
                s=(math.log(d)-logz0)/dl if d<5e4 else 1e9;s=min(s,nz-1.0001);q=int(s);c=s-q;m=q;q+=1
            for(jj,ii,ww) in((j,i,(1-a)*(1-b)),(j,i+1,a*(1-b)),(j+1,i,(1-a)*b),(j+1,i+1,a*b)):
                if m<0:To[y,x]+=ww*(1-c+c*T[jj,ii,0]);
                else:To[y,x]+=ww*(T[jj,ii,m]*(1-c)+T[jj,ii,q]*c)
                for e in range(3):Fo[y,x,e]+=ww*(F[jj,ii,0,e]*c if m<0 else F[jj,ii,m,e]*(1-c)+F[jj,ii,q,e]*c)
    return Fo,To
def air(k,cache=True):
    """how thick the mist is and where the sun gets in, for every cell of the view"""
    gx,gy,nz,zn=grid(k);sig=f"{k['near']}_{k['thick']}_{k['low']}_{k['hs']}_{k['wisp']}_{os.path.getmtime(DW+os.environ.get('SUNF','sun_y.npz'))}_{os.path.getmtime(os.path.dirname(os.path.abspath(__file__))+'/place.py')}";f=DW+'air.npz'
    if cache and os.path.exists(f):
        c=np.load(f,allow_pickle=True)
        if str(c['sig'])==sig:return c['V'].astype(np.float32),c['S'].astype(np.float32),zn
    s=np.load(DW+os.environ.get('SUNF','sun_y.npz'));x=np.arange(-60,60,.25);y=np.arange(-12,96,.25);La=np.minimum(P0.land(x[:,None],y[None],False),P0.land(x[:,None],y[None],False)).astype(np.float32);r=np.random.default_rng(4);T=r.random((64,64,64)).astype(np.float32)
    V,S=march(P0.EYE,P0.look(),P0.FPX,P0.W,P0.H,gx,gy,zn,s['d'].astype(np.float32),s['e'],float(s['X']),La,-60.,-12.,.25,T,0,0,(k['thick'],k['low'],k['hs'],k['wisp'],k['near'],0.),r.random(4096));V=np.stack([cv2.GaussianBlur(V[...,q],(0,0),.7) for q in range(V.shape[-1])],-1);np.savez(f,V=V.astype(np.float16),S=S.astype(np.float16),sig=sig);print('air',f'{time.time()-T0:.0f}s');return V,S,zn
def off_axis(P):
    """how far along the ray of sun that hits the flower, and how far beside it"""
    q=P-P0.FLOWER;al=q@P0.SUN;return al,np.sqrt(np.maximum((q*q).sum(-1)-al*al,0))
sm_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def shade(k,al,rho):
    """leaves near the sun side keep the light off around the flower, all but one hole"""
    return 1-k['ring']*sm_(k['sw']*1.1,k['sw']*2.6,rho)*(1-sm_(k['rw']*.55,k['rw']*1.6,rho))*(1-sm_(5.,9.,al))
def rays(k,P,V,S):
    al,rho=off_axis(P);V=V*shade(k,al,rho);b=np.exp(-(rho/k['sw'])**2);tp=sm_(-2.6,-.3,al)*(1-sm_(4,9,al));V=np.maximum(V,b*tp);S=S+k['shaft']*b*tp
    x=(P-P0.EYE)@P0.look().T;px=P0.W/2+x[...,0]/x[...,2]*P0.FPX;a=np.cross(P0.SUN,[0,0,1.]);a/=np.linalg.norm(a);c=np.cross(a,P0.SUN);u=P@a;v=P@c
    n=P0.fbm(u*.28+3.1,v*.55+1.7,5,3)                                                                                      # treetops out of the picture cut the light in the gap into broad, soft shafts
    g=sm_(k['gx0'],k['gx0']+70,px)*(1-sm_(k['gx1']-60,k['gx1'],px))*sm_(20,40,x[...,2])*k['gap'];return (V*np.clip(1-g*(1.0+2.2*n),0,1)).astype(np.float32),S.astype(np.float32)
def light(k,V,S,zn):
    """light the mist sends to the eye up to each depth (F), and how much of what lies behind gets through (T)"""
    gy,gx,nz=V.shape;R=P0.look();x=((np.arange(gx)+.5)/gx-.5)*P0.W/P0.FPX;y=(.5-(np.arange(gy)+.5)/gy)*P0.H/P0.FPX;X,Y=np.meshgrid(x,y);d=X[...,None]*R[0]+Y[...,None]*R[1]+R[2];ln=np.linalg.norm(d,axis=-1);d/=ln[...,None];c=d@P0.SUN;hg=lambda g:(1-g*g)/(4*np.pi*(1+g*g-2*g*c)**1.5);ph=.62*hg(k['g'])+.38*hg(.2)
    dz=np.diff(zn)[None,None]*ln[...,None];ex=S*dz;tau=np.cumsum(ex,-1);T=np.exp(-tau);Tm=np.exp(-(tau-ex*.5));w=Tm*(1-np.exp(-ex))/np.maximum(1,1);zm=(zn[1:]+zn[:-1])/2
    P=P0.EYE+(d*ln[...,None])[...,None,:]*zm[None,None,:,None];al=P@P0.SUN;at=np.exp(-k['att']*.045*np.clip(40-al,0,60)).astype(np.float32)                              # the sun has come through some mist already
    Vb,S=rays(k,P,V,S);ex=S*dz;tau=np.cumsum(ex,-1);T=np.exp(-tau);Tm=np.exp(-(tau-ex*.5));w=Tm*(1-np.exp(-ex));Vb=Vb*at;soft=np.stack([cv2.GaussianBlur(Vb[...,q],(0,0),max(1.,26*1.6*6/ (zm[q]+3))) for q in range(nz)],-1);soft=cv2.GaussianBlur(soft.reshape(gy*gx,nz),(0,0),sigmaX=5,sigmaY=.01).reshape(gy,gx,nz)          # light that bounced twice: a soft glow around the beams
    sun=np.array([k['sunr'],k['sung'],k['sunb']])*k['sun'];amb=np.array([k['ar'],k['ag'],k['ab']])*k['amb'];hgt=np.clip(P[...,2]/6,0,1)
    A=(w*Vb*ph[...,None])[...,None]*sun*k['beam']+(w*soft)[...,None]*sun*k['scatter']*.08+(w*(.75+.5*hgt))[...,None]*amb;return np.cumsum(A,2).astype(np.float32),T.astype(np.float32),d,c
def denoise(c,a,n):
    from pyoidn import denoise as D;D=D.denoise if hasattr(D,'denoise') else D;f=lambda x:np.ascontiguousarray(x.astype(np.float32));a2=D(f(np.clip(a,0,1)),quality='high');return D(f(c),f(a2),f(np.clip(n,-1,1)),hdr=True,clean_aux=False,quality='high')
def tower(k,w,h):
    """his Honeysuckle Tower (245 m), km away, tx degrees to the right, its foot ty degrees under the horizon and hidden behind the slope → how much of each point it covers, and how lit its left side is"""
    if not k['tower']:return None
    z=np.load(DW+f"tower_{int(k['yaw'])}.npz");I=z['a'].astype(np.float32);L=z['s'].astype(np.float32);R=P0.look();pit=math.degrees(math.asin(R[2,2]));s=w/P0.W;f=P0.FPX*s;px=w/2+math.tan(math.radians(k['tx']))*f;y0=h/2-math.tan(math.radians(-k['ty']-pit))*f;sc=f/(k['km']*1000)/4.;M=np.array([[sc,0,px-I.shape[1]/2*sc],[0,sc,y0-262*4*sc]]);q=lambda A:cv2.GaussianBlur(cv2.warpAffine(cv2.GaussianBlur(A,(0,0),.45/sc),M,(w,h),flags=cv2.INTER_LINEAR),(0,0),.9*s)
    a=q(I);y=np.arange(h);a[y>y0-8*4*sc]=np.maximum(a[y>y0-8*4*sc],0);return a,q(L)
def run(tag,k,dn=True,limit=None):
    V,S,zn=air(k);F,T,d,c=light(k,V,S,zn);fs=sorted(glob.glob(DW+f'pass_{tag}/*.npz'))[int(k['first']):int(k['last'])];Rk=P0.look();fl=np.array([k['fr'],k['fg'],k['fb']])*k['fill'];o=None;l0=math.log(zn[1]);dl=math.log(zn[2])-l0;sc=np.array([k['sunr'],k['sung'],k['sunb']])*k['sun'];sk=np.array([k['sr'],k['sg'],k['sb']])*k['sky'];tw=None
    for f in fs:
        z=np.load(f);dep=(np.minimum(z['m'],z['z']) if 'm' in z else z['z']).astype(np.float32);h,w=dep.shape;Fo,To=lay(dep,F,T,l0,dl,zn[1],w,h)
        if o is None:o=np.zeros((h,w,3),np.float64);a=np.zeros((h,w,3));n=np.zeros((h,w,3));tw=tower(k,w,h);D3=np.zeros((h,w))
        inf=dep>(94 if 'm' in z else 200);D9=np.minimum(dep,95)[...,None];XY=np.stack(np.meshgrid((np.arange(w)+.5)/w-.5,.5*h/w-(np.arange(h)+.5)/w),-1).astype(np.float32)*P0.W/P0.FPX;P=P0.EYE.astype(np.float32)+D9*(XY[...,:1]*Rk[0].astype(np.float32)+XY[...,1:]*Rk[1].astype(np.float32)+Rk[2].astype(np.float32));al,rho=off_axis(P);su=z['sun']*sc*math.exp(-k['att']*.045*30)*shade(k,al,rho)[...,None]*(1-k['corner']*(1-sm_(-.5+60/1920,-.5+230/1920,XY[...,0]*P0.FPX/P0.W))*(1-sm_(-.12,-.05,XY[...,1]*P0.FPX/P0.W)))[...,None]
        hero=(np.linalg.norm(P-P0.FLOWER,axis=-1)<.09)[...,None];lu=su.max(-1,keepdims=True);dF=np.hypot(XY[...,0]*P0.FPX-(P0.CENTRE[0]-.5)*P0.W,XY[...,1]*P0.FPX-(.5-P0.CENTRE[1])*P0.H)[...,None];cap=np.where(hero,12.,k['soft']+(6.-k['soft'])*sm_(200,460,dF));su=np.where(hero,su*k['hero']*np.array([1.25,k['hg'],k['hb']]),su);lu=su.max(-1,keepdims=True);kn=cap*.5;su=su*(np.where(lu<kn,lu,kn+kn*(1-np.exp(-(lu-kn)/kn)))/np.maximum(lu,1e-6))                                    # a wet leaf may flash, not burn out
        q=su+z['sky']*sk+z['air']*(k['afar']+(k['air']-k['afar'])*(1-sm_(13,30,dep)))[...,None]
        if 'fill' in z:q=q+z['fill']*fl+z['rim']*sc*math.exp(-k['att']*.045*30)*k['rim']
        q=q*To[...,None]+Fo
        if tw is not None:g=sm_(80,93,dep)[...,None]*k['tower'];q=q*(1-g*(tw[0]-.35*tw[1])[...,None]*np.array([1.,.90,.72]))+(g*k['win'])*0
        o+=q;a+=z['alb']/255.*To[...,None]*np.where(inf,0,1)[...,None]+.5*(1-To[...,None]);n+=z['nor']/127.*To[...,None];D3+=np.minimum(dep,100)
    m=len(fs);o/=m;a/=m;n/=m;print(m,'passes',o.shape,f'{time.time()-T0:.0f}s');return (denoise(o,a,n) if dn and k['dn'] else o),o,D3/m
if __name__=='__main__':
    tag=sys.argv[1];name=None;k=dict(K)
    for a in sys.argv[2:]:
        if '=' in a:q,v=a.split('=');k[q]=float(v)
        else:name=a
    I,raw,dep=run(tag,k);import kit;sc_=I.shape[1]/P0.W;gx_,gy_,_=P0.see(P0.FLOWER+np.array([.004,-.02,-.0185]));I=np.ascontiguousarray(I.astype(np.float64));kit.splat(I,[gx_*sc_],[gy_*sc_],np.array([[1.,.86,.62]])*k['glint']*sc_**2,.75) if k['glint'] else 0;gz=P0.see(P0.FLOWER+np.array([0,0,.012]))
    if k['halo']:[kit.splat(I,[gz[0]*sc_],[gz[1]*sc_],np.array([c_])*k['halo']*sc_**2,s_*sc_) for s_,c_ in((5.,(26.,16.5,4.2)),(13.,(52.,31.,9.)),(38.,(90.,52.,20.)))]                       # the drop itself: one spark of the sun
    if I.shape[0]!=P0.H and name is None:pass
    fol=None if name and name.startswith('03_') else DW+'looks';kit.develop(I,name or 'mist',exposure=k['ev'],contrast=k['contrast'],colour=k['colour'],bloom=k['bloom'],vignette=k['vig'],grain=.006*(I.shape[0]/P0.H),keep=fol is None,folder=fol);print('light: middle',np.percentile(I.mean(-1),[1,10,50,90,99]).round(4),f'{time.time()-T0:.0f}s')
