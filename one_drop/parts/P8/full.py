"""the full-size key pictures of P8 (Blender). Every picture stands alone, has fixed seeds and is skipped when it is there already.
   python3 parts/P8/full.py KIND n,n,…|a:b:step [w=1920] [passes=3] [spp=16] [minutes=24] [out=K1] [box=x0,x1,y0,y1 in parts of the picture] …
   KIND  eye     the moth's head without wings, as in still 14          n = number of the film's frame (24 a second)
         whole   the whole moth on the flower (from 236.0 to 247.1)     fine: the skins of still 01/14, for close looks
         flower  the flower without the moth (247.1 to the end)
         drop    only a frame round the drop, water trembling truly
         fly     the moth in the air, cut out by the flower where it is behind it, and the shade it throws on the flower
         back    what is far behind, without flower and moth
   The disc of the sun as water mirrors it is left out (add the word sun to have it): it is a point of light that few rays find, so weave.py lays those sparks in afterwards, exactly and without flicker.
   → data/parts/P8/OUT/<kind>_<n>.exr : R G B A light with a clear background, Z how far behind the plane of the picture's middle (mm), X which thing. turned the right way round (the scenes are built mirrored)"""
import sys,os,math,time,numpy as np
ME=os.path.dirname(os.path.abspath(__file__));H=os.path.dirname(os.path.dirname(ME));DATA=os.environ.get('ONEDROP_DATA',H+'/data');os.environ['ONEDROP_DATA']=DATA;FD=DATA+'/parts/P8/N';SC=ME+'/scene'
t0=time.time();A=sys.argv[1:];KIND,LIST=A[0],A[1];a=dict(x.split('=') for x in A[2:] if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));R=f"{DATA}/parts/P8/{a.get('out','K1')}/";os.makedirs(R,exist_ok=True)
sys.path[:0]=[ME,H];import path as WAY;import move as MV;import OpenEXR
NS=[n for q in LIST.split(',') for n in (range(*map(int,q.split(':'))) if ':' in q else [int(q)])];NS=[n for n in NS if not os.path.exists(f'{R}{KIND}_{n:05d}.exr')]
if not NS:print('all there');sys.exit()
sys.path.insert(0,SC);import bpy,mathutils
W_=gf('w',1920);H_=round(W_*804/1920);spp=gf('spp',16);PASS=gf('passes',3);mode='drop' if KIND in('eye','drop') or 'fine' in A else 'flower';MOTH=KIND in('eye','whole','fly');MI=np.array([-1.,1,1]);M4=np.diag([-1.,1,1,1])
sys.argv=['scene.py',mode,f'w={W_}',f'spp={spp}','raw']+[x for x in A if x=='bare']+[f'{k}={v}' for k,v in a.items() if k in('b','clamp','sun','sky')];G={'__name__':'flowerscene','__file__':SC+'/scene.py','FD':FD};exec(compile(open(SC+'/scene.py').read(),SC+'/scene.py','exec'),G);S=G['S']
for k in('DW','P'):G.pop(k,None)
for ob in [q for q in bpy.data.objects if q.name=='moth']:bpy.data.objects.remove(ob)                                                                   # the far moth of 01 and 02 is this one: it is drawn afresh for every frame
if 'sun' not in A:bpy.data.objects['sundisc'].hide_render=True
FAR=[ob for ob in bpy.data.objects if ob.name.startswith(('far','glint'))];PLANT=[ob for ob in bpy.data.objects if ob.type=='MESH' and ob not in FAR and ob.name not in('sundisc','drop')];DROP=bpy.data.objects['drop']
for ob in bpy.data.objects:ob.pass_index=12 if ob in FAR else 11 if ob is DROP else 10
S.cycles.sample_clamp_indirect=gf('ci',0.);S.cycles.sample_clamp_direct=gf('cd',0.)
if MOTH:
    import moth;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=3;whole=KIND!='eye';o=dict(mirror=True,whole=whole,card=.60 if whole else .45,glow=.30);o.update({k:float(v) for k,v in a.items() if k in('thin','thinb')});M=moth.build(o);OBJ=M['obj'];nm=lambda ob:ob.name.split('.')[0]
    IDX=dict(wool=1,skin=1,loose=1,mothdew=1,eye=4,feeler=2,feelerscales=2,feelerhair=2,leg=5,leghair=5,spur=5,claw=5,belly=6,bellywool=6,wing=3,winghair=3,fringe=3)
    for ob in OBJ:ob.pass_index=IDX.get(nm(ob),1)
    i=[k for k,ob in enumerate(OBJ) if nm(ob)=='feeler'];j=next(k for k,ob in enumerate(OBJ) if nm(ob) in('leg','leghair'));FEEL=[OBJ[i[0]:i[1]],OBJ[i[1]:j]]
    for ob in FEEL[1]:ob.pass_index=8
    st=[l['i'] for l in M['legs']]+[next((k for k,ob in enumerate(OBJ) if nm(ob)=='belly'),len(OBJ))];LEG=[OBJ[x:y] for x,y in zip(st,st[1:])];STEP=LEG[3] if whole else []
    for ob in STEP:ob.pass_index=7
    REST=[ob for ob in OBJ if ob not in FEEL[0] and ob not in FEEL[1] and ob not in STEP];card=bpy.data.objects['card'];ms=[n for n in bpy.data.materials['eye'].node_tree.nodes if n.type=='EMISSION'][0].inputs['Strength'].links[0].from_node;gsock=ms.inputs[1];assert abs(gsock.default_value-.30)<1e-5
    SH=[];WG=[]
    if KIND=='whole':                                                                                                   # the shade of the wings on the wool comes on slowly, and so do the wings (still 14 is drawn without them)
        wf=bpy.data.materials['fur'].copy();wf.name='wingfur'
        for ob in OBJ:
            if nm(ob) in('winghair','fringe'):ob.data.materials.clear();ob.data.materials.append(wf)
        for m in [wf]+[q for q in bpy.data.materials if q.name in('wingfore','winghind')]:
            t=m.node_tree;out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];s=out.inputs[0].links[0].from_socket;lp=t.nodes.new('ShaderNodeLightPath');mx=t.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';t.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);t.links.new(lp.outputs['Is Diffuse Ray'],mx.inputs[1]);ml=t.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY';t.links.new(mx.outputs[0],ml.inputs[0]);ge=t.nodes.new('ShaderNodeNewGeometry');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(ge.outputs['Position'],sx.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';t.links.new(sx.outputs[0],mr.inputs[0]);mr.inputs[3].default_value=1.;mr.inputs[4].default_value=0.;m2=t.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';t.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]);t.links.new(mr.outputs[0],m2.inputs[1]);m3=t.nodes.new('ShaderNodeMath');m3.operation='MAXIMUM';t.links.new(ml.outputs[0],m3.inputs[0]);t.links.new(m2.outputs[0],m3.inputs[1]);ml_=ml;ml=m3;WG.append(mr);tr=t.nodes.new('ShaderNodeBsdfTransparent');mi=t.nodes.new('ShaderNodeMixShader');t.links.new(ml.outputs[0],mi.inputs[0]);t.links.new(s,mi.inputs[1]);t.links.new(tr.outputs[0],mi.inputs[2]);t.links.new(mi.outputs[0],out.inputs[0]);SH.append(ml_.inputs[1])
