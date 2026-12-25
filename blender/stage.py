import os
OUTD=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'out');__import__('os').makedirs(OUTD,exist_ok=True)
import sys,json;sys.path.insert(0,'.')
from assets import *
import assets
class Stage:
    def __init__(s,name,cam,target,fov=50):
        s.name=name;s.s=reset();assets.materials();s.obs=[];glowmat();mountmat();s.cam=cam;s.target=target;s.fov=fov;s.lamps=[];s.groups=[];s.extra={}
        s.w=bpy.data.worlds.new('w');s.s.world=s.w;s.G=None
        for g in('night','aur'):s.grp(g)
    def grp(s,g):
        if g not in s.groups:s.groups.append(g);group(g)
        return g
    def sky(s,moon_az,moon_el,moon=1.0,amb=(.0040,.0085,.024),mc=(.55,.70,1.)):
        """azimuth: 0 = straight ahead (+y), positive = right"""
        s.w.lightgroup='night';s.w.node_tree.nodes['Background'].inputs[0].default_value=(*amb,1)
        def sun(az,el,col,W,ang,g):
            a=math.radians(az);e=math.radians(el);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));o=light('SUN',(0,0,50),col,W,math.radians(ang),g);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return d
        d=sun(moon_az,moon_el,mc,moon,1.6,'night');s.extra['moon']=list(d);sun(10,58,(.16,.80,.46),.040,75,'aur');sun(-60,40,(.38,.22,.90),.022,75,'aur')
    def firs(s):
        s.G=firs();r=np.random.default_rng(3);s.F=[fir(s.G,'F%d'%i,h,20+i,w,b,sn) for i,(h,w,b,sn) in enumerate([(17,1.0,.07,1),(14,1.12,.05,1),(20,.92,.10,.95),(11,1.15,.03,1),(8,1.2,.02,1),(5,1.25,.02,1)])];s.FH=[17,14,20,11,8,5]
    def tree(s,x,y,k,rot=None,sc=1.,z=None):
        (y<40 and s.obs.append([round(x,2),round(y,2),[.95,.85,1.05,.75,.62,.5][k]*sc]));place(s.F[k],x,y,(float(s.ground(np.array([x]),np.array([y]))[0]) if z is None else z)-.1,(x*7+y*3)%6.28 if rot is None else rot,sc)
    def forest(s,n,xr,yr,avoid,seed=5,ks=(0,1,2,3),gap=3.2,sc=(.8,1.15)):
        r=np.random.default_rng(seed);P=[];t=0
        while len(P)<n and t<n*60:
            t+=1;x=xr[0]+(xr[1]-xr[0])*r.random();y=yr[0]+(yr[1]-yr[0])*r.random()
            if avoid(x,y) or any((x-a)**2+(y-b)**2<gap**2 for a,b in P):continue
            P.append((x,y));s.tree(x,y,ks[r.integers(len(ks))],r.random()*6.28,sc[0]+(sc[1]-sc[0])*r.random())
        print('forest',len(P));return P
    def lamp(s,p,rot,g,W=150,h=2.55,seed=1):
        s.grp(g);z=float(s.ground(np.array([p[0]]),np.array([p[1]]))[0]);q=post((p[0],p[1],z),rot,g,W,h,seed);s.obs.append([p[0],p[1],.30]);s.lamps.append(dict(g=g,p=[float(v) for v in q],post=[p[0],p[1],z]));return q
    def render(s,W,H,spp,bounces=4):
        gx,gy=np.meshgrid(np.linspace(-24,24,97),np.linspace(0,48,97),indexing='ij');s.extra['height']=dict(x0=-24,y0=0,step=.5,n=97,z=[round(float(v),3) for v in s.ground(gx,gy).ravel()])
        c=camera(s.cam,s.target,s.fov,W,H);S=s.s;C=S.cycles;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.015;C.max_bounces=bounces;C.diffuse_bounces=bounces;C.glossy_bounces=2;C.transmission_bounces=6;C.transparent_max_bounces=4;C.use_denoising=False;C.sample_clamp_indirect=6;C.sample_clamp_direct=0;C.caustics_reflective=False;C.caustics_refractive=False;C.blur_glossy=1.
        S.render.film_transparent=True;vl=bpy.context.view_layer;vl.use_pass_z=True;pass;vl.cycles.denoising_store_passes=True;S.render.threads_mode='AUTO'
        I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='32' if W<900 else '16';I.exr_codec='ZIP';S.render.filepath=f'{OUTD}/{s.name}_{W}.exr'
        bpy.context.view_layer.update();M=[list(r) for r in c.matrix_world];json.dump(dict(name=s.name,cam=list(s.cam),target=list(s.target),fov=s.fov,W=W,H=H,M=M,lamps=s.lamps,groups=s.groups,obs=s.obs,**s.extra),open(f'{OUTD}/{s.name}.json','w'))
        hf=os.environ.get('HALF')
        if hf:
            k,n=map(int,hf.split('/'));R=S.render;R.use_border=True;R.use_crop_to_border=True;R.border_min_x=0;R.border_max_x=1;R.border_min_y=k/n;R.border_max_y=(k+1)/n;R.filepath=f'{OUTD}/part{k}_{s.name}_{W}.exr'
        t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',s.name,W,H,spp,round(time.time()-t,1),'s')
