"""07_solar_system: just past Saturn, looking back at the Sun, the Earth and the dust between the planets.
   python3 make07.py [scale]      scale 1 = 1920 x 804 (default), .333 = a quick look"""
from saturn import *
import time
FOV=64.;SHOT=dict(d=4.6,lat=15.5,az=27.,sun=(30,165),roll=-16.)
ECL=np.array([0,-math.sin(math.radians(23.4393)),math.cos(math.radians(23.4393))])
def camera(d,lat,az,sun,roll,fov=FOV,k=1.):
    """d: Saturn radii from the centre; lat: degrees above the rings; az: how far off the line behind Saturn; sun: where the Sun stands, pixels right of and above the middle; roll: degrees, 0 = the planets' plane is level"""
    la,a=np.radians([lat,az]);c=np.array([-math.cos(la)*math.cos(a),-math.cos(la)*math.sin(a),math.sin(la)])@AX*d
    x=unit(np.cross(SUN,ECL));y=np.cross(x,SUN);r=math.radians(roll);X=x*math.cos(r)+y*math.sin(r);Y=-x*math.sin(r)+y*math.cos(r);f=960/math.tan(math.radians(fov)/2);z=unit(SUN-X*sun[0]/f-Y*sun[1]/f);return Cam(c,c+z,Y,fov,round(W*k),round(H*k))
SAT=AUPOS['saturn'];SOL=AUPOS['sun']
def zodiac(cam,w=480,h=201,n=260):
    """sunlight on the dust between the planets (Kelsall et al. 1998 cloud, Hong 1985 scattering), seen from Saturn. any unit"""
    c=Cam(cam.eye,cam.eye+cam.R[2],cam.R[1],cam.fov,w,h);d=c.rays().reshape(-1,3).astype(np.float32);p0=SAT-SOL;i,O=np.radians([2.03,77.7]);e2=np.cross([1,0,0],ECL)*-1;e2=np.cross(ECL,[1,0,0]);N=math.sin(i)*math.sin(O)*np.array([1,0,0])-math.sin(i)*math.cos(O)*e2+math.cos(i)*ECL
    b=-(d@p0);bmin=np.linalg.norm(p0+b[:,None]*d,axis=1);o=np.zeros(len(d))
    # step finely near the point closest to the Sun
    q=np.linspace(-1,1,n);
    for a in range(n):
        u=q[a];w0=.004+bmin;s=np.sinh(u*np.arcsinh(6/w0))*w0;ds=np.cosh(u*np.arcsinh(6/w0))*w0*np.arcsinh(6/w0)*(q[1]-q[0]);t=b+s;P=p0+t[:,None]*d;r=np.linalg.norm(P,axis=1);z=np.abs(P@N)/r;g=np.where(z<.189,z*z/(2*.189),z-.189/2);den=np.maximum(r,.02)**-1.34*np.exp(-4.14*g**.942)*(1-ss(2.8,5.0,r))
        co=(P*d).sum(1)/r;ph=.665*HG(co,.70)+.33*HG(co,-.2)+.005*HG(co,-.81);o+=np.where(t>0,den*ph/np.maximum(r,.02)**2*ds,0)
    return o.reshape(h,w)
def asteroids(when=2461228.96875):
    """480 thousand (480,232) real minor planets (JPL small-body database) at their true places: barycentric-ish AU, ICRS, and size brightness H"""
    f=D+'/ast.npz'
    if not os.path.exists(f):
        a=np.array([[np.nan if v is None else float(v) for v in r] for r in json.load(open(D+'/ast.json'))['data']]);a=a[np.isfinite(a).all(1)&(a[:,1]<.97)&(a[:,0]>0)&(a[:,0]<6)];sm,e,i,om,w,ma,ep,Hm=a.T;M=np.radians(ma)+.01720209895/sm**1.5*(when-ep);E=M+e*np.sin(M)
        for _ in range(30):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
        i,om,w=np.radians([i,om,w]);x=sm*(np.cos(E)-e);y=sm*np.sqrt(1-e*e)*np.sin(E);co,so,cw,sw,ci,si=np.cos(om),np.sin(om),np.cos(w),np.sin(w),np.cos(i),np.sin(i);X=(co*cw-so*sw*ci)*x+(-co*sw-so*cw*ci)*y;Y=(so*cw+co*sw*ci)*x+(-so*sw+co*cw*ci)*y;Z=sw*si*x+cw*si*y;ob=math.radians(23.4392911);np.savez(f,p=np.stack([X,Y*math.cos(ob)-Z*math.sin(ob),Y*math.sin(ob)+Z*math.cos(ob)],1),H=Hm)
    z=np.load(f);return z['p'],z['H']
