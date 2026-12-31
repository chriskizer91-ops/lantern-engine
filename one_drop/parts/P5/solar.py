"""Saturn, the Sun, the planets and the gold dust between them for a moving camera: scenes/planets/make07.py made ready once and kept.
   s=Solar(); parts=s.layers(cam)   cam: kit camera, eye in AU from the Sun (ICRS). light in the units of make07 (its exposure is 4.3)"""
import sys,os,math;HOME='/home/user/lantern-engine/one_drop';sys.path[:0]=[HOME,HOME+'/scenes/planets']
from kit import *
import make07 as M;from make07 import HG,ECL,SUN,AX,S0,RS,asteroids,ss
import saturn5 as SA
from numba import njit,prange
SAT=AUPOS['saturn']-AUPOS['sun'];RS_AU=RS/KM_AU
_i,_O=np.radians([2.03,77.7]);_e2=np.cross(ECL,[1,0,0]);NZ=math.sin(_i)*math.sin(_O)*np.array([1,0,0])-math.sin(_i)*math.cos(_O)*_e2+math.cos(_i)*ECL
@njit(parallel=True,fastmath=True,cache=True)
def dustlight(d,p0,N,n):
    """make07.zodiac for any place: sunlight on the dust between the planets"""
    m=len(d);o=np.zeros(m);hg=lambda c,g:(1-g*g)/(1+g*g-2*g*c)**1.5
    for i in prange(m):
        dx,dy,dz=d[i,0],d[i,1],d[i,2];b=-(dx*p0[0]+dy*p0[1]+dz*p0[2]);bx,by,bz=p0[0]+b*dx,p0[1]+b*dy,p0[2]+b*dz;w0=.004+math.sqrt(bx*bx+by*by+bz*bz)
        if w0>5.2:continue
        as_=math.asinh(6/w0);du=2./(n-1);s_=0.
        for a in range(n):
            u=-1+a*du;s=math.sinh(u*as_)*w0;ds=math.cosh(u*as_)*w0*as_*du;t=b+s
            if t<=0:continue
            x=bx+s*dx;y=by+s*dy;z=bz+s*dz;r=math.sqrt(x*x+y*y+z*z);q=min(max((r-2.8)/2.2,0.),1.)
            if q>=1:continue
            h=abs(x*N[0]+y*N[1]+z*N[2])/r;g=h*h/(2*.189) if h<.189 else h-.189/2;den=max(r,.02)**-1.34*math.exp(-4.14*g**.942)*(1-q*q*(3-2*q));co=(x*dx+y*dy+z*dz)/r
            s_+=den*(.665*hg(co,.70)+.33*hg(co,-.2)+.005*hg(co,-.81))/max(r,.02)**2*ds
        o[i]=s_
    return o
MIXS=dict(crescent=.055,shine=.36,rings=.062,ringshine=.22,zod=.64,E=.13,G=.17,ast=1.,stars=10.,mw=1.,planets=1.,sun=1.,moons=.25,earth=10.,fall=.95,top=.8,points=2500,fog=2.6)
MOONS=M.MOONS
def moons(cam,k,T):
    """the moons at their places that morning (PyEphem), lit from behind: thin crescents a few pixels wide"""
    import ephem;S=BODY['saturn'];e=unit(np.cross([0,0,1],S));n=np.cross(S,e);h,w=cam.h,cam.w;I=np.zeros((h,w,3),np.float32)
    for name,km in MOONS.items():
        m=getattr(ephem,name)();m.compute(ephem.Date('2026/7/7 11:15:00'));p=m.x*e-m.y*n-m.z*S;x,y,z=cam.see(p[None])
        if not(z[0]>0 and -9<x[0]<w+9 and -9<y[0]<h+9):continue
        if z[0]>np.linalg.norm(cam.eye) and T[int(np.clip(y[0],0,h-1)),int(np.clip(x[0],0,w-1))]<.5:continue      # behind the globe
        r=km/RS/z[0]*cam.f;q=int(r+4);X,Y=int(x[0]),int(y[0]);g=(np.arange(2*q*12)+.5)/12-q;a,b=np.meshgrid(g+X-x[0],g+Y-y[0]);a/=r;b/=-r;d2=a*a+b*b;N=a[...,None]*cam.R[0]+b[...,None]*cam.R[1]-np.sqrt(np.maximum(1-d2,0))[...,None]*cam.R[2];v=np.where(d2<1,np.clip(N@SUN,0,1)*.9+.0012,0);v=cv2.resize(v,(2*q,2*q),interpolation=cv2.INTER_AREA);v=cv2.GaussianBlur(v,(0,0),.55*max(k,.6))
        for j in range(2*q):
            for i in range(2*q):
                if 0<=Y-q+j<h and 0<=X-q+i<w:I[Y-q+j,X-q+i]+=v[j,i]*np.array([1,.97,.92],np.float32)
    return I      # their night side darker than in make07: as a grey disc it looked like a fault
