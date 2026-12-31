"""P2 final: one key picture of the wood, taken from way.at(T), without mist.    needs only data/parts/P2/f/woods.blend
   python3 parts/P2/fkeys.py T [w=1920] [passes=16] [spp=4] [crop=x0,y0,x1,y1]      → data/parts/P2/fk/<T*100>.npz : I light (half floats), z distance ahead, zf how much mist lies before a point that shows several depths, s what sways or is water
   carries on after a stop: every pass is kept in data/parts/P2/fk/tmp_<T>/ until the picture is whole. Same seeds everywhere → same picture everywhere"""
import sys,os,math,time,glob,shutil,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path[:0]=[HERE,ROOT+'/scenes/woods',ROOT];t0=time.time()
T=float(sys.argv[1]);a=dict(q.split('=') for q in sys.argv[2:]);w=int(a.get('w',1920));h=round(w*804/1920);n=int(a.get('passes',16));spp=int(a.get('spp',4));CR=[int(v) for v in a['crop'].split(',')] if 'crop' in a else None
D=os.environ.get('P2DATA',ROOT+'/data/parts/P2')+'/';tag=f'{round(T*100)}'+(f'_{w}' if w!=1920 else '')+(a.get('tag','_crop') if CR else '');OUT=D+f'fk/{tag}.npz';TMP=D+f'fk/tmp_{tag}/'
if os.path.exists(OUT):print('there already',OUT);sys.exit()
os.makedirs(TMP,exist_ok=True);import way,place as P0
K=way.at(T);e0=way.towood(K['eye']);ro=K['R']@way.M.T;fp=K['f']*w
def channels(p):
    import OpenEXR;f=OpenEXR.File(p,separate_channels=True);return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def rgb(c,k):return np.nan_to_num(np.stack([next(v for q_,v in c.items() if q_.endswith(k+'.'+q)) for q in('XYZ' if k.endswith('Normal') else 'RGB')],-1).astype(np.float32),posinf=0,neginf=0)
def halton(i,b):
    f=1.;r=0.
    while i>0:f/=b;r+=f*(i%b);i//=b
    return r
from statistics import NormalDist
todo=[k for k in range(n) if not os.path.exists(TMP+f'{k:03d}.npz')]
if todo:
    import bpy,mathutils
    bpy.ops.wm.open_mainfile(filepath=D+'f/woods.blend');S=bpy.context.scene;VL=bpy.context.view_layer;R=S.render;C=S.cycles;R.engine='CYCLES';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',os.cpu_count() or 4))
    C.device='CPU';C.use_denoising=False;C.use_adaptive_sampling=False;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=.01;R.use_persistent_data=True;C.max_bounces=4;C.diffuse_bounces=2;C.glossy_bounces=2;C.transmission_bounces=3;C.transparent_max_bounces=32;C.sample_clamp_indirect=2.5;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False
    S.view_settings.view_transform='Standard';VL.use_pass_z=True;VL.use_pass_mist=True;VL.use_pass_material_index=True;VL.pass_alpha_threshold=.5;R.film_transparent=True;VL.cycles.denoising_store_passes=True
    I_=R.image_settings;I_.media_type='MULTI_LAYER_IMAGE';I_.file_format='OPEN_EXR_MULTILAYER';I_.color_depth='32';m_=S.world.mist_settings;m_.start=0.;m_.depth=110.;m_.falloff='LINEAR'
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.05;cam.data.clip_end=500;cam.data.lens=K['f']*36;R.resolution_x=w;R.resolution_y=h;C.samples=spp;AP=.044/2./2;foc=K['L'];print('open',f'{time.time()-t0:.0f}s',flush=True)
    if CR:R.use_border=True;R.use_crop_to_border=True;R.border_min_x=(CR[0]+.1)/w;R.border_max_x=(CR[2]+.1)/w;R.border_min_y=(h-CR[3]+.1)/h;R.border_max_y=(h-CR[1]+.1)/h
    for k in todo:
        i=k+1;r_=math.sqrt(halton(i,2))*AP;q=2*math.pi*halton(i,3);lx,ly=r_*math.cos(q),r_*math.sin(q);nd=NormalDist(0,.42);jx,jy=nd.inv_cdf(min(max(halton(i,5),.004),.996)),nd.inv_cdf(min(max(halton(i,7),.004),.996))
        e=e0+ro[0]*lx+ro[1]*ly;cam.matrix_world=mathutils.Matrix(np.vstack([np.c_[np.stack([ro[0],ro[1],-ro[2]],1),e],[0,0,0,1]]).tolist());cam.data.shift_x=(jx-lx*fp/foc)/w;cam.data.shift_y=(jy-ly*fp/foc)/w;C.seed=k*7+1+int(T*100);p=TMP+f't_{os.getpid()}';R.filepath=p;bpy.ops.render.render(write_still=True);c=channels(p+'.exr')
        z=next(v for kk,v in c.items() if kk.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or kk=='Z').astype(np.float32);sun,sky,allv,fi,ri=[rgb(c,j) for j in('Combined_sun','Combined_sky','Combined','Combined_fill','Combined_rim')];mi=next(v for kk,v in c.items() if 'Mist' in kk).astype(np.float32);ix=next((v for kk,v in c.items() if 'Material Index' in kk or 'IndexMA' in kk),0*z).astype(np.float32)
        x0,y0,x1,y1=CR or (0,0,w,h);xx,yy=np.meshgrid((np.arange(x0,x1)+.5-w/2)/fp,(np.arange(y0,y1)+.5-h/2)/fp);cs=1/np.sqrt(1+xx*xx+yy*yy);o=dict(fill=fi.astype(np.float16),rim=ri.astype(np.float16),m=(mi*110*cs).astype(np.float16),sun=sun.astype(np.float16),sky=sky.astype(np.float16),air=np.maximum(allv-sun-sky-fi-ri,0).astype(np.float16),z=np.minimum(z,6e4).astype(np.float16),alb=(rgb(c,'Denoising Albedo')*255).clip(0,255).astype(np.uint8),nor=(rgb(c,'Denoising Normal')*127).clip(-127,127).astype(np.int8),ix=ix.clip(0,255).astype(np.uint8))
        np.savez(TMP+'w.tmp.npz',**o);os.replace(TMP+'w.tmp.npz',TMP+f'{k:03d}.npz');os.remove(p+'.exr');print('pass',k+1,'of',n,f'{time.time()-t0:.0f}s',flush=True)
