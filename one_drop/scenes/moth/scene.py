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
SUNE,SUNC=gf('sun',9.),(1.,.70,.42)
w=bpy.data.worlds.new('w');S.world=w;n=Nodes('',w.node_tree);im=bpy.data.images.load(PL+'world.exr');im.colorspace_settings.name='Non-Color';g=n.node('ShaderNodeTexCoord').outputs['Generated'];x,y,z=n.sep(g);e=n.node('ShaderNodeTexEnvironment',{'Vector':n.xyz(n.m('MULTIPLY',x,-1.),y,z)},image=im,interpolation='Linear')
front=n.m('MULTIPLY',n.smooth(n.m('MULTIPLY',y,-1.),-.15,.70),gf('front_',.92));lum=n.v('DOT_PRODUCT',e.outputs[0],(.2126,.7152,.0722));card=n.v('MULTIPLY',n.xyz(lum,lum,lum),tuple(gf('card',2.6)*np.array([.88,.90,1.16])));e=n.mix(front,e,card)      # the side behind the lens a little whiter and brighter, as with a photographer's white card
bg=n.node('ShaderNodeBackground',[e,gf('sky',1.)]);o=n.node('ShaderNodeOutputWorld');n.t.links.new(bg.outputs[0],o.inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
l=bpy.data.lights.new('sun','SUN');l.energy=SUNE;l.color=SUNC;l.angle=math.radians(gf('disc',.53));so=bpy.data.objects.new('sun',l);so.rotation_euler=mathutils.Vector(SUN.tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
# ---------------------------------------------------------------- hair
def hairs(name,X,R,C,mat,twosided=True):
    N,K=X.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*N);cu.attributes['position'].data.foreach_set('vector',X.astype(np.float32).ravel());r=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',R.astype(np.float32).ravel())
    t=cu.attributes.new('col','FLOAT_VECTOR','POINT');t.data.foreach_set('vector',C.astype(np.float32).ravel());o=bpy.data.objects.new(name,cu);cu.materials.append(mat);S.collection.objects.link(o);return o
def fur(name,through=.45,shine=.05,rough=.35,warm=(1.,.985,.965)):
    """a hollow scale-hair: scatters light, lets a good part through, a thin shine"""
    n=Nodes(name);c=n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector'];d=n.node('ShaderNodeBsdfDiffuse',{'Color':c});tc=n.mix(1.,c,(*warm,1),'MULTIPLY');t=n.node('ShaderNodeBsdfTranslucent',{'Color':tc});g=n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':rough});m=n.node('ShaderNodeMixShader',[through,d,t]);n.out(n.node('ShaderNodeMixShader',[shine,m,g]));return n.mat
FUR=fur('fur',.55,.05,.35)
z=np.load(D+'parts/wool.npz');th=gf('thin',1)
if no('moth'):sys.argv+=['nolegs','nodew'];th=4000
hairs('wool',put(z['X'][::th]),z['R'][::th]*(th**.5),z['C'][::th],FUR)
z=np.load(D+'parts/skin.npz');n=Nodes('skin');n.out(n.node('ShaderNodeBsdfDiffuse',{'Color':n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector']}));None if no('moth') else mesh('skin',dict(v=put(z['v']),f=z['f'],col=z['col']),n.mat)
z=z0=np.load(D+'parts/small.npz');hairs('loose',put(z['X']),z['R'],z['C'],FUR)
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
    n=Nodes('horn');obj=n.node('ShaderNodeTexCoord').outputs['Object'];k=n.noise(obj,3.,3);c=n.mix(k,(.86,.67,.20,1),(.93,.80,.36,1));sg=n.attr('seg');c=n.mix(n.m('MULTIPLY',n.m('MAXIMUM',sg,0.),.75),c,(.42,.20,.05,1));c=n.mix(n.m('MULTIPLY',n.m('MAXIMUM',n.m('MULTIPLY',sg,-1.),0.),.5),c,(.70,.38,.09,1));d=n.node('ShaderNodeBsdfDiffuse',{'Color':c});t=n.node('ShaderNodeBsdfTranslucent',{'Color':(.95,.72,.24,1)});g=n.node('ShaderNodeBsdfGlossy',{'Roughness':.32});fr=n.node('ShaderNodeFresnel',{'IOR':1.5}).outputs[0];n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,.5),n.node('ShaderNodeMixShader',[.62,d,t]),g]));return n.mat
