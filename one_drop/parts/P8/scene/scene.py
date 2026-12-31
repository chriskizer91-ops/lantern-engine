"""the two pictures. python3 scene.py drop|flower [w=1920] [spp=64] [seed=0] [x0,x1 as parts: part=0/4] [coarse] [out=name]
   writes linear light to data/flower/r/<name>.exr. finish.py joins and develops."""
import sys,os,json,pickle,math,numpy as np;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/flower']
import bpy,mathutils;from bl import *;import plant as p,grow as G
from plant import unit
D=H+'/data/flower';M=D+'/maps/';a=dict(x.split('=') for x in sys.argv[2:] if '=' in x);what=sys.argv[1];C='coarse' in sys.argv;gf=lambda k,d:type(d)(a.get(k,d))
W_=gf('w',1920);H_=round(W_*804/1920);spp=gf('spp',64);seed=gf('seed',0);OFF=np.array(json.load(open(D+f"/off{a.get('dtag','')}.json")))                                      # OFF: the round belly of the drop comes to (0,0,0)
os.makedirs(D+'/r',exist_ok=True)
fresh();S=setup(W_,H_,spp,seed,denoise='raw' not in sys.argv,bounces=(gf('b',14),4,8,14,8),clamp=gf('clamp',0.))
S.render.use_persistent_data='raw' in sys.argv;S.cycles.caustics_reflective=True;S.cycles.caustics_refractive=True;S.cycles.blur_glossy=gf('blur',.0);S.cycles.use_light_tree=True
P=pickle.load(open(D+('/plant_c.pkl' if C else '/plant.pkl'),'rb'));DW=pickle.load(open(D+('/dew_c.pkl' if C else '/dew.pkl'),'rb')) if 'bare' not in sys.argv else None
def put(name,m,mat,**k):
    o=mesh(name,m,mat,**k);o.location=OFF.tolist()
    if name.startswith(('corolla','bud','thread','vine','stalk','twig')) and name!='corolla1':SKIN.objects.link(o)
    return o
