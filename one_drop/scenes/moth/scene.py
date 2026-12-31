"""still 14. python3 scene.py [w=1920] [spp=64] [seed=0] [out=name] [thin=1] [raw passes= minutes=] …   linear light → data/moth/r/<name>.exr
   World, millimetres, as in the finished film picture: x right, y away from the lens, z up. The drop hangs at (0,0,0) (the flower scene builds the same plant as in a mirror)."""
import sys,os,pickle,math,time,numpy as np;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/moth']
import bpy,mathutils;from bl import *
D=H+'/data/moth/';PL=D+'flower/';J=H+'/data/moth/next.txt'
if 'out=q' in sys.argv and os.path.exists(J):sys.argv[1:]=open(J).read().split();print('doing instead:',sys.argv[1:],flush=True)
a=dict(x.split('=') for x in sys.argv[1:] if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));no=lambda k:('no'+k) in sys.argv
W_=gf('w',1920);H_=round(W_*804/1920);spp=gf('spp',64);unit=lambda q:np.asarray(q,float)/np.linalg.norm(q)
SUN=np.array([-math.sin(math.radians(52))*math.cos(math.radians(8.44)),math.cos(math.radians(52))*math.cos(math.radians(8.44)),math.sin(math.radians(8.44))])
# ---------------------------------------------------------------- where the moth sits
YAW,ROLL=math.radians(gf('yaw',43.)),math.radians(gf('roll',18.));E=np.array([gf('ex',-6.9),gf('ey',-1.2),gf('ez',-.1)])          # E: middle of the near eye
F0=np.array([math.cos(YAW),-math.sin(YAW),0]);L0=np.array([-math.sin(YAW),-math.cos(YAW),0]);c_,s_=math.cos(ROLL),math.sin(ROLL);RY=np.array([[c_,0,-s_],[0,1,0],[s_,0,c_]]);MR=RY@np.stack([F0,L0,[0,0,1.]],1);EYE=np.array([.05,1.42,0.]);T0=E-MR@EYE
put=lambda X:X@MR.T.astype(np.float32)+T0.astype(np.float32)
OFF=np.array([.45,.35,-.45]);plant=lambda m:dict({k:v for k,v in m.items() if k!='n'},v=((m['v']+OFF)*[-1,1,1]).astype(np.float32),f=m['f'][:,::-1])
os.makedirs(D+'r',exist_ok=True);fresh();S=setup(W_,H_,spp,gf('seed',0),denoise='raw' not in sys.argv,bounces=(gf('b',14),8,5,12,12),clamp=gf('clamp',0.));S.cycles.use_light_tree=True;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=True;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=3
# ---------------------------------------------------------------- light: the same wood and the same sun as over the flower
SUNE,SUNC=gf('sun',7.5),(1.,.68,.38)
w=bpy.data.worlds.new('w');S.world=w;n=Nodes('',w.node_tree);im=bpy.data.images.load(PL+'world.exr');im.colorspace_settings.name='Non-Color';g=n.node('ShaderNodeTexCoord').outputs['Generated'];x,y,z=n.sep(g);e=n.node('ShaderNodeTexEnvironment',{'Vector':n.xyz(n.m('MULTIPLY',x,-1.),y,z)},image=im,interpolation='Linear')
front=n.m('MULTIPLY',n.smooth(n.m('MULTIPLY',y,-1.),.05,.85),gf('front_',.75));lum=n.v('DOT_PRODUCT',e.outputs[0],(.2126,.7152,.0722));card=n.v('MULTIPLY',n.xyz(lum,lum,lum),tuple(gf('card',1.7)*np.array([.97,.93,1.03])));e=n.mix(front,e,card)      # the side behind the lens a little whiter and brighter, as with a photographer's white card
bg=n.node('ShaderNodeBackground',[e,gf('sky',1.)]);o=n.node('ShaderNodeOutputWorld');n.t.links.new(bg.outputs[0],o.inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
l=bpy.data.lights.new('sun','SUN');l.energy=SUNE;l.color=SUNC;l.angle=math.radians(gf('disc',.53));so=bpy.data.objects.new('sun',l);so.rotation_euler=mathutils.Vector(SUN.tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
# ---------------------------------------------------------------- hair
def hairs(name,X,R,C,mat,twosided=True):
    N,K=X.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*N);cu.attributes['position'].data.foreach_set('vector',X.astype(np.float32).ravel());r=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',R.astype(np.float32).ravel())
    t=cu.attributes.new('col','FLOAT_VECTOR','POINT');t.data.foreach_set('vector',C.astype(np.float32).ravel());o=bpy.data.objects.new(name,cu);cu.materials.append(mat);S.collection.objects.link(o);return o
def fur(name,through=.45,shine=.05,rough=.35,warm=(1.,.93,.80)):
    """a hollow scale-hair: scatters light, lets a good part through, a thin shine"""
    n=Nodes(name);c=n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector'];d=n.node('ShaderNodeBsdfDiffuse',{'Color':c});tc=n.mix(1.,c,(*warm,1),'MULTIPLY');t=n.node('ShaderNodeBsdfTranslucent',{'Color':tc});g=n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':rough});m=n.node('ShaderNodeMixShader',[through,d,t]);n.out(n.node('ShaderNodeMixShader',[shine,m,g]));return n.mat