HORN=horn();FEEL=[];FLUFF=fur('fluff',.6,.05,.3,(1.,.9,.7))
for sd in(1,-1) if not no('moth') else ():
    m,(hx,hr),ax_=lb.feeler(sd,np.random.default_rng(40+sd));mesh('feeler',dict(v=put(m['v']),f=m['f'],seg=m['seg']),HORN);FEEL.append(m['dew']);x_,r2_,c2_=lb.scales(np.random.default_rng(50+sd),ax_[0],ax_[4]*.96,1500,.10,16,5,lambda u,a,rng:np.array([.90,.80,.50])*np.exp(rng.normal(0,.12,(len(u),1))),ends=(.0,.8));hairs('feelerscales',put(x_.astype(np.float32)),r2_,c2_,FUR);no('dew') or balls('dew',put(m['dew'][0].astype(np.float32)),m['dew'][1].astype(np.float32),WATER);hairs('feelerhair',put(hx),hr,np.broadcast_to(np.array([.92,.78,.42]),hx.shape),FLUFF)
LEGF=fur('legf',.35,.13,.30);n=Nodes('shell');n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':(.05,.014,.014,1),'Roughness':.35}));SHELL=n.mat
def leg(rng,pts,r,tones,dens=1.6,L=.40):
    """pts: joints in the world (hip, knee, ankle, toes …); r: half width at each; tones: colour of every stretch (belly side, outer side). thigh and shin are one bent limb, the foot five short joints"""
    P=[np.array(q,float) for q in pts];h,k_,an=P[0],P[1],P[2];u1=unit(k_-h);u2=unit(an-k_);A_,B_=k_-u1*.55,k_+u2*.60;C=np.concatenate([h+(A_-h)*np.linspace(0,1,26)[:-1,None],lb.bez([A_,k_+(u1-u2)*.10,B_],15)[:-1],B_+(an-B_)*np.linspace(0,1,34)[:,None]]);C=C+np.cross(u2,unit(np.cross(u2,[0,0,1])))[None]*(np.sin(np.linspace(0,1,len(C))*np.pi*3)*.05)[:,None]
    sl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);kn=np.linalg.norm(A_-h)+.5;w=np.interp(sl,[0,kn*.6,kn-.35,kn+.05,kn+.7,kn+(sl[-1]-kn)*.6,sl[-1]-.25,sl[-1]],[r[0],r[0]*.98,r[1]*1.0,r[1]*1.08,r[1]*.92,r[2]*1.18,r[2]*1.05,r[2]*.8]);kn/=sl[-1]
    def dress(C,w,tone,n,L):
        v,f,_=lb.tube(C,w,w*.9,16);mesh('leg',dict(v=v,f=f),SHELL)
        for N_,l,wd,li in((n,L,20,7),(n//24,L*1.3,12,26)):X,R,c=lb.scales(rng,C,w,N_,l,wd,li,tone);hairs('leghair',X,R,c,LEGF)
    def tone(u,a,rng):
        inn=lb.ss(-.2,.5,np.sin(a-1.9)+rng.normal(0,.2,len(a)))[:,None];cream=inn*lb.ss(kn*.60,kn*.18,u+rng.normal(0,.025,len(a)))[:,None];cap=(np.exp(-((u-kn)/.05)**2))[:,None];c=np.array(tones[1][1])*(1-cream)+np.array(tones[0][0])*cream;c=c*(1-cap*.45);pal=lb.ss(kn+.1,1.,u)[:,None]*.35;c=c*(1-pal)+np.array(PK)*pal;return c*np.exp(rng.normal(0,.36,(len(a),1)))
    dress(C,w,tone,int(2*np.pi*w.mean()*sl[-1]*1700*dens),L)
    for i in range(2,len(P)-1):
        p,q=P[i],P[i+1];d=q-p;l=np.linalg.norm(d);C=p+d*np.linspace(-.03,1.0,12)[:,None];C[:,2]+=np.sin(np.linspace(0,np.pi,12))*.05*l;s=np.linspace(0,1,12);w=np.interp(s,[0,.15,.8,1],[.72,.92,1.10,.9])*np.interp(s,[0,1],[r[i]*.78,r[i+1]*.78]) if i==2 else np.interp(s,[0,.15,.8,1],[.72,.92,1.12,.9])*np.interp(s,[0,1],[r[i],r[i+1]])
        def tone2(u,a,rng):ring=lb.ss(.80,.98,u+rng.normal(0,.03,len(u)))[:,None]*.5;c=np.array(tones[i][1])*(1-ring)+np.array([.50,.33,.27])*ring;return c*np.exp(rng.normal(0,.34,(len(a),1)))
        dress(C,w,tone2,int(2*np.pi*w.mean()*l*1700*dens),min(.28,l*.4))
        e_=C[-1];X=np.stack([np.stack([e_+unit(rng.normal(0,1,3)*[1,.6,1]-[0,0,.6])*w[-1]*.7+(unit(d)*.6+unit(rng.normal(0,1,3)-[0,0,1.])*.8)*t*.20 for t in np.linspace(0,1,4)]) for _ in range(4)]);X=X[:,:1]+(X[:,-1:]-X[:,:1])*np.linspace(0,1,4)[None,:,None];hairs('spur',X,np.repeat(np.array([[.016,.014,.010,.002]]),4,0),np.full(X.shape,.03),LEGF)
CR=(.90,.82,.66);PL_=(.235,.068,.090);PK=(.42,.165,.190)
e=lambda x,y,z:E+np.array([x,y,z])
if not no('legs'):
    r_=np.random.default_rng(77)
    leg(r_,[e(-4.2,-1.6,-5.4),e(-1.95,-3.0,-2.0),e(2.7,-2.75,-3.0),e(4.4,-2.55,-3.08),e(5.8,-2.35,-2.92),e(7.0,-2.15,-2.70),e(8.3,-1.95,-2.55),e(10.2,-1.8,-2.45)],[.52,.40,.29,.27,.225,.215,.205,.19],[(CR,PL_),(PL_,PL_),(PK,PL_),(PK,PL_),(PK,PL_),(PK,PL_),(PK,PL_)])
# ---------------------------------------------------------------- the rest of the moth, for the wider picture: abdomen, wings, the other legs
if 'whole' in sys.argv:
    q=np.load(D+'parts/abdomen.npz');n=Nodes('belly');n.out(n.node('ShaderNodeBsdfDiffuse',{'Color':(.5,.46,.38,1)}));mesh('belly',dict(v=put(q['v']),f=q['f']),n.mat);tb=gf('thinb',1);hairs('bellywool',put(q['X'][::tb]),q['R'][::tb]*tb**.5,q['C'][::tb],FUR)
    def wingskin(k):
        n=Nodes('wing'+k);uv=n.node('ShaderNodeUVMap').outputs[0];c=n.image(D+f'parts/{k}.png',uv,interp='Cubic').outputs[0];v=n.image(D+f'parts/{k}_v.png',uv,interp='Cubic').outputs[0];obj=n.node('ShaderNodeTexCoord').outputs['Object'];sc=n.noise(obj,9.,3,.6);b=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('ADD',n.m('MULTIPLY',v,.12),n.m('MULTIPLY',sc,.05))})
        thr=n.mix(1.,n.node('ShaderNodeGamma',[c,1.25]).outputs[0],(.96,1.,.62,1),'MULTIPLY');thr=n.mix(n.m('MULTIPLY',v,.45),thr,(.30,.34,.14,1));body=n.node('ShaderNodeMixShader',[.50,n.node('ShaderNodeBsdfDiffuse',{'Color':c,'Normal':b}),n.node('ShaderNodeBsdfTranslucent',{'Color':thr,'Normal':b})]);n.out(n.node('ShaderNodeMixShader',[.05,body,n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.42,'Normal':b})]));return n.mat
    rw=np.random.default_rng(31)
    for k in('fore','hind'):
        wm=wingskin(k)
        for sd in(1,-1):
            q=np.load(D+f'parts/{k}{sd}.npz');mesh('wing',dict(v=put(q['v']),f=q['f'],uv=q['uv']),wm);V_,F_=q['v'],q['f'];A3=V_[F_];nr=np.cross(A3[:,1]-A3[:,0],A3[:,2]-A3[:,0]);ar=np.linalg.norm(nr,axis=1);nr/=ar[:,None];rr_=q['r'][F_].mean(1);pw=ar*np.exp(-(rr_/.20)**2);kk=rw.choice(len(F_),9000,p=pw/pw.sum());w_=rw.dirichlet((1,1,1),9000);p_=(A3[kk]*w_[...,None]).sum(1);sg=np.where(rw.random(9000)<.6,1,-1)[:,None]*nr[kk];away=unit(p_-V_[q['r'].argmin()]);s_=np.linspace(0,1,6);L_=(1.8*np.exp(-(rr_[kk]/.25)**2)+.5)*rw.lognormal(0,.3,9000);dr=away+sg*.35+rw.normal(0,.18,(9000,3));dr/=np.linalg.norm(dr,axis=1)[:,None];X=p_[:,None]+dr[:,None]*(s_[None]*L_[:,None])[...,None]-sg[:,None]*(.25*s_[None]**2*L_[:,None])[...,None];gm=np.array([.80,.88,.68])*rw.uniform(.85,1.05,(9000,1));hairs('winghair',put(X.astype(np.float32)),np.repeat((6e-3*np.interp(s_,[0,.5,1],[.7,1,.2]))[None],9000,0),np.repeat(gm[:,None],6,1),FUR)
    M2=lambda f,l,d:(MR@np.array([f,l,d])+T0)
    r_=np.random.default_rng(78);TN=[(CR,PL_),(PL_,PL_)]+[(PK,PL_)]*5;foot=lambda an,ft,n_=5:[an+(ft-an)*t+np.array([0,0,.25*math.sin(t*3.1)]) for t in np.linspace(0,1,n_+1)];R_=[.55,.42,.30,.25,.22,.21,.20,.19]
    for hip,knee,ankle,ft in((M2(-4.6,3.2,-6.8),np.array([-6.2,-4.6,-8.6]),np.array([-.6,-4.4,-7.6]),np.array([4.0,-3.2,-4.7])),(M2(-7.0,3.0,-7.2),np.array([-9.6,-4.0,-13.5]),np.array([-3.6,-3.6,-14.5]),np.array([2.2,-1.5,-13.2])),(M2(-2.6,-1.6,-6.2),np.array([-3.6,.6,-4.6]),np.array([.4,.9,-3.6]),np.array([4.2,-1.2,-1.6])),(M2(-4.4,-2.6,-6.6),np.array([-4.2,1.2,-8.8]),np.array([1.0,.2,-7.6]),np.array([4.3,-1.6,-3.6]))):leg(r_,[hip,knee]+foot(ankle,ft),R_,TN)
