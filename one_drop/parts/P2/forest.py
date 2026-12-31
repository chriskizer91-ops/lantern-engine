"""P2 final: the forest from the wood up through the treetops (35 to 48 s) at full size.
   scene() puts the nursery (flora.py) where the trees of the approved film stand (wood.py: the same places, sizes, kinds) · Forest(T,w,M).picture(photo) → light (h,w,3) with the mist M already in front, depth
   python3 forest.py w N T T …   test pictures without photographs and land"""
import sys,os,math,time,ctypes as C,subprocess,numpy as np,cv2
import wood as Wd,way,film,flora;from film import ss
HERE,ROOT=Wd.HERE,Wd.ROOT;D=ROOT+'/data/parts/P2/f/';so=HERE+'/forest_c.so'
if not os.path.exists(so) or max(os.path.getmtime(HERE+'/'+q) for q in('forest.c','p2.c'))>os.path.getmtime(so):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',HERE+'/forest.c','-o',so,'-lm'],check=True)
L_=C.CDLL(so);f_,d_,i_,p_=C.c_float,C.c_double,C.c_int,C.c_void_p;P,F32,F64=Wd.P,Wd.F32,Wd.F64
class Lf(C.Structure):_fields_=[('sun',f_*3),('sky',f_*3),('thru',f_*3),('glow',f_*3)]+[(k,f_) for k in 'ao0 t wet moss pad'.split()]
L_.f_mesh.argtypes=[i_,p_,p_,p_,i_,i_,f_,f_,f_,f_];L_.f_model.argtypes=[i_,p_,p_,i_,f_,f_,f_,f_,f_];L_.f_gather.argtypes=[p_,p_,f_,i_,i_,p_,i_,p_,f_,f_,f_,f_,f_];L_.f_gather.restype=C.c_size_t;L_.f_add.argtypes=[p_,i_,i_,i_];L_.f_see.argtypes=[p_,p_,f_,i_,i_]+[f_]*7+[p_]*3;L_.f_tex.argtypes=[i_,i_,p_,i_,i_,f_];L_.f_sun.argtypes=[i_,p_,p_,f_,i_,i_];L_.f_light.argtypes=[p_,p_,f_,i_,i_]+[f_]*5+[p_]*5+[C.c_uint,i_,p_,p_,i_,i_,i_,f_,f_,f_,p_,p_];L_.f_sum.argtypes=[i_,i_]+[p_]*7+[f_,p_];L_.set_noise.argtypes=[p_,p_]
TREE=np.dtype([('p','f4',3),('s','f4'),('c','f4'),('n','f4'),('tint','f4',3),('model','i4'),('flag','i4'),('ph','f4')]);_k=[];_up=False
Q=F32([19,46,110,46,110,270,720])                                                           # metres (for a picture of 2350 points per unit): twigs get simpler at the first three, branches at the next two, whole trees become clumps at the last two
def _tex(i,make,mm):
    f=D+f'tex_{i}.npy'
    if not os.path.exists(f):rgb,h=make();np.save(f,np.dstack([np.clip(np.sqrt(np.clip(rgb,0,1))*255+.5,0,255),np.clip(h*255,0,255)]).astype(np.uint8))
    a=np.load(f);l=0
    while min(a.shape[:2])>=4:a=np.ascontiguousarray(a);_k.append(a);L_.f_tex(i,l,P(a),a.shape[1],a.shape[0],mm);a=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA);l+=1
