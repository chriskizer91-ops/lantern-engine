"""the picture.   python3 heavy.py 4 3 -- python3 scenes/land/render.py [w=1920] [spp=9] [name=04_land] [fog=1] …"""
import sys,time;from lib import *;from lib import _l;import fogbuild;from kit import Cam,develop
CAM=dict(ex=2.3,ey=-16.6,ez=6.,az=152.5,pitch=12.9,fov=50.)
_l.picture.argtypes=[p_,p_,d_,i_,i_,i_,i_,i_,i_,i_,i_,p_,i_,p_,p_,i_,i_,p_,d_,d_,p_,p_,C.c_uint];_l.set_tile.argtypes=[p_]*4
def cam(ex,ey,ez,az,pitch,fov,w=1920,h=804):
    """eye in km (ez above sea level), true azimuth, degrees down, field of view across"""
    t=math.radians(az);n=np.array([math.sin(t),math.cos(t)]);dx,dy=n@AX,n@AY;p=math.radians(pitch);e=np.array([ex*1e3,ey*1e3,ez*1e3-drop(ex*1e3,ey*1e3)]);return Cam(e,e+np.array([dx*math.cos(p),dy*math.cos(p),-math.sin(p)]),(0,0,1),fov,w,h)
def world(A=True,fog=True,fogs={}):
    from build import G;L=lambda n:np.load(D+n+'.npy',mmap_mode='r');i=0
    if A:x,y,d=G['A'][:3];set_level(i,L('A_h'),x,y,d,L('A_c'),L('A_v'),L('A_a'));i+=1
    x,y,d=G['B'][:3];set_level(i,L('B_h'),x,y,d,L('B_c'),L('B_v'),L('B_a'),L('B_hc'));x,y,d=G['C'][:3];set_level(i+1,L('C_h'),x,y,d,L('C_c'),L('C_v'),L('C_a'));t=[np.load(D+n+'.npy') for n in('T_h','T_t','T_w','T_a')];fogbuild._kp.append(t);_l.set_tile(*map(P,t));set_shade(L('B_S'),-45000+15.,-12000+15.,40.)
    if fog:fogbuild.use(**fogs)
def ylm(d):
    x,y,z=d.T;return np.stack([np.full_like(x,.282095),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)],1)
def skylight(h=1300.,n=3000,gnd=(.10,.10,.11),amb=1.):
    """the whole sky (and a little light from below) as nine numbers per colour, and its light on a flat place"""
    i=np.arange(n)+.5;z=1-2*i/n;a=np.pi*(1+5**.5)*i;d=np.stack([np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z],1);up=d[:,2]>0;tk=np.concatenate([[0],np.geomspace(50,1.1e6,140)]);I=np.zeros((n,3));I[up]=air_stack((0,0,h),d[up],tk,amb)[0][:,-1];E=(I[up]*d[up,2:3]).sum(0)*4*np.pi/n
    I[~up]=(E+sun_at(h)*SUN[2])*np.array(gnd)/np.pi;return (ylm(d).T@I*4*np.pi/n).astype(np.float32),E
def picture(K,spp=9,air=(320,134),look={},box=None,seed=1,amb=1.):
    W_,H_=K.w,K.h;tk=np.concatenate([[0],np.geomspace(1500,1.1e6,190)]).astype(np.float32);t=time.time();r=Cam(K.eye,K.eye+K.R[2],K.R[1],K.fov,air[0],air[1]).rays();q=air[1]/air[0]*W_/H_
    aL,aT=air_stack(K.eye,r,tk,amb);print('air',round(time.time()-t,1),flush=True);sh,E=skylight(amb=amb);l=dict(kleaf=1.35,thru=.16,far=1.,fogsky=1.,fogsun=1.5,phase1=1.1,sat=.82,vary=1.);l.update(look)
    lk=np.concatenate([sh.ravel(),E,[l[k] for k in('kleaf','thru','far','fogsky','fogsun','phase1','sat','vary')]]).astype(np.float32);print('sky light',E,'sun',sun_at(1300.));c0,r0,c1,r1=box or(0,0,W_,H_);o=np.empty((r1-r0,c1-c0,3),np.float32);z=np.empty((r1-r0,c1-c0),np.float32);t=time.time()
    _l.picture(P(np.asarray(K.eye,np.float64)),P(np.ascontiguousarray(K.R,np.float64)),K.f,W_,H_,r0,r1,c0,c1,spp,spp,P(tk),len(tk),P(np.ascontiguousarray(aL)),P(np.ascontiguousarray(aT)),air[0],air[1],P(lk),2110.,3.2e5,P(o),P(z),seed);print('picture',round(time.time()-t,1),flush=True);return o,z
if __name__=='__main__':
    a=dict(q.split('=') for q in sys.argv[1:]);w=int(a.get('w',960));h=int(round(w*804/1920));spp=int(a.get('spp',4));c={k:float(a.get(k,v)) for k,v in CAM.items()};A={k[2:]:float(v) for k,v in a.items() if k[:2]=='a_'};Lk={k[2:]:float(v) for k,v in a.items() if k[:2]=='l_'}
    AIR=dict(haze=.020e-3,ray=(7.13e-6,13.8e-6,32.9e-6),Hh=1100.,mix=500.,blue=1.5,absorb=.06,E0=(1.,.88,.82));AIR.update(A);set_air(**AIR);world(A=int(a.get('A',1))>0,fog=int(a.get('fog',1))>0);K=cam(w=w,h=h,**c);I,z=picture(K,spp,look=Lk,box=tuple(map(int,a['box'].split(','))) if 'box' in a else None);n=a.get('name','test');S=os.environ.get('LAND_TMP','/tmp/claude-0/s/325160146313/scratchpad/landfix');np.save(f'{S}/{n}.npy',I);np.save(f'{S}/{n}_z.npy',z);develop(I,n,exposure=float(a.get('ev',4.)),keep=False,folder=S)