FUR=fur('fur')
z=np.load(D+'parts/wool.npz');th=gf('thin',1)
if no('moth'):sys.argv+=['nolegs','nodew'];th=4000
hairs('wool',put(z['X'][::th]),z['R'][::th]*(th**.5),z['C'][::th],FUR)
z=np.load(D+'parts/skin.npz');n=Nodes('skin');n.out(n.node('ShaderNodeBsdfDiffuse',{'Color':n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector']}));None if no('moth') else mesh('skin',dict(v=put(z['v']),f=z['f'],col=z['col']),n.mat)
z=np.load(D+'parts/small.npz');hairs('loose',put(z['X']),z['R'],z['C'],FUR)
def water(name,r):n=Nodes(name);n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',n.node('ShaderNodeLightPath').outputs['Is Shadow Ray'],.85),n.node('ShaderNodeBsdfGlass',{'Color':(1,1,1,1),'Roughness':r,'IOR':1.333}),n.node('ShaderNodeBsdfTransparent',{'Color':(1,1,1,1)})]));return n.mat
WATER=water('dew',.03);DROPW=water('drop',.012)
def balls(name,P,R,mat,nu=18,nv=11,sm=True):
    t=np.linspace(0,np.pi,nv);p=np.linspace(0,2*np.pi,nu,endpoint=False);u=np.stack([np.sin(t)[:,None]*np.cos(p),np.sin(t)[:,None]*np.sin(p),np.repeat(np.cos(t)[:,None],nu,1)],-1).reshape(-1,3);i=np.arange(nu*nv).reshape(nv,nu);j=np.roll(i,-1,1);f=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4);return mesh(name,dict(v=(P[:,None]+u*R[:,None,None]).reshape(-1,3),f=np.concatenate([f+k*len(u) for k in range(len(P))])),mat)
if not no('dew'):balls('dew',put(z['P'].astype(np.float32)),z['Q'],WATER)
# ---------------------------------------------------------------- the eye
def eyeskin():
    n=Nodes('eye');ax=n.node('ShaderNodeAttribute',attribute_name='ax').outputs['Vector'];rnd=n.attr('rnd');rr=n.attr('rr');geo=n.node('ShaderNodeNewGeometry');inc=geo.outputs['Incoming']
    lean=n.v('NORMALIZE',n.v('ADD',inc,(gf('gx',.12),0.,gf('gz',-.10))));ang=n.m('DEGREES',n.m('ARCCOSINE',n.m('MINIMUM',n.v('DOT_PRODUCT',ax,lean),.99999)));r2=n.m('FRACT',n.m('MULTIPLY',rnd,37.7));an=n.m('ADD',ang,n.m('MULTIPLY',n.m('SUBTRACT',rnd,.5),gf('grain',4.)))
    x,y,z=n.sep(ax);wob=n.noise(ax,1.6,2);R=n.m('ADD',gf('disk',37.),n.m('MULTIPLY',n.m('SUBTRACT',wob,.5),14.));q=n.m('DIVIDE',an,R)                       # q: 0 in the middle of the glow, 1 at its rim
    inside=n.smooth(q,1.05,.84,0.,1.);ring=n.m('MULTIPLY',n.smooth(q,.62,.95,0.,1.),inside);core=n.smooth(n.m('DIVIDE',ang,R),.05,.85,gf('core',.16),.60);halo=n.m('MULTIPLY',n.smooth(q,1.75,.95,0.,1.),.045)
    lens=n.smooth(rr,1.,.35,.10,1.);amount=n.m('ADD',n.m('MULTIPLY',core,inside),n.m('ADD',n.m('MULTIPLY',ring,.38),halo));amount=n.m('MULTIPLY',n.m('MULTIPLY',amount,lens),n.m('ADD',.55,n.m('MULTIPLY',r2,.75)))
    amount=n.m('MULTIPLY',amount,n.smooth(n.m('ADD',n.m('MULTIPLY',x,.8),n.m('MULTIPLY',z,-.5)),-.65,.65,.20,1.25))
    c=n.ramp(n.m('MULTIPLY',q,.8),[(0,(.42,.060,.012)),(.40,(.72,.17,.022)),(.74,(1.,.40,.065)),(.82,(1.,.47,.10)),(.95,(.75,.16,.03))]);em=n.node('ShaderNodeEmission',{'Color':c,'Strength':n.m('MULTIPLY',amount,gf('glow',.30))});n.mat.cycles.emission_sampling='NONE'
    dark=n.node('ShaderNodeBsdfDiffuse',{'Color':(.016,.008,.020,1)});dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',inc,geo.outputs['Normal']));fr=n.m('ADD',.045,n.m('MULTIPLY',.95,n.m('POWER',n.m('SUBTRACT',1.,dt),5.)));sharp=n.node('ShaderNodeBsdfGlossy',{'Color':(.97,.93,1.,1),'Roughness':gf('er',.035)});soft=n.node('ShaderNodeBsdfGlossy',{'Color':(.62,.55,.95,1),'Roughness':.42})
    b=n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,gf('shine',3.)),n.node('ShaderNodeMixShader',[gf('haze',.045),dark,soft]),sharp]);n.out(n.node('ShaderNodeAddShader',[b,em]));return n.mat