# ---- all passes together: the steps of scenes/woods/mist.py that belong to the things themselves, not to the mist
import cv2,mist as MI
k_=dict(MI.K);SUNC=np.array([k_['sunr'],k_['sung'],k_['sunb']])*k_['sun'];SKYC=np.array([k_['sr'],k_['sg'],k_['sb']])*k_['sky'];sm=MI.sm_;Rn=ro;dim=math.exp(-k_['att']*.045*30);SE,SR,SF=P0.EYE.copy(),P0.look(),P0.FPX/P0.W;fs=[TMP+f'{k:03d}.npz' for k in range(n)]
Z=[(lambda z:(z['m'].astype(np.float32),np.minimum(z['z'].astype(np.float32),1e3)))(np.load(q)) for q in fs];q1=np.stack([m/np.maximum(z,.1) for m,z in Z]);q2=np.stack([z for _,z in Z]);whole=(np.median(q1,0)>.93)|((np.percentile(q1,75,axis=0)>.93)&(q2.max(0)<1.18*q2.min(0)))|(np.percentile(q2,90,axis=0)<1.06*np.percentile(q2,10,axis=0));del Z,q1,q2      # some rays of the mist pass are lost (above all in water): where the plain distance is sure, take that
o=al_=no=0;D3=[];SW=0;WA=0;x0,y0,x1,y1=CR or (0,0,w,h);XY=np.stack(np.meshgrid((np.arange(x0,x1)+.5)/w-.5,.5*h/w-(np.arange(y0,y1)+.5)/w),-1).astype(np.float32)/K['f'];f3=lambda v:v.astype(np.float32)
for q in fs:
    z=np.load(q);dep=np.where(whole|(z['m']<.4),np.minimum(z['z'],100),np.minimum(z['m'],z['z'])).astype(np.float32);D9=np.minimum(dep,95)[...,None];X=f3(e0)+D9*(XY[...,:1]*f3(Rn[0])+XY[...,1:]*f3(Rn[1])+f3(Rn[2]));al,rho=MI.off_axis(X);s3=(X-SE)@SR.T;zz=np.maximum(s3[...,2],.5);cx,cy=s3[...,0]/zz*SF,s3[...,1]/zz*SF
    su=z['sun']*SUNC*dim*MI.shade(k_,al,rho)[...,None]*(1-k_['corner']*(1-sm(-.5+60/1920,-.5+230/1920,cx))*(1-sm(-.12,-.05,cy))*sm(.5,2.,s3[...,2]))[...,None];hero=(np.linalg.norm(X-P0.FLOWER,axis=-1)<.09)[...,None];cap=np.where(hero,12.,k_['soft']);su=np.where(hero,su*k_['hero']*np.array([1.25,k_['hg'],k_['hb']]),su);lu=su.max(-1,keepdims=True);kn=cap*.5;su=su*(np.where(lu<kn,lu,kn+kn*(1-np.exp(-(lu-kn)/kn)))/np.maximum(lu,1e-6))
    q_=su+z['sky']*SKYC+z['air']*(k_['afar']+(k_['air']-k_['afar'])*(1-sm(13,30,dep-(K['L']-8.7))))[...,None]+z['fill']*np.array([k_['fr'],k_['fg'],k_['fb']])*k_['fill']+z['rim']*SUNC*dim*k_['rim'];o=o+q_;al_=al_+z['alb']/255.;no=no+z['nor']/127.;D3.append(np.minimum(dep,100));SW=SW+np.where(z['ix']==1,.5,np.where(z['ix']==2,1.,0.));WA=WA+(z['ix']==9)
I=MI.denoise(o/n,al_/n,no/n);D3=np.stack(D3);z=np.median(D3,0).astype(np.float32);z=cv2.medianBlur(z,3 if w>=1600 else 5);zf=(-45*np.log(np.clip(np.exp(-D3/45).mean(0),1e-3,1))).astype(np.float32);zm=cv2.medianBlur(zf,3);zf=np.where(zf<.86*zm,zm,zf)
s=np.where(WA/n>.5,255,(SW/n*200)).clip(0,255).astype(np.uint8);np.savez_compressed(OUT+'.tmp.npz',I=np.maximum(I,0).astype(np.float16),z=z.astype(np.float16),zf=zf.astype(np.float16),s=s,**({'crop':np.array([x0,y0,w,h]),'raw':(o/n).astype(np.float16)} if CR else {}));os.replace(OUT+'.tmp.npz',OUT)
if 'keep' not in a:shutil.rmtree(TMP)
import resource;print('key',T,'whole',round(os.path.getsize(OUT)/1e6,1),'MB',f'{time.time()-t0:.0f}s','memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