# ---------------------------------------------------------------- light
w=bpy.data.worlds.new('w');S.world=w;n=Nodes('',w.node_tree);im=bpy.data.images.load(M+'world.exr');im.colorspace_settings.name='Non-Color';e=n.node('ShaderNodeTexEnvironment',image=im,interpolation='Cubic');bg=n.node('ShaderNodeBackground',[e,gf('sky',1.)]);o=n.node('ShaderNodeOutputWorld');n.t.links.new(bg.outputs[0],o.inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
SUNE=7.5;SUNC=(1.,.68,.38);CAU=pickle.load(open(M+'caustic.pkl','rb')) if os.path.exists(M+'caustic.pkl') else {}
l=bpy.data.lights.new('sun','SUN');l.energy=gf('sun',SUNE);l.color=SUNC;l.angle=math.radians(.53);so=bpy.data.objects.new('sun',l);so.rotation_euler=mathutils.Vector(G.SUN.tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
so.visible_glossy=False;so.visible_transmission=False;MNEE='nomnee' not in sys.argv
if MNEE:l.cycles.is_caustics_light=True
SKIN=bpy.data.collections.new('skin');l2=l.copy();l2.energy=l.energy*gf('satin',.55);so2=bpy.data.objects.new('sun2',l2);so2.rotation_euler=so.rotation_euler;S.collection.objects.link(so2);so2.visible_diffuse=False;so2.visible_transmission=False;l2.cycles.is_caustics_light=False;so2.light_linking.receiver_collection=SKIN      # satin: only skins mirror the sun softly, water never does (its sparks are worked out in glints.py)
# the disc of the sun itself, seen only in water: a small far ball, a little over twice too wide and as much dimmer, so that the spark is caught by enough rays (light falling on a surface divided by the size of the disc in the sky)
n=Nodes('sundisc');lp=n.node('ShaderNodeLightPath');k=n.m('MULTIPLY',n.m('LESS_THAN',lp.outputs['Diffuse Depth'],.5),lp.outputs['Is Singular Ray']);n.out(n.node('ShaderNodeEmission',{'Color':(*SUNC,1),'Strength':n.m('MULTIPLY',k,gf('spark',1.)*SUNE/(math.pi*math.radians(.60)**2))}));n.mat.cycles.emission_sampling='NONE'
aa=np.linspace(0,np.pi,24);sd=mesh('sundisc',p.moved(p.tube_along(np.stack([0*aa,0*aa,-np.cos(aa)],1),np.sin(aa)+1e-5,32,False,up=(1,0,0))[0],np.eye(3)*6e4*math.radians(.60),G.SUN*6e4),n.mat);sd.visible_camera=False;sd.visible_diffuse=False;sd.visible_shadow=False
# ---------------------------------------------------------------- skins
def cells(n,uv,across,along,wide,long,h):
    """little domed cells, h mm high"""
    x,y,_=n.sep(uv);q=n.xyz(n.m('MULTIPLY',x,across/wide),n.m('MULTIPLY',y,along/long));v=n.node('ShaderNodeTexVoronoi',{'Vector':q,'Scale':1.,'Randomness':.85},voronoi_dimensions='2D',feature='F1').outputs[0];return n.m('MULTIPLY',n.m('SUBTRACT',1.,n.m('MULTIPLY',v,v)),h),v
def petal(i,img,fine=1.):
    n=Nodes(f'petal{i}');uv=n.node('ShaderNodeUVMap').outputs[0];t=n.image(img,uv,interp='Linear');blot,_g,_r=None,None,None;sp=n.node('ShaderNodeSeparateColor',[t]);vein,blot,wear=sp.outputs[0],sp.outputs[1],sp.outputs[2]
    age=n.attr('age');s=n.attr('s');inner=n.attr('inner');obj=n.node('ShaderNodeTexCoord').outputs['Object']
    big=n.noise(obj,.32,2);small=n.noise(obj,1.7,4,.6);A=n.m('ADD',age,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',big,.5),.55),n.m('MULTIPLY',n.m('SUBTRACT',blot,.5),.10)));A=n.m('ADD',A,n.m('MULTIPLY',n.m('SUBTRACT',.5,inner),n.m('MULTIPLY',age,.16)))
    c=n.ramp(A,[(.0,(.99,.80,.11)),(.24,(.98,.655,.040)),(.48,(.95,.46,.016)),(.76,(.90,.235,.010)),(1.,(.66,.070,.016))])
    base=n.mix(n.m('MULTIPLY',n.smooth(s,13.,1.,0.,1.),.75),c,n.ramp(age,[(0,(.80,.68,.20)),(.5,(.86,.52,.10)),(1,(.80,.30,.05))]))
    v=n.mix(n.m('MULTIPLY',vein,.72),base,n.mix(.5,base,(.62,.20,.02,1),'MULTIPLY'));v=n.mix(n.m('MULTIPLY',n.smooth(small,.3,.8),.18),v,(1.,.80,.35,1),'MULTIPLY');v=n.mix(n.m('MULTIPLY',wear,n.smooth(age,.25,1.,.12,.85)),v,(.16,.055,.018,1))
    v=n.mix(n.m('MULTIPLY',n.smooth(n.attr('d'),.55,0.),n.smooth(age,.55,1.05,0,.55)),v,(.22,.05,.02,1))                       # old rims go brown
    # the skin: very fine cells drawn out along the petal, faint ribs over the veins. light comes through, most of all at the thin rim
    x,y,_=n.sep(uv);grain=n.noise(n.xyz(n.m('MULTIPLY',x,13.8/.055),n.m('MULTIPLY',y,32./.62)),1.,3,.55);ribs=n.noise(n.xyz(n.m('MULTIPLY',x,13.8/.17),n.m('MULTIPLY',y,32./7.)),1.,3,.5)
    h,cv=cells(n,uv,13.8,32.,.030,.115,.0020*fine);hh=n.m('ADD',n.m('MULTIPLY',h,n.smooth(small,.25,.75,.45,1.3)),n.m('ADD',n.m('MULTIPLY',vein,-.010),n.m('ADD',n.m('MULTIPLY',grain,.0045*fine),n.m('MULTIPLY',ribs,.010))))
    b=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':hh});g=n.node('ShaderNodeNewGeometry');thin=n.smooth(n.attr('d'),.62,.0,0.,1.)
    lit=n.mix(1.,v,(gf('kr',.84),)*3+(1,),'MULTIPLY');gam=n.node('ShaderNodeGamma',[v,gf('gt',.62)]);thr=n.mix(1.,gam,n.mix(n.m('MULTIPLY',vein,.9),(1.,1.,1.,1),(.50,.31,.16,1)),'MULTIPLY');thr=n.mix(n.smooth(ribs,.40,.62,0,.72),thr,n.mix(1.,thr,(.80,.64,.46,1),'MULTIPLY'));thr=n.mix(n.m('MULTIPLY',thin,.62),thr,(1.,.90,.52,1))
    dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',g.outputs['Incoming'],b));fr=n.m('MULTIPLY',gf('gl',.42),n.m('ADD',.035,n.m('MULTIPLY',.965,n.m('POWER',n.m('SUBTRACT',1.,dt),5.))))
    body=n.node('ShaderNodeMixShader',[n.m('ADD',gf('tr',.64),n.m('MULTIPLY',thin,.16)),n.node('ShaderNodeBsdfDiffuse',{'Color':lit,'Normal':b}),n.node('ShaderNodeBsdfTranslucent',{'Color':thr,'Normal':b})]);gloss=n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':n.m('ADD',.36,n.m('MULTIPLY',small,.14)),'Normal':b});end=n.node('ShaderNodeMixShader',[fr,body,gloss]).outputs[0]
    if i in CAU and gf('cau',1.):                                                                                      # the light the drop gathers, worked out ray by ray in caustic.py
        ci=n.image(f'{M}caustic{i}.exr',uv,interp='Linear').outputs[0];side=CAU[i][1]>.5;same=inner if side else n.m('SUBTRACT',1.,inner);k=gf('sun',SUNE)/math.pi*.44*gf('cau',1.)
        em=n.node('ShaderNodeEmission',{'Color':n.mix(1.,n.mix(1.,ci,n.mix(same,n.node('ShaderNodeGamma',[v,1.3]),v),'MULTIPLY'),(*SUNC,1),'MULTIPLY'),'Strength':k});n.mat.cycles.emission_sampling='NONE';end=n.node('ShaderNodeAddShader',[end,em]).outputs[0]
    n.out(end);return n.mat
fine=1. if what=='drop' else .55
for i,m in enumerate(P['corolla']):
    ob=put(f'corolla{i}',m,petal(i,f'{M}petal{i}.png',fine))
b=petal('b',f'{M}bud.png',fine)
for m in P['bud']:put('bud',m,b)
def flesh(name,col,scale=.25,rough=.45,bump=None,radius=(1,.6,.2)):
    n=Nodes(name);k={'Base Color':col,'Roughness':rough,'IOR':1.42,'Subsurface Weight':1.,'Subsurface Radius':radius,'Subsurface Scale':scale,'Specular IOR Level':.4};
    if bump:k['Normal']=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('MULTIPLY',n.noise(n.node('ShaderNodeTexCoord').outputs['Object'],bump[0],bump[2] if len(bump)>2 else 2),bump[1])})
    n.out(n.node('ShaderNodeBsdfPrincipled',k));return n
f=flesh('thread',(.95,.74,.24,1),.16,.42,(9.,.02));thread=f.mat
n=Nodes('anther');obj=n.node('ShaderNodeTexCoord').outputs['Object'];vv=n.node('ShaderNodeTexVoronoi',{'Vector':obj,'Scale':17.}).outputs[0];c=n.mix(n.m('MULTIPLY',n.attr('age'),.75),(1.,.78,.20,1),(.66,.33,.07,1));c=n.mix(n.smooth(vv,.15,.7,0,.25),c,(.75,.42,.07,1));n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.62,'Subsurface Weight':.4,'Subsurface Radius':(1,.95,.6),'Subsurface Scale':.08,'Specular IOR Level':.25,'Normal':n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('MULTIPLY',n.m('SUBTRACT',1.,n.m('MULTIPLY',vv,vv)),.025)})}));anth=n.mat
for m in P['thread']:put('thread',m,thread)
for m in P['anther']:put('anther',m,anth)
if 'bare' not in sys.argv:put('pollen',DW['pollen'],flesh('pollen',(.92,.56,.07,1),.02,.5).mat)
knob=flesh('knob',(.30,.44,.09,1),.2,.25,(12.,.04)).mat;green=flesh('ovary',(.24,.38,.17,1),.3,.5,(5.,.05)).mat
for m in P['knob']:put('knob',m,knob)
for m in P['ovary']:put('ovary',m,green)
# leaves: one sheet that lets light through, blue-green wax above, paler with raised veins below
def leaf(i,img,above):
    n=Nodes(f'leaf{i}');uv=n.node('ShaderNodeUVMap').outputs[0];t=n.image(img,uv,interp='Linear');sp=n.node('ShaderNodeSeparateColor',[t]);main,net,wear=sp.outputs[0],sp.outputs[1],sp.outputs[2];obj=n.node('ShaderNodeTexCoord').outputs['Object'];g=n.node('ShaderNodeNewGeometry');back=g.outputs['Backfacing']
    if above<0:back=n.m('SUBTRACT',1.,back)
    big=n.noise(obj,.06,3);mid=n.noise(obj,.5,4,.6);fin=n.noise(obj,6.,3)
    wax=n.m('MULTIPLY',n.smooth(mid,.32,.62),n.smooth(big,.25,.6,.55,1.));top=n.mix(big,(.028,.082,.048,1),(.046,.108,.058,1));top=n.mix(n.m('MULTIPLY',wax,.74),top,(.098,.172,.182,1));top=n.mix(n.m('ADD',n.m('MULTIPLY',main,.75),n.m('MULTIPLY',net,.10)),top,(.22,.31,.16,1));top=n.mix(n.m('MULTIPLY',wear,.55),top,(.13,.085,.035,1))
    und=n.mix(mid,(.12,.20,.13,1),(.16,.25,.17,1));und=n.mix(n.m('ADD',n.m('MULTIPLY',main,.8),n.m('MULTIPLY',net,.45)),und,(.33,.42,.24,1));col=n.mix(back,top,und)
    thr=n.mix(big,(.115,.25,.040,1),(.18,.32,.055,1));thr=n.mix(n.m('MULTIPLY',net,.30),thr,(.30,.42,.08,1));thr=n.mix(n.m('MULTIPLY',main,.7),thr,(.36,.44,.14,1));thr=n.mix(n.m('MULTIPLY',wear,.8),thr,(.09,.045,.012,1))
    x,y,_=n.sep(uv);cell=n.node('ShaderNodeTexVoronoi',{'Vector':n.xyz(n.m('MULTIPLY',x,100/.05),n.m('MULTIPLY',y,100/.05)),'Scale':1.},voronoi_dimensions='2D').outputs[0]
    hh=n.m('ADD',n.m('MULTIPLY',main,-.07),n.m('ADD',n.m('MULTIPLY',net,-.028),n.m('ADD',n.m('MULTIPLY',fin,.04),n.m('MULTIPLY',cell,-.003))));bp=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':hh})
    df=n.node('ShaderNodeBsdfDiffuse',{'Color':col,'Normal':bp});tr=n.node('ShaderNodeBsdfTranslucent',{'Color':thr,'Normal':bp});gl=n.node('ShaderNodeBsdfGlossy',{'Color':(.8,.9,1.,1),'Roughness':n.m('ADD',.42,n.m('MULTIPLY',wax,.16)),'Normal':bp});dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',g.outputs['Incoming'],bp));fr=n.m('ADD',.03,n.m('MULTIPLY',.97,n.m('POWER',n.m('SUBTRACT',1.,dt),5.)))
    n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,.55),n.node('ShaderNodeAddShader',[df,tr]),gl]));return n.mat
