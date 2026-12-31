"""still 13 to the lenses of the eye (219.3 to 228.7): the picture opens, everything goes out of focus, the beads and cell bodies become round soft lights, and every light finds its place in the comb. No picture is laid over another: each lens of the moth's eye was a light in the brain"""
from honey import *;import brain as BR
HOLD=43.                                                                                                            # µm from lens to lens
TL=lambda T:220.*h(T)/H13                                                                                           # µm from the lens to the knot
B=None
def bcam(T):
    global B
    B=B or BR.Brain();C=B.CM.CAM;return B.CM.Cam(B.CM.AIM-C.R[2]*TL(T),B.CM.AIM,C.R[1],B.CM.FOV,W,H)
def choose():
    """which point of the brain becomes which lens → data/parts/P8/lights.npz"""
    f=K_+'lights.npz'
    if os.path.exists(f):return np.load(f)
    import pandas as pd;T=224.6;c=bcam(T);e=cam(T);x,z=project(C3,e);out=np.einsum('ij,ij->i',AX3,e['eye']-C3);K=np.where((out>0)&(np.abs(x[:,0]-W/2)<W*1.6)&(np.abs(x[:,1]-H/2)<W*1.2))[0];x=x[K]
    D=HERE+'/data/brain';t=pd.read_pickle(D+'/table.pkl').set_index('bodyId').somaLocation;so=np.array([np.array(t[int(b)])*.008 for b in np.load(D+'/somas.npy')[:,0]]);S=B.S;r=np.random.default_rng(2);P=S['P'];hot=(S['heat']>84)&(S['heat']<200)&(S['r']<.4);i=np.where(hot)[0];q=np.floor(P[i]/5).astype(np.int64);u,j,v=np.unique(q@np.array([1,4096,4096**2]),return_index=True,return_inverse=True);n=np.bincount(v.ravel(),(S['emi'][i]*S['a'][i]).astype(float));bead=P[i][j][n>np.quantile(n,.86)];print('beads',len(bead))
    th=np.where((S['heat']<70)&(S['emi']>.004))[0];thr=P[r.choice(th,30000,replace=False)]
    C=np.concatenate([so,bead,thr]);kind=np.r_[np.zeros(len(so)),np.ones(len(bead)),2*np.ones(len(thr))];y=np.stack(c.see(C)[:2],1);dz=np.abs(c.see(C)[2]-TL(T));ok=np.isfinite(y).all(1)&(np.abs(y[:,0]-W/2)<W*.7)&(np.abs(y[:,1]-H/2)<H*.8)&(dz<90);C,kind,y=C[ok],kind[ok],y[ok]
    want=(x-[W/2,H/2])*1.16+[W/2,H/2];P0=np.full((len(K),3),np.nan);kd=np.full(len(K),2);used=np.zeros(len(C),bool);tr=cKDTree(y);sp=HOLD/1000/e['h']*H
    for a in np.argsort(np.hypot(*(want-[W/2,H/2]).T)):
        n=np.array(tr.query_ball_point(want[a],sp*1.0));n=n[~used[n]] if len(n) else n
        if not len(n):continue
        s=np.hypot(*(y[n]-want[a]).T)/sp+np.array([-.9,0.,.55])[kind[n].astype(int)];b=n[s.argmin()];P0[a]=C[b];kd[a]=kind[b];used|=np.hypot(*(y-y[b]).T)<sp*.33
    col,_,have=measure();lone=(r.random((len(K),2))-.5)*sp*1.0;kd=np.where(np.isnan(P0[:,0]),np.where(r.random(len(K))<.42,1,2),np.where((kd<2)&(r.random(len(K))<.22),2,kd));np.savez(f,k=K,P0=P0,kind=kd,lone=lone/sp,rnd=r.random((len(K),6)));print('lights',len(K),'from the brain',np.isfinite(P0[:,0]).sum(),np.bincount(kd));return np.load(f)
_L=None
VIO=np.array([.085,.045,.21]);GOLD=np.array([.40,.185,.045]);ROSE=np.array([.30,.10,.11])
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lens_colours():
    """colours of the lenses as measured; where a loose scale lay on one, the colour of its neighbours, darker"""
    col,prof,have=measure();c=col.copy();grey=(c[:,2]>.55*c[:,0])&(c.mean(1)>.02);c[grey]=c[NB[1][grey][:,1:4]].mean(1)*.4;return c,prof
