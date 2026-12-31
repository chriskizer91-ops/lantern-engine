"""the two moth pictures, drawn inside the flower builder's own scene, so that plant, dew, woods and light are the very ones of 01 and 02.
   python3 shot.py eye|whole|only [w=1920] [spp=16] [out=name] [raw passes= minutes=] [box=x0,x1,y0,y1] …    linear light → data/moth/r/<name>…  (mirrored, like the flower scene; finish.py turns it round)
   the plant is a snapshot in data/moth/snap (snap.sh takes a fresh one); the word live uses the flower builder's files as they are now
   only: the moth alone in the same light (quick looks)"""
import sys,os,math,time,numpy as np;H='/home/user/lantern-engine/one_drop';ME=H+'/scenes/moth';SN=H+'/data/moth/snap';LIVE='live' in sys.argv;FL=H+'/scenes/flower' if LIVE else SN+'/code';FD=H+'/data/flower' if LIVE else SN;sys.path[:0]=[ME]
A=sys.argv[1:];what=A[0];a=dict(x.split('=') for x in A[1:] if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));R=H+'/data/moth/r/';os.makedirs(R,exist_ok=True)
import bpy,mathutils
W_=gf('w',1920);H_=round(W_*804/1920);spp=gf('spp',16);SHOT=dict(eye=dict(high=8.0,dist=156.,tx=1.6,tz=1.05,ap=2.4,front=1.05,pan=2.3),whole=dict(high=120.,dist=600.,tx=9.,tz=-10.,ap=9.,front=0.,pan=0.),only=dict(high=120.,dist=600.,tx=-14.,tz=-22.,ap=0.,front=0.,pan=0.))[what];s=lambda k:gf(k,SHOT[k])
if what!='only':
    src=open(FL+'/scene.py').read().replace("H+'/scenes/flower'",repr(FL)).replace("H+'/data/flower'",repr(FD));i=src.index('# ---------------------------------------------------------------- the lens');sys.argv=['scene.py','drop' if what=='eye' else 'flower',f'w={W_}',f'spp={spp}','raw']+[x for x in A[1:] if x in('coarse','bare','nomnee')]+[f'{k}={v}' for k,v in a.items() if k in('b','clamp','sun','sky')];G={'__name__':'flowerscene','__file__':FL+'/scene.py'};exec(compile(src[:i],FL+'/scene.py','exec'),G);S=G['S'];del src
    for k in('DW','P','d'):G.pop(k,None)
else:
    from bl import *;fresh();S=setup(W_,H_,spp,0,denoise='raw' not in A);w=bpy.data.worlds.new('w');S.world=w;n=Nodes('',w.node_tree);im=bpy.data.images.load(FD+'/maps/world.exr');im.colorspace_settings.name='Non-Color';e=n.node('ShaderNodeTexEnvironment',image=im);bg=n.node('ShaderNodeBackground',[e,1.]);o=n.node('ShaderNodeOutputWorld');n.t.links.new(bg.outputs[0],o.inputs[0]);import importlib.util as iu;sys.path.append(FL);import grow as G0
    l=bpy.data.lights.new('sun','SUN');l.energy=7.5;l.color=(1.,.68,.38);l.angle=math.radians(.53);so=bpy.data.objects.new('sun',l);so.rotation_euler=mathutils.Vector(G0.SUN.tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
for ob in [q for q in bpy.data.objects if q.name=='moth']:bpy.data.objects.remove(ob)                                                              # the one that flies in 01 and 02 is this one
for k in('bl',):sys.modules.pop(k,None)
sys.path.insert(0,ME);sys.modules.pop('body',None);import moth;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=3
o={k:(float(v) if v.replace('.','',1).replace('-','',1).isdigit() else v) for k,v in a.items()};o.update(mirror=True,whole=what!='eye');o.setdefault('card',.45 if what=='eye' else .60);o.setdefault('glow',.30 if what=='eye' else .02);M=moth.build(o);E=M['E']
from bl import camera,shoot
pit=math.radians(3.);pan=math.radians(s('pan'));look=np.array([-math.sin(pan)*math.cos(pit),math.cos(pan)*math.cos(pit),-math.sin(pit)]);to=(E if what=='eye' else np.array([-6.9,-1.2,-.1]))+[s('tx'),0,s('tz')];eye=to-look*s('dist');fov=2*math.degrees(math.atan(s('high')/2*1920/804/s('dist')));mir=np.array([-1.,1,1]);camera(eye*mir,to*mir,fov=fov,focus=s('dist')-s('front'),aperture=s('ap'))
name=a.get('out','q')
import gc;gc.collect()
import pickle;V=[];T=[];k=0
for v,f in M['solid']:t=np.concatenate([f[:,[0,1,2]],f[f[:,2]!=f[:,3]][:,[0,2,3]]]) if f.shape[1]==4 else f;V.append(v);T.append(t+k);k+=len(v)
rt=np.cross(look*mir,[0,0,1.]);pickle.dump(dict(eye=eye*mir,to=to*mir,look=look*mir,right=rt/np.linalg.norm(rt),dist=s('dist'),high=s('high'),ap=s('ap'),foc=s('dist')-s('front'),spark=M['spark'],V=np.concatenate(V),T=np.concatenate(T),T0=M['T0'],MR=M['MR']),open(R+name+'_cam.pkl','wb'));del V,T,M
if 'box' in a:x0,x1,y0,y1=map(float,a['box'].split(','));x0,x1=1-x1,1-x0;S.render.use_border=True;S.render.use_crop_to_border='crop' in A;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
import resource;gb=lambda:round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2)
if 'raw' not in A:S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';t=time.time();shoot(R+name+'.exr');print('PICTURE',round(time.time()-t,1),'s',gb(),'GB')
else:                                                                                                                   # full pictures in passes: finish.py adds them up. carries on where it stopped
    vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True;S.render.use_persistent_data=True;q=S.render.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='16';fo=R+name;os.makedirs(fo,exist_ok=True);lim=gf('minutes',9.)*60;T0=time.time();k=0;last=0
    while k<gf('passes',8):
        f=f'{fo}/{k:03d}.exr'
        if not os.path.exists(f):
            if time.time()-T0+last>lim:print('time is up');break
            t=time.time();S.cycles.seed=1000+k;shoot(fo+'/tmp.exr');os.replace(fo+'/tmp.exr',f);last=time.time()-t;print('PASS',k,round(last,1),'s',gb(),'GB',flush=True)
        k+=1