@njit(parallel=True,cache=True)
def _dust(d,eye,S,n):
    """E and G ring: fine ice grains, most of all lit when looking towards the Sun"""
    h,w=d.shape[:2];E=np.zeros((h,w));G=np.zeros((h,w))
    for i in prange(h):
        for j in range(w):
            x,y,z=d[i,j];co=x*S[0]+y*S[1]+z*S[2];ph=.75*(1-.88**2)/(1+.88**2-2*.88*co)**1.5+.25*(1-.5**2)/(1+.5**2-co)**1.5
            if abs(z)<1e-5:z=1e-5
            for k in range(n):
                q=-.55+(k+.5)*1.1/n;t=(q-eye[2])/z          # step in height through the disc
                if t<=0:continue
                X=eye[0]+t*x;Y=eye[1]+t*y;r=math.sqrt(X*X+Y*Y);
                if r>2.9:
                    a=(r/3.95)**(14 if r<3.95 else -6.5)*(1-math.exp(-max(r-2.95,0)*3));sg=.055+.035*abs(r-3.95);E[i,j]+=a*math.exp(-.5*(q/sg)**2)/(sg*2.5066)*1.1/n/abs(z)*ph
            t=-eye[2]/z
            if t>0:
                X=eye[0]+t*x;Y=eye[1]+t*y;r=math.sqrt(X*X+Y*Y);G[i,j]=(math.exp(-.5*((r-2.79)/.012)**2) if r<2.79 else math.exp(-(r-2.79)/.045))*ph/max(abs(z),.03)
    return E,G
MOONS=dict(Mimas=198.,Enceladus=252.,Tethys=531.,Dione=561.,Rhea=764.)      # radii, km
def moons(cam,k,T):
    """the moons at their places that morning (PyEphem), lit from behind: thin crescents a few pixels wide"""
    import ephem;S=BODY['saturn'];e=unit(np.cross([0,0,1],S));n=np.cross(S,e);h,w=cam.h,cam.w;I=np.zeros((h,w,3),np.float32)
    for name,km in MOONS.items():
        m=getattr(ephem,name)();m.compute(ephem.Date('2026/7/7 11:15:00'));p=m.x*e-m.y*n-m.z*S;x,y,z=cam.see(p[None])
        if not(z[0]>0 and -9<x[0]<w+9 and -9<y[0]<h+9):continue
        if z[0]>np.linalg.norm(cam.eye) and T[int(np.clip(y[0],0,h-1)),int(np.clip(x[0],0,w-1))]<.5:continue      # behind the globe
        r=km/RS/z[0]*cam.f;q=int(r+4);X,Y=int(x[0]),int(y[0]);g=(np.arange(2*q*12)+.5)/12-q;a,b=np.meshgrid(g+X-x[0],g+Y-y[0]);a/=r;b/=-r;d2=a*a+b*b;N=a[...,None]*cam.R[0]+b[...,None]*cam.R[1]-np.sqrt(np.maximum(1-d2,0))[...,None]*cam.R[2];v=np.where(d2<1,np.clip(N@SUN,0,1)*.9+.012,0);v=cv2.resize(v,(2*q,2*q),interpolation=cv2.INTER_AREA);v=cv2.GaussianBlur(v,(0,0),.55*max(k,.6))
        for j in range(2*q):
            for i in range(2*q):
                if 0<=Y-q+j<h and 0<=X-q+i<w:I[Y-q+j,X-q+i]+=v[j,i]*np.array([1,.97,.92],np.float32)
    return I
