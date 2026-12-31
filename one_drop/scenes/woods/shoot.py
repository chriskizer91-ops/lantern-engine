"""photographs woods.blend.
   python3 shoot.py W H PASSES SPP TAG [FIRST]    PASSES pictures of SPP rays a point, each through its own spot of the lens and its own spot of the pixel, kept apart
                                                  (light of the sun, light of the sky, distance), so that the mist can be put in afterwards, exactly, in seconds
   python3 shoot.py sun N                         the wood seen from the sun, N times across its disc: the shadows in the mist"""
import bpy,sys,os,math,numpy as np,mathutils,time,resource,atexit;atexit.register(lambda:print('most memory',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB',f'{time.time()-T:.0f}s'));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import place as P0
DW='/home/user/lantern-engine/one_drop/data/woods/';T=time.time();bpy.ops.wm.open_mainfile(filepath=DW+os.environ.get('BLEND','woods.blend'));S=bpy.context.scene;VL=bpy.context.view_layer;R=S.render;C=S.cycles;R.engine='CYCLES';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',4))
C.use_denoising=False;C.use_adaptive_sampling=False;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=.01;R.use_persistent_data=True;C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=2;C.transmission_bounces=4;C.transparent_max_bounces=48;C.sample_clamp_indirect=2.5;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False;C.debug_use_spatial_splits=False
S.view_settings.view_transform='Standard';VL.use_pass_z=True;VL.use_pass_mist=True;VL.pass_alpha_threshold=.5;R.film_transparent=True
I_=R.image_settings;I_.media_type='MULTI_LAYER_IMAGE';I_.file_format='OPEN_EXR_MULTILAYER';I_.color_depth='32';I_.exr_codec='ZIPS' if 'ZIPS' in [e.identifier for e in I_.bl_rna.properties['exr_codec'].enum_items] else 'ZIP'
if S.world:m_=S.world.mist_settings;m_.start=0.;m_.depth=110.;m_.falloff='LINEAR'                                          # the mist pass: the mean distance of what a point shows, edges of leaves included
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_width=P0.WIDE;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.05;cam.data.clip_end=500
def channels(p):
    import OpenEXR;f=OpenEXR.File(p,separate_channels=True);return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def rgb(c,k):return np.stack([next(v for n,v in c.items() if n.endswith(k+'.'+q)) for q in('XYZ' if k.endswith('Normal') else 'RGB')],-1).astype(np.float32)
if sys.argv[1]=='sun':
    n=int(sys.argv[2]);X=74.;Z=22.;w=int(os.environ.get('SUNW',4096));h=int(w*Z/X);cam.data.type='ORTHO';cam.data.ortho_scale=X;R.resolution_x=w;R.resolution_y=h;C.samples=1;C.max_bounces=0;C.pixel_filter_type='BOX';VL.use_pass_combined=True;mid=np.array([1.,16.,3.]);D=[];s0=P0.SUN
    a=np.cross(s0,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(a,s0);E=[]
    for k in range(n):
        q=math.sqrt((k+.5)/n)*math.radians(.265);f=k*2.39996;s=s0+a*q*math.cos(f)+b*q*math.sin(f);s/=np.linalg.norm(s);x=np.cross(s*-1,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,-s);M=np.stack([x,y,s],1);e=mid+s*95;cam.matrix_world=mathutils.Matrix(np.vstack([np.c_[M,e],[0,0,0,1]]).tolist());R.filepath=f'{DW}tmp_sun';R.image_settings.file_format='OPEN_EXR_MULTILAYER';bpy.ops.render.render(write_still=True);c=channels(f'{DW}tmp_sun.exr');d=next(v for kk,v in c.items() if kk.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or kk=='Z').astype(np.float32);d=np.where(d>400,1e4,d);D.append(d.astype(np.float16) if 0 else d);E.append(np.concatenate([e,x,y,-s]));print('sun',k,d.shape,f'{time.time()-T:.0f}s',flush=True)
    np.savez(DW+os.environ.get('SUNF','sun.npz'),d=np.stack(D),e=np.stack(E),X=X,Z=Z);os.remove(DW+'tmp_sun.exr');sys.exit()
w,h,n,spp,tag=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];first=int(sys.argv[6]) if len(sys.argv)>6 else 0;F=DW+f'pass_{tag}/';os.makedirs(F,exist_ok=True)
VL.cycles.denoising_store_passes=True;R.resolution_x=w;R.resolution_y=h;C.samples=spp;fp=P0.FPX*w/P0.W;ro=P0.look();cam.data.lens=P0.LENS;FN=float(os.environ.get('FN','2.0'));AP=P0.LENS/1000/FN/2;foc=float((P0.FLOWER-P0.EYE)@ro[2])
CR=[int(v) for v in os.environ['CROP'].split(',')] if 'CROP' in os.environ else None                          # CROP=x0,y0,x1,y1 : draw only this part again and set it into the pictures that are there
if CR:R.use_border=True;R.use_crop_to_border=True;R.border_min_x=(CR[0]+.1)/w;R.border_max_x=(CR[2]+.1)/w;R.border_min_y=(h-CR[3]+.1)/h;R.border_max_y=(h-CR[1]+.1)/h
def halton(i,b):
    f=1.;r=0.
    while i>0:f/=b;r+=f*(i%b);i//=b
    return r
from statistics import NormalDist
for k in range(first,first+n):
    f=F+f'{k:03d}.npz'
    if os.path.exists(f) and not CR:continue
    i=k+1;a=math.sqrt(halton(i,2))*AP;q=2*math.pi*halton(i,3);lx,ly=a*math.cos(q),a*math.sin(q);nd=NormalDist(0,.42);jx,jy=nd.inv_cdf(min(max(halton(i,5),.004),.996)),nd.inv_cdf(min(max(halton(i,7),.004),.996))
    e=P0.EYE+ro[0]*lx+ro[1]*ly;M=np.stack([ro[0],ro[1],-ro[2]],1);cam.matrix_world=mathutils.Matrix(np.vstack([np.c_[M,e],[0,0,0,1]]).tolist())
    cam.data.shift_x=(jx-lx*fp/foc)/w;cam.data.shift_y=(jy-ly*fp/foc)/w;C.seed=k*7+1;R.filepath=DW+f'tmp_{tag}_{first}';bpy.ops.render.render(write_still=True);c=channels(DW+f'tmp_{tag}_{first}.exr')
    if k==first:print(list(c)[:60],flush=True)
    z=next(v for kk,v in c.items() if kk.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or kk=='Z').astype(np.float32);sun=rgb(c,'Combined_sun');sky=rgb(c,'Combined_sky');allv=rgb(c,'Combined');has=any('Combined_fill' in q for q in c);fi=rgb(c,'Combined_fill') if has else 0*sun;ri=rgb(c,'Combined_rim') if has else 0*sun;mi=next(v for kk,v in c.items() if 'Mist' in kk).astype(np.float32);xx,yy=np.meshgrid((np.arange(w)+.5-w/2)/fp,(np.arange(h)+.5-h/2)/fp);cs=1/np.sqrt(1+xx*xx+yy*yy);cs=cs[CR[1]:CR[3],CR[0]:CR[2]] if CR else cs;O=dict(fill=fi.astype(np.float16),rim=ri.astype(np.float16),m=(mi*110*cs).astype(np.float16),sun=sun.astype(np.float16),sky=sky.astype(np.float16),air=np.maximum(allv-sun-sky-fi-ri,0).astype(np.float16),z=np.minimum(z,6e4).astype(np.float16),alb=(rgb(c,'Denoising Albedo')*255).clip(0,255).astype(np.uint8),nor=(rgb(c,'Denoising Normal')*127).clip(-127,127).astype(np.int8),j=np.array([lx,ly,jx,jy,foc]))
    if CR:
        B={q:v.copy() for q,v in np.load(f).items()} if os.path.exists(f) else {q:np.zeros((h,w)+v.shape[2:],v.dtype) if q!='j' else v for q,v in O.items()}
        for q in[q for q in O if q!='j']:assert O[q].shape[:2]==(CR[3]-CR[1],CR[2]-CR[0]),O[q].shape;B[q][CR[1]:CR[3],CR[0]:CR[2]]=O[q]
        O=B
    np.savez(f,**O);print(k,f'{time.time()-T:.0f}s',flush=True)
try:os.remove(DW+f'tmp_{tag}_{first}.exr')
except OSError:pass