def sizes(c,w,h,fov=None):
    k=Cam.__new__(Cam);k.eye,k.R=c.eye,c.R;k.w,k.h=w,h;k.fov=c.fov;k.f=c.f*w/c.w;return k
class Solar:
    def __init__(s):
        c=M.camera(**M.SHOT);c0=Cam.__new__(Cam);c0.__dict__.update(c.__dict__);c0.eye=c.eye*RS_AU+SAT;z=dustlight(sizes(c0,480,201).rays().reshape(-1,3),c0.eye,NZ,260);s.kz=1/np.percentile(z,99.5)
        d=sizes(c,480,201).rays()@AX.T;E,G=M._dust(d,AX@c.eye,S0,72);s.kE,s.kG=1/np.percentile(E,99),1/np.percentile(G,99.5)
        p,H=asteroids();s.ap,s.aH,s.ar=p,H,np.linalg.norm(p,axis=1);q=p-SAT;mg=H+5*np.log10(s.ar*np.linalg.norm(q,axis=1));b=10**(-.4*(mg-20.5));b=2.2*(b/(1+b/4))**.55;s.near=b>np.sort(b)[-MIXS['points']]
    def saturn(s,c,ssn=4,line=0.):
        """everything that belongs to Saturn, and what it lets through. only the part of the picture where it stands. line (0…1): lift the light of the rings as they close to a line"""
        m=MIXS;e=(c.eye-SAT)/RS_AU;d=np.linalg.norm(e);k=sizes(c,c.w,c.h);k.eye=e;h,w=c.h,c.w;I=np.zeros((h,w,3),np.float32);T=np.ones((h,w),np.float32)
        if d<900:
            x,y,z=k.see(np.zeros((1,3)));r=2.5/math.sqrt(max(d*d-6.25,.1))*c.f*1.25+6 if d>5 else 9999;x0,x1=int(max(0,x[0]-r)),int(min(w,x[0]+r));y0,y1=int(max(0,y[0]-r)),int(min(h,y[0]+r))
            if d<12:x0,y0,x1,y1=0,0,w,h
            if x1>x0+2 and y1>y0+2:
                n=ssn if d<40 else min(8,int(ssn*d/40)+1);o=s.trace(k,x0,y0,x1-x0,y1-y0,n);I[y0:y1,x0:x1]=o['crescent']*m['crescent']*(1+1.5*line)+o['shine']*m['shine']+o['rings']*np.array([1.04,.985,.86],np.float32)*m['rings']*(1+3.2*line)+o['ringshine']*m['ringshine'];T[y0:y1,x0:x1]=o['through']
        # the two haze rings. seen ever more edge-on and against the Sun they would outshine everything: held at the brightness of the still
        g=ss(40.,8.,d) if d<40 else 0.
        if g>0:
            q=sizes(k,w,h);E,G=M._dust(q.rays()@AX.T,AX@e,S0,30);E*=s.kE;G*=s.kG;up=lambda a:cv2.resize((a/(1+(a/3.)**2)**.5).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);I+=(up(E)[...,None]*np.array([.50,.48,1.],np.float32)*.0055*m['E']+up(G)[...,None]*np.array([.62,.68,1.],np.float32)*.004*m['G'])*T[...,None]*g
            I+=moons(k,c.w/1920,T)*m['moons']*g
        return I,T
    def trace(s,k,x0,y0,w,h,n):
        r,U,L,t=s.rp if hasattr(s,'rp') else SA.ringprofile()
        if not hasattr(s,'rp'):
            s.rp=(r,U,L,t);U=U*np.clip(U.mean(1,keepdims=True)/.35,.02,3)**.45*np.exp(-np.clip(t-.9,0,3)*.42)[:,None];s.cu=(SA.cum(U),SA.cum(t),SA.cum(L));s.li=SA.light();s.ba=SA.bands();s.cl=SA.clouds()
        dr=r[1]-r[0];o=SA._trace(w,h,n,k.f,k.R@AX.T,AX@k.eye,S0,SA.POL,r[0]-dr/2,dr,len(r),*s.cu,*s.li,s.ba,np.array([1.,.86,.66,0.,1.,.86,.64]),k.w/2-x0,k.h/2-y0,.5*696340/(np.linalg.norm(SAT)*KM_AU),s.cl);return dict(zip(('crescent','shine','rings','ringshine','through'),o))
    def gold(s,c):
        """the dust and the small planets between the planets, and the planets themselves"""
        m=MIXS;h,w=c.h,c.w;r=np.linalg.norm(c.eye);k=w/1920;I=np.zeros((h,w,3),np.float32)
        if r<4000:
            # far away the cloud is only a few picture elements wide: look closely there
            x,y,_=c.see(np.zeros((1,3)));half=6.5/max(math.sqrt(max(r*r-42,1.)),1.)*c.f+4 if r>8 else 1e9
            if half>w*.4:q=sizes(c,480,201);z=dustlight(q.rays().reshape(-1,3),c.eye,NZ,140).reshape(201,480)*s.kz;z=np.exp(cv2.resize(np.log(np.maximum(z,1e-9)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC));Z=z**m['fall']/(1+z**m['fall']/m['top'])
            else:
                x0,y0=int(x[0]-half),int(y[0]-half);n=int(2*half)+2;u=min(6,max(1,int(240/n)));g=(np.arange(n*u)+.5)/u;X,Y=np.meshgrid(x0+g,y0+g);d=((X-c.w/2)/c.f)[...,None]*c.R[0]+((c.h/2-Y)/c.f)[...,None]*c.R[1]+c.R[2];d/=np.linalg.norm(d,axis=-1,keepdims=True)
                z=dustlight(d.reshape(-1,3),c.eye,NZ,140).reshape(n*u,n*u)*s.kz;z=z**m['fall']/(1+z**m['fall']/m['top']);z=cv2.resize(z.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA);Z=np.zeros((h,w),np.float32);a0,b0,a1,b1=max(0,x0),max(0,y0),min(w,x0+n),min(h,y0+n);Z[b0:b1,a0:a1]=z[b0-y0:b1-y0,a0-x0:a1-x0]
            I+=Z[...,None]*np.array([1,.745,.425],np.float32)*.020*m['zod']
            q=s.ap-c.eye;dist=np.linalg.norm(q,axis=1);dn=np.linalg.norm(s.ap-SAT,axis=1);b=10**(-.4*(s.aH+5*np.log10(s.ar*np.minimum(dist,dn+1.5))-20.5));b=2.2*(b/(1+b/4))**.55*np.minimum(1.,(dn+1.5)/dist)**2;x,y,z=c.see(q,far=True);ok=(z>0)&(x>-8)&(x<w+8)&(y>-8)&(y<h+8);so=np.where(s.near,.62,np.clip(m['fog']*.5*min(1.,20/r)**.5,.7,9));Q=np.zeros((h,w,3),np.float32);splat(Q,x[ok],y[ok],b[ok,None]*np.array([1,.8,.55]),so[ok]);I+=Q*.00022*m['ast']*k*k
        g=min(1.,30/r)**1.5
        if g>1e-4:
            P=np.zeros((h,w,3),np.float32)
            for n_,mag,col in(('venus',.2,[1,.95,.85]),('mercury',5.2,[1,.93,.85]),('earth',2.5,[.36,.62,1.]),('mars',5.0,[1,.55,.3]),('jupiter',.4,[1,.9,.75])):
                x,y,z=c.see((AUPOS[n_]-AUPOS['sun'])[None])
                if z[0]>0:b=.10*10**(-.4*.55*(mag-1.5))*g*.55;u=getattr(c,'boost',1.);b*=u;splat(P,x,y,np.array([col])*b*(m['earth'] if n_=='earth' else 1.3),.55*u**.34);splat(P,x,y,np.array([col])*b*.5,1.1*u**.34)
            I+=P*m['planets']
        return I
    def spark(s,c):
        """Saturn once it is too small to show a shape: a gold point, growing out of the tiny disc"""
        u=getattr(c,'boost',1.);P=np.zeros((c.h,c.w,3),np.float32);r=np.linalg.norm(c.eye);d=np.linalg.norm(c.eye-SAT)/RS_AU;x,y,z=c.see(SAT[None]);g=min(1.,30/r)**1.5
        if d<130 or g<1e-4 or z[0]<=0:return P
        f=ss(math.log(130),math.log(1100),math.log(d));splat(P,x,y,np.array([[1,.84,.58]])*.17*g*f*u*min(1.,(1100/d))**.25,.55*u**.34);splat(P,x,y,np.array([[1,.84,.58]])*.05*g*f*u,1.2*u**.34);return P
    def sun(s,c,shut=1.):
        """the Sun as a camera sees it at this distance. shut: 1 = the glare of still 07, 0 = only a point"""
        x,y,z=c.see(np.zeros((1,3)));k=c.w/1920;o=np.zeros((c.h,c.w),np.float32);yy,xx=np.mgrid[0:c.h,0:c.w];u=5;x0,y0=int(x[0])-8,int(y[0])-8
        def gl(rr):a=1/max(shut,.02);return shut**.5*60*np.clip(1.45-rr,0,1)+shut**.7*1.1/(1+(rr/2.6)**2)**1.55+shut*.014/(1+(rr/(20*max(shut,.15)**.5))**2)**1.35+shut*.0007/(1+(rr/(120*max(shut,.15)**.5))**2)**1.5
        o=gl(np.hypot(xx+.5-x[0],yy+.5-y[0])/k);g=(np.arange(16*u)+.5)/u;X,Y=np.meshgrid(x0+g,y0+g);q=cv2.resize(gl(np.hypot(X-x[0],Y-y[0])/k).astype(np.float32),(16,16),interpolation=cv2.INTER_AREA)
        if 0<=y0<c.h-16 and 0<=x0<c.w-16:o[y0:y0+16,x0:x0+16]=q
        return (o[...,None]*np.array([1,.93,.80])).astype(np.float32),(x[0],y[0])