lin=lambda p:(lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4))(cv2.imread(p)[...,::-1].astype(np.float32)/255)
half2=lambda a:cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
def _mirror(a):a=np.concatenate([a,a[::-1]],0);return np.concatenate([a,a[:,::-1]],1)
def scene():
    global _up,ALL,SOILM,GT
    if _up:return
    Wd.start();[L_.set_noise(P(Wd._keep[0][0]),P(Wd._keep[0][1]))];z=np.load(D+'flora.npz');n=0
    def mesh(V,A,F):
        nonlocal n
        V=F32(V);A=np.ascontiguousarray(A);F=np.ascontiguousarray(F,np.int32);m=(V.min(0)+V.max(0))/2;_k.append((V,A,F));L_.f_mesh(n,P(V),P(A),P(F),len(V),len(F),float(np.linalg.norm(V-m,axis=1).max()),*map(float,m));n+=1;return n-1
    k=0
    while f'V{k}_0' in z:
        for l in range(4):mesh(z[f'V{k}_{l}'],z[f'A{k}_{l}'],z[f'F{k}_{l}'])
        k+=1
    j=0;fern=int(z['fern0'])
    while f'T{j}' in z:
        sk=np.array([mesh(z[f'SV{j}_{l}'],z[f'SA{j}_{l}'],z[f'SF{j}_{l}']) for l in range(5)],np.int32);t=z[f'T{j}'].copy();t[:,1]*=4;t=F32(t);V=z[f'SV{j}_0'];lo=np.minimum(V.min(0),t[:,2:5].min(0)-.5);hi=np.maximum(V.max(0),t[:,2:5].max(0)+.5);m=(lo+hi)/2;_k.append((sk,t));L_.f_model(j,P(sk),P(t),len(t),float(np.linalg.norm(hi-lo)/2),*map(float,m),float([0,1,1,0,2,2,1,1,0][j//3]));j+=1
    # ferns stand alone: a model whose only part is the fern
    FE=[]
    for v in range(5):sk=np.array([(fern+v)*4+l for l in(0,1,2,3,3)],np.int32);_k.append(sk);L_.f_model(j,P(sk),None,0,.9,0,0,.3,0.);FE.append(j);j+=1
    for i,q in enumerate(('tulip','old','hemlock')):_tex(i,lambda:(_mirror(half2(lin(Wd.DW+f'bark_{q}.jpg'))),_mirror(half2(cv2.imread(Wd.DW+f'bark_{q}_h.png',0).astype(np.float32)/255))),.003)
    flat=np.full((2048,2048),.5,np.float32);_tex(8,lambda:(lin(Wd.DW+'tex/forest_leaves_03/Diffuse.jpg'),flat),2.3/2048);_tex(9,lambda:(lin(Wd.DW+'tex/dry_decay_leaves/Diffuse.jpg'),flat),2.1/2048)
    # who stands where: the approved places
    def rows(T,Z,sd,extra=0):
        o=np.zeros(len(T),TREE);r=np.random.default_rng(sd);o['p']=np.stack([T[:,0],T[:,1],Z],1);o['s']=T[:,3];o['c'],o['n']=np.cos(T[:,4]),np.sin(T[:,4]);o['model']=T[:,2].astype(int)*3+r.integers(0,3,len(T));q=r.normal(0,1,(len(T),2));o['tint']=np.exp(.17*q[:,:1])*(1+np.array([.07,0,-.05])*q[:,1:]);o['flag']=(T[:,5]>0).astype(int)+extra;o['ph']=r.random(len(T));return o
    tr=rows(Wd.TR,Wd.TZ,31);sh=rows(Wd.SH,Wd.SZ,32);mo=rows(Wd.MO,Wd.MZ,33);sh['s']*=1.05
    r=np.random.default_rng(34);n_=16000;a,q=r.uniform(0,6.28,n_),np.sqrt(r.random(n_))*120;x,y=q*np.cos(a),q*np.sin(a)-60;E=np.array([way.towood(way.at(t)['eye']) for t in np.arange(27.6,42.,.1)]);hg=E[:,2]-Wd.height(E[:,0],E[:,1]);ok=(np.hypot(x[:,None]-E[:,0],y[:,None]-E[:,1])+2*np.clip(hg-1.5,0,30)>2.2).all(1)&(Wd.P0.fbm(x*.16,y*.16,63,3)>-.08);s3=(np.stack([x,y,0*x+1.5],1)-Wd.STILL[0])@Wd.STILL[1].T;ok&=~((s3[:,2]>-1.)&(np.abs(s3[:,0])<.42*np.maximum(s3[:,2],0)+2)&(s3[:,2]<98));x,y=x[ok],y[ok];fe=np.zeros(len(x),TREE);fe['p']=np.stack([x,y,Wd.height(x,y)-.03],1);fe['s']=r.uniform(.7,1.7,len(x));a=r.uniform(0,6.28,len(x));fe['c'],fe['n']=np.cos(a),np.sin(a);fe['tint']=np.exp(r.normal(0,.2,(len(x),1)));fe['model']=np.array(FE)[r.integers(0,5,len(x))];fe['ph']=r.random(len(x))
    ALL=np.ascontiguousarray(np.concatenate([tr,sh,mo,fe]));KN=np.concatenate([0*np.arange(len(tr)),0*np.arange(len(sh))+1,0*np.arange(len(mo))+2,0*np.arange(len(fe))+3]).astype(int)
    SOILM=mesh(*_soil());_suns(KN);_up=True;print('forest',len(tr),len(sh),len(mo),len(fe),flush=True)
def _soil():
    f=D+'soil.npz'
    if os.path.exists(f):z=np.load(f);return z['V'],z['A'],z['F']
    n,m=440,760;r=np.concatenate([[0],np.geomspace(.5,1250,n-1)]);a=np.linspace(0,2*np.pi,m,endpoint=False);X=r[:,None]*np.cos(a)-8;Y=r[:,None]*np.sin(a)-34;Z=Wd.height(X,Y);e=.35+.02*np.hypot(X+8,Y+34);gx=(Wd.height(X+e,Y)-Wd.height(X-e,Y))/(2*e);gy=(Wd.height(X,Y+e)-Wd.height(X,Y-e))/(2*e);B=flora.Bag();i=np.arange(n*m).reshape(n,m);j=np.roll(i,-1,1)
    B.add(np.stack([X,Y,Z],-1),np.concatenate([np.stack([i[:-1],i[1:],j[1:]],-1).reshape(-1,3),np.stack([i[:-1],j[1:],j[:-1]],-1).reshape(-1,3)]),np.stack([-gx,-gy,np.ones_like(gx)],-1),.2,flora.SOIL,1.);V,A,F=B.out();np.savez(f,V=V,A=A,F=F);return V,A,F
def _sunmap(k,rows,mid,X,w,h,q):
    fz=D+f'sun_{k}.npz'
    if os.path.exists(fz) and os.path.getmtime(fz)>os.path.getmtime(D+'flora.npz'):z=np.load(fz);Z,sh=z['Z'],F64(z['sh']);_k.append((Z,sh));L_.f_sun(k,P(Z),P(sh),X,h,w);return
    S=Wd.SUN;e=np.asarray(mid,float)+S*1200;R=np.zeros((3,3));R[2]=-S;R[0]=np.cross(-S,[0,0,1.]);R[0]/=np.linalg.norm(R[0]);R[1]=np.cross(R[0],-S);T=np.ascontiguousarray(rows);L_.f_gather(P(F64(e)),P(F64(R)),1.,w,h,P(T),len(T),P(F32(q)),.5,0.,0.,X,1e9);Z=np.empty((h,w),np.float32);L_.f_see(P(F64(e)),P(F64(R)),1.,w,h,0,0,0,0,1.,X,0.,P(Z),None,None);sh=F64(np.concatenate([e,R.ravel()]));_k.append((Z,sh));L_.f_sun(k,P(Z),P(sh),X,h,w);np.savez(fz,Z=Z,sh=sh)
def _suns(KN):
    """the wood seen from the sun, twice: finely round the way of the camera, coarsely far around. only six trees in ten throw shadows (as in the approved film), or no light would come down at all"""
    r=np.random.default_rng(8).random(len(ALL));near=ALL[(KN<2)&(r<.60)];wide_=ALL[((KN==0)&(r<.60))|((KN==2)&(r<.8))];f=D+'suns.npz';big=[1e9]*7
    _sunmap(0,near,(-30.,-75.,22.),215.,6656,2176,[60,120,1e9,30,1e9,1e9,1e9]);_sunmap(2,ALL[KN<2],(-30.,-75.,22.),215.,6656,2176,[60,120,1e9,30,1e9,1e9,1e9]);_sunmap(1,wide_,(-60.,-330.,60.),1700.,8192,2560,[0,0,0,0,0,0,1e9])
SH_=.30/24                                                                                    # how long the shutter is open (of 1/24 s)
def halton(i,b):
    f=1.;r=0.
    while i>0:f/=b;r+=f*(i%b);i//=b
    return r
def lamps(T):
    kl=ss(40.1,41.5,T);l=Lf();l.sun[:]=list(Wd.SUNC*np.array([.36,.33,.28])*(1-.24*kl));l.sky[:]=list(Wd.SKYC*np.array([.81,.81,.9]));l.thru[:]=[.56-.06*kl,.50-.05*kl,.55+.35*kl];l.glow[:]=list(Wd.SUNC*np.array([.0044,.0040,.0040])*(1-.3*kl));l.ao0=.10;l.t=T;l.wet=1.;l.moss=1.;return l
def picture(T,w,M,N=12,photo=None,far=1e9,sway=1.):
    """→ light with the mist in front (h,w,3), nearest thing in the middle of the open shutter (for the melt into the land), how much of the flower's light finds a way between my trees.  photo(T) → J, Zp, ok, wp of the photographs, or None"""
    scene();h=round(w*402/960);Fo,To,zn=M;gy,gx,nz=To.shape;A=np.zeros((h,w,3),np.float32);Z=np.empty((h,w),np.float32);I=np.empty((h,w),np.int32);Tr=np.empty((h,w),np.int32);O=np.empty((h,w,3),np.float32);G=np.empty((h,w),np.uint8);li=lamps(T);AP=.044/2/2;rows=ALL if T>43.5 else ALL[ALL['flag']>=0];Zm=None;seen=0.;ph=None;nph=4
    order=[(i*5+2)%N if N%5 else (i*7+2)%N for i in range(N)];Ik=np.eye(3,4,dtype=np.float32).ravel().copy()
    for i in range(N):
        k=order[i];Ts=T+((k+.5)/N-.5)*SH_;K=way.at(Ts);e=way.towood(K['eye']);R=K['R']@way.M.T;fx=K['f']*w;a=math.sqrt(halton(i+1,2))*AP;q=2*math.pi*halton(i+1,3);lx,ly=a*math.cos(q),a*math.sin(q);tent=lambda u:math.sqrt(2*u)-1 if u<.5 else 1-math.sqrt(2-2*u);sx,sy=.85*tent(halton(i+1,5)),.85*tent(halton(i+1,7))
        L_.f_gather(P(F64(e)),P(F64(R)),fx,w,h,P(rows),len(rows),P(Q),(i+.5)/N,Ts,sway,0.,far);L_.f_add(P(Ik),SOILM,1 if photo else 0,0);L_.f_see(P(F64(e)),P(F64(R)),fx,w,h,sx,sy,lx,ly,K['L'],0.,.35,P(Z),P(I),P(Tr));L_.f_light(P(F64(e)),P(F64(R)),fx,w,h,sx,sy,lx,ly,K['L'],P(Z),P(I),P(Tr),P(F64(Wd.SUN)),C.addressof(li),int(T*24)*17+3,i,P(Fo),P(To),gx,gy,nz,math.log(zn[1]),math.log(zn[2]/zn[1]),float(zn[1]),P(O),P(G))
        if photo and k*nph//N!=ph:ph=k*nph//N;pj=photo(T+((ph+.5)/nph-.5)*SH_)
        L_.f_sum(w,h,P(O),P(Z),P(G),*(map(P,pj) if photo and pj else (None,)*4),1./N,P(A))
        if i==0 or abs(k-N/2)<.6:Zm=Z.copy()
        x,y,_=way.see(K,way.wood(Wd.P0.FLOWER),w,h);r=int(10*w/1920);x,y=int(x),int(y);n_=Z[max(y-r,0):y+r+1,max(x-r,0):x+r+1];g=G[max(y-r,0):y+r+1,max(x-r,0):x+r+1];seen+=float(((n_>.8*K['L'])|((g&1)>0)*(photo is not None)).mean())/N
    return A,Zm,seen
if __name__=='__main__':
    S='/tmp/claude-0/s/325160146313/scratchpad/p2f/';w,N=int(sys.argv[1]),int(sys.argv[2]);t=time.time();scene();print('scene',round(time.time()-t,1))
    for T in map(float,sys.argv[3:]):
        t=time.time();c=time.process_time();K=way.at(T);b,wd,col=Wd.cond(T);M=Wd.mist(K,b,wd,col);t1=time.process_time();A,Z,s=picture(T,w,M,N);print(T,'seen',round(s,2),f'{time.time()-t:.1f}s mist {t1-c:.1f} forest {time.process_time()-t1:.1f}',flush=True);cv2.imwrite(f'{S}f_{T:05.2f}.png',film.look(A,**Wd.look_of(T))[...,::-1])