S.render.use_persistent_data=True;S.render.film_transparent=True;S.cycles.film_transparent_glass=False;S.cycles.use_denoising=False;vl=bpy.context.view_layer
c=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',c);S.collection.objects.link(co);S.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.clip_start=.5;c.clip_end=1e6
def aim(q):
    eye,l=q['eye']*MI,q['look']*MI;z=-l;x=np.cross([0,0,1.],z);x/=np.linalg.norm(x);y=np.cross(z,x);X=np.eye(4);X[:3,0]=x;X[:3,1]=y;X[:3,2]=z;X[:3,3]=eye;co.matrix_world=mathutils.Matrix(X.tolist());c.angle=math.radians(q['fov']);c.dof.use_dof=True;c.dof.focus_distance=q['foc'];c.dof.aperture_fstop=c.lens*1e-3/(2*q['ap'])
BASE={ob.name:np.array(ob.matrix_basis) for ob in bpy.data.objects}
def pose(obs,M):
    """M: 4 x 4 in film axes"""
    Q=M4@M@M4
    for ob in obs:ob.matrix_basis=mathutils.Matrix((Q@BASE[ob.name]).tolist())
def border(b):
    """b: x0,x1,y0,y1 in parts of the finished picture (y from above)"""
    S.render.use_border=S.render.use_crop_to_border=b is not None
    if b is not None:S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=1-b[1],1-b[0],1-b[3],1-b[2]
