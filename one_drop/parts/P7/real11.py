"""the real galaxies of still 11 (river11.py) for a moving camera: every galaxy a point in space, its light decided once, at the still. home = middle, camera axes, Mpc.
   python3 real11.py prep      once, through heavy.py
   R=Real(scale); R.light(D,f) → linear light as river11.py has it before its near galaxies, which come from near.py"""
import os,sys,math,time,numpy as np,cv2
from prep import _l,_p,CACHE,ONE,WD,sheet
from web12 import dots,gas,LU
D11=223.;F11=960/math.tan(math.radians(22.5));LOOK=dict(exposure=0.,contrast=1.16,colour=1.2,bloom=.07,vignette=.1)
DX,DY=1700,800            # how far beyond the still's middle galaxies are kept, in its pixels
def prep():
    argv=sys.argv;sys.argv=['x'];sys.path.insert(0,ONE+'/scenes/web');import river11 as R;from near11 import crowd;sys.argv=argv;kw=R.DONE;P=lambda k,v:float(kw.get(k,v));cam=R.camera(1920);t=time.time();out={}
    G=R.galaxies();Q=R.swarm(P);c=crowd(G['p']);o=[]
    for g in(G,Q):
        x,y,z=cam.see(g['p']);d=z/cam.d;m=(d>.02)&(d<1.7)&(np.abs(x-960)<DX)&(np.abs(y-402)<DY);o.append([x[m],y[m],d[m],g['L'][m],g['red'][m],c[m] if g is G else np.full(m.sum(),30.)])
    x,y,d,L,red,cr=[np.concatenate(q).astype(float) for q in zip(*o)];print('galaxies',len(x),time.time()-t,flush=True)
    # the light of each one: far() of river11.py
    C=1/(1+(P('cc',7)/np.maximum(cr,.1))**P('cp',2.2));C=P('c0',.06)+(1-P('c0',.06))*C;f=R.light(x,y,d,P)*C/np.maximum(d,.3)**1.4;b=f*L**P('lp',1.35);f0=f*L**.9;inn=(np.abs(x-960)<1040)&(np.abs(y-402)<470);q=np.quantile(b[inn],1-P('ns',5000)/inn.sum());sh=np.clip((np.log(np.maximum(b,1e-12)/q)+.9)/1.8,0,1);sh=sh*sh*(3-2*sh);col=R.tint(np.clip(red+P('rd',.12)*np.clip(cr/40,0,1),0,1));top=P('cap',7)*q;b=top*(1-np.exp(-b/top))
    pos=np.stack([(x-960)/F11*d*D11,(402-y)/F11*d*D11,(d-1)*D11],1);w3=np.exp(-(R.off(R.to3(x,y,d))/P('R',9.))**2)
    k=sh>0;out|=dict(AP=pos[k],Ac=col[k]*(b*sh)[k,None]/q,As=np.clip(.44+.07*np.log(np.maximum(b[k]/q,.3)),.40,.72));k=(sh<1)&(f0>1e-5);out|=dict(BP=pos[k],Bc=col[k]*(f0*(1-sh))[k,None]/q);k=(np.abs(d-.7)<.13)&(L>.02);w=w3[k]*C[k]*L[k]**.9/q;kk=w>1e-4*w.max();out|=dict(SP=pos[k][kk],Sc=col[k][kk]*w[kk,None])
    # the glow of clusters
    c,M=R.groups();H=np.load(f'{R.D}/{R.SIM}_halos.npz');q_=H['p'].astype(float);dh=np.linalg.norm(q_-R.LO.HOME,axis=1);k=(H['M']<np.where(dh<70,3e12,np.where(dh<130,1e13,np.where(dh<190,4e13,1e17))));p=np.concatenate([c,q_[k]]);M=np.concatenate([M,H['M'][k].astype(float)]);x,y,zz=cam.see(p);d=zz/cam.d;k=(d>.03)&(d<1.7)&(np.abs(x-960)<DX)&(np.abs(y-402)<DY)&(M>3e12);x,y,d,M=x[k],y[k],d[k],M[k];w=R.light(x,y,d,P)*(M/1e13)**P('hp',1.1)/np.maximum(d,.3)**1.5;t_=np.clip(np.log10(M/1e12)/2.6,0,1)[:,None];cc=(1-t_)*np.array([1.,.74,.62])+t_*np.array([1.,.60,.20]);cc/=(cc@LU)[:,None];out|=dict(CP=np.stack([(x-960)/F11*d*D11,(402-y)/F11*d*D11,(d-1)*D11],1),Cc=cc*w[:,None],CR=2.06*(M/1e15)**(1/3))
    out={k:v.astype(np.float32) for k,v in out.items()};del G,Q
    # the violet gas along the river
    X,B=sheet('local384',R.LO.HOME,cam.R,D11,6.,6.,-150.,95.,-150.,95.,1.,R.B0,R.DB,.7,2,1,ax=DX/F11,ay=DY/F11);w=np.empty(len(X),np.float32)
    for i in range(0,len(X),2000000):v=X[i:i+2000000].astype(float);d=v[:,2]/D11+1;w[i:i+2000000]=R.light(960+v[:,0]/d/D11*F11,402-v[:,1]/d/D11*F11,d,P)
    r=np.random.default_rng(2);keep=np.clip(w/.05,0,1)*.1;k=r.random(len(w))<keep;X=X[k];X[:,3]*=w[k]/keep[k];B=B[k];print('gas points',len(X)/1e6);out|=dict(GX=X,GB=B);np.savez(CACHE+'/real.npz',**out)
    s=Real(1.);s.n=dict(A=1.,B=1.,S=1.,T=1.,C=1.);z=s.parts(D11,F11);n={k:float(np.percentile(v@LU,99.5)) for k,v in z.items()};print(n);np.save(CACHE+'/real_n.npy',n)
