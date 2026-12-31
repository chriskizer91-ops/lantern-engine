"""key pictures from Blender for P8, each with a map of where every pixel lies in the world.
   python3 keys.py eye|whole|flower OUT leg:h,leg:h… (or leg:all) [w=960] [spp=12] [minutes=9]     → data/parts/P8/OUT/<leg>_<h*1000>.exr (light) and .npz (place, thing). mirrored like the scenes; read by keysread.py. carries on where it stopped
   eye: the moth's head without wings, as in still 14. whole: all of the moth. flower: no moth. all inside the flower builder's scene as snapped by the moth builder (the same plant and light as 01 and 02)"""
import sys,os,math,time,json,numpy as np;H='/home/user/lantern-engine/one_drop';ME=H+'/scenes/moth';SN=H+'/data/moth/snap';FL=SN+'/code';FD=SN;PART=H+'/parts/P8'
t0=time.time();A=sys.argv[1:];what,OUT=A[0],A[1];a=dict(x.split('=') for x in A[3:] if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));R=f'{H}/data/parts/P8/{OUT}/';os.makedirs(R,exist_ok=True)
sys.path[:0]=[PART,ME];import path as WAY;TS=[(int(x.split(':')[0]),h) for x in A[2].split(',') for h in (WAY.KEYS[int(x.split(':')[0])] if x.endswith('all') else [float(x.split(':')[1])])];TS=[t for t in TS if not os.path.exists(R+WAY.name(*t)+'.npz')]
if not TS:print('all there');sys.exit()
import bpy,mathutils
W_=gf('w',960);H_=round(W_*804/1920);spp=gf('spp',12);LT=gf('light',1)
src=open(FL+'/scene.py').read().replace("H+'/scenes/flower'",repr(FL)).replace("H+'/data/flower'",repr(FD));i=src.index('# ---------------------------------------------------------------- the lens');mode='drop' if what=='eye' or a.get('fine') else 'flower';sys.argv=['scene.py',mode,f'w={W_}',f'spp={spp}']+[x for x in A if x in('coarse','bare','nomnee')];G={'__name__':'flowerscene','__file__':FL+'/scene.py'};exec(compile(src[:i],FL+'/scene.py','exec'),G);S=G['S']
for k in('DW','P','d'):G.pop(k,None)
if what!='flower' or 'nofly' in A:
    for ob in [q for q in bpy.data.objects if q.name=='moth']:bpy.data.objects.remove(ob)
for ob in bpy.data.objects:ob.pass_index=12 if ob.name.startswith('far') else 11 if ob.name.startswith('drop') else 13 if ob.name.startswith('moth') else 10
SH=None;EMI=None
if what!='flower':
    sys.modules.pop('bl',None);sys.path.insert(0,ME);sys.modules.pop('body',None);import moth;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=3
    o=dict(mirror=True,whole=what!='eye',card=.45 if what=='eye' else .60,glow=.30);o.update({k:(float(v) if v.replace('.','',1).replace('-','',1).isdigit() else v) for k,v in a.items() if k in('thin','thinb')});M=moth.build(o)
    IDX=dict(wool=1,skin=1,loose=1,mothdew=1,eye=4,feeler=2,feelerscales=2,feelerhair=2,leg=5,leghair=5,spur=5,claw=5,belly=6,bellywool=6,wing=3,winghair=3,fringe=3)
    for ob in M['obj']:ob.pass_index=IDX.get(ob.name.split('.')[0],1)
    LG=[ob for ob in M['obj'] if ob.name.split('.')[0] in('leg','leghair','spur','claw')];STEP=[]
    if what=='whole':
        n5=len(LG)//5;STEP=LG[3*n5:4*n5]
        for ob in STEP:ob.pass_index=7
    card=bpy.data.objects.get('card');glow=[n for n in bpy.data.materials['eye'].node_tree.nodes if n.type=='EMISSION'][0];ms=glow.inputs['Strength'].links[0].from_node;gsock=ms.inputs[1]                      # the ember's strength is the last number of the multiplication
    assert abs(gsock.default_value-.30)<1e-5,gsock.default_value
    if what=='whole':                                                                                                   # the shade of the wings on the wool comes on slowly (still 14 is drawn without wings)
        SH=[];fur=bpy.data.materials['fur'];wf=fur.copy();wf.name='wingfur'
        for ob in M['obj']:
            if ob.name.split('.')[0] in('winghair','fringe'):ob.data.materials.clear();ob.data.materials.append(wf)
        for m in [wf]+[q for q in bpy.data.materials if q.name in('wingfore','winghind')]:
            t=m.node_tree;out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];s=out.inputs[0].links[0].from_socket;lp=t.nodes.new('ShaderNodeLightPath');mx=t.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';t.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);t.links.new(lp.outputs['Is Diffuse Ray'],mx.inputs[1]);ml=t.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY';t.links.new(mx.outputs[0],ml.inputs[0]);tr=t.nodes.new('ShaderNodeBsdfTransparent');mi=t.nodes.new('ShaderNodeMixShader');t.links.new(ml.outputs[0],mi.inputs[0]);t.links.new(s,mi.inputs[1]);t.links.new(tr.outputs[0],mi.inputs[2]);t.links.new(mi.outputs[0],out.inputs[0]);SH.append(ml.inputs[1])
