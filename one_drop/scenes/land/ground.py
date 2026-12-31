"""The ground in one simple frame, and the grids cut from the real maps.
   Origin: 35.680 N 83.395 W at sea level, flat plane touching the Earth there. This is the film's OLD flower spot, and it stays
   the zero point for good: every map in data/land was cut round it. The flower itself has moved 640 m, see FLOWER.
   +x = away from the Sun (azimuth 248.24), +y = azimuth 158.24 (south-south-east), +z = up. Metres.
   So the Sun shines along rows, from the left, and a shadow is a running maximum along x.
   The Earth's roundness is a drop of d*d/(2R) taken off the heights (R = 7/6 of the true radius: air bends light a little)."""
import os,sys,json,math,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));D=ROOT+'/data/land/';sys.path.insert(0,ROOT)
LAT,LON,SAZ,SAL=35.680,-83.395,68.24,8.44      # fixed numbers, on purpose: not from facts.json, or new maps would not fit the old ones
F=json.load(open(ROOT+'/facts.json'));assert abs(F['bodies']['sun']['az']-SAZ)<.05 and abs(F['bodies']['sun']['alt']-SAL)<.05,'the moment of the film has changed: rebuild everything'
R=6371000*7/6;_a=math.radians(SAZ+180);AX=np.array([math.sin(_a),math.cos(_a)]);AY=np.array([-AX[1],AX[0]])   # (east, north) of +x and +y
assert abs((math.degrees(math.atan2(AY[0],AY[1]))-(SAZ+90))%360)<1e-6
SUN=np.array([-math.cos(math.radians(SAL)),0,math.sin(math.radians(SAL))])            # towards the Sun, in (x,y,z)
A,E2=6378137.,.00669438002290
def ecef(la,lo,h):
    s,c=np.sin(la),np.cos(la);n=A/np.sqrt(1-E2*s*s);return np.stack([(n+h)*c*np.cos(lo),(n+h)*c*np.sin(lo),(n*(1-E2)+h)*s],-1)
_la,_lo=math.radians(LAT),math.radians(LON);_O=ecef(_la,_lo,0.);_E=np.array([-math.sin(_lo),math.cos(_lo),0]);_N=np.array([-math.sin(_la)*math.cos(_lo),-math.sin(_la)*math.sin(_lo),math.cos(_la)]);_U=np.cross(_E,_N)
def to_ll(x,y):
    """our x,y → latitude, longitude in degrees"""
    x,y=np.asarray(x,float),np.asarray(y,float);e=x*AX[0]+y*AY[0];n=x*AX[1]+y*AY[1];d2=e*e+n*n;P=_O+e[...,None]*_E+n[...,None]*_N-(d2/(2*6371000))[...,None]*_U
    p=np.hypot(P[...,0],P[...,1]);b=A*math.sqrt(1-E2);t=np.arctan2(P[...,2]*A,p*b);ep=E2/(1-E2);la=np.arctan2(P[...,2]+ep*b*np.sin(t)**3,p-E2*A*np.cos(t)**3);return np.degrees(la),np.degrees(np.arctan2(P[...,1],P[...,0]))
def to_xy(lat,lon):
    q=(ecef(np.radians(np.asarray(lat,float)),np.radians(np.asarray(lon,float)),0.)-_O);e,n=q@_E,q@_N;return e*AX[0]+n*AX[1],e*AY[0]+n*AY[1]
def drop(x,y):return (x*x+y*y)/(2*R)
FLOWER=tuple(float(q) for q in to_xy(F['lat'],F['lon']))                     # where the flower stands now (facts.json), in our metres
def lattice(x0,y0,d,nx,ny):
    """latitude, longitude of every cell centre (float32 is too coarse for 2 m: returns float64 made from a thin lattice)"""
    k=64;gx=np.arange(0,nx+k,k);gy=np.arange(0,ny+k,k);X,Y=np.meshgrid(x0+gx*d,y0+gy*d);return to_ll(X,Y),k
def cut(x0,y0,d,nx,ny,what,sources,interp=cv2.INTER_CUBIC,rows=1024):
    """sample one-degree squares on our grid. sources = [(array HxW or CxHxW, north, west, pixels per degree)] coarse first; later ones win"""
    (La,Lo),k=lattice(x0,y0,d,nx,ny);first=sources[0][0];C=1 if first.ndim==2 else first.shape[0];out=np.zeros((ny,nx) if C==1 else (ny,nx,C),np.float32)
    ix=(np.arange(nx)/k).astype(np.float32)
    for r0 in range(0,ny,rows):
        r1=min(ny,r0+rows);iy=(np.arange(r0,r1)/k);j=np.minimum(iy.astype(int),La.shape[0]-2);f=(iy-j)[:,None]
        def up(G):a=G[j]*(1-f)+G[j+1]*f;i=np.minimum(ix.astype(int),G.shape[1]-2);g=ix-i;return a[:,i]*(1-g)+a[:,i+1]*g
        la,lo=up(La),up(Lo)
        for S,north,west,ppd in sources:
            v=(north-la)*ppd-.5;u=(lo-west)*ppd-.5;ok=(v>-.5)&(v<ppd-.5)&(u>-.5)&(u<ppd-.5)
            if not ok.any():continue
            a0,a1,b0,b1=[int(q) for q in(max(0,v[ok].min()-4),v[ok].max()+5,max(0,u[ok].min()-4),u[ok].max()+5)]
            for c in range(C):
                s=(S if C==1 else S[c])[a0:a1,b0:b1].astype(np.float32);o=cv2.remap(s,(u-b0).astype(np.float32),(v-a0).astype(np.float32),interp,borderMode=cv2.BORDER_REPLICATE)
                if C==1:out[r0:r1][ok]=o[ok]
                else:out[r0:r1,:,c][ok]=o[ok]
    return out
def heights(level):
    L=lambda n,w,k:(np.load(f'{D}h_n{n}w{w:03d}_{k}.npy',mmap_mode='r'),n,-w,10800/k)   # the squares have a 6 pixel rim
    def T(n,w,k):a,n_,w_,p=L(n,w,k);r=6/k;return (a,n_+r/p,w_-r/p,p)
    o=[T(n,w,8) for n in(34,35,36,37) for w in(82,83,84,85,86)]
    if level!='far':o+=[T(36,83,4),T(35,84,4),T(35,83,4),T(36,84,1)]
    return o
def colours(level):
    o=[(np.load(f'{D}c_N{s}W{w:03d}_8.npy',mmap_mode='r'),s+1,-w,1500) for s in(33,34,35,36) for w in(82,83,84,85)]
    return o