z=np.load(D+'parts/eye.npz');EM=eyeskin()
def eye(side):
    v=(z['v']+EYE)*np.array([1,side,1]);ax=z['ax']*np.array([1,side,1]);f=z['f'] if side<0 else z['f'][:,::-1];mesh('eye',dict(v=put(v.astype(np.float32)),f=f,ax=(ax@MR.T),rnd=z['rnd'],rr=z['rr']),EM)
if not no('moth'):eye(1);eye(-1)
# ---------------------------------------------------------------- feelers and legs
import limbs as lb;from body import PLUM,DARK
def horn():
    n=Nodes('horn');obj=n.node('ShaderNodeTexCoord').outputs['Object'];k=n.noise(obj,3.,3);c=n.mix(k,(.86,.58,.10,1),(.93,.72,.20,1));d=n.node('ShaderNodeBsdfDiffuse',{'Color':c});t=n.node('ShaderNodeBsdfTranslucent',{'Color':(.95,.66,.17,1)});g=n.node('ShaderNodeBsdfGlossy',{'Roughness':.32});fr=n.node('ShaderNodeFresnel',{'IOR':1.5}).outputs[0];n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,.5),n.node('ShaderNodeMixShader',[.62,d,t]),g]));return n.mat
HORN=horn();FLUFF=fur('fluff',.6,.05,.3,(1.,.9,.7))
for sd in(1,-1) if not no('moth') else ():
    m,(hx,hr),_=lb.feeler(sd,np.random.default_rng(40+sd));mesh('feeler',dict(v=put(m['v']),f=m['f']),HORN);hairs('feelerhair',put(hx),hr,np.broadcast_to(np.array([.92,.78,.42]),hx.shape),FLUFF)