class Real:
    def __init__(s,scale=1.):
        s.S=scale;s.w,s.h=round(1920*scale),round(804*scale);z=np.load(CACHE+'/real.npz');s.t={k:z[k] for k in z};s.n=np.load(CACHE+'/real_n.npy',allow_pickle=True).item() if os.path.exists(CACHE+'/real_n.npy') else None;r=np.random.default_rng(4).random(len(s.t['BP']))<.5;s.half=r;y,x=np.mgrid[:s.h,:s.w].astype(np.float32);s.x,s.y=(x+.5)/scale-960,(y+.5)/scale-402;s.soft=.55;s.bend=None;s.off=(0.,0.);s.warp=None
    def see(s,k,D,f):
        """places in the picture (1920-wide pixels). bend(points' key, x, y) may move them"""
        P=s.t[k];z=P[:,2]+D;q=np.where(z>1,f/np.maximum(z,1),np.nan);x,y=960+s.off[0]+P[:,0]*q,402+s.off[1]-P[:,1]*q
        return (x,y,z) if s.bend is None else (*s.bend(k,x,y),z)
    def parts(s,D,f,seen=None):
        """A bright galaxies, B melted faint ones, S the river's own glow, T violet gas, C clusters. seen(key, x, y) → how much of each one's light is left"""
        o={};S=s.S;t=s.t;new=lambda:np.zeros((s.h,s.w,3),np.float32);g=lambda k,x,y:1. if seen is None else seen(k,x,y)[:,None]
        x,y,z=s.see('AP',D,f);m=np.isfinite(x);o['A']=dots(new(),x[m]*S,y[m]*S,np.maximum(t['As'][m],s.soft)*S,(t['Ac']*g('AP',x,y))[m]*S*S)
        x,y,z=s.see('BP',D,f);m=np.isfinite(x);c=t['Bc']*g('BP',x,y)*S*S;I=new()
        for h,sg in((s.half,1.2),(~s.half,3.5)):a=dots(new(),x[m&h]*S,y[m&h]*S,.55,c[m&h]);I+=cv2.GaussianBlur(a,(0,0),max((sg*S)**2-.3,.05)**.5)
        o['B']=I;x,y,z=s.see('SP',D,f);m=np.isfinite(x);o['S']=cv2.GaussianBlur(dots(new(),x[m]*S,y[m]*S,.55,(t['Sc']*g('SP',x,y))[m]*S*S),(0,0),4*S)
        V=(np.array([.17,.10,.95]),np.array([.34,.16,.85]),np.array([.80,.34,.52]),np.array([1.,.56,.17]));C=[0,V[0]*.05,V[0]*.7,V[1],(.6*V[1]+.4*V[2])*.6,(.5*V[2]+.5*V[3])*.15];q=gas(t['GX'],t['GB'],D,f*S,s.w,s.h,far=-1.,G=None if s.warp is None else s.warp*S,gs=16*S,off=(s.off[0]*S,s.off[1]*S));I=new()
        for b in range(1,6):I+=cv2.GaussianBlur(q[...,b],(0,0),max([0,4.5,2.8,1.7,1.2,1.0][b]*1.33*S,.3))[...,None]*(C[b]*(.3*math.exp(1.1*b))**.4).astype(np.float32)
        o['T']=I if seen is None else I*seen('GX',s.x+960,s.y+402)[...,None];x,y,z=s.see('CP',D,f);m=np.isfinite(x);x,y=x[m]*S,y[m]*S;c=(t['Cc']*g('CP',*s.see('CP',D,f)[:2]))[m]*S*S;R=t['CR'][m]*f/z[m];I=new()
        for sg,wt in((.035,.07),(.13,.38),(.42,.55)):I=dots(I,x,y,np.clip(sg*R,.6,60)*S,c*wt)
        o['C']=I
        return o if s.n is None else {k:v/np.float32(s.n[k]) for k,v in o.items()}
    def light(s,D,f,seen=None):
        o=s.parts(D,f,seen);L=lambda a:(np.array(a)/(np.array(a)@LU)).astype(np.float32);R=o['S'];R=.68*R+.32*cv2.GaussianBlur(R,(0,0),12*s.S);R=R*np.maximum(R@LU,1e-9)[...,None].astype(np.float32)**(.82-1);B=o['B'];B=B*np.maximum(B@LU,0)[...,None].astype(np.float32)**.5
        I=o['A']*.22+B*L([1.,.86,.62])*.12+R*L([1.,.78,.46])*.155+o['T']*.034+o['C']*.06;return I.astype(np.float32)
    def dim(s):r=np.hypot(s.x,s.y*1.2)/960;return (1-.35*np.clip(r-.3,0,1)**1.3)[...,None].clip(.2,1).astype(np.float32)
def toe(I,k=.012):t=I.mean(-1,keepdims=True);return I*t/(t+k)
if __name__=='__main__':
    import film
    if sys.argv[1:2]==['prep']:prep()
    from near import Near,over
    for S in(1.,.5):
        t=time.time();c=time.process_time();s=Real(S);N=Near(S);print('load',time.time()-t);t=time.time();c=time.process_time();I=over(toe(s.light(D11,F11))*s.dim(),N.light(D11,F11));o=film.look(I,**LOOK);print('frame',round(time.time()-t,2),'cpu',round(time.process_time()-c,2));o=cv2.resize(o,(960,402),interpolation=cv2.INTER_AREA)[...,::-1];q=film.still('11_superclusters');P='/tmp/claude-0/s/325160146313/scratchpad/P7/';cv2.imwrite(P+f'r11_{S:g}.png',np.vstack([o,q]));print('mean ours/still',o.reshape(-1,3).mean(0),q.reshape(-1,3).mean(0),'difference',np.abs(o.astype(float)-q).mean())
