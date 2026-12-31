"""small helpers round Blender (bpy as a module)"""
import bpy,numpy as np,os,math
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True);return bpy.context.scene
def mesh(name,m,mat=None,smooth=True,normals=None):
    v=np.asarray(m['v'],np.float32);f=np.asarray(m['f'],np.int32);me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    tri=(f[:,2]==f[:,3]) if f.shape[1]==4 else np.ones(len(f),bool);cnt=np.where(tri,3,4) if f.shape[1]==4 else np.full(len(f),3);mask=np.ones(f.shape,bool)
    if f.shape[1]==4:mask[tri,3]=False
    # quads that fold onto one corner (a==b etc.) are kept as triangles elsewhere
    li=f[mask];me.loops.add(len(li));me.loops.foreach_set('vertex_index',li);st=np.concatenate([[0],np.cumsum(cnt)[:-1]]);me.polygons.add(len(f));me.polygons.foreach_set('loop_start',st)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if 'uv' in m:u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',np.asarray(m['uv'],np.float32)[li].ravel())
    for k,a in m.items():
        if k in('v','f','uv','n'):continue
        a=np.asarray(a,np.float32)
        if a.ndim==1:t=me.attributes.new(k,'FLOAT','POINT');t.data.foreach_set('value',a)
        else:t=me.attributes.new(k,'FLOAT_VECTOR','POINT');t.data.foreach_set('vector',a.ravel())
    me.update();me.validate(clean_customdata=False);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if normals is not None:me.normals_split_custom_set_from_vertices(np.asarray(normals,np.float32).tolist())
    if mat:me.materials.append(mat)
    return o
class Nodes:
    """write a material as arithmetic. n=Nodes('name'); n('ShaderNodeMath',operation='ADD',_in=[a,b]) …"""
    def __init__(s,name,tree=None):
        if tree is None:
            s.mat=bpy.data.materials.new(name);s.mat.use_nodes=True;s.t=s.mat.node_tree
        else:s.mat=None;s.t=tree
        s.t.nodes.clear()
    def node(s,kind,_in=None,**k):
        n=s.t.nodes.new(kind)
        for a,b in k.items():setattr(n,a,b)
        for a,b in (_in.items() if isinstance(_in,dict) else enumerate(_in or [])):s.put(n.inputs[a],b)
        return n
    def put(s,sock,b):
        if b is None:return
        if isinstance(b,bpy.types.NodeSocket):s.t.links.new(b,sock)
        elif isinstance(b,bpy.types.Node):s.t.links.new(b.outputs[0],sock)
        else:
            try:sock.default_value=b
            except Exception:sock.default_value=(*b,1.) if hasattr(b,'__len__') else (b,)*len(sock.default_value)
    def m(s,op,*a,clamp=False):return s.node('ShaderNodeMath',list(a),operation=op,use_clamp=clamp).outputs[0]
    def v(s,op,*a):
        n=s.node('ShaderNodeVectorMath',list(a),operation=op);return n.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else n.outputs[0]
    def attr(s,k,what='Fac'):return s.node('ShaderNodeAttribute',attribute_name=k).outputs[what]
    def smooth(s,x,a,b,c=0.,d=1.):return s.node('ShaderNodeMapRange',[x,a,b,c,d],interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        n=s.t.nodes.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=blend;n.clamp_factor=True;s.put(n.inputs[0],f);s.put(n.inputs[6],a);s.put(n.inputs[7],b);return n.outputs[2]
    def ramp(s,x,stops):
        n=s.t.nodes.new('ShaderNodeValToRGB');s.put(n.inputs[0],x);e=n.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1) if len(c)==3 else c
        return n.outputs[0]
    def noise(s,vec,scale,detail=3,rough=.5):return s.node('ShaderNodeTexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':rough}).outputs[0]
    def xyz(s,x,y,z=0.):return s.node('ShaderNodeCombineXYZ',[x,y,z]).outputs[0]
    def sep(s,v):n=s.node('ShaderNodeSeparateXYZ',[v]);return n.outputs[0],n.outputs[1],n.outputs[2]
    def image(s,path,vec=None,data=True,interp='Cubic',ext='EXTEND'):
        im=bpy.data.images.load(path,check_existing=True)
        if data:im.colorspace_settings.name='Non-Color'
        im.alpha_mode='CHANNEL_PACKED';n=s.node('ShaderNodeTexImage',{'Vector':vec} if vec is not None else None,image=im,interpolation=interp,extension=ext);return n
    def out(s,sh,vol=None,disp=None):
        o=s.node('ShaderNodeOutputMaterial');s.t.links.new(sh if isinstance(sh,bpy.types.NodeSocket) else sh.outputs[0],o.inputs[0])
        if disp is not None:s.t.links.new(disp,o.inputs[2])
        return s.mat
def camera(eye,to,up=(0,0,1),fov=30.,focus=None,aperture=0.,blades=0,rot=0.):
    """fov across the width, degrees. aperture = radius of the lens opening, in scene units"""
    import mathutils as M
    c=bpy.data.cameras.new('cam');o=bpy.data.objects.new('cam',c);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o
    z=np.asarray(eye,float)-np.asarray(to,float);z/=np.linalg.norm(z);x=np.cross(up,z);x/=np.linalg.norm(x);y=np.cross(z,x);R=np.eye(4);R[:3,0]=x;R[:3,1]=y;R[:3,2]=z;R[:3,3]=eye;o.matrix_world=M.Matrix(R.tolist())
    c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.angle=math.radians(fov);c.clip_start=.5;c.clip_end=1e6
    if aperture:c.dof.use_dof=True;c.dof.focus_distance=focus;c.dof.aperture_fstop=c.lens*1e-3/(2*aperture);c.dof.aperture_blades=blades;c.dof.aperture_rotation=rot
    return o
def setup(w,h,spp,seed=0,threads=None,adaptive=.0,bounces=(12,4,6,12,8),denoise=True,clamp=0.):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.seed=seed;c.use_adaptive_sampling=adaptive>0
    if adaptive:c.adaptive_threshold=adaptive;c.adaptive_min_samples=32
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces,c.transparent_max_bounces=bounces;c.sample_clamp_indirect=clamp;c.use_denoising=denoise
    if denoise:c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.render.threads_mode='FIXED';s.render.threads=threads or int(os.environ.get('HEAVY_CORES','2'));s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.use_persistent_data=False
    s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;return s
def shoot(path):bpy.context.scene.render.filepath=path;bpy.ops.render.render(write_still=True)
