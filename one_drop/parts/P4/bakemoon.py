"""the ground of the Moon's far north for 98 to 109 s, as fine as the picture needs it, with its light baked in (the Sun does not move, so shadows stay where they are).
   real heights every 118 m (getlola.py) laid on a flat sheet over the ground we pass, 79 m a point near by (A) and 158 m further out (B); below that invented small craters, hummocks and blocks with the Moon's own statistics (pits.py)
   python3 bakemoon.py heights|craters|light|all   → data/parts/P4/A_*.npy, B_*.npy   (h: uint16, .3052 m a step from -10 km; s: slopes along x,y, int16 / 8192; v: how much of the Sun is up, 0..255; a: brightness of the soil against the colour map, 128 = same)"""
import os,sys,math,time,numpy as np
HERE='/home/user/lantern-engine/one_drop';C=HERE+'/data/parts/P4';sys.path[:0]=[HERE,HERE+'/scenes/earth']
os.environ.setdefault('NUMBA_CACHE_DIR',C+'/nb')
from numba import njit,prange
RM=1737.4
EZ=np.array([-0.0395613,-0.0895136,0.9951996])                                             # placeholder, replaced below: middle of the sheet (84.38 N, 113.83 W), x across the picture at 101 s, y ahead
_a,_o=np.radians([84.38259342747679,-113.82721885686736]);EZ=np.array([math.cos(_a)*math.cos(_o),math.cos(_a)*math.sin(_o),math.sin(_a)])
BOX=dict(A=(-257.952,352.086,-382.03,299.898),B=(-330.,900.,-890.,410.));PX=dict(A=.079,B=.158)      # A starts on a point of B
def axes_():
    import json;f=C+'/sheet.json'
    if not os.path.exists(f):
        os.environ.setdefault('FILM','final');import draw as D;p=D.pose(D.early(101.));r=D.MV.MF@p['R'][0];ex=r-(r@EZ)*EZ;ex/=np.linalg.norm(ex);s=D.MV.MF@D.unit(D.SP-D.MP);json.dump(dict(ex=list(ex),sun=list(s)),open(f,'w'))
    z=json.load(open(f));ex=np.array(z['ex']);return ex,np.cross(EZ,ex),np.array(z['sun'])
def size(n):b=BOX[n];q=PX[n];return round((b[3]-b[2])/q/2)*2,round((b[1]-b[0])/q/2)*2
def xy(n,r0,r1):
    """places of the points of rows r0..r1: directions (…,3)"""
    ex,ey,_=axes_();h,w=size(n);b=BOX[n];q=PX[n];X,Y=np.meshgrid(b[0]+(np.arange(w)+.5)*q,b[2]+(np.arange(r0,r1)+.5)*q);k=(X*X+Y*Y)/(4*RM*RM);d=(X/RM)[...,None]*ex+(Y/RM)[...,None]*ey+(1-k)[...,None]*EZ;return d/(1+k)[...,None]
@njit(parallel=True,cache=True,fastmath=True)
def cubic(H,D,w0):
    """real heights (km) at these directions, soft cubic between the points"""
    n,m=D.shape[:2];o=np.zeros((n,m),np.float32);h,w=H.shape;R=46080
    for i in prange(n):
        P=np.empty(4);Q=np.empty(4)
        for j in range(m):
            x,y,z=D[i,j];v=(math.acos(min(max(z,-1.),1.))/math.pi)*R-.5 if z<.9 else (math.atan2(math.sqrt(x*x+y*y),z)/math.pi)*R-.5;u=(math.atan2(y,x)/(2*math.pi)+.5)*w-.5;a=int(math.floor(v));b=int(math.floor(u));p=v-a;q=u-b
            for A_,t in((P,p),(Q,q)):A_[0]=((-.5*t+1)*t-.5)*t;A_[1]=(1.5*t-2.5)*t*t+1;A_[2]=((-1.5*t+2)*t+.5)*t;A_[3]=(.5*t-.5)*t*t      # Catmull-Rom: keeps what was measured
            s=0.
            for k in range(4):
                r=a-1+k;sh=0
                if r<0:r=-1-r;sh=w//2
                if r>=h:r=h-1
                for l in range(4):s+=P[k]*Q[l]*H[r,(b-1+l+sh)%w]
            o[i,j]=s*.0005
    return o
