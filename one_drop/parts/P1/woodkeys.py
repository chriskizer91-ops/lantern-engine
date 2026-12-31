"""key pictures of the wood for the final of P1: sharp, without mist, one picture for every layer (what stands behind something is drawn too, so nothing has to be guessed when the camera moves).
   python3 woodkeys.py LAYERS T,T,… [w=1920] [over=1.08] [spp=48] [minutes=24] [out=wood]      LAYERS: F wood · T great trunk · I ivy on it · W wisteria · H the small shoot with the flower (hero_shoot of still 03)      → data/parts/P1/f/<out>/<layer><T*1000>.exr : c light × cover, a cover, z distance ahead (m)
   Tests: box=x0,x1,y0,y1 (shares of the picture), blend=woods_plain"""
import sys,os,math,time,numpy as np;t0=time.time();H=os.environ.get('ONEDROP','/home/user/lantern-engine/one_drop');DAT=os.environ.get('ONEDROP_DATA',H+'/data')+'/parts/P1/f/';sys.path[:0]=[H+'/parts/P1',H+'/scenes/woods',H]
A=sys.argv[1:];a=dict(x.split('=') for x in A if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));DIR=DAT+a.get('out','wood')+'/';os.makedirs(DIR,exist_ok=True)
import path as WAY;name=lambda l,T:DIR+f'{l}{round(T*1000):05d}.exr';TS=[float(x) for x in A[1].split(',')];TODO=[(l,T) for T in TS for l in A[0] if not os.path.exists(name(l,T))]
if not TODO:print('all there');sys.exit()
import bpy,mathutils,OpenEXR,surf
bpy.ops.wm.open_mainfile(filepath=DAT+a.get('blend','woods')+'.blend');S=bpy.context.scene;VL=bpy.context.view_layer;R=S.render;C=S.cycles;R.engine='CYCLES';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',os.cpu_count()))
C.device='CPU';C.use_denoising=False;C.use_adaptive_sampling=False;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.5;R.use_persistent_data=True;C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=2;C.transmission_bounces=4;C.transparent_max_bounces=48;C.sample_clamp_indirect=2.5;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False;C.debug_use_spatial_splits=False
S.view_settings.view_transform='Standard';VL.use_pass_z=True;VL.use_pass_mist=True;VL.pass_alpha_threshold=.5;R.film_transparent=True;VL.cycles.denoising_store_passes=True;m_=S.world.mist_settings;m_.start=0.;m_.depth=110.;m_.falloff='LINEAR'
OVER=gf('over',1.08);W_=round(gf('w',1920)*OVER/2)*2;H_=round(W_*804/1920/2)*2;R.resolution_x=W_;R.resolution_y=H_;R.resolution_percentage=100;C.samples=gf('spp',48);x0,x1,y0,y1=0,W_,0,H_
if 'box' in a:b=[float(v) for v in a['box'].split(',')];x0,x1,y0,y1=round(b[0]*W_),round(b[1]*W_),round(b[2]*H_),round(b[3]*H_);R.use_border=True;R.use_crop_to_border=True;R.border_min_x=(x0+.1)/W_;R.border_max_x=(x1+.1)/W_;R.border_min_y=(H_-y1+.1)/H_;R.border_max_y=(H_-y0+.1)/H_
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.05;cam.data.clip_end=500
q=R.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='32';tmp=f'{DIR}tmp_{os.getpid()}.exr';print('open',round(time.time()-t0,1),flush=True);import resource
last=0
for l,T in TODO:
    if os.path.exists(name(l,T)):continue
    if time.time()-t0+last>gf('minutes',24.)*60:print('time is up');break
    t=time.time();c=dict(WAY.at(T));c['tan']*=OVER;M=np.eye(4);M[:3,0]=c['R'][0];M[:3,1]=c['R'][1];M[:3,2]=-c['R'][2];M[:3,3]=c['eye'];cam.matrix_world=mathutils.Matrix(M.tolist());cam.data.angle=2*math.atan(c['tan']);C.seed=(int(T*997)*5+'FTIWH'.index(l))%99991
    for o in bpy.data.objects:
        if 'layer' in o:k_=o['layer'];k_='H' if k_=='-' else k_;o.is_holdout=k_ in dict(F='',T='F',I='FT',W='F',H='FTI')[l];o.visible_camera=k_==l or o.is_holdout                 # what stands in front cuts the layer out; what stands behind is drawn in its own layer, whole
    R.filepath=tmp;bpy.ops.render.render(write_still=True);ch={}
    for r in OpenEXR.File(tmp,separate_channels=True).parts:ch.update({k:v.pixels for k,v in r.channels.items()})
    os.remove(tmp);t1=time.time();rgb=lambda k,x='RGB':np.nan_to_num(np.stack([next(v for n,v in ch.items() if n.endswith(k+'.'+j)) for j in x],-1).astype(np.float32),posinf=0,neginf=0);al=rgb('Combined','RGBA');cov=np.clip(al[...,3],0,1);z=np.minimum(next(v for k,v in ch.items() if k.endswith(('ViewLayer.Depth.Z','ViewLayer.Depth.V')) or k=='Z').astype(np.float32),400);mi=next(v for k,v in ch.items() if 'Mist' in k).astype(np.float32)
    x=(np.arange(x0,x1)+.5-W_/2)/(W_/2)*c['tan'];y=(np.arange(y0,y1)+.5-H_/2)/(W_/2)*c['tan'];cs=1/np.sqrt(1+x[None]**2+y[:,None]**2)
    if l=='F':mi=mi*110*cs;dep=np.where(mi<.9*z,z,mi)                                                       # the mean distance is wrong where the moss lets a ray fall through
    else:dep=np.where(cov>.02,np.clip((mi-(1-cov))/np.maximum(cov,.02),0,1)*110*cs,0)
    L={k:rgb('Combined_'+k) for k in('sun','sky','fill','rim')};L['air']=np.maximum(al[...,:3]-sum(L.values()),0);I=surf.surface(L,np.where(dep>0,dep,50.),c,rgb('Denoising Albedo'),rgb('Denoising Normal','XYZ'),(x0,y0,W_,H_));cov=np.where((l!='F')&(cov<.5)&(I.max(-1)<.0015*cov),0,cov);surf.store(name(l,T),I,cov,dep,(x0,y0,W_,H_))
    print('WOOD',l,T,'d',round(c['d'],2),'drawn',round(t1-t,1),'all',round(time.time()-t,1),'s',round(os.path.getsize(name(l,T))/1e6,1),'MB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',flush=True);last=time.time()-t
if os.path.exists(DIR+'then.txt'):                                                                                                                       # more to do in the same turn of the queue: one command a line, taken off the list
    q=[x for x in open(DIR+'then.txt').read().split('\n') if x.strip()]
    if q:open(DIR+'then.txt','w').write('\n'.join(q[1:]));sys.stdout.flush();os.execvp('sh',['sh','-c',q[0]])
