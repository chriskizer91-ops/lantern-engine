"""still 06: behind the Moon, looking home.  python3 pic06.py out=m w=960 cam=3500,1.5,12,22,.05,.1,0 ss=2 hd=0 tex=3600"""
import sys,time,cv2,tifffile
from earth import *
from kit import *
from moonview import *
import moon
a=dict(out='m',w='960',cam='3500,1.5,12,22,.05,.1,0',ss='2',ess='5',hd='0',tex='3600',gain='1.2',shine='0',moon='.004',city='.03',ev='2.0',name='',stars='0',contrast='1.12',colour='1.18');a.update(q.split('=') for q in sys.argv[1:]);n=lambda k:float(a[k]);t0=time.time()
b,gap,turn,fov,lx,ly,roll=map(float,a['cam'].split(','));w=int(a['w']);h=round(w*804/1920);c=view(b,off_for(b,gap),turn,fov,(lx,ly),roll,w,h);print(numbers(c));ss=int(a['ss'])
DD='/home/user/lantern-engine/one_drop/data/'
if n('hd'):HM=np.load(D+'moon_h.npy',mmap_mode='r');cell=.474;C=np.load(D+'moon_col.npy',mmap_mode='r') if os.path.exists(D+'moon_col.npy') and n('hd')>1 else tifffile.imread(DD+'moon/color_8k.tif')[...,:3]
else:HM=tifffile.imread(D+'ldem_16_uint.tif');cell=1.9;C=tifffile.imread(D+'lroc_color_16bit_srgb_4k.tif')[...,:3]
f=lambda x:cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA);eye=MF@(c.eye-MP);sun=MF@unit(SP-MP);home=MF@unit(-c.eye)
R=(c.rays(ss)@MF.T);I,T,S=moon.render(HM,C,eye,R.reshape(-1,3),sun,MF@unit(-MP),n('shine'),n('gain'),cell,1/255. if C.dtype==np.uint8 else 1/65535.);I=I.reshape(R.shape);T=T.reshape(R.shape[:2]);cover=f((T>0).astype(np.float32));I=f(I);k=cover>.99;print('Moon light, dark..bright',np.percentile(I[k],[50,90,99.5]).round(4),round(time.time()-t0),'s')
# the Earth: only the small window it fills, finer
x,y,_=c.see(np.zeros((1,3)));r=c.f*math.tan(math.asin(6471/np.linalg.norm(c.eye)))+3;x0,x1=max(0,int(x[0]-r)),min(w,int(x[0]+r)+2);y0,y1=max(0,int(y[0]-r)),min(h,int(y[0]+r)+2);e=int(a['ess'])
X=((np.arange(x0*e,x1*e)+.5)/e-w/2)/c.f;Y=(h/2-(np.arange(y0*e,y1*e)+.5)/e)/c.f;X,Y=np.meshgrid(X,Y);d=X[...,None]*c.R[0]+Y[...,None]*c.R[1]+c.R[2];d/=np.linalg.norm(d,axis=-1,keepdims=True)
day,night,city,q=picture(Tex(int(a['tex'])),FIXED.T@c.eye,d@FIXED,kmoon=n('moon'),kcity=n('city'));g=lambda v:cv2.resize(v,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);E=np.zeros((h,w,3),np.float32);Q=np.ones((h,w),np.float32);E[y0:y1,x0:x1]=g(day+night+city);Q[y0:y1,x0:x1]=g(q)
print('Earth at',round(x[0]),round(y[0]),'radius',round(r-3),'px; sun side brightness',np.percentile(E[y0:y1,x0:x1].max(-1),[50,90,99]).round(3))
B=np.zeros((h,w,3),np.float32)
if n('stars'):starfield(B,c,zero=6.,limit=9.,s=.55*w/1920+.2);B*=n('stars')
I=I+(E+B*Q[...,None])*(1-cover[...,None]);np.savez_compressed(D+'last06.npz',I=I.astype(np.float32))
develop(I,a['name'] or a['out'],exposure=n('ev'),contrast=n('contrast'),colour=n('colour'),folder=None if a['name'] else '/tmp/claude-0/s/325160146313/scratchpad',keep=bool(a['name']));print(round(time.time()-t0),'s')