TMP=f'{R}tmp{os.getpid()}.exr';fmt=S.render.image_settings
def shoot(depth):
    fmt.media_type='MULTI_LAYER_IMAGE';fmt.file_format='OPEN_EXR_MULTILAYER';fmt.color_depth=depth;S.render.filepath=TMP;bpy.ops.render.render(write_still=True);ch={}
    for p in OpenEXR.File(TMP,separate_channels=True).parts:ch.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in p.channels.items()})
    os.remove(TMP);return ch
from pyoidn import denoise as dn
dn=dn.denoise if hasattr(dn,'denoise') else dn;ca=lambda x:np.ascontiguousarray(x,np.float32)
def light(n,keep=.06):
    """several passes: what only one pass saw is noise; then the last noise is taken out. → light (premultiplied), cover"""
    vl.use_pass_position=vl.use_pass_object_index=False;vl.cycles.denoising_store_passes=True;S.cycles.samples=spp;S.cycles.max_bounces=gf('b',14);L=[];Al=No=Aa=0
    for k in range(PASS):
        S.cycles.seed=100003*(1+k)+n;ch=shoot('32');g=lambda q,x:np.nan_to_num(np.stack([ch[q+'.'+y] for y in x],-1).astype(np.float32),posinf=0,neginf=0);L.append(g('Combined','RGB'));Aa=Aa+g('Combined','A')[...,0]/PASS;Al=Al+g('Denoising Albedo','RGB')/PASS;No=No+g('Denoising Normal','XYZ')/PASS
    L=np.stack(L);m=L.mean(-1);I=L.mean(0)
    if PASS>=3:hi=m.max(0);rest=(m.sum(0)-hi)/(PASS-1);bad=hi>5*rest+.8;w=np.ones(m.shape,np.float32);y,x=np.where(bad);w[m.argmax(0)[y,x],y,x]=0;I=(L*w[...,None]).sum(0)/w.sum(0)[...,None]
    D=np.asarray(dn(color=ca(I),albedo=ca(Al),normal=ca(No),hdr=True));B=np.asarray(dn(color=ca(np.repeat(np.clip(Aa,0,1)[...,None],3,2)),albedo=ca(Al),normal=ca(No),hdr=False))[...,0];return D*(1-keep)+I*keep,np.clip(B*(1-keep)+Aa*keep,0,1)
def place(q):
    """for every point the thing and how far it is, seen through a pinhole"""
    vl.use_pass_position=vl.use_pass_object_index=True;vl.cycles.denoising_store_passes=False;S.cycles.samples=1;S.cycles.max_bounces=0;S.cycles.seed=0;c.dof.use_dof=False;mb=S.render.use_motion_blur;S.render.use_motion_blur=False;ch=shoot('32');c.dof.use_dof=True;S.render.use_motion_blur=mb;k=lambda s:next(v for n,v in ch.items() if n.lower().replace(' ','').startswith(s));P=np.nan_to_num(np.stack([k('position.x'),k('position.y'),k('position.z')],-1));X=np.round(next(v for n,v in ch.items() if 'ndex' in n)).astype(np.uint8);Z=(P*MI-q['eye'])@q['look']-q['d'];Z[X==0]=0;return Z,X
def save(f,I,al,Z=None,X=None,at=(0,0),**more):
    """at: the corner of a cut-out in the whole picture, which is W_ wide"""
    I=np.clip(np.nan_to_num(I),0,6e4);d={'R':I[...,0],'G':I[...,1],'B':I[...,2],'A':al,**more}
    if Z is not None:d.update(Z=Z,X=X.astype(np.float32))
    OpenEXR.File({'compression':OpenEXR.DWAB_COMPRESSION,'type':OpenEXR.scanlineimage,'dwaCompressionLevel':float(gf('dwa',25.)),'corner':f'{at[0]},{at[1]},{W_},{H_}'},{k:OpenEXR.Channel(np.ascontiguousarray(v[:,::-1],np.float16)) for k,v in d.items()}).write(f+'.tmp');os.replace(f+'.tmp',f)
