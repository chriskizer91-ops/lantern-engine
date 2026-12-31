"""P6: the picture at time T.   python3 picture.py small A B STEP name    strips to look at ;  python3 picture.py go [A B]   the frames (through heavy.py, carries on where it stopped)"""
import os,sys,math,time,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[p for p in(HERE,ONE,ONE+'/scenes/galaxies') if p not in sys.path]
import film as FM,path;from film import ss;from path import cam,GAL,SUN,HOME0,P31;from sky import *;from disc import Disc;import stream as ST
from kit import Cam;from behind import _gal,lumcol;HERE=os.path.dirname(os.path.abspath(__file__))
SH=.5/24                                                                    # the shutter is open for half a frame
def inframe(c,A,O,w=None):
    """the same camera in the axes A (rows) with the zero point O; w: another picture width"""
    k=Cam.__new__(Cam);k.eye=A@(c.eye-O);k.R=c.R@A.T;s=1 if w is None else w/c.w;k.w,k.h,k.fov,k.f=round(c.w*s),round(c.h*s),c.fov,c.f*s;return k
def exposed(I,H):
    """mean of a picture moved by several homographies"""
    return sum(cv2.warpPerspective(I,h,(I.shape[1],I.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for h in H)/len(H)
def plane(c,s=1.):
    """places in the disc (x,y,1) → pixels (homogeneous)"""
    f=c.f*s;K=np.array([[f,0,c.w*s/2-.5],[0,-f,c.h*s/2-.5],[0,0,1]]);M=np.stack([c.R[:,0],c.R[:,1],-c.R@c.eye],1);return K@M
class Big:
    """a galaxy: drawn fresh while large, from a ready picture when small"""
    def __init__(s,name,A,O,radius,turn):
        s.d=Disc(name);s.A,s.O,s.rad,s.name=A,O,radius,name;s.veils={};s.turn=turn;s.ready=None;s.C=s.d.C*s.d.Q[:,None]
        if name=='m31':k=(s.d.P[:,0]<-20.2)&(s.d.P[:,1]<-4);s.C[k]*=.3           # one lone star cloud off the far end, outside the frame of still 10: it looked like a crumb
    def dust(s,T):
        """how much each star is dimmed: worked out every second or two along the road, in between blended"""
        g=s.turn;i=int(np.clip(np.searchsorted(g,T)-1,0,len(g)-2));k=float(np.clip((T-g[i])/(g[i+1]-g[i]),0,1))
        for t in(g[i],g[i+1]):
            if t not in s.veils:s.veils[t]=np.exp(-np.outer(s.d.veil(inframe(cam(t),s.A,s.O).eye),[s.d.q[8],1,s.d.q[9]])).astype(np.float32)
        for t in list(s.veils):
            if t not in(g[i],g[i+1]):del s.veils[t]
        return s.veils[g[i]]*(1-k)+s.veils[g[i+1]]*k
    def stars(s,I,c,T,q=1.):
        k=inframe(c,s.A,s.O);x,y,z=see3(k,s.d.P);ok=np.where((z>.3)&(x>-40)&(x<c.w+40)&(y>-40)&(y<c.h+40))[0]
        if not len(ok):return I
        D=s.dust(T)[ok];col=s.C[ok]*D*(q*(c.f/z[ok])**2)[:,None].astype(np.float32);mv=None
        if T is not None:
            a,b=[inframe(cam(t,c.w,c.h),s.A,s.O) for t in(T-SH/2,T+SH/2)];xa,ya,_=see3(a,s.d.P[ok]);xb,yb,_=see3(b,s.d.P[ok]);mv=np.nan_to_num(np.stack([xb-xa,yb-ya],1)).clip(-120,120)
        return dots(I,x[ok],y[ok],np.hypot(.60,s.d.Z[ok]/z[ok]*c.f*.5),col,mv)
    def fresh(s,I,c,T,n=0,half=2):
        """the whole galaxy at the camera. diffuse light at 1/half size"""
        k=inframe(c,s.A,s.O,c.w//half);z=np.linalg.norm(k.eye);px=z/k.f;lod=1
        while lod<8 and s.d.px*lod*2<px*.75:lod*=2
        O,A=s.d.light(k,1,seed=n+1,k=lod);H0=np.linalg.inv(plane(k));mv=[plane(inframe(cam(T+SH*(j/3-.5),c.w,c.h),s.A,s.O,c.w//half)) for j in(0,1,2,3)] if T is not None else []
        if mv:
            r=np.array([[0,0,1],[s.rad*.6,0,1],[0,s.rad*.6,1],[-s.rad*.6,0,1],[0,-s.rad*.6,1]],float).T;p=lambda M:(lambda q:q[:2]/q[2])(M@r)
            if np.nanmax(np.abs(p(mv[0])-p(mv[-1])))>1.2:h=[np.linalg.inv(m@H0) for m in mv];O,A=exposed(O,h),exposed(A,h)
        up=lambda a:cv2.resize(a,(c.w,c.h),interpolation=cv2.INTER_CUBIC);I*=np.clip(up(A),0,1);I+=np.maximum(up(O),0);s.A3=A;return s.stars(I,c,T)
    def get_ready(s,T,size=700):
        """a picture of the galaxy as seen at T, about `size` pixels wide, for all later moments"""
        f=KEEP+f'ready_{s.name}.npz'
        c=cam(T);k=inframe(c,s.A,s.O);z=np.linalg.norm(k.eye);kk=Cam.__new__(Cam);kk.eye=k.eye;d=-k.eye/z;y=k.R[1]-k.R[1]@d*d;y/=np.linalg.norm(y);kk.R=np.stack([np.cross(d,y)*np.sign(np.cross(d,y)@k.R[0]),y,d]);kk.w,kk.h=size,size;kk.f=size*.5*z/(s.rad*1.12);kk.fov=0
        if not os.path.exists(f):
            O,A=s.d.light(kk,2,k=1);I=np.ascontiguousarray(O.astype(np.float32));x,y_,zz=see(kk,s.d.P);v=np.exp(-np.outer(s.d.veil(kk.eye),[s.d.q[8],1,s.d.q[9]]));dots(I,x,y_,np.hypot(.60,s.d.Z/zz*kk.f*.5),s.C*v*((kk.f/zz)**2)[:,None]);np.savez(f+f'.{os.getpid()}.npz',I=I.astype(np.float32),A=A.astype(np.float32),M=plane(kk));os.replace(f+f'.{os.getpid()}.npz',f)
        q=np.load(f);L=[(q['I'],q['A'])]
        while L[-1][0].shape[0]>10:L.append(tuple(cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for a in L[-1]))
        s.ready=(L,q['M'])
    def small(s,I,c,w=1.):
        L,M=s.ready;k=inframe(c,s.A,s.O);r=np.array([[0,0,1],[8,0,1],[0,8,1]],float).T;p=lambda M:(lambda q:(q[:2]/q[2]).T)(M@r);x,y,z=see(k,np.zeros((1,3)));R=s.rad/z[0]*c.f*1.1
        if z[0]<=0 or not(-R<x[0]<c.w+R and -R<y[0]<c.h+R):return I
        l=0
        while l<len(L)-1 and L[l+1][0].shape[0]>=2.2*R:l+=1
        P,A=L[l];g=P.shape[0]/L[0][0].shape[0];x0,y0=int(x[0]-R)-4,int(y[0]-R)-4;n=int(2*R)+8;src=(p(M)+.5)*g-.5;dst=p(plane(k))-[x0,y0];H=cv2.getAffineTransform(src.astype(np.float32),dst.astype(np.float32));sc=2*R/P.shape[0]
        if sc<.8:sg=.42*math.sqrt(max(1/sc**2-1,.01));P,A=[cv2.GaussianBlur(a,(0,0),sg) for a in(P,A)]
        q=cv2.warpAffine(P,H,(n,n),flags=cv2.INTER_LINEAR);a=1-cv2.warpAffine(1-A,H,(n,n),flags=cv2.INTER_LINEAR);paste(I,q*np.float32(w),x0,y0,a);return I

GMW=[161.4,163.5,165.5,167.5,169,170.2,171.2,172.2,173.5,176];GAN=[173.5,174.5,175.2,175.8,176.5,177.3,178.2,179.2,180.2,181.2,182.2,183.4,186]      # when the dust in front of every star is worked out again
TMW,TAN=172.3,184.3                                                         # from here on a ready picture is enough
class Film6:
    def __init__(s):
        s.sky=Sky();s.mw=Big('mw',GAL,HOME0,16.,GMW);s.an=Big('m31',AND,P31,21.5,GAN);s.h9=halo_points(HOME0,3000);s.h10=halo_points(P31,9000,rmax=100.);s.co=companion_points();s.t=None
    def lone(s,I,c,P,col,w=1.,near=2.):
        """single stars far out"""
        x,y,z=see(c,P);ok=(z>near)&(x>-5)&(x<c.w+5)&(y>-5)&(y<c.h+5);return dots(I,x[ok],y[ok],.60,col[ok]*np.float32(w)*((c.f/z[ok])**2)[:,None]) if ok.any() and w>0 else I
    def two(s,T,n=0,half=2,w=1920):
        """light of everything up to the two great galaxies, in the units of scenes/galaxies"""
        c=cam(T,w,round(w*804/1920));I=np.zeros((c.h,c.w,3),np.float32);s.sky.far(I,c,T,1-float(ss(189.3,192.,T)),1-float(ss(186.5,190.3,T)))
        if T>192.5:return I
        s.sky.clouds(I,c,T,1-float(ss(186.,188.,T)))
        s.lone(I,c,*s.h9,1-float(ss(168,176,T)))
        if T<TMW:s.mw.fresh(I,c,T,n,half)
        else:
            if s.mw.ready is None:s.mw.get_ready(174.)
            s.mw.small(I,c)
        if T>173.4:
            s.lone(I,c,*s.h10,float(ss(174.,176.,T)))
            if T<TAN:s.an.fresh(I,c,T,n,half)
            else:
                if s.an.ready is None:s.an.get_ready(185.)
                s.an.small(I,c)
            for o in s.co:s.companion(I,c,o,T)
        return I
    def companion(s,I,c,o,T):
        """M32 and NGC 205. what is behind Andromeda's disc is dimmed by the measured dust, as in still 10"""
        e,q=to_and(c.eye),to_and(o['P']);t=e[2]/(e[2]-q[2]);f=e+(q-e)*t;hid=0<t<1 and math.hypot(f[0],f[1])<24.;w=np.array([.33,.21,.13]) if hid else np.ones(3);x,y,z=see(c,o['P'][None])
        if z[0]<3 or not(-400<x[0]<c.w+400 and -400<y[0]<c.h+400):return
        a=c.R@o['ax'];ang=math.atan2(-a[1],a[0]);J=np.zeros(I.shape);_gal(J,x,y,lumcol(kelvin(o['T']))*(o['L']*(c.f/z[0])**2)*w,np.array([o['re']/z[0]*c.f]),np.array([o['ba']]),np.array([ang]),np.array([o['k']]));I+=J.astype(np.float32);s.lone(I,c,o['X'],o['c']*np.float32(w),near=1.)
    def light(s,T,n=0,half=2,w=1920):
        """all light, as still 11 has it (exposure 0)"""
        ev=3.4-.2*float(ss(165.,178.,T));I=s.two(T,n,half,w)*np.float32(2**ev)
        if T>183.5:
            if s.t is None:s.t=(ST.Stream(),ST.River())
            S,R=s.t;v=float(ss(188.,193.2,T));small=lambda J:J if w==1920 else cv2.resize(J,(w,I.shape[0]),interpolation=cv2.INTER_AREA)
            if T>187.:I+=small(ST.toe(R.light(T,float(ss(187.,190.4,T)),float(ss(188.6,191.4,T))))*(1-v+v*R.dim))
            I=ST.over(I,small(S.light(T)),float(ss(191.5,193.3,T)))
        return I
    def finish(s,I,T):
        """light → the frame, 960 wide"""
        u=float(ss(183.,190.,T));o=FM.look(I,contrast=1.22+(1.16-1.22)*u,colour=1.18+.02*u,bloom=.06+.01*u,frame=int(T*24));return o if o.shape[1]<=960 else cv2.resize(o,(960,402),interpolation=cv2.INTER_AREA)
    def picture(s,T,n=0,half=2,w=1920):return s.finish(s.light(T,n,half,w),T)
if __name__=='__main__':
    if sys.argv[1]=='test':
        P='/tmp/claude-0/s/325160146313/scratchpad/P6/';os.makedirs(P,exist_ok=True);F=Film6()
        for T,n in((162.1,'09_milky_way'),(180.,'10_local_group')) if len(sys.argv)<3 else [((162.1,'09_milky_way'),(180.,'10_local_group'))[int(sys.argv[2])]]:
            t=time.time();c=time.process_time();I=F.light(T);print(T,'light',round(time.time()-t,1),'cpu',round(time.process_time()-c,1));o=F.finish(I,T)[...,::-1];t1=time.process_time();print('all',round(time.time()-t,1),'cpu',round(time.process_time()-c,1));q=FM.still(n);print('mean ours',o.reshape(-1,3).mean(0).round(2),'still',q.reshape(-1,3).mean(0).round(2),'difference',np.abs(o.astype(float)-q).mean().round(2),'blurred',np.abs(cv2.GaussianBlur(o.astype(np.float32),(0,0),3)-cv2.GaussianBlur(q.astype(np.float32),(0,0),3)).mean().round(2));cv2.imwrite(P+n+'.png',np.vstack([o,q]))
        import resource;print('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
    if sys.argv[1]=='small':
        P='/tmp/claude-0/s/325160146313/scratchpad/P6/';A,B,st=[float(v) for v in sys.argv[2:5]];F=Film6();O=[];c=time.process_time()
        for T in np.arange(A,B+1e-6,st):o=F.picture(T,int(T*24),2,960);o=cv2.resize(o,(480,201),interpolation=cv2.INTER_AREA);cv2.putText(o,f'{T:.2f}',(5,15),0,.45,(255,255,255),1);O.append(o[...,::-1])
        while len(O)%4:O.append(O[0]*0)
        cv2.imwrite(P+sys.argv[5]+'.jpg',np.vstack([np.hstack(O[i:i+4]) for i in range(0,len(O),4)]),[1,92]);print('cpu',round(time.process_time()-c,1),'for',len(O))
    if sys.argv[1]=='full':
        P='/tmp/claude-0/s/325160146313/scratchpad/P6/';F=Film6();O=[]
        for v in sys.argv[3:]:c=time.process_time();O.append(F.picture(float(v),int(float(v)*24))[...,::-1]);print(v,'cpu',round(time.process_time()-c,1))
        cv2.imwrite(P+sys.argv[2]+'.png',np.vstack(O))
    if sys.argv[1]=='go':                                                   # go A B i/k minutes=9 : the frames between A and B seconds, share i of k, first every fourth, then the rest. what is there is kept
        a=[q for q in sys.argv[2:] if '=' not in q];m=float(dict(q.split('=') for q in sys.argv[2:] if '=' in q).get('minutes',9));A,B=(float(a[0]),float(a[1])) if len(a)>1 else (0,999);i,k=[int(q) for q in a[2].split('/')] if len(a)>2 else (0,1);t0=time.time();L=[n for n in FM.span('P6') if A<=n/24<=B];L=[n for s in((0,),(2,),(1,3)) for n in L if n%4 in s];L=[n for j,n in enumerate(L) if j%k==i];F=Film6();d=0
        for n in L:
            if FM.have('P6',n):continue
            if time.time()-t0>m*60:break
            FM.save('P6',n,F.picture(n/24,n));d+=1
        print('drew',d,'left',sum(not FM.have('P6',n) for n in FM.span('P6')),'cpu',round(time.process_time()),'s wall',round(time.time()-t0),flush=True);import resource;print('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
    if sys.argv[1]=='again':                                                # again A B LIST : draws frames anew that are older than this program, one after another; the old ones stay until then
        a=sys.argv;m=float(dict(q.split('=') for q in a if '=' in q).get('minutes',9.5));t0=time.time();new=max(os.path.getmtime(HERE+'/'+f) for f in('picture.py','sky.py','stream.py','path.py','disc.py','paint.c'));L=[n for n in FM.span('P6') if float(a[2])<=n/24<float(a[3])];F=Film6();d=0
        for n in L:
            if FM.have('P6',n) and os.path.getmtime(FM.path('P6',n))>new:continue
            if time.time()-t0>m*60:break
            FM.save('P6',n,F.picture(n/24,n));d+=1
        print('drew',d,'of',len(L),'cpu',round(time.process_time()),'wall',round(time.time()-t0),flush=True)
