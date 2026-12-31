"""makes the ground the camera sees, from the real maps → data/land/{A,B,C,T}_*.npy    python3 heavy.py 3.5 2 -- python3 scenes/land/build.py T C B A P
   A: 2 m, single trees, round Porters Creek · B: 10 m, 90 x 72 km, trees from a tile · C: 90 m, to the horizon · T: the tile · P: plants trees in the holes of A (run it once, after A)"""
import sys,time;from lib import *;from lib import _l;import rasterio;from rasterio.windows import Window;from rasterio.warp import transform
G=dict(A=(-12000.,-7000.,2.,13000,8000),B=(-45000.,-12000.,10.,9000,7200),C=(-150000.,-20000.,90.,3400,3000))
A1,A2=2048/292,2048/158
_l.crowns.argtypes=[p_]*5+[i_,i_,f_,d_,d_,f_,f_,i_];_l.openness.argtypes=[p_,p_,i_,i_,f_,i_,f_]
def say(*a):print(f'{time.time()-T0_:.0f}s',*a,flush=True)
T0_=time.time()
def save(n,a):np.save(D+n+'.npy',a)
def drops(x0,y0,d,nx,j0,j1):x=x0+np.arange(nx)*d;y=y0+np.arange(j0,j1)*d;return ((x[None]**2+y[:,None]**2)/(2*R)).astype(np.float32)
def utm(x0,y0,d,nx,j0,j1):
    """our grid rows j0…j1 → UTM 17 easting, northing (thin lattice, then straight lines between)"""
    k=32;gx=np.arange(0,nx+k,k);gy=np.arange(j0,j1+k,k);X,Y=np.meshgrid(x0+gx*d,y0+gy*d);la,lo=to_ll(X,Y);u,v=transform('EPSG:4326','EPSG:32617',lo.ravel(),la.ravel());u=np.reshape(u,X.shape);v=np.reshape(v,X.shape)
    ix=np.arange(nx)/k;iy=(np.arange(j0,j1)-j0)/k;i=ix.astype(int);j=iy.astype(int);fx=(ix-i)[None];fy=(iy-j)[:,None];f=lambda g:(g[j][:,i]*(1-fx)+g[j][:,i+1]*fx)*(1-fy)+(g[j+1][:,i]*(1-fx)+g[j+1][:,i+1]*fx)*fy;return f(u),f(v)
_S={}
def summer(x0,y0,d,nx,j0,j1):
    """red, green, blue, infrared of a clear summer day, 0…1"""
    if not _S:_S.update(KV=np.load(D+'s_KV.npy',mmap_mode='r'),LV=np.load(D+'s_LV.npy',mmap_mode='r'))
    u,v=utm(x0,y0,d,nx,j0,j1);o=np.zeros((j1-j0,nx,4),np.float32)+np.array([.0225,.047,.0245,.38],np.float32)
    for n,e0,px,gain in(('LV',300000.,20.,(1.14,1.18,1.33,1.08)),('KV',199980.,10.,(1,1,1,1))):
        s=_S[n];N=s.shape[1];a=(u-e0)/px-.5;b=(4000020-v)/px-.5;ok=(a>1)&(b>1)&(a<N-3)&(b<N-3)
        if not ok.any():continue
        r0,r1,c0,c1=int(b[ok].min())-2,int(b[ok].max())+3,int(a[ok].min())-2,int(a[ok].max())+3;r0=max(r0,0);c0=max(c0,0);a=(a-c0).astype(np.float32);b=(b-r0).astype(np.float32);t=s[:,r0:r1,c0:c1]
        w=None
        for c in range(4):
            m=cv2.remap(t[c].astype(np.float32),a,b,cv2.INTER_LINEAR if d>=10 else cv2.INTER_CUBIC);
            if w is None:w=ok&(cv2.remap((t[0]>0).astype(np.uint8),a,b,cv2.INTER_NEAREST)>0)
            o[...,c][w]=(m[w]/1e4*gain[c])
    return np.maximum(o,.002)