DV=None
def tremble(T):
    """the water in its place at this moment: every point moved, the skin turned with it"""
    global DV
    me=DROP.data
    if DV is None:v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);DV=v.reshape(-1,3).astype(float)+G['OFF'],np.asarray(G['d']['n'],float) if 'n' in G['d'] else None
    P,Nn=DV;Q=P*MI;D=MV.dropD(Q,T);me.vertices.foreach_set('co',((Q+D)*MI-G['OFF']).astype(np.float32).ravel())
    if Nn is not None:
        e=1e-3;J=np.stack([(MV.dropD(Q+e*np.eye(3)[k],T)-D)/e for k in range(3)],-1)+np.eye(3);nn=np.einsum('nij,nj->ni',np.transpose(np.linalg.inv(J),(0,2,1)),Nn*MI);nn/=np.linalg.norm(nn,axis=1,keepdims=True);me.normals_split_custom_set_from_vertices((nn*MI).astype(np.float32).tolist())
    me.update()
if KIND=='back':
    for ob in PLANT+[DROP]:ob.visible_camera=False
    S.render.film_transparent=False
else:
    for ob in FAR:ob.visible_camera=False
print('built',round(time.time()-t0,1),'s',flush=True);import resource;last=0;BOX=[float(v) for v in a['box'].split(',')] if 'box' in a else None
if KIND=='fly':exec(open(ME+'/flight.py').read())
for n in NS:
    if time.time()-t0+last>gf('minutes',24.)*60:print('time is up');break
    t=time.time();T=n/24;q=WAY.cam(T) if 'h' not in a else WAY.camh(int(a['leg']),float(a['h']));aim(q);box=BOX;f=f'{R}{KIND}_{n:05d}.exr';hh=q['h']
    if MOTH:
        w=float(np.clip(math.log(hh/8.)/math.log(15.),0,1)) if whole else 0.;w=1. if KIND=='fly' else w;gsock.default_value=.30*(1-w)+.02*w
        if whole:card.data.energy=(.45+.15*w)*1e6
        for s in SH:s.default_value=1-w*w*(3-2*w)
        for m in WG:x0=-15.+21.*WAY.ss(236.1,238.9,T);m.inputs[1].default_value=-x0;m.inputs[2].default_value=-(x0-10.)      # the wings come in from the left edge: see-through right of x0, solid 10 mm further left (x is mirrored here)
        if KIND!='fly' and 'rest' not in A:B=MV.T4(MV.breathD(T));pose(REST,B);pose(STEP,MV.T4(WAY.foot(hh)));[pose(FEEL[k],B@MV.feelM(T,k)) for k in(0,1)]
    if KIND in('flower','drop') and T>MV.TLIFT:tremble(T)
    if KIND=='drop':
        m=2.75;x0,x1,z0,z1=-2.9,2.9,-3.2,2.9;P=np.array([[x,0,z] for x in(x0,x1) for z in(z0,z1)]);e=(P-q['eye'])@np.stack([np.cross(q['look'],[0,0,1.]),np.cross(np.cross(q['look'],[0,0,1.]),q['look']),q['look']]).T;ff=.5/math.tan(math.radians(q['fov'])/2);u=.5+e[:,0]/e[:,2]*ff;v=.5-e[:,1]/e[:,2]*ff*1920/804;px=lambda x,m:min(max(round(x*m),0),m);box=[px(u.min(),W_)/W_,px(u.max(),W_)/W_,px(v.min(),H_)/H_,px(v.max(),H_)/H_]
    if KIND=='fly':fly(n,T,q,f)
    else:
        border(box);I,al=light(n,.06 if KIND!='back' else 0.);t1=time.time();Z,X=place(q) if KIND!='back' else (None,None);save(f,I,al,Z,X,at=(round(box[0]*W_),round(box[2]*H_)) if box else (0,0));last=time.time()-t;print('KEY',KIND,n,round(hh,2),I.shape,'light',round(t1-t,1),'place',round(time.time()-t1,1),'s',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',round(os.path.getsize(f)/1e6,2),'MB',flush=True)
