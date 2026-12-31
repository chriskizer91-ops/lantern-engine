"""key pictures of the wood for P1, sharp (a pinhole), without mist, each with its distances.
   BLEND=woods_y.blend python3 heavy.py 5 2 -- python3 woodskeys.py T,T,… [w=960] [spp=8] [minutes=9]     → data/parts/P1/woods/<T*1000>.npz : c light of all surfaces, z distance ahead (m)
   The shoot and the flower of still 03 are left out (plantkeys.py draws them) unless `flower` is given."""
import sys,os,math,time,numpy as np;t0=time.time();H='/home/user/lantern-engine/one_drop';OUT=H+'/data/parts/P1/';sys.path[:0]=[H+'/parts/P1',H+'/scenes/woods',H]
A=sys.argv[1:];a=dict(x.split('=') for x in A if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));DIR=OUT+a.get('dir','woods')+'/';os.makedirs(DIR,exist_ok=True)
import path as WAY,place as P0;name=lambda T:DIR+f'{round(T*1000):05d}.npz';TS=[T for T in map(float,A[0].split(',')) if not os.path.exists(name(T))]
if not TS:print('all there');sys.exit()
import bpy,mathutils;import mix
bpy.ops.wm.open_mainfile(filepath=H+'/data/woods/'+os.environ.get('BLEND','woods_y.blend'));S=bpy.context.scene;VL=bpy.context.view_layer;R=S.render;C=S.cycles;R.engine='CYCLES';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',2))
C.use_denoising=False;C.use_adaptive_sampling=False;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.5;R.use_persistent_data=True;C.max_bounces=gf('b',4);C.diffuse_bounces=2;C.glossy_bounces=2;C.transmission_bounces=2;C.transparent_max_bounces=64;C.sample_clamp_indirect=2.5;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False
VL.use_pass_z=True;VL.use_pass_mist=True;VL.pass_alpha_threshold=.5;R.film_transparent=True;VL.cycles.denoising_store_passes=True;m_=S.world.mist_settings;m_.start=0.;m_.depth=110.;m_.falloff='LINEAR'
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.05;cam.data.clip_end=500;W_=gf('w',960);H_=round(W_*804/1920);R.resolution_x=W_;R.resolution_y=H_;C.samples=gf('spp',8)
if 'flower' not in A:
    for o in bpy.data.objects:
        if o.name.startswith('hero_shoot'):o.visible_camera=False
print('open',round(time.time()-t0,1),flush=True);last=0
for T in TS:
    if os.path.exists(name(T)):continue
    if time.time()-t0+last>gf('minutes',9.)*60:print('time is up');break
    t=time.time();c=WAY.at(T);M=np.eye(4);M[:3,0]=c['R'][0];M[:3,1]=c['R'][1];M[:3,2]=-c['R'][2];M[:3,3]=c['eye'];cam.matrix_world=mathutils.Matrix(M.tolist());cam.data.angle=2*math.atan(c['tan']);C.seed=int(T*997)
    q=R.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='32';f=f'{OUT}tmpw_{os.getpid()}.exr';R.filepath=f;bpy.ops.render.render(write_still=True)
    import OpenEXR;ch={}
    for r in OpenEXR.File(f,separate_channels=True).parts:ch.update({k:v.pixels for k,v in r.channels.items()})
    os.remove(f);rgb=lambda k,x='RGB':np.nan_to_num(np.stack([next(v for n,v in ch.items() if n.endswith(k+'.'+j)) for j in x],-1).astype(np.float32),posinf=0,neginf=0);t1=time.time()
    z=next(v for k,v in ch.items() if k.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or k=='Z').astype(np.float32);mi=next(v for k,v in ch.items() if 'Mist' in k).astype(np.float32);x=(np.arange(W_)+.5-W_/2)/(W_/2)*c['tan'];y=(np.arange(H_)+.5-H_/2)/(W_/2)*c['tan'];cs=1/np.sqrt(1+x[None]**2+y[:,None]**2);mi=mi*110*cs;z=np.minimum(z,400);dep=np.where(mi<.9*z,z,mi)                                       # the mean distance is wrong where the moss lets a ray fall through
    L={k:rgb('Combined_'+k) for k in('sun','sky','fill','rim')};al=rgb('Combined');L['air']=np.maximum(al-sum(L.values()),0);alb=rgb('Denoising Albedo');nor=rgb('Denoising Normal','XYZ');np.savez(name(T),c=mix.surface(L,dep,c,alb,nor).astype(np.float16),z=dep.astype(np.float32));last=time.time()-t;print('WOOD',T,'d',round(c['d'],2),'drawn',round(t1-t,1),'all',round(last,1),'s',flush=True)