S2=dict(az=131.79,el=71.47)
def relight(c,h,d,sm=0,C=(.55,.45,.9,.35)):
    """take the midday light of the satellite picture out again (C-correction, Teillet 1982)"""
    g=cv2.GaussianBlur(h,(0,0),sm) if sm else h;gy,gx=np.gradient(g,d);m=1/np.sqrt(1+gx*gx+gy*gy);t=math.radians(S2['az']);n=np.array([math.sin(t),math.cos(t)]);s=(n@AX*math.cos(math.radians(S2['el'])),n@AY*math.cos(math.radians(S2['el'])),math.sin(math.radians(S2['el'])))
    ci=(-gx*s[0]-gy*s[1]+s[2])*m
    for i in range(c.shape[-1]):c[...,i]*=np.clip((s[2]+C[i])/(np.maximum(ci,.0)+C[i]),.6,1.8)
    return c
def clean(c,h,d):
    """scraps of cloud that were in the satellite picture on more than one day: fill them from the forest round them"""
    m=((c[...,2]>.080)&(c[...,2]>.72*c[...,0])&(h>800)).astype(np.uint8);r=max(1,round(46/d));k=max(1,round(16/d));m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2));w=cv2.GaussianBlur(m.astype(np.float32),(0,0),max(.6,25/d));S=c.shape[1]//k,c.shape[0]//k
    g=cv2.resize((1.-m),S,interpolation=cv2.INTER_AREA).astype(np.float32);a=cv2.resize(c*(1-m)[...,None].astype(np.float32),S,interpolation=cv2.INTER_AREA);s=170/(d*k);a=cv2.GaussianBlur(a,(0,0),s)/np.maximum(cv2.GaussianBlur(g,(0,0),s),1e-3)[...,None]
    f=np.clip(np.maximum(w*2,m),0,1)[...,None];f=cv2.GaussianBlur(f,(0,0),max(.6,20/d))[...,None];return c*(1-f)+cv2.resize(a,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR)*f
def pack(c):return np.clip(np.sqrt(np.maximum(c[...,:3],0)/.5)*255+.5,0,255).astype(np.uint8)
def forest(c):
    nd=(c[...,3]-c[...,0])/(c[...,3]+c[...,0]+1e-6);return np.clip((nd-.62)/.18,0,1)
def fir(c,h):
    """spruce and fir: dark in the infrared, and high up"""
    return np.clip((.30-c[...,3])/.07,0,1)*np.clip((h-1250)/250,0,1)*forest(c)
def canopy(j0,j1):
    """tree heights (Meta and World Resources Institute, 1 m) on the rows j0…j1 of A, quarter metres"""
    x0,y0,d,nx,ny=G['A'];k=32;gx=np.arange(0,nx+k,k);gy=np.arange(j0,j1+k,k);X,Y=np.meshgrid(x0+gx*d,y0+gy*d);la,lo=to_ll(X,Y);r=6378137.;mx=np.radians(lo)*r;my=r*np.log(np.tan(np.pi/4+np.radians(la)/2))
    q=_S['chm'];s=q['px'];a=(mx-q['x'])/s-.5;b=(q['y']-my)/s-.5;a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR);b=cv2.resize(b,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)   # resize centres are half a cell off: undo
    ix=(np.arange(nx)/k);iy=(np.arange(j0,j1)-j0)/k;i=ix.astype(int);j=iy.astype(int);fx=(ix-i)[None];fy=(iy-j)[:,None];A=(mx-q['x'])/s-.5;B=(q['y']-my)/s-.5;f=lambda g:((g[j][:,i]*(1-fx)+g[j][:,i+1]*fx)*(1-fy)+(g[j+1][:,i]*(1-fx)+g[j+1][:,i+1]*fx)*fy).astype(np.float32)
    a,b=f(A),f(B);r0=max(0,int(b.min())-2);r1=int(b.max())+3;return cv2.remap(q['a'][r0:r1],a,b-r0,cv2.INTER_LINEAR)