def enc(h):return np.clip((h+10.)/.0003052+.5,0,65535).astype(np.uint16)
def heights(n):
    H=np.load(C+'/lola_d.npy',mmap_mode='r');h,w=size(n);O=np.lib.format.open_memmap(C+f'/{n}_h.npy','w+',np.uint16,(h,w))
    for r in range(0,h,512):O[r:r+512]=enc(cubic(H,xy(n,r,min(h,r+512)),0))
    O.flush();print(n,O.shape,'heights',O.min()*.0003052-10,O.max()*.0003052-10)
# ---------------------------------------------------------------- the invented small things
def coarse(n,h):
    """at a tenth of the size: how steep, how rough (0 plains … 1 rugged) the ground is, and how dark the soil"""
    g=cv2.resize(h,(h.shape[1]//8,h.shape[0]//8),interpolation=cv2.INTER_AREA);q=PX[n]*8;gy,gx=np.gradient(g,q);sl=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),.4/q);b=lambda a,k:cv2.GaussianBlur(a,(0,0),k/q);r=np.sqrt(b((g-b(g,2.))**2,4.));ro=ss(.03,.16,r)
    K=np.load(HERE+'/data/earthscene/moon_col.npy',mmap_mode='r');d=np.concatenate([xy(n,a,a+1)[:,4::8] for a in range(4,h.shape[0]//8*8,8)])[:, :g.shape[1]];la=np.arccos(np.clip(d[...,2],-1,1))/np.pi*K.shape[0];lo=(np.arctan2(d[...,1],d[...,0])/(2*np.pi)+.5)*K.shape[1];c=K[np.clip(la.astype(int),0,K.shape[0]-1),lo.astype(int)%K.shape[1],1].astype(np.float32)
    dark=1-ss(150.,195.,b(c,3.));return sl,ro,dark,np.degrees(np.pi/2-la/K.shape[0]*np.pi)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def craters(n):
    """real heights + invented small ones → <n>_f.npy (float32 km), <n>_a.npy (brightness, float16)"""
    import pits as M;h=np.load(C+f'/{n}_h.npy').astype(np.float32)*np.float32(.0003052)-10;q=PX[n];b=BOX[n];S=h.shape;a=np.zeros(S,np.float32);sl,ro,dark,lat=coarse(n,h);up=lambda x:cv2.resize(x.astype(np.float32),S[::-1],interpolation=cv2.INTER_LINEAR);at=lambda m,x,y:m[np.clip(((y-b[2])/q/8).astype(int),0,m.shape[0]-1),np.clip(((x-b[0])/q/8).astype(int),0,m.shape[1]-1)]
    m=1e-3*(.13+1.12*up(ro))                                                                 # hummocks: rounded, everywhere, less on the plains
    for cell,amp,seed in(((.17,.75,11),(.31,1.35,12),(.56,1.9,13)) if n=='A' else ((.32,1.35,22),(.56,1.9,23))):h+=M.noise(S,cell/q,seed)*m*amp
    if n=='A':
        p=ss(.9,2.,M.noise(S,2.2/q,31)+1.3*up(ss(.2,.45,sl)));h+=M.noise(S,1.25,32)*p*(.0003+.0016*up(ro));a+=p*.04*up(ro)      # blocky patches, mostly on steep ground
    k=M.noise(S,1.3/q,41);h+=np.exp(-(k/.13)**2)*ss(.2,1.6,M.noise(S,6./q,42))*.0045*(.4+.6*up(1-ro))      # low narrow ridges
    del k,m
    sets=[M.population(BOX['B'],.32,.80,1)]+([M.population(BOX['A'],.16,.32,2)] if n=='A' else [M.population(BOX['B'],.22,.32,3)]);tot=0
    for i,(x,y,D,u,v) in enumerate(sets):
        A=BOX['A'];keep=(x>b[0]-1)&(x<b[1]+1)&(y>b[2]-1)&(y<b[3]+1)&((i==0) | (n=='A') | ~((x>A[0])&(x<A[1])&(y>A[2])&(y<A[3])))
        x,y,D,u,v=[t[keep] for t in(x,y,D,u,v)];pr=(1-ss(.40,.80,D))*(1-.75*ss(.25,.5,at(sl,x,y)))*(1-.55*(1-at(ro,x,y))*(.35+.65*at(dark,x,y)));k=u<pr;x,y,D,v=x[k],y[k],D[k],v[k];age=v**.5;dep=.2*D*(1-.93*age);soft=ss(.12,.65,age);fresh=.30*(1-ss(.0,.06,v));tot+=len(x)
        o=np.argsort(-age);M.stamp(h,a,(x[o]-b[0])/q-.5,(y[o]-b[2])/q-.5,D[o]/2/q,dep[o],soft[o],fresh[o],q,3.);print(n,'craters',len(x),'mean depth to width',round(float((dep/D).mean()),3),flush=True)
    g=cv2.GaussianBlur(h,(0,0),.12/q);gy,gx=np.gradient(g,q);t=np.hypot(gx,gy);del g,gx,gy;a+=(.26*ss(.22,.62,t)-.02)*ss(66,71,up(lat));a+=.030*M.noise(S,.9/q,51)+.022*M.noise(S,.25/q,52)      # steep ground is fresher and brighter (south of 70 N the colour map shows that itself)
    np.save(C+f'/{n}_f.npy',h);np.save(C+f'/{n}_a.npy',a.astype(np.float16))
# ---------------------------------------------------------------- the light
@njit(cache=True,fastmath=True,inline='always')
def bil(H,u,v):
    a=int(v);b=int(u);p=v-a;q=u-b;return (H[a,b]*(1-q)+H[a,b+1]*q)*(1-p)+(H[a+1,b]*(1-q)+H[a+1,b+1]*q)*p
@njit(cache=True,fastmath=True)
def over(x,y,z,A,ba,qa,B,bb,qb,G,ex,ey,ez,lev):
    """height of a point above the ground; which sheet it was read from sets the pace. sheet axes"""
    r=math.sqrt(x*x+y*y+z*z);k=2*RM/(r+z);X=x*k;Y=y*k
    if lev==0:
        u=(X-ba[0])/qa-.5;v=(Y-ba[2])/qa-.5
        if u>=0 and v>=0 and u<A.shape[1]-1.01 and v<A.shape[0]-1.01:return r-RM-bil(A,u,v),qa
    if lev<=1:
        u=(X-bb[0])/qb-.5;v=(Y-bb[2])/qb-.5
        if u>=0 and v>=0 and u<B.shape[1]-1.01 and v<B.shape[0]-1.01:return r-RM-bil(B,u,v),qb
    return r-RM-MO.hgt(G,x*ex[0]+y*ey[0]+z*ez[0],x*ex[1]+y*ey[1]+z*ez[1],x*ex[2]+y*ey[2]+z*ez[2]),.474
@njit(parallel=True,cache=True,fastmath=True)
def shade(h0,r0,r1,box,q,A,ba,qa,B,bb,qb,G,ex,ey,ez,s,lev0,al,top):
    """rows r0..r1 of a sheet: slopes and sunlight (share of the Sun that is up x how squarely it falls x brightness of the soil)"""
    H,W=h0.shape;O=np.zeros((r1-r0,W,3),np.uint16);pen=.00465
    for i in prange(r0,r1):
        for j in range(W):
            X=box[0]+(j+.5)*q;Y=box[2]+(i+.5)*q;k=(X*X+Y*Y)/(4*RM*RM);ux=X/RM/(1+k);uy=Y/RM/(1+k);uz=(1-k)/(1+k);a=X/(2*RM);b=Y/(2*RM);j0=max(j-1,0);j1=min(j+1,W-1);i0=max(i-1,0);i1=min(i+1,H-1)
            gx=(h0[i,j1]-h0[i,j0])/((j1-j0)*q)*(1+k);gy=(h0[i1,j]-h0[i0,j])/((i1-i0)*q)*(1+k)
            nx=ux-(1-ux*a)*gx+ux*b*gy;ny=uy+uy*a*gx-(1-uy*b)*gy;nz=uz+(1+uz)*(a*gx+b*gy);m=(nx*s[0]+ny*s[1]+nz*s[2])/math.sqrt(nx*nx+ny*ny+nz*nz);f=0.
            if m>0:
                r=RM+h0[i,j]+.004;x=ux*r;y=uy*r;z=uz*r;t=q*.8;mn=1e9;lev=lev0;f=1.
                for _ in range(3000):
                    px=x+s[0]*t;py=y+s[1]*t;pz=z+s[2]*t
                    if t>22 and lev==0:lev=1
                    if t>85 and lev==1:lev=2
                    rr=math.sqrt(px*px+py*py+pz*pz)
                    if rr>RM+top and (px*s[0]+py*s[1]+pz*s[2])>0:break
                    if rr>RM+top or rr<RM-9.5:
                        if rr<RM-9.5:f=0.;break
                        t+=2.;continue
                    g,c=over(px,py,pz,A,ba,qa,B,bb,qb,G,ex,ey,ez,lev);mn=min(mn,g/t)
                    if mn<-pen:f=0.;break
                    t+=max(c*.6,abs(g)*.55)
                    if t>1500:break
                if f>0:f=min(max((mn/pen+1)*.5,0.),1.);f=f*f*(3-2*f)
            O[i-r0,j,0]=int(min(max(gx*8192+32768.5,0.),65535.));O[i-r0,j,1]=int(min(max(gy*8192+32768.5,0.),65535.));O[i-r0,j,2]=int(min(max(m,0.)*f*max(1+al[i,j],.4)*40000+.5,65535.))
    return O
def light(n,mins=8.):
    """→ <n>_s.npy. carries on where it stopped"""
    t0=time.time();ex,ey,s=axes_();S=np.array([s@ex,s@ey,s@EZ]);A=np.load(C+'/A_f.npy');B=np.load(C+'/B_f.npy');G=np.load(HERE+'/data/earthscene/moon_h.npy',mmap_mode='r');h=A if n=='A' else B;al=np.load(C+f'/{n}_a.npy').astype(np.float32);p=C+f'/{n}_s.npy';d=C+f'/{n}_s.done';D=set(json.load(open(d))) if os.path.exists(d) else set()
    if not D:np.lib.format.open_memmap(p,'w+',np.uint16,h.shape+(3,)).flush()
    O=np.lib.format.open_memmap(p,'r+');ba=np.array(BOX['A']);bb=np.array(BOX['B'])
    for r in range(0,h.shape[0],256):
        if r in D:continue
        if time.time()-t0>mins*60:O.flush();json.dump(sorted(D),open(d,'w'));return False
        r1=min(r+256,h.shape[0]);O[r:r1]=shade(h,r,r1,np.array(BOX[n]),PX[n],A,ba,PX['A'],B,bb,PX['B'],G,ex,ey,EZ,S,0 if n=='A' else 1,al,6.4);D.add(r)
        if r%1024==0:print(n,r,round(time.time()-t0),'s',flush=True)
    O.flush();json.dump(sorted(D),open(d,'w'));return True
def merge():
    """where A lies, B (heights too, before its light is worked out) is the mean of A: one ground, two finenesses"""
    A=np.load(C+'/A_f.npy',mmap_mode='r');B=np.lib.format.open_memmap(C+'/B_f.npy','r+');Aa=np.load(C+'/A_a.npy',mmap_mode='r');Ba=np.lib.format.open_memmap(C+'/B_a.npy','r+');i=round((BOX['A'][2]-BOX['B'][2])/PX['B']);j=round((BOX['A'][0]-BOX['B'][0])/PX['B']);h,w=size('A');off=((BOX['A'][2]-BOX['B'][2])/PX['B']-i,(BOX['A'][0]-BOX['B'][0])/PX['B']-j);print('offset',off)
    hw=(h//2,w//2);ry=cv2.resize(np.array(A),hw[::-1],interpolation=cv2.INTER_AREA);ra=cv2.resize(np.array(Aa,np.float32),hw[::-1],interpolation=cv2.INTER_AREA);X=np.minimum(np.arange(hw[1]),np.arange(hw[1])[::-1]);Y=np.minimum(np.arange(hw[0]),np.arange(hw[0])[::-1]);k=np.clip(np.minimum(X[None],Y[:,None])/24.,0,1).astype(np.float32);b=B[i:i+hw[0],j:j+hw[1]];B[i:i+hw[0],j:j+hw[1]]=b*(1-k)+ry*k;b=Ba[i:i+hw[0],j:j+hw[1]].astype(np.float32);Ba[i:i+hw[0],j:j+hw[1]]=b*(1-k)+ra*k
def pack():
    """heights 16 bit, coarser copies of the light, the colours on the same sheet; then the big working files may go"""
    for n in 'AB':
        f=np.load(C+f'/{n}_f.npy',mmap_mode='r');O=np.lib.format.open_memmap(C+f'/{n}_h.npy','w+',np.uint16,f.shape)
        for r in range(0,len(f),512):O[r:r+512]=enc(f[r:r+512])
        O.flush()
    f=np.load(C+'/B_f.npy',mmap_mode='r');h,w=f.shape;k=16;t=np.zeros((h//k+1,w//k+1),np.float32)-10
    for i in range(t.shape[0]):
        a=np.array(f[i*k:i*k+k])
        if len(a):a=np.pad(a,((0,k-len(a)),(0,(k-w%k)%k+k)),'edge')[:,:t.shape[1]*k];t[i]=a.reshape(k,-1,k).max((0,2))
    np.save(C+'/B_top.npy',cv2.dilate(t,np.ones((3,3)))+.012)
    s=np.load(C+'/B_s.npy',mmap_mode='r')
    for nm in 'CD':
        o=np.empty((s.shape[0]//2,s.shape[1]//2,3),np.uint16)
        for r in range(0,len(o),256):b=np.array(s[2*r:2*r+512],np.float32)[:len(o[r:r+256])*2,:o.shape[1]*2];o[r:r+256]=b.reshape(b.shape[0]//2,2,o.shape[1],2,3).mean((1,3)).round()
        np.save(C+f'/{nm}_s.npy',o);s=o
def colour():
    """the colour map on the sheet, 316 m a point, linear light 16 bit; streaks at the pole smoothed (there the map is only a coarse one)"""
    K=np.load(HERE+'/data/earthscene/moon_col.npy',mmap_mode='r');h,w=size('B');h//=2;w//=2;b=BOX['B'];q=PX['B']*2;ex,ey,_=axes_();X,Y=np.meshgrid(b[0]+(np.arange(w)+.5)*q,b[2]+(np.arange(h)+.5)*q);k=(X*X+Y*Y)/(4*RM*RM);d=((X/RM)[...,None]*ex+(Y/RM)[...,None]*ey+(1-k)[...,None]*EZ)/(1+k)[...,None];d=d.astype(np.float32)
    u=((np.arctan2(d[...,1],d[...,0])/(2*np.pi)+.5)*K.shape[1]-.5)%K.shape[1];v=np.arctan2(np.hypot(d[...,0],d[...,1]),d[...,2])/np.pi*K.shape[0]-.5;a=np.floor(v).astype(int);p=(v-a)[...,None];i=np.floor(u).astype(int);t=(u-i)[...,None];R=lambda y,x:K[np.clip(y,0,K.shape[0]-1),x%K.shape[1]].astype(np.float32)
    c=(R(a,i)*(1-t)+R(a,i+1)*t)*(1-p)+(R(a+1,i)*(1-t)+R(a+1,i+1)*t)*p;c/=255;c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32);la=np.degrees(np.arcsin(np.clip(d[...,2],-1,1)));w_=ss(76,84,la)[...,None];c=c*(1-w_)+cv2.GaussianBlur(c,(0,0),6./q)*w_;np.save(C+'/sheet_col.npy',(c*65535).astype(np.uint16));print('colour',c.mean((0,1)))
import moonfast as MO,json,cv2
if __name__=='__main__':
    t=time.time();nx=int(os.environ.get('HEAVY_CORES',1));cv2.setNumThreads(nx)
    for q in sys.argv[1:]:
        if q=='heights':[heights(n) for n in 'AB']
        if q=='craters':[craters(n) for n in 'AB'];merge()
        if q=='lightA' and not light('A'):sys.exit(3)
        if q=='lightB' and not light('B'):sys.exit(3)
        if q=='pack':pack();colour()
    print(round(time.time()-t),'s',round(__import__('resource').getrusage(0).ru_maxrss/1e6,2),'GB')
