"""where the fog lies and how light goes through it → data/land/F_*.npy    python3 heavy.py 2.5 2 -- python3 scenes/land/fogbuild.py [sheet|light]
   South of the crest: the real fog of that morning, from the weather satellite (GOES-19, 11:10 UTC), run on to the hillsides at the height it stands. North of it: valley fog laid
   along the real streams (made up), ending just under the flower, which stands in the sun on its upper shore (SHORE, GAP; sunpath.py measures it).
   Under the crest: a torn thin veil lying on the slope, where the satellite saw scraps of cloud (veil() in fog.h). F_shade.npy: the shadow of all this fog on the land."""
import sys,time;from lib import *;from lib import _l;from numba import njit;import heapq
K_=int(os.environ.get('FOGK','1'));PRE='F_' if K_==1 else 'f_'
X0,Y0,DD,NX,NY=-32000.,-11960.,40.*K_,1600//K_,1448//K_;NZ,Z0,DZ=28,-276.,12.;G1=.18;SIG=.045;AMP,WIS=24.,.9;SHORE,GAP=680.,(170.,800.);SINK,RAG,REACH=95.,260.,1500.;VX,VUP=(-2600.,4200.),120.
_l.set_fog.argtypes=[p_]*6+[i_,i_,i_,d_,d_,f_,f_,f_,p_,f_,f_,f_];_l.set_fogmax.argtypes=[p_];_l.fog_dens.argtypes=[p_,p_,i_,i_,i_,d_,d_,f_,f_,f_];_l.fog_beam.argtypes=[p_]*4+[i_,i_,i_]+[f_]*5;_l.dens_many.argtypes=[p_]*4+[i_];_l.set_fogshadow.argtypes=[p_];_l.set_veil.argtypes=[f_,f_];_l.fog_shadow.argtypes=[p_]*4+[i_,i_,i_]+[f_]*6;_l.fog_light.argtypes=[p_]*3+[i_,i_,i_]+[f_]*7+[i_]
def noise3(seed=3,n=128):
    """a block of smooth noise that repeats, about -1…1 → bytes"""
    r=np.random.default_rng(seed);o=np.zeros((n,n,n),np.float32)
    f=np.fft.fftfreq(n)*n;K=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+f[None,None,:n//2+1]**2);S=np.exp(-.5*((np.log2(np.maximum(K,.1))-np.log2(9))/.75)**2)*(K>0)/np.maximum(K,1);o=np.fft.irfftn(np.fft.rfftn(r.normal(size=(n,)*3).astype(np.float32))*S,s=(n,)*3);o/=o.std();return np.clip((o/2.6+1)*127.5,0,255).astype(np.uint8)
@njit(cache=True)
def drain(h):
    """water: fill the pits, then how many cells flow through each"""
    ny,nx=h.shape;f=h.copy();done=np.zeros((ny,nx),np.uint8);q=[(h[0,0],0)];q.pop()
    for i in range(nx):
        for j in(0,ny-1):q.append((f[j,i],j*nx+i));done[j,i]=1
    for j in range(ny):
        for i in(0,nx-1):
            if not done[j,i]:q.append((f[j,i],j*nx+i));done[j,i]=1
    heapq.heapify(q);order=np.empty(nx*ny,np.int64);to=np.full(nx*ny,-1,np.int64);n=0
    while q:
        z,p=heapq.heappop(q);order[n]=p;n+=1;j=p//nx;i=p-j*nx
        for v in range(-1,2):
            for u in range(-1,2):
                a=j+v;b=i+u
                if a<0 or b<0 or a>=ny or b>=nx or done[a,b]:continue
                done[a,b]=1;f[a,b]=max(f[a,b],z+1e-3);to[a*nx+b]=p;heapq.heappush(q,(f[a,b],a*nx+b))
    A=np.ones(nx*ny,np.float32)
    for k in range(nx*ny-1,-1,-1):
        p=order[k]
        if to[p]>=0:A[to[p]]+=A[p]
    return f,A.reshape(ny,nx)
def smooth(a,s):return cv2.GaussianBlur(a,(0,0),max(.5,s/K_),borderType=cv2.BORDER_REPLICATE)
def fbm(shape,size,seed,oct=4,gain=.55):
    size=size/K_
    r=np.random.default_rng(seed);o=np.zeros(shape,np.float32);a=1;t=0
    for k in range(oct):
        s=size/2**k
        if s<1.5:break
        n=(int(shape[0]/s)+4,int(shape[1]/s)+4);g=r.normal(size=n).astype(np.float32);Y,X=np.mgrid[0:shape[0],0:shape[1]].astype(np.float32);o+=a*cv2.remap(g,X/s+1,Y/s+1,cv2.INTER_CUBIC);t+=a*a;a*=gain
    return o/math.sqrt(t)/.62
def lakes(m,km2):
    """leave out patches smaller than so many square km: the satellite's half-kilometre dots would become loaves"""
    n,L,st,_=cv2.connectedComponentsWithStats((smooth(m.astype(np.float32),3)>.28).astype(np.uint8));keep=(st[:,4]*DD*DD/1e6>km2)&(np.arange(n)>0);return m*np.clip(smooth(cv2.dilate(keep[L].astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32),4)*1.6,0,1)
def lumps(F,s,h,km2=3.,round_=.30):
    """small round patches of far fog that end in open air look like cotton: leave them out (long torn ones may stay)"""
    v=((F>h+4)&(s>.004)).astype(np.uint8);v[:int((5200-Y0)/DD)]=0;n,L,st,_=cv2.connectedComponentsWithStats(v);kill=np.zeros(n,bool)
    for i in range(1,n):
        x,y,w_,h_,a=st[i]
        if a*DD*DD/1e6<km2:c=max(cv2.findContours((L[y:y+h_,x:x+w_]==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);P_=cv2.arcLength(c,True);kill[i]=a*DD*DD<8e4 or 4*math.pi*a/max(P_,1)**2>round_
    k=cv2.dilate(kill[L].astype(np.uint8),np.ones((5,5),np.uint8))>0;k&=(L==0)|kill[L];s=s.copy();s[k]=0;print('small round patches left out:',int(kill.sum()),'of',n-1);return s
def ground40():
    B=np.load(D+'B_h.npy',mmap_mode='r');x=X0+np.arange(NX)*DD;y=Y0+np.arange(NY)*DD;b=cv2.blur(np.asarray(B,np.float32),(4,4))
    h=np.full((NY,NX),0,np.float32);Bx,By,Bd=-45000.,-12000.,10.;u=((x-Bx)/Bd).astype(np.float32);v=((y-By)/Bd).astype(np.float32);h=cv2.remap(b,u[None].repeat(NY,0),v[:,None].repeat(NX,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    X,Y=np.meshgrid(x,y);return h+drop(X,Y).astype(np.float32),X,Y
def sheet(near=1.,seed=5,pseed=23):
    h,X,Y=ground40();f,A=drain(h);A*=DD*DD/1e6                                           # square km that drain through each place
    # ---- north: along the streams
    ch=(A>1.2);w=np.where(ch,np.minimum(A,60)**.35,0).astype(np.float32);th=np.interp(np.log10(np.maximum(A,.1)),[0,.6,1.2,1.9,2.6],[20,62,105,150,175]).astype(np.float32)
    # steep streams hold little fog: it lies where the valley floor is nearly level
    zc=smooth(np.where(ch,h,0),9)/np.maximum(smooth(ch.astype(np.float32),9),1e-4);gy,gx=np.gradient(zc,DD);sl=smooth(np.where(ch,np.hypot(gx,gy),0),6)/np.maximum(smooth(ch.astype(np.float32),6),1e-4);th*=1.22*np.clip(1.4-sl/.13,.14,1)
    n=0;m=0
    for s,k in((7,1.),(16,.05),(32,.002)):n=n+k*smooth(w*(h+th),s);m=m+k*smooth(w,s)
    F=n/np.maximum(m,1e-12);pres=np.clip(np.log10(np.maximum(smooth(w,16),1e-9))+3.2,0,1)
    yc=5200+.12*np.maximum(X,0)-.10*np.minimum(X,0)*0;F=smooth(F,4);big=fbm(h.shape,70,seed,3);F=F+big*22-55*(1-pres)-260*np.clip((Y-(yc-3200))/3200,0,1)**1.5
    # the flower stands in the sun on the upper shore of the mist: the lake ends just under it, and up the creek the mist only begins again after a gap
    d=np.hypot(X-FLOWER[0],Y-FLOWER[1]);lev=SHORE+.10*np.maximum(d-150,0);up=np.clip((d-GAP[0])/(GAP[1]-GAP[0]),0,1);up=up*up*(3-2*up);F=np.minimum(F,np.maximum(lev,h+(F-h)*up-30*(1-up)))
    # ---- south: what the satellite saw
    g=np.load(D+'goes.npy');q=cv2.remap(g,((X+60000)/100).astype(np.float32),((Y+20000)/100).astype(np.float32),cv2.INTER_CUBIC);q=q+2.6*fbm(h.shape,26,seed+7,6,.74);m=np.clip((q-13.5)/9,0,1);m=lakes(m,2.2);crest=np.clip((Y-yc)/1500,0,1)
    # its top is nearly flat: from the heights of the ground that it covers. it runs on past the satellite's half-kilometre dots, sinking slowly, until it meets the hillsides: so its shores are real contours
    bright=smooth(m,6);W=80;T=smooth(h*bright,W)/np.maximum(smooth(bright,W),1e-3);sd=np.sqrt(np.maximum(smooth(h*h*bright,W)/np.maximum(smooth(bright,W),1e-3)-T*T,0));Fs=smooth(np.clip(T+.62*sd,900,1720).astype(np.float32),20)
    out=cv2.distanceTransform((bright<.45).astype(np.uint8),cv2.DIST_L2,5)*DD;lump=fbm(h.shape,26,seed+1,4);torn=fbm(h.shape,34,seed+31,6,.72)
    Fs=smooth(Fs+lump*9+fbm(h.shape,11,seed+21,3,.7)*8,4)-SINK*np.maximum(out+RAG*torn,0)/1000;thin=np.clip(1.25-(out+1.6*RAG*torn)/REACH,0,1)
    s=SIG*np.where(crest>.02,np.clip((crest-.10)*3,0,1)*thin,np.clip((yc-Y)/1800,0,1));S=np.where(crest>.02,Fs,F);bot=np.full(h.shape,-2000,np.float32)
    # ---- a torn veil of cloud lying on the slope under the crest, where the satellite saw scraps of it
    puff=np.clip((q+5.*fbm(h.shape,14,pseed+9,4,.7)-20.)/12,0,1)*np.clip((X-VX[0])/900,0,1)*np.clip((VX[1]-X)/900,0,1)*np.clip((h-1150)/200,0,1)*(1-crest)*np.clip((Y-1800)/600,0,1)
    E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*max(1,round(n/K_))+1,)*2);val=(S>h+8)&(s>.002);far=1-np.clip(smooth(cv2.dilate(val.astype(np.uint8),E(5)).astype(np.float32),3)*1.6,0,1);puff=np.clip(smooth(puff.astype(np.float32),8.)*2.1,0,1)*far;k=(puff>.03)&~(cv2.dilate(val.astype(np.uint8),E(4))>0)
    hs=smooth(h,5);S=np.where(k,hs+VUP,S);bot=np.where(k,hs-70,bot);s=np.where(k,.05*puff,s);s=np.where((cv2.dilate(k.astype(np.uint8),E(2))>0)&~k&~val,0,s)
    s=np.where((~k)&(crest<=.02)&(pres<=0),0,s);z=smooth(s.astype(np.float32),1.);s=np.where(s<=0,0,z);s[S<np.where(k,h-300,h-60)]=0
    s=lumps(S,s,h)
    for n_,a in(('F',S),('B',bot),('s',s),('g',h)):np.save(D+PRE+f'{n_}.npy',np.ascontiguousarray(a,np.float32))
    return h,S,s,A,q
def use(light=True,amp=AMP,wis=WIS):
    Fo={k:np.load(D+PRE+f'{k}.npy') for k in('F','B','s')};G=np.load(D+PRE+'shade.npy') if light else None;L={k:np.load(D+PRE+f'{k}.npy') if light else None for k in('sun','sky','beam')}
    f=D+'noise.npy'
    if not os.path.exists(f):np.save(f,noise3())
    n=np.load(f);r=round(12/K_);M=cv2.dilate(np.where(Fo['s']>5e-4,Fo['F'],-1e4).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2));_kp.append((Fo,L,n,M,G));_l.set_fog(P(Fo['F']),P(Fo['B']),P(Fo['s']),P(L['sun']),P(L['sky']),P(L['beam']),NX,NY,NZ,X0,Y0,DD,Z0,DZ,P(n),float((Fo['F']*(Fo['s']>0)).max()+80),amp,wis);_l.set_fogmax(P(M));_l.set_fogshadow(P(G))
_kp=[]
def light(iters=60):
    use(False);h=np.load(D+PRE+'g.npy');F=np.load(D+PRE+'F.npy');t=time.time();sg=np.empty((NY,NX,NZ),np.float32);_l.fog_dens(P(sg),P(h),NX,NY,NZ,X0,Y0,DD,Z0,DZ);print('fog',time.time()-t,float((sg>0).mean()),flush=True)
    H=h-drop(*np.meshgrid(X0+np.arange(NX)*DD,Y0+np.arange(NY)*DD)).astype(np.float32);X,Y=np.meshgrid(X0+np.arange(NX)*DD,Y0+np.arange(NY)*DD);S=(cv2.remap(np.load(D+'B_S.npy'),((X+45000-15)/40).astype(np.float32),((Y+12000-15)/40).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)+drop(X,Y)).astype(np.float32)
    b=np.empty_like(sg);_l.fog_beam(P(sg),P(F),P(S),P(b),NX,NY,NZ,DD,Z0,DZ,T1,G1);q=lambda a:np.clip(a*(65535/4),0,65535).astype(np.uint16)
    for n,sky,sun in(('sky',1.,0.),('sun',0.,1.)):p=np.full_like(sg,3. if sky else .3);_l.fog_light(P(sg),P(b),P(p),NX,NY,NZ,DD,DZ,G1,sky,sun,.07,.002,iters);np.save(D+PRE+f'{n}.npy',q(p));print(n,time.time()-t,float(p[sg>0].mean()),float(p[sg>0].max()),flush=True);del p
    _l.fog_beam(P(sg),P(F),P(np.full_like(S,-1e6)),P(b),NX,NY,NZ,DD,Z0,DZ,T1,.5);np.save(D+PRE+'beam.npy',q(b));o=np.empty((NY,NX),np.float32);_l.fog_shadow(P(sg),P(F),P(h),P(o),NX,NY,NZ,DD,Z0,DZ,T1,.5,9000.);np.save(D+PRE+'shade.npy',o);print('beam and shadows',time.time()-t)
if __name__=='__main__':
    a=sys.argv[1:] or['sheet','light']
    if 'sheet' in a:sheet()
    if 'light' in a:light()