def lights(I,T):
    global _L
    if _L is None:z=choose();_L={k:z[k] for k in z.files};_L['col'],_L['prof']=lens_colours()
    L=_L;e=cam(T);k=L['k'];x,z=project(C3,e);xe=x[k];dv=x[NB[1][k,1:]]-xe[:,None];sp=HOLD/1000/e['h']*H;r=L['rnd'];ctr=np.array([W/2,H/2]);xb=ctr+(xe-ctr)*1.16+L['lone']*sp;a=np.isfinite(L['P0'][:,0]);y=np.stack(bcam(T).see(np.where(a[:,None],L['P0'],0))[:2],1);xb[a]=y[a]
    far=np.hypot(*(xe-ctr).T)/W;t0=224.5+.9*r[:,0]+.3*np.clip(far,0,1);s=sm(0,1,(T-t0)/2.7)[:,None];p=xb*(1-s)+xe*s                                                       # its way into the comb
    m=sm(0,1,(T-t0-1.9)/1.);q=1-s[:,0];R=swell(T)*((.70+.60*r[:,2])*q+1.*(1-q));full=.5*sp;R=np.minimum(R,full)*(1-m)+full*m;R=np.maximum(R,1.)
    born=sm(222.3+.8*r[:,1],223.9+.9*r[:,1],T);glow=np.interp(T,[222.3,223.6,224.6,226.,227.6],[1.5,.55,.34,.55,.95]);v=L['kind'][:,None]==2;c0=np.where(v,VIO*(1-.6*(r[:,3:4]>.72))+ROSE*.6*(r[:,3:4]>.72),GOLD)*(.22+1.25*r[:,4:5]**1.7)
    u1=sm(.05,.6,s);u2=sm(.4,1.,s);mid=np.array([.27,.085,.04])*(.4+.9*r[:,4:5]);c=np.where(v,c0*(1-u1)+mid*u1,c0);c=(c*(1-u2)*glow+L['col'][k]*u2*(1-(1-glow)*(1-u2))*(.74+.26*m[:,None]))*(born*(1+(1-s[:,0])*.26*np.sin(2*math.pi*(.22+.38*r[:,5])*T+40*r[:,0])*ss(223.,224.5,T)))[:,None]                    # they are alive: each one swells and sinks slowly, until it has found its place
    ed=.46-.26*s[:,0];n=(p[:,0]>-120)&(p[:,0]<W+120)&(p[:,1]>-120)&(p[:,1]<H+120)&(born>.002);paintlights(I,p[n],dv[n],c[n],m[n],R[n],ed[n],L['prof'],0.);return I
def swell(T):
    """radius of a light that is out of focus, pixels: the whole brain goes soft by the same measure"""
    return float(np.interp(T,*_SW))
_t=np.linspace(222.,229.,200);_SW=(_t,np.interp(_t,[222.,222.6,223.4,224.2,225.2,226.4,229],[0,2.2,9.,17.,22.,24.,24.]));_SW=(_t,np.convolve(np.pad(_SW[1],8,'edge'),np.ones(17)/17,'valid'))
EDGE=-172.                                                                                                          # µm left of the knot: there our piece of brain ends
def soft_end(I,T):
    """the brain does not end with an edge: towards the left it sinks into its own violet haze, before the end comes into view"""
    k=ss(220.9,222.4,T)
    if k<=0:return I
    m=402/h(T)/1000;x=(np.arange(W)+.5-W/2)/m;y=(np.arange(H)+.5-H/2)/m;X,Y=np.meshgrid(x,y);w=X-EDGE+14*np.sin(Y/31.+1.)+7*np.sin(Y/13.);a=sm(6.,95.,w)[...,None].astype(np.float32);J=cv2.resize(I,(240,100),interpolation=cv2.INTER_AREA)
    J=np.pad(J,((40,40),(40,40),(0,0)),'edge');J=cv2.GaussianBlur(J,(0,0),14)[40:-40,40:-40];J=cv2.resize(J,(W,H),interpolation=cv2.INTER_CUBIC);return I*(1-k*(1-a))+k*(1-a)*np.maximum(J,0)*.55
G0=None
def ember(T):
    """a trace of the knot's warm light stays behind the lights until they close up"""
    global G0
    k=ss(224.2,225.7,T)*(1-ss(226.1,227.2,T))
    if k<=0:return 0.
    if G0 is None:bcam(T);J=soft_end(B.light(TL(224.6),224.6,swell(224.6)),224.6)*np.float32(1-sm(223.5,225.9,224.6));J=cv2.GaussianBlur(cv2.resize(J,(480,201),interpolation=cv2.INTER_AREA),(0,0),13);Y,X=np.mgrid[0:201,0:480];J=(J+cv2.GaussianBlur(J,(0,0),45)*.5)*np.exp(-(((X-245)/150.)**2+((Y-100)/82.)**2)**1.3)[...,None].astype(np.float32);G0=np.maximum(cv2.resize(J,(W,H),interpolation=cv2.INTER_CUBIC),0)
    s=(h(224.6)/h(T))**.6;return cv2.warpAffine(G0,np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*k*np.array([.36,.29,.20],np.float32)*(1+.10*math.sin(2*math.pi*.45*T))
def picture(T):
    I=np.zeros((H,W,3),np.float32)
    if T<225.9:bcam(T);I+=soft_end(B.light(TL(T),T,swell(T)),T)*np.float32(1-sm(223.5,225.9,T))
    I=(I+ember(T)).astype(np.float32)
    if T>222.3:lights(I,T)
    return I