rim=flesh('rim',(.50,.56,.38,1),.12,.4,(3.,.03),radius=(1,1,.7)).mat
for i,(nm,m,r,_,_) in enumerate(P['leaf']):put(nm,m,leaf(i,f'{M}leaf{i}.png',1));put(nm+' rim',r,rim)
n=Nodes('vine');uv=n.node('ShaderNodeUVMap').outputs[0];obj=n.node('ShaderNodeTexCoord').outputs['Object'];_,y,_z=n.sep(uv);big=n.noise(obj,.12,3);fin=n.noise(obj,1.4,4,.6)
q=n.smooth(n.m('ADD',y,n.m('MULTIPLY',n.m('SUBTRACT',big,.5),90.)),150.,265.);c=n.mix(q,(.33,.155,.105,1),(.25,.27,.135,1));c=n.mix(n.smooth(fin,.35,.75,0,.55),c,(.40,.36,.30,1));c=n.mix(n.smooth(n.noise(obj,.9,2),.60,.72,0,.5),c,(.12,.07,.05,1))
n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55,'IOR':1.42,'Subsurface Weight':.6,'Subsurface Radius':(1,.7,.4),'Subsurface Scale':.25,'Specular IOR Level':.35,'Normal':n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('ADD',n.m('MULTIPLY',fin,.10),n.m('MULTIPLY',n.noise(n.xyz(n.m('MULTIPLY',n.sep(uv)[0],22.),n.m('MULTIPLY',y,.5)),1.,3),.09))})}));vine=n.mat;stalk=flesh('stalk',(.26,.33,.15,1),.35,.45,(3.,.06)).mat
n=Nodes('twig');uv=n.node('ShaderNodeUVMap').outputs[0];x,y,_=n.sep(uv);q=n.xyz(n.m('MULTIPLY',x,9.),n.m('MULTIPLY',y,.35));k=n.noise(q,1.6,6,.65);c=n.ramp(k,[(.25,(.035,.024,.018)),(.55,(.13,.095,.07)),(.8,(.26,.22,.18))]);n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.85,'Normal':n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('MULTIPLY',k,.55)})}));twig=n.mat
for nm,m in P['stem']:put(nm,m,dict(stalk=stalk,petiole=stalk,vine=vine,twig=twig)[nm])
n=Nodes('hair');n.out(n.node('ShaderNodeMixShader',[.5,n.node('ShaderNodeBsdfDiffuse',{'Color':(.95,.80,.45,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(.95,.75,.35,1)})]))
if 'bare' not in sys.argv:put('hair',DW['hair'],n.mat);('silk' in DW) and put('silk',DW['silk'],n.mat)
# ---------------------------------------------------------------- water, true optics
def water(name,cheap):
    n=Nodes(name);gl=n.node('ShaderNodeBsdfGlass',{'Color':(1,1,1,1),'Roughness':0.,'IOR':1.333})
    if cheap:n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',n.node('ShaderNodeLightPath').outputs['Is Shadow Ray'],(0. if MNEE else .8) if cheap==1 else n.m('MULTIPLY',.92,n.node('ShaderNodeNewGeometry').outputs['Backfacing'])),gl,n.node('ShaderNodeBsdfTransparent',{'Color':(1,1,1,1)})]))         # small beads: their shadows are let through, their bright spots are too small to matter
    else:n.out(gl)
    return n.mat
dew=water('dew',1)
if 'bare' not in sys.argv:put('dew',DW['water'],dew);put('hairdew',DW['hairdew'],dew)
d=np.load(D+f"/drop_raw{a.get('dtag','')}.npz");f=d['f'][:,::-1];drop=put('drop',dict(v=d['v'],f=f),water('water',2),normals=d['n'] if 'n' in d else None);drop.hide_render='nodrop' in sys.argv
if MNEE:
    for o in bpy.data.objects:
        if o.name.startswith(('corolla','bud','disc','pair') if what!='drop' else ('corolla0','corolla1')) and not o.name.startswith('corolla10'):o.cycles.is_caustics_receiver=True
        if o.name in('dew','drop'):o.cycles.is_caustics_caster=o.name=='dew'
# ---------------------------------------------------------------- far things
SHRUBS=gf('shrubs',0);SHADE=gf('shade',1);import far;far.build(globals())
# ---------------------------------------------------------------- the lens
pit=math.radians(gf('pitch',3.));look=np.array([0,math.cos(pit),-math.sin(pit)])
if what=='drop':dist,high,ap,foc=160.,8.2,gf('ap',2.2),160-gf('front',2.2)
else:dist,high,ap,foc=600.,150.,gf('ap',11.),600.
if what=='near':                                                                                                        # a loupe for looking at details: at=x,y,z wide=mm
    q=np.array([float(v) for v in a['at'].split(',')]);camera(q-look*200,q,fov=2*math.degrees(math.atan(gf('wide',20.)/400)),focus=200,aperture=gf('ap',1.))
elif what=='moth':camera(MOTH+[0,-500,0],MOTH+[0,0,-15],fov=30)
else:camera(-look*dist,(0,0,0),fov=2*math.degrees(math.atan(high/2*1920/804/dist)),focus=foc,aperture=ap)
if 'part' in a:
    i,m=map(int,a['part'].split('/'));S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x=0;S.render.border_max_x=1;S.render.border_min_y=i/m;S.render.border_max_y=(i+1)/m
if 'box' in a:x0,x1,y0,y1=map(float,a['box'].split(','));S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
import time;t=time.time()
if 'raw' not in sys.argv:shoot(f"{D}/r/{a.get('out',what)}.exr");print('PICTURE',time.time()-t,'s')
else:                                                                                                                   # full pictures in passes: every pass is a whole noisy picture, finish.py adds them up. carries on where it stopped
    vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True;q=S.render.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='16';fo=f"{D}/r/{a.get('out',what)}";os.makedirs(fo,exist_ok=True);lim=gf('minutes',9.)*60;T0=time.time();k=0;last=0
    while k<gf('passes',8):
        f=f'{fo}/{k:03d}.exr'
        if not os.path.exists(f):
            if time.time()-T0+last>lim:print('time is up');break
            t=time.time();S.cycles.seed=1000+k;shoot(fo+'/tmp.exr');os.replace(fo+'/tmp.exr',f);last=time.time()-t;print('PASS',k,round(last,1),'s',flush=True)
        k+=1