def load_chm():
    x0,y0,d,nx,ny=G['A'];la,lo=to_ll(*np.meshgrid([x0,x0+nx*d],[y0,y0+ny*d]));r=6378137.
    with rasterio.open(D+'chm.tif') as t:
        px=t.transform.a;X=np.radians(lo)*r;Y=r*np.log(np.tan(np.pi/4+np.radians(la)/2));c0=int((X.min()-t.bounds.left)/px)-20;c1=int((X.max()-t.bounds.left)/px)+20;r0=int((t.bounds.top-Y.max())/px)-20;r1=int((t.bounds.top-Y.min())/px)+20;c0,r0=max(c0,0),max(r0,0);c1,r1=min(c1,t.width),min(r1,t.height);c1-=(c1-c0)%2;r1-=(r1-r0)%2;o=[]
        for r_ in range(r0,r1,2048):a=t.read(1,window=Window(c0,r_,c1-c0,min(2048,r1-r_)));o.append(cv2.resize(a.astype(np.float32)*4,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA).round().clip(0,255).astype(np.uint8))
        _S['chm']=dict(a=np.vstack(o),px=2*px,x=t.bounds.left+c0*px,y=t.bounds.top-r0*px);say('tree heights',_S['chm']['a'].shape)
def crowns(h,hc,fr,x0,y0,d=2.,wrap=0):
    t=np.empty(hc.shape,np.uint8);w=np.empty(hc.shape,np.uint8);_l.crowns(P(h),P(hc),P(fr),P(t),P(w),h.shape[1],h.shape[0],d,x0,y0,A1,A2,wrap);return t,w
def leafsky(h,d=2.):
    """how much sky a leaf sees past its neighbours"""
    a=cv2.blur(h,(5,5));b=cv2.blur(h,(13,13));return np.clip(1.02-.050*np.maximum(b-h,0)-.05*np.maximum(a-h,0)+.012*np.maximum(h-b,0),.16,1)
def openness(h,d,naz=16,reach=9000.):o=np.empty_like(h);_l.openness(P(h),P(o),h.shape[1],h.shape[0],d,naz,reach);return o
def make_T():
    n=1024;h=np.zeros((n,n),np.float32);hc=np.full((n,n),72,np.uint8);t,w=crowns(h,hc,np.zeros((n,n),np.uint8),0.,0.,2.,2048);p=np.pad(h,16,'wrap');save('T_h',h);save('T_t',t);save('T_w',w);save('T_a',(leafsky(p)[16:-16,16:-16]*255).astype(np.uint8));say('tile',h.mean(),h.min(),h.max())
def make_C():
    x0,y0,d,nx,ny=G['C'];h=cut(x0,y0,d,nx,ny,'h',heights('far')).astype(np.float32);c=cut(x0,y0,d,nx,ny,'c',colours('far'),cv2.INTER_LINEAR)/1e4;f=np.clip(((c[...,3]-c[...,0])/(c[...,3]+c[...,0]+1e-6)-.45)/.2,0,1)[...,None];c=c[...,:3]*(1-f)+f*c[...,:3]*np.array([.60,.98,.72])
    save('C_c',pack(c));h-=drops(x0,y0,d,nx,0,ny);save('C_h',h);save('C_v',sweep_vis(h,d,8.));save('C_a',np.full(h.shape,235,np.uint8));say('C')