S.render.use_persistent_data=True;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
c=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',c);S.collection.objects.link(co);S.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.clip_start=.5;c.clip_end=1e6;MI=np.array([-1.,1,1])
def aim(q):
    eye,l=q['eye']*MI,q['look']*MI;z=-l;x=np.cross([0,0,1.],z);x/=np.linalg.norm(x);y=np.cross(z,x);X=np.eye(4);X[:3,0]=x;X[:3,1]=y;X[:3,2]=z;X[:3,3]=eye;co.matrix_world=mathutils.Matrix(X.tolist());c.angle=math.radians(q['fov']);c.dof.use_dof=True;c.dof.focus_distance=q['foc'];c.dof.aperture_fstop=c.lens*1e-3/(2*q['ap'])
vl=bpy.context.view_layer;q=S.render.image_settings
import OpenEXR
def light(f):
    vl.use_pass_position=vl.use_pass_object_index=False;S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=14;q.media_type='IMAGE';q.file_format='OPEN_EXR';q.color_depth='16';q.color_mode='RGB';S.render.filepath=f+'.tmp.exr';bpy.ops.render.render(write_still=True);os.replace(f+'.tmp.exr',f)
def place(f):
    vl.use_pass_position=vl.use_pass_object_index=True;S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.max_bounces=0;c.dof.use_dof=False;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='32';S.render.filepath=f+'.tmp.exr';bpy.ops.render.render(write_still=True)
    ch={}
    for p in OpenEXR.File(f+'.tmp.exr',separate_channels=True).parts:ch.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in p.channels.items()})
    k=lambda s:next(v for n,v in ch.items() if n.lower().replace(' ','').startswith(s));P=np.stack([k('position.x'),k('position.y'),k('position.z')],-1).astype(np.float32);I=np.round(next(v for n,v in ch.items() if 'ndex' in n)).astype(np.uint8);P[~np.isfinite(P)]=0;np.savez(f[:-6]+'.npz' if f.endswith('_p.exr') else f,P=P,I=I);os.remove(f+'.tmp.exr')
print('built',round(time.time()-t0,1),'s',flush=True);import resource;last=0
for leg,Hh in TS:
    if time.time()-t0+last>gf('minutes',9.)*60:print('time is up');break
    t=time.time();Q=WAY.camh(leg,Hh);aim(Q);n=WAY.name(leg,Hh)
    if what!='flower':
        w=np.clip(math.log(Q['h']/8.)/math.log(15.),0,1);gsock.default_value=gf('glow',.30*(1-w)+.02*w if what=='whole' else .30)
        if what=='whole':
            for ob in STEP:ob.location=(WAY.foot(Hh)*MI).tolist()
            card.data.energy=(.45+.15*w)*1e6
            for s in SH:s.default_value=1-w*w*(3-2*w)
    if LT:light(R+n+'.exr')
    t1=time.time();place(R+n+'_p.exr');last=time.time()-t;print('KEY',leg,round(Hh,3),'light',round(t1-t,1),'place',round(time.time()-t1,1),'s',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',flush=True)