def make(k=1.,shot=SHOT,name=None,ssn=4,mix=None,keep=True):
    c=camera(**shot,k=k);w,h=c.w,c.h;L=layers(c,ssn);T=L['through'].astype(np.float32);m=dict(crescent=.055,shine=.36,rings=.062,ringshine=.22,zod=.64,E=.13,G=.17,ast=1.,stars=10.,mw=1.,planets=1.,sun=1.,moons=.25,earth=10.,fall=.95,top=.8,points=2500,noise=.08,fog=2.6);m.update(mix or {})
    up=lambda a:cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    z=zodiac(c);z=z/np.percentile(z,99.5);zod=up(np.log(np.maximum(z,1e-9)));zod=np.exp(zod)
    d=c.rays();dS=d@AX.T;E,G=_dust(dS,AX@c.eye,S0,72);E/=np.percentile(E,99);G/=np.percentile(G,99.5)
    sky=np.zeros((h,w,3),np.float32)
    # stars: a star of magnitude −4.6 would be as bright as 1 pixel of I/F 1 (worked out in the report); lifted
    starfield(sky,c,zero=-3.1,limit=10.5,s=.62*max(k,.6)+.05,cap=.035);sky*=m['stars']
    sky+=milkyway(d)*.0009*m['mw']
    zod=zod**m['fall']/(1+zod**m['fall']/m['top']);sky+=zod[...,None]*np.array([1,.745,.425],np.float32)*.020*m['zod']
    # asteroids
    p,Hm=asteroids();q=p-(SAT-SOL);dist=np.linalg.norm(q,axis=1);r=np.linalg.norm(p,axis=1);mg=Hm+5*np.log10(r*dist);b=10**(-.4*(mg-20.5));b=2.2*(b/(1+b/4))**.55;x,y,zz=c.see(q,far=True);A=np.zeros((h,w,3),np.float32);ok=zz>0;near=b>np.sort(b[ok])[-m['points']];so=np.where(near,.6,m['fog'])*max(k,.5);splat(A,x[ok],y[ok],b[ok,None]*np.array([1,.8,.55]),so[ok]);      # the few thousand brightest are points, the rest melt into a glow
    sky+=A*.00022*m['ast']*k*k
    pl=np.zeros((h,w,3),np.float32)
    # the planets: brightness as seen from Saturn that day (Mallama & Hilton 2018), lifted alike
    for n_,mag,col in(('venus',.2,[1,.95,.85]),('mercury',5.2,[1,.93,.85]),('earth',2.5,[.36,.62,1.]),('mars',5.0,[1,.55,.3]),('jupiter',.4,[1,.9,.75])):
        x,y,zz=c.see((AUPOS[n_]-SAT)[None],far=True);b=.10*10**(-.4*.55*(mag-1.5));splat(pl,x,y,np.array([col])*b*(m['earth'] if n_=='earth' else 1.3),.72*max(k,.6));splat(pl,x,y,np.array([col])*b*.5,2.2*max(k,.5))
    sky+=pl*m['planets'];x,y,zz=c.see(SUN[None],far=True);yy,xx=np.mgrid[0:h,0:w];rr=np.hypot(xx+.5-x[0],yy+.5-y[0])/k;disc=.5*696340/(np.linalg.norm(SOL-SAT)*KM_AU)*2*1663
    gl=60*np.clip(1.45-rr,0,1)+1.1/(1+(rr/2.6)**2)**1.55+.014/(1+(rr/20)**2)**1.35+.0007/(1+(rr/120)**2)**1.5;sun=(gl[...,None]*np.array([1,.93,.80])).astype(np.float32)*m['sun']
    hid=T[int(np.clip(y[0],0,h-1)),int(np.clip(x[0],0,w-1))]
    I=sky*T[...,None]+sun*hid
    I+=E[...,None]*np.array([.50,.48,1.],np.float32)*.0055*m['E']*T[...,None]+G[...,None]*np.array([.62,.68,1.],np.float32)*.004*m['G']*T[...,None]
    I+=L['crescent']*m['crescent']+L['shine']*m['shine']+L['rings']*np.array([1.04,.985,.86],np.float32)*m['rings']+L['ringshine']*m['ringshine']
    I+=moons(c,k,T)*m['moons'];
    # the finest grain a sensor has: every pixel and colour for itself. it also hides the steps between neighbouring dark tones
    I=I*(1+np.random.default_rng(5).normal(0,m['noise'],I.shape).astype(np.float32)/np.sqrt(1+np.maximum(I.mean(2,keepdims=True),0)/.002));return I,c,L
if __name__=='__main__':
    k=float(sys.argv[1]) if len(sys.argv)>1 else 1.;t=time.time();I,c,L=make(k,ssn=4 if k==1 else 3);develop(I,'07_solar_system' if k==1 else 'quick07',exposure=4.3,bloom=.05,vignette=.12,folder=None if k==1 else D);print(round(time.time()-t),'s',I.shape)
