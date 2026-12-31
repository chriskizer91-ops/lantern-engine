"""quick look at a camera: python3 look.py name ex ey ez(km) azimuth pitch fov"""
import sys,time;from lib import *;from kit import Cam,develop
def small():
    f=D+'small.npz'
    if os.path.exists(f):z=np.load(f);return {k:z[k] for k in z}
    X,Y=np.meshgrid(np.arange(2250)*40-45000.,np.arange(1800)*40-12000.);B=cut(-45000,-12000,40,2250,1800,'h',heights('mid'))-drop(X,Y)
    X,Y=np.meshgrid(np.arange(3400)*90-150000.,np.arange(3000)*90-20000.);G=cut(-150000,-20000,90,3400,3000,'h',heights('far'))-drop(X,Y)
    c=cut(-45000,-12000,40,2250,1800,'c',colours('mid'),cv2.INTER_LINEAR);np.savez(f,B=B.astype(np.float32),G=G.astype(np.float32),c=c.astype(np.float32));return small()
z=small();B,G,c=z['B'],z['G'],z['c'];SB=sweep(B,40.);
a=sys.argv;name=a[1];ex,ey,ez,az,pi,fov=map(float,a[2:8]);W_,H_=960,402
def cam(ex,ey,ez,az,pi,fov,w=1920,h=804):
    """eye in km (z above sea level), true azimuth, pitch down, field of view across"""
    t=math.radians(az);n=np.array([math.sin(t),math.cos(t)]);dx,dy=n@AX,n@AY;p=math.radians(pi);e=np.array([ex*1e3,ey*1e3,ez*1e3-drop(ex*1e3,ey*1e3)]);return Cam(e,e+np.array([dx*math.cos(p),dy*math.cos(p),-math.sin(p)]),(0,0,1),fov,w,h)
if __name__=='__main__':
    set_air(haze=.03e-3,Hh=1200.,mix=300.);set_level(0,B,-45000,-12000,40.);set_level(1,G,-150000,-20000,90.);set_shade(SB,-45000,-12000,40.)
    K=cam(ex,ey,ez,az,pi,fov,W_,H_);r=K.rays();t0=time.time();t=hits(K.eye,r,1/K.f);print('hits',time.time()-t0)
    p=K.eye+r*t[...,None];h=B-SB;gy,gx=np.gradient(B,40.);u=((p[...,0]+45000)/40).astype(np.float32);v=((p[...,1]+12000)/40).astype(np.float32)
    S=lambda m:cv2.remap(m,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);nx,ny=-S(gx),-S(gy);nl=1/np.sqrt(1+nx*nx+ny*ny);nd=(nx*SUN[0]+SUN[2])*nl;vis=np.clip(S(h)/20+.5,0,1);vis[(u<0)|(v<0)|(u>2248)|(v>1798)]=1
    al=S(c)[...,:3]/1e4*np.array([.7,1,.65]);al[(u<0)|(v<0)|(u>2248)|(v>1798)]=[.03,.05,.02]
    s=sun_at(1200.);print('sun',s);amb=np.array([.035,.05,.085])*1.6
    Lg=al/np.pi*(np.clip(nd,0,1)*vis)[...,None]*s*1.3+al*amb[None,None]
    t0=time.time();tk=np.concatenate([[0],np.geomspace(3000,4e5,150)]);r2=cam(ex,ey,ez,az,pi,fov,240,101).rays();L,T=air_stack(K.eye,r2,tk);print('air',time.time()-t0)
    tt=np.where(t<0,4e5,t);k=np.interp(tt,tk,np.arange(len(tk)));k0=np.minimum(k.astype(int),len(tk)-2);f=(k-k0)[...,None].astype(np.float32);yy,xx=np.mgrid[0:H_,0:W_];xi=np.minimum(xx//4,239);yi=np.minimum(yy//4,100)
    g=lambda Q:Q[yi,xi,k0]*(1-f)+Q[yi,xi,k0+1]*f
    I=g(L)+g(T)*np.where(t[...,None]<0,0,Lg)
    develop(I,name,exposure=4.0,keep=False,folder='/tmp/claude-0/s/325160146313/scratchpad/land')
    q=to_xy(35.68,-83.395);P_=np.array([[q[0],q[1],700.]]+[[*map(float,to_xy(la,lo)),hh] for la,lo,hh in((35.654,-83.4371,2010),(35.6373,-83.3767,1680),(35.705,-83.2573,2018),(35.5629,-83.4985,2025))]);P_[:,2]-=drop(P_[:,0],P_[:,1]);X,Y,Zz=K.see(P_)
    im=cv2.imread(f'/tmp/claude-0/s/325160146313/scratchpad/land/{name}.png')
    for n,x,y,d in zip(('PC','LeC','Bunion','Guyot','Clingmans'),X,Y,Zz):
        if np.isfinite(x):print(n,int(x*2),int(y*2),round(d/1000,1));cv2.putText(im,n,(int(x),int(y)),0,.4,(0,255,255),1);cv2.circle(im,(int(x),int(y)),2,(0,0,255),1)
    cv2.imwrite(f'/tmp/claude-0/s/325160146313/scratchpad/land/{name}.png',im)