# ---------------------------------------------------------------- the flower and the drop
if not no('flower'):
    P=pickle.load(open(PL+'plant_c.pkl','rb'))
    if 'all' not in sys.argv:P=dict(corolla=[P['corolla'][i] for i in(0,1,2,7)],bud=[],thread=[P['thread'][i] for i in(0,1,2,7)],anther=[],knob=[],ovary=[],leaf=[],stem=[])
    import flowerskin as fs;fs.build(globals(),P)
# ---------------------------------------------------------------- the woods behind, far out of focus: leaves in the low sun and wet glints
if 'whole' in sys.argv and not no('far'):import farwide;farwide.build(globals(),P)
elif not no('far'):
    r_=np.random.default_rng(gf('fs',5));aim=E+[gf('tx',1.),0,gf('tz',.63)]
    def far(name,k,d_,t_):n=Nodes(name);n.out(n.node('ShaderNodeAddShader',[n.node('ShaderNodeBsdfDiffuse',{'Color':(*d_,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(*t_,1)})]));return n.mat
    M_=[far('far0',0,(.04,.075,.035),(.11,.17,.03)),far('far1',1,(.03,.05,.03),(.07,.10,.02)),far('far2',2,(.02,.018,.03),(.02,.02,.02))]
    def leafs(c,n_,spread,size,mats):
        V=[];F=[];o=0;t=np.linspace(0,2*np.pi,14,endpoint=False)
        for i in range(n_):
            q=np.linalg.qr(r_.normal(0,1,(3,3)))[0];s_=size*r_.uniform(.6,1.4);p=np.stack([np.cos(t)*s_*.5,np.sin(t)*s_*.30*(1+.3*np.cos(t)),0*t],1)@q.T+c+r_.normal(0,1,3)*spread;V.append(p);F.append(np.stack([np.full(12,0),np.arange(1,13),np.arange(2,14),np.arange(2,14)],1)+o);o+=14
        mesh('farleaf',dict(v=np.concatenate(V),f=np.concatenate(F)),mats,smooth=False)
    at=lambda u,v,d:aim+np.array([u*(d+124),d,v*(d+124)-.0524*d])                          # u, v: picture place as a slope: the edges are at ±.077, ±.032
    leafs(at(.046,-.040,2300),34,(50,200,20),48,M_[0]);leafs(at(.018,-.040,1500),34,(45,150,16),40,M_[1]);leafs(at(.080,.030,1900),46,(45,150,34),52,M_[1]);leafs(at(-.060,-.034,2100),50,(80,150,20),50,M_[2])
    GO,GR,VI=(1.,.58,.20),(.72,.78,.26),(.55,.46,.95)
    for u,v,d,k,c in((.0225,.020,300,2.4,GO),(.0315,.0065,120,1.2,VI),(.012,.0265,760,1.9,VI),(.0285,-.0095,210,1.0,GR),(.0195,-.004,1400,.6,GR),(-.0555,.0255,330,2.0,GO),(-.0690,.015,900,.9,VI),(.0690,-.004,520,1.4,GO),(.0560,-.0235,240,1.1,GR),(.0700,-.024,900,.9,VI),(.046,.032,1100,1.2,VI)):
        n=Nodes('glint');n.out(n.node('ShaderNodeEmission',{'Color':(*c,1),'Strength':k*gf('glint',1.)}));n.mat.cycles.emission_sampling='NONE';o=balls('glint',at(u,v+.0,d)[None],np.array([.0052*d*d/(d+124.)]),n.mat,24,14);o.visible_diffuse=False;o.visible_shadow=False;o.visible_transmission=False;o.visible_glossy=False
# ---------------------------------------------------------------- where the sun flashes in the beads of dew: worked out here, added by finish.py
def flashes(cam):
    P=[put(z0['P'].astype(np.float32))]+[put(q[0].astype(np.float32)) for q in FEEL];R=np.concatenate([z0['Q']]+[q[1] for q in FEEL]);P=np.concatenate(P);v=cam-P;v/=np.linalg.norm(v,axis=1)[:,None];dg=bpy.context.evaluated_depsgraph_get();free=lambda o,d:not S.ray_cast(dg,mathutils.Vector(o.tolist()),mathutils.Vector(d.tolist()),distance=60.)[0]
    for o in bpy.data.objects:
        if o.name.startswith(('dew','glint','farleaf','eye')):o.hide_viewport=True
    dg=bpy.context.evaluated_depsgraph_get();ok=np.array([free(p+(SUN+w)*(r*1.3),SUN) and free(p+(SUN+w)*(r*1.3),w) for p,r,w in zip(P,R,v)])
    for o in bpy.data.objects:o.hide_viewport=False
    th=np.arccos(np.clip(-(v@SUN),-1,1));i=np.radians(np.linspace(1,89.5,900));t=np.arcsin(np.sin(i)/1.333);de=2*(i-t);ii=np.interp(th,de,i);rr=np.arcsin(np.sin(ii)/1.333);dt=2*(1-np.cos(ii)/(1.333*np.cos(rr)));fres=lambda c:.02+.98*(1-c)**5;sig=np.where(th<de.max(),np.sin(ii)*np.cos(ii)/np.maximum(np.sin(th),.02)/np.maximum(dt,1e-3)*(1-fres(np.cos(ii)))**2,0);h=SUN+v;h/=np.linalg.norm(h,axis=1)[:,None];rf=fres((h*v).sum(1))/4
    from body import solid;rg=np.random.default_rng(8);M_=(P-T0)@MR;s_=SUN@MR;t_=np.arange(.25,7,.12);dep=np.zeros(len(P))
    for q in t_:h_=solid(M_+s_*q)[0];dep+=np.clip((.75-h_)/.75,0,1)*(h_>-.3)*.12
    ok&=rg.random(len(P))<np.exp(-dep*1.6)
    np.savez(f"{D}r/{a.get('out','q')}_flash.npz",P=P[ok],I=(SUNE*np.array(SUNC))[None]*(R[ok]**2*(sig+rf)[ok])[:,None],cam=cam,look=look,fov=fov,focus=DIST-gf('front',1.0),ap=gf('ap',2.25));print('flashes',ok.sum(),'of',len(ok))
# ---------------------------------------------------------------- the lens
HH=gf('high',7.4);DIST=gf('dist',124.);pit=math.radians(3.);look=np.array([0,math.cos(pit),-math.sin(pit)]);to=E+[gf('tx',1.),0,gf('tz',.63)];fov=2*math.degrees(math.atan(HH/2*1920/804/DIST));no('dew') or flashes(to-look*DIST);camera(to-look*DIST,to,fov=fov,focus=DIST-gf('front',1.0),aperture=gf('ap',2.25),blades=0)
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