n=Nodes('shell');n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':(.05,.014,.014,1),'Roughness':.35}));SHELL=n.mat
def leg(rng,pts,r,tones,dens=1.6,L=.36):
    """pts: joints in the world; r: half width at each; tones: colour of every stretch"""
    for i in range(len(pts)-1):
        p,q=np.array(pts[i],float),np.array(pts[i+1],float);d=q-p;l=np.linalg.norm(d);sag=np.cross(d/l,unit(np.cross(d,[0,0,1])))*l*.05*rng.uniform(-1,1);C=lb.bez([p,p+d*.5+sag,q],24);s=np.linspace(0,1,24);w=np.interp(s,[0,.12,.55,.9,1],[.80,1.,1.05,.95,.80])*np.interp(s,[0,1],[r[i],r[i+1]]);v,f,_=lb.tube(C,w,w*.9,14);mesh('leg',dict(v=v,f=f),SHELL)
        A=2*np.pi*(r[i]+r[i+1])/2*l;m=int(A*1500*dens);inner,outer=tones[i]
        def tone(u,a,rng):
            k=lb.ss(-.2,.5,np.sin(a-1.9)+rng.normal(0,.2,len(a)))[:,None]*lb.ss(1.02,.62,u+rng.normal(0,.05,len(a)))[:,None];c=np.array(outer)*(1-k)+np.array(inner)*k;ring=lb.ss(.86,1.,u+rng.normal(0,.03,len(u)))[:,None]*.55;c=c*(1-ring)+np.array([.42,.26,.22])*ring;return c*np.exp(rng.normal(0,.38,(len(a),1)))
        X,R,c=lb.scales(rng,C,w,m,min(L,l*.55),15,11,tone);hairs('leghair',X,R,c,FUR);X,R,c=lb.scales(rng,C,w,m//22,min(L*1.4,l*.6),11,34,tone);hairs('leghair',X,R,c,FUR)
CR=(.90,.82,.66);PL_=tuple(PLUM*1.35);PK=tuple(PLUM*2.1+np.array([.03,.012,.01]))
e=lambda x,y,z:E+np.array([x,y,z])
if not no('legs'):
    r_=np.random.default_rng(77)
    leg(r_,[e(-4.2,-1.6,-5.4),e(-1.95,-3.0,-2.0),e(2.7,-2.75,-3.0),e(4.4,-2.55,-3.08),e(5.8,-2.35,-2.92),e(7.0,-2.15,-2.70),e(8.3,-1.95,-2.55),e(10.2,-1.8,-2.45)],[.58,.44,.33,.24,.225,.22,.21,.20],[(CR,PL_),(PL_,PL_),(PK,PL_),(PK,PL_),(PK,PL_),(PK,PL_),(PK,PL_)])
# ---------------------------------------------------------------- the flower and the drop
if not no('flower'):
    P=pickle.load(open(PL+'plant_c.pkl','rb'))
    if 'all' not in sys.argv:P=dict(corolla=[P['corolla'][i] for i in(0,1,2,7)],bud=[],thread=[P['thread'][i] for i in(0,1,2,7)],anther=[],knob=[],ovary=[],leaf=[],stem=[])
    import flowerskin as fs;fs.build(globals(),P)
# ---------------------------------------------------------------- the woods behind, far out of focus: leaves in the low sun and wet glints
if not no('far'):
    r_=np.random.default_rng(gf('fs',5));aim=E+[gf('tx',1.),0,gf('tz',.55)]
    def far(name,k,d_,t_):n=Nodes(name);n.out(n.node('ShaderNodeAddShader',[n.node('ShaderNodeBsdfDiffuse',{'Color':(*d_,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(*t_,1)})]));return n.mat
    M_=[far('far0',0,(.04,.075,.035),(.11,.17,.03)),far('far1',1,(.03,.05,.03),(.07,.10,.02)),far('far2',2,(.02,.018,.03),(.02,.02,.02))]
    def leafs(c,n_,spread,size,mats):
        V=[];F=[];o=0;t=np.linspace(0,2*np.pi,14,endpoint=False)
        for i in range(n_):
            q=np.linalg.qr(r_.normal(0,1,(3,3)))[0];s_=size*r_.uniform(.6,1.4);p=np.stack([np.cos(t)*s_*.5,np.sin(t)*s_*.30*(1+.3*np.cos(t)),0*t],1)@q.T+c+r_.normal(0,1,3)*spread;V.append(p);F.append(np.stack([np.full(12,0),np.arange(1,13),np.arange(2,14),np.arange(2,14)],1)+o);o+=14
        mesh('farleaf',dict(v=np.concatenate(V),f=np.concatenate(F)),mats,smooth=False)
    at=lambda u,v,d:aim+np.array([u*(d+124),d,v*(d+124)-.0524*d])                          # u, v: picture place as a slope: the edges are at ±.077, ±.032
    leafs(at(.050,-.036,2300),46,(50,200,22),50,M_[0]);leafs(at(.018,-.040,1500),40,(45,150,16),40,M_[1]);leafs(at(-.080,.034,2600),60,(80,200,40),64,M_[1]);leafs(at(.080,.030,1900),46,(45,150,34),52,M_[1]);leafs(at(-.060,-.034,2100),50,(80,150,20),50,M_[2])
    GO,GR,VI=(1.,.58,.20),(.72,.78,.26),(.55,.46,.95)
    for u,v,d,k,c in((.021,.017,300,2.2,GO),(.030,.0045,120,1.5,VI),(.012,.0245,700,2.0,VI),(.0265,-.0085,210,1.3,GR),(.017,-.002,1400,1.1,GR),(-.0515,.0235,380,2.2,GO),(-.0635,.012,900,2.2,VI),(-.034,.0265,200,1.6,GO),(.0615,-.006,520,2.0,GO),(.0515,-.0215,240,1.6,GR),(.064,-.022,900,1.6,VI),(.040,.030,1100,1.8,VI)):
        n=Nodes('glint');n.out(n.node('ShaderNodeEmission',{'Color':(*c,1),'Strength':k*gf('glint',1.)}));n.mat.cycles.emission_sampling='NONE';o=balls('glint',at(u,v+.0,d)[None],np.array([.0052*d*d/(d+124.)]),n.mat,24,14);o.visible_diffuse=False;o.visible_shadow=False;o.visible_transmission=False;o.visible_glossy=False
# ---------------------------------------------------------------- the lens
HH=gf('high',7.4);DIST=gf('dist',124.);pit=math.radians(3.);look=np.array([0,math.cos(pit),-math.sin(pit)]);to=E+[gf('tx',1.),0,gf('tz',.55)];camera(to-look*DIST,to,fov=2*math.degrees(math.atan(HH/2*1920/804/DIST)),focus=DIST-gf('front',1.0),aperture=gf('ap',2.6),blades=0)
if 'box' in a:x0,x1,y0,y1=map(float,a['box'].split(','));S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
import resource;gb=lambda:round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2)
if 'raw' not in sys.argv:t=time.time();shoot(f"{D}r/{a.get('out','q')}.exr");print('PICTURE',round(time.time()-t,1),'s',gb(),'GB')
else:                                                                                                                   # full pictures in passes: every pass is a whole noisy picture, finish.py adds them up. carries on where it stopped
    vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True;S.render.use_persistent_data=True;q=S.render.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='16';fo=f"{D}r/{a.get('out','full')}";os.makedirs(fo,exist_ok=True);lim=gf('minutes',9.)*60;T0=time.time();k=0;last=0
    while k<gf('passes',8):
        f=f'{fo}/{k:03d}.exr'
        if not os.path.exists(f):
            if time.time()-T0+last>lim:print('time is up');break
            t=time.time();S.cycles.seed=1000+k;shoot(fo+'/tmp.exr');os.replace(fo+'/tmp.exr',f);last=time.time()-t;print('PASS',k,round(last,1),'s',gb(),'GB',flush=True)
        k+=1