def make_B():
    x0,y0,d,nx,ny=G['B'];h=cut(x0,y0,d,nx,ny,'h',heights('mid')).astype(np.float32);say('B heights')
    c8=np.empty((ny,nx,3),np.uint8);hc=np.empty((ny,nx),np.uint8)
    for j in range(0,ny,900):
        j1=min(ny,j+900);c=clean(relight(summer(x0,y0,d,nx,j,j1),h[j:j1],d,1.),h[j:j1],d);f=forest(c);hc[j:j1]=np.clip(f*18*4*(1-.35*np.clip((h[j:j1]-1500)/400,0,1)),0,255);c8[j:j1]=pack(c)
    save('B_c',c8);save('B_hc',hc);del c8;q=openness(cv2.resize(h,(nx//4,ny//4),interpolation=cv2.INTER_AREA),40.);save('B_a',(cv2.resize(q,(nx,ny))*255).astype(np.uint8));del q
    h-=np.concatenate([drops(x0,y0,d,nx,0,ny)]);save('B_h',h);s=np.load(D+'C_h.npy');h+=hc*.25*.8;save('B_v',sweep_vis(h,d,0.,*edge(x0,y0,d,ny)));say('B')
    S=sweep(cv2.resize(h,(nx//4,ny//4),interpolation=cv2.INTER_AREA),40.,T1,edge(x0+15,y0+15,40.,ny//4,one=True));save('B_S',S)
def make_Bc():
    x0,y0,d,nx,ny=G['B'];c8=np.empty((ny,nx,3),np.uint8);h=np.load(D+'B_h.npy')
    for j in range(0,ny,900):j1=min(ny,j+900);H=h[j:j1]+drops(x0,y0,d,nx,j,j1);c8[j:j1]=pack(clean(relight(summer(x0,y0,d,nx,j,j1),H,d,1.),H,d))
    save('B_c',c8);say('B colours')
def edge(x0,y0,d,ny,one=False,src='C'):
    """shadow thrown into a grid from outside, at its sunward edge, for the two rims of the Sun"""
    h=np.load(D+src+'_h.npy',mmap_mode='r');X,Y,s,NX,NY=G[src];o=[]
    if src=='B':h=h+np.load(D+'B_hc.npy',mmap_mode='r')*.2
    for t in([T1] if one else T0):S=sweep(np.ascontiguousarray(h).astype(np.float32),s,t);i=(x0-X)/s;j=(y0+np.arange(ny)*d-Y)/s;o.append(cv2.remap(S,np.full((ny,1),i,np.float32),j.astype(np.float32)[:,None],cv2.INTER_LINEAR)[:,0].astype(np.float32).copy())
    return o[0] if one else o
def make_A():
    x0,y0,d,nx,ny=G['A'];load_chm();e=edge(x0,y0,d,ny,src='B');say('edge');B=np.load(D+'B_a.npy',mmap_mode='r');bx,by,bd=G['B'][:3]
    H=np.lib.format.open_memmap(D+'A_h.npy','w+',np.float32,(ny,nx));Cc=np.lib.format.open_memmap(D+'A_c.npy','w+',np.uint8,(ny,nx,3));V=np.lib.format.open_memmap(D+'A_v.npy','w+',np.uint8,(ny,nx));Am=np.lib.format.open_memmap(D+'A_a.npy','w+',np.uint8,(ny,nx));src=heights('mid')[-1:];m=16
    for j in range(0,ny,1000):
        j0,j1=max(0,j-m),min(ny,j+1000+m);n=j1-j0;h=cut(x0,y0+j0*d,d,nx,n,'h',src).astype(np.float32);c=clean(relight(summer(x0,y0,d,nx,j0,j1),h,d,5.),h,d);f=forest(c);hc=canopy(j0,j1);fr=(fir(c,h)*255).astype(np.uint8)
        hc=(hc*np.clip(f*1.5,0,1)*(1-.30*(fr/255.))).astype(np.uint8);t,w=crowns(h,hc,fr,x0,y0+j0*d);a=leafsky(h)*cv2.remap(np.asarray(B),((x0-bx+np.arange(nx)*d)/bd).astype(np.float32)[None].repeat(n,0),((y0-by+np.arange(j0,j1)*d)/bd).astype(np.float32)[:,None].repeat(nx,1),cv2.INTER_LINEAR)
        t=t/128.;w=(w.astype(np.float32)-128)/100;c[...,0]*=t*(1+.30*w);c[...,1]*=t;c[...,2]*=t*(1-.15*w);h-=drops(x0,y0,d,nx,j0,j1)
        v=sweep_vis(h,d,.4,*[q[j0:j1].copy() for q in e]);k=slice(j-j0,j-j0+min(1000,ny-j));z=slice(j,min(ny,j+1000));H[z]=h[k];Cc[z]=pack(c)[k];V[z]=v[k];Am[z]=np.clip(a[k],0,255).astype(np.uint8);say('A',j)
def make_P(tmp=os.environ.get('LAND_TMP',D)):
    """plants trees where the tree-height map has holes on a slope (deep shade in its pictures), then works out sun and sky again. needs A. writes A_*.npy anew"""
    x0,y0,d,nx,ny=G['A'];e=edge(x0,y0,d,ny,src='B');say('edge');B=np.load(D+'B_a.npy',mmap_mode='r');bx,by,bd=G['B'][:3];L=lambda n:np.load(D+n+'.npy',mmap_mode='r');H0,C0=L('A_h'),L('A_c');src=heights('mid')[-1:];m=60;tot=0
    new=lambda n,t,s:np.lib.format.open_memmap(f'{tmp}/{n}_new.npy','w+',t,s);H=new('A_h',np.float32,(ny,nx));Cc=new('A_c',np.uint8,(ny,nx,3));V=new('A_v',np.uint8,(ny,nx));Am=new('A_a',np.uint8,(ny,nx));disk=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
    for j in range(0,ny,1000):
        j0,j1=max(0,j-m),min(ny,j+1000+m);n=j1-j0;g=cut(x0,y0+j0*d,d,nx,n,'h',src).astype(np.float32);dr=drops(x0,y0,d,nx,j0,j1);h=np.array(H0[j0:j1])+dr;c=np.array(C0[j0:j1]);t=h-g
        sm=cv2.resize(g,(nx//8,n//8),interpolation=cv2.INTER_AREA);gy,gx=np.gradient(sm,8*d);sl=cv2.resize(np.hypot(gx,gy).astype(np.float32),(nx,n));bare=cv2.morphologyEx((t<1.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));bare=((cv2.dilate(bare,disk(2))>0)&(t<4)&((sl>.14)|(g>820))).astype(np.uint8);tot+=float(bare[:1000].mean())
        X=(x0+np.arange(nx)*d).astype(np.float32);v=cv2.remap(np.load(D+'noise.npy')[40],np.mod(X/9,128)[None].repeat(n,0),np.mod((y0+np.arange(j0,j1)*d)/9,128).astype(np.float32)[:,None].repeat(nx,1),cv2.INTER_LINEAR);hc=(bare*np.clip(48+(v.astype(np.float32)-127)*.16,30,72)).astype(np.uint8)
        q=g.copy();ti,wa=crowns(q,hc,np.zeros_like(hc),x0,y0+j0*d);got=(q>h)&(bare>0);h=np.where(got,q,h)
        # their colour: the forest round them, a little darker where the satellite saw plain green
        w=cv2.dilate(bare,disk(3));k=4;S=(nx//k,n//k);G1=cv2.resize((1-w).astype(np.float32),S,interpolation=cv2.INTER_AREA);f=cv2.resize(c.astype(np.float32)*(1-w)[...,None],S,interpolation=cv2.INTER_AREA);f=cv2.GaussianBlur(f,(0,0),14)/np.maximum(cv2.GaussianBlur(G1,(0,0),14),2e-3)[...,None];f=cv2.resize(f,(nx,n),interpolation=cv2.INTER_LINEAR);a=cv2.GaussianBlur(bare.astype(np.float32),(0,0),1.5)[...,None]
        tt=np.sqrt(np.clip(ti/128.,.4,1.6))[...,None]*np.where(got[...,None],1,.8);ww=(wa.astype(np.float32)-128)/100;tt=tt*np.dstack([1+.15*ww,np.ones_like(ww),1-.07*ww]);c=np.clip(c*(1-a)+np.clip(f,0,120)*tt*a,0,255).astype(np.uint8)
        am=leafsky(h)*cv2.remap(np.asarray(B),((x0-bx+np.arange(nx)*d)/bd).astype(np.float32)[None].repeat(n,0),((y0-by+np.arange(j0,j1)*d)/bd).astype(np.float32)[:,None].repeat(nx,1),cv2.INTER_LINEAR);h-=dr;vis=sweep_vis(h,d,.4,*[q_[j0:j1].copy() for q_ in e])
        k=slice(j-j0,j-j0+min(1000,ny-j));z=slice(j,min(ny,j+1000));H[z]=h[k];Cc[z]=c[k];V[z]=vis[k];Am[z]=np.clip(am[k],0,255).astype(np.uint8);say('P',j,'planted so far, share of a strip',round(tot,3))
    del H,Cc,V,Am,H0,C0;import shutil;[shutil.move(f'{tmp}/{n}_new.npy',D+n+'.npy') for n in('A_h','A_c','A_v','A_a')]
if __name__=='__main__':
    for k in sys.argv[1:]:globals()['make_'+k]()
