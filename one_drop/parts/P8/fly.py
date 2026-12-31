"""the moth opens its wings and flies off: drawn alone (clear background), with true movement blur, in the light of the scene.
   python3 fly.py [spp=6] [minutes=9] [only=n,n,…]    → data/parts/P8/fly/<n>.npz : c light (premultiplied by cover), a cover, o corner, z distance"""
import sys,os,math,time,numpy as np;H='/home/user/lantern-engine/one_drop';ME=H+'/scenes/moth';SN=H+'/data/moth/snap';R_=H+'/data/parts/P8/'+os.environ.get('FLY','fly')+'/'
from path import *;from scipy.spatial.transform import Rotation as Ro,Slerp
W_,H_=960,402;TA,TB=247.0,251.7;TOPEN,TLIFT=247.15,248.10
# ---------------------------------------------------------------- the flight, told without Blender so that it can be planned
_k=np.array([(248.08,0,0,0),(248.17,-1.5,.5,1.8),(248.30,-6.,3,6.),(248.55,-16.5,12,10.5),(248.85,-33,42,14.5),(249.27,-54,120,18),(249.82,-83,300,23.5),(250.52,-112,540,32),(251.22,-128,710,39),(252.02,-135,785,42.6),(253.52,-136.1,801.2,43.1)])
_p=P_(_k[:,0],_k[:,1:])
def _beats():
    """wing beats so far, in radians, 0 = wings high. one slow one while they open, two small ones of six frames, and the first full one begins with the lift (248.10); six frames each until the moth is clear of the flower, then quicker"""
    g=np.linspace(TOPEN,260,12000);f=np.interp(g,[TOPEN,247.45,247.75,TLIFT,248.95,249.7,250.3,252],[1.6,2.3,3.9,4.,4.,5.4,6.2,6.]);c=np.concatenate([[0],np.cumsum(f)[:-1]])*(g[1]-g[0]);k=round(np.interp(TLIFT,g,c))/np.interp(TLIFT,g,c);f=np.where(g<TLIFT,f*k,f);return g,np.concatenate([[0],np.cumsum(f)[:-1]])*(g[1]-g[0])*2*math.pi
_g,_ph=_beats();phase=lambda T:float(np.interp(T,_g,_ph))
SHUT=lambda T:.64+.41*ss(247.4,247.8,T)                                                                             # how long the shutter is open, in frames: the wings smear along their way
def where(T):
    """how far the middle of the body has gone (mm): every stroke down lifts it"""
    q=_p(np.clip(T,_k[0,0],_k[-1,0]));a=ss(248.08,248.5,T);u=phase(T);return q+a*np.array([1.2*math.sin(T*5.3),0,-2.1*math.cos(u-.6)*(1-.35*ss(249.,250.,T))])
def stroke(T):
    """wing angle over the body, degrees (90 = closed over the back), and how much the wing has left its place at rest"""
    a=ss(TOPEN,TOPEN+.75,T);u=phase(T);amp=np.interp(T,[TOPEN,247.6,248.08,248.24,248.6,249.5,252],[10,17,22,44,52,48,40]);mid=np.interp(T,[TOPEN,247.9,248.08,248.26,248.6],[52,52,50,30,22]);return 78-(78-mid)*a+amp*a*math.cos(u),a
def turn(T):
    """body axes (columns f, l, d) from the pose at rest to the one in the air: back towards us, head up"""
    YAW,ROLL=math.radians(43.),math.radians(18.);F0=np.array([math.cos(YAW),-math.sin(YAW),0]);L0=np.array([-math.sin(YAW),-math.cos(YAW),0]);c,s=math.cos(ROLL),math.sin(ROLL);A=np.array([[c,0,-s],[0,1,0],[s,0,c]])@np.stack([F0,L0,[0,0,1.]],1)
    f=np.array([.30,-.12,.94]);f/=np.linalg.norm(f);d=np.array([.16,-.97,-.18]);d-=f*(d@f);d/=np.linalg.norm(d);l=np.cross(d,f);s_=np.linalg.det(A);l=l if s_>0 else -l;f,d=.46*f-.888*d,.888*f+.46*d;B=np.stack([f,l,d],1)                                       # the body hangs at an angle to the head: it is the body that points up
    if s_<0:M=np.diag([1.,-1,1]);r=Slerp([0,1],Ro.from_matrix(np.stack([A@M,B@M])))(ss(248.07,249.6,T)).as_matrix()@M
    else:r=Slerp([0,1],Ro.from_matrix(np.stack([A,B])))(ss(248.07,249.6,T)).as_matrix()
    return A,r
def wing(Z,kind,side,T,rest):
    """the wing in the air: flat, turned about its root, bending with the air. moth axes f,l,d"""
    ang,a=stroke(T-(.012 if kind=='hind' else 0));P=Z[f'{kind}{side}_P'];b,q=P[:,0],P[:,1];r=np.hypot(b,q);w=math.radians(ang);v_=math.radians(-np.interp(T,[TOPEN,248.05,248.35,252],[6,12,28,26]))*math.sin(phase(T))*a*(r/45.)**1.6;w=w+v_
    root=np.array([-6.4,1.75,1.6]) if kind=='fore' else np.array([-8.4,2.2,.4]);sw=math.radians(8 if kind=='fore' else -4);x=b*math.cos(sw)-q*math.sin(sw)*0;ff=q+b*math.sin(sw);out=b*math.cos(sw)
    if kind=='hind':t=np.clip((-q-27)/34,0,1);out=out+6*t*t*math.sin(phase(T)-1.2)*a*.5+3*t
    up=out*np.sin(w)+.0025*np.minimum(q+30,0)**2;v=np.stack([root[0]+.46*ff-.888*up,root[1]+out*np.cos(w),root[2]+.888*ff+.46*up],1)*np.array([1,side,1]);return rest*(1-a)+v*a
if __name__=='__main__':
    t0=time.time();A=sys.argv[1:];a=dict(x.split('=') for x in A if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));os.makedirs(R_,exist_ok=True);spp=gf('spp',14);NS=[int(x) for x in a['only'].split(',')] if 'only' in a else range(math.ceil(TA*24),math.floor(TB*24)+1);NS=[n for n in NS if not os.path.exists(R_+f'{n}.npz')]
    if not NS:print('all there');sys.exit()
    sys.path.insert(0,ME);from bl import *;import mathutils,OpenEXR;fresh();S=setup(W_,H_,spp,0,denoise=False);w=bpy.data.worlds.new('w');S.world=w;n=Nodes('',w.node_tree);im=bpy.data.images.load(SN+'/maps/world.exr');im.colorspace_settings.name='Non-Color';e=n.node('ShaderNodeTexEnvironment',image=im);bg=n.node('ShaderNodeBackground',[e,1.]);o=n.node('ShaderNodeOutputWorld');n.t.links.new(bg.outputs[0],o.inputs[0]);sys.path.append(SN+'/code');import grow as G0
    l=bpy.data.lights.new('sun','SUN');l.energy=7.5;l.color=(1.,.68,.38);l.angle=math.radians(.53);so=bpy.data.objects.new('sun',l);so.rotation_euler=mathutils.Vector(G0.SUN.tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so)
    import moth;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=2;M=moth.build(dict(mirror=True,whole=True,card=.60,glow=.02,thin=gf('thin',8.),thinb=4.));S.render.use_persistent_data=True;S.render.film_transparent=True
    MI=np.diag([-1.,1,1]);MR,T0_=M['MR'],M['T0'];hold=bpy.data.objects.new('hold',None);S.collection.objects.link(hold);wings=[];soft=[]
    Z=np.load(moth.D+'wings.npz');names=[(k,sd) for k in('fore','hind') for sd in(1,-1)];i=0
    for ob in M['obj']:
        k=ob.name.split('.')[0]
        if k=='wing':wings.append((ob,)+names[i]);i+=1
        else:
            ob.parent=hold
            if k in('winghair','fringe'):soft.append(ob)
    c=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',c);S.collection.objects.link(co);S.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.clip_start=.5;c.clip_end=1e6;q=S.render.image_settings;q.media_type='IMAGE';q.file_format='OPEN_EXR';q.color_mode='RGBA';q.color_depth='32'
    from pyoidn import denoise as dn;dn=dn.denoise if hasattr(dn,'denoise') else dn;import kit
    def FC(o):
        ad=o.animation_data
        if hasattr(ad.action,'fcurves'):return list(ad.action.fcurves)
        return [f for l in ad.action.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]
    ctr=np.array([-10.,0,-3.]);last=0;FT=(.5,.75,1.,1.25,1.5);print('built',round(time.time()-t0,1),MR.round(2).tolist(),turn(0)[0].round(2).tolist(),flush=True)
    for n in NS:
        if time.time()-t0+last>gf('minutes',9.)*60:print('time is up');break
        t1=time.time();T=n/24;cc=cam(T);eye,lk=cc['eye']*[-1,1,1],cc['look']*[-1,1,1];z=-lk;x=np.cross([0,0,1.],z);x/=np.linalg.norm(x);y=np.cross(z,x);X=np.eye(4);X[:3,0]=x;X[:3,1]=y;X[:3,2]=z;X[:3,3]=eye;co.matrix_world=mathutils.Matrix(X.tolist());c.angle=math.radians(cc['fov']);c.dof.use_dof=True;c.dof.focus_distance=cc['foc'];c.dof.aperture_fstop=c.lens*1e-3/(2*cc['ap']);pc0=MR@ctr+T0_
        SPAN=.5*SHUT(T)/24;pose=[(Ts,turn(Ts)[1],pc0+where(Ts)) for Ts in(T-SPAN,T-SPAN/2,T,T+SPAN/2,T+SPAN)]                                           # five moments while the shutter is open
        Vs=[[(np.asarray(wing(Z,k,sd,Ts,Z[f'{k}{sd}_v']))-ctr)@R1.T+pc for _,k,sd in wings] for Ts,R1,pc in pose]
        K=kit.Cam(cc['eye'],cc['eye']+cc['look'],(0,0,1),cc['fov'],W_,H_);al=np.concatenate([v for q_ in Vs for v in q_]+[(np.array([[4,0,3],[-20,0,-20.],[6,6,-4],[6,-6,-4],[8,-3,6.],[8,6,-10]])-ctr)@R1.T+pc for _,R1,pc in pose]);u,v,zz=K.see(al);bl=cc['ap']*np.abs(zz-cc['foc'])/zz*K.f/cc['foc'];x0,x1=int(np.nanmin(u-bl))-5,int(np.nanmax(u+bl))+6;y0,y1=int(np.nanmin(v-bl))-5,int(np.nanmax(v+bl))+6;x0,x1=max(0,x0),min(W_,x1);y0,y1=max(0,y0),min(H_,y1)
        if x1-x0<4 or y1-y0<4:np.savez(R_+f'{n}.npz',c=np.zeros((2,2,3),np.float16),a=np.zeros((2,2),np.float16),o=np.array([0,0]),z=float(np.median(zz)));continue
        S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x=1-x1/W_,1-x0/W_;S.render.border_min_y,S.render.border_max_y=1-y1/H_,1-y0/H_
        for f_,(Ts,R1,pc) in zip(FT,pose):                                                                             # body: rest world → turned: x' = R1 MR^T (x - pc0) + pc, all in mirrored axes
            Q=R1@MR.T;Y=np.eye(4);Y[:3,:3]=MI@Q@MI;Y[:3,3]=MI@(pc-Q@pc0);m_=mathutils.Matrix(Y.tolist());hold.rotation_mode='QUATERNION';hold.location=m_.to_translation();q_=m_.to_quaternion();
            if f_>FT[0] and q_.dot(last_q)<0:q_.negate()
            last_q=q_;hold.rotation_quaternion=q_;hold.keyframe_insert('location',frame=f_);hold.keyframe_insert('rotation_quaternion',frame=f_)
        aa=stroke(T)[1]
        for ob in soft:ob.hide_render=aa>.03
        for i,(ob,k,sd) in enumerate(wings):
            kb=ob.data.shape_keys.key_blocks if ob.data.shape_keys else None
            if kb is None:
                [ob.shape_key_add(name=nm) for nm in 'abcde'];kb=ob.data.shape_keys.key_blocks
                for i_,nm in enumerate('bcde',1):
                    for j_,f_ in enumerate(FT):vv=float(i_==j_);kb[nm].value=vv;kb[nm].keyframe_insert('value',frame=f_)
                for fc in FC(ob.data.shape_keys):
                    for p_ in fc.keyframe_points:p_.interpolation='LINEAR'
                ob.cycles.use_deform_motion=True;ob.cycles.motion_steps=2
            for nm,V in zip('abcde',Vs):kb[nm].data.foreach_set('co',(V[i]@MI).astype(np.float32).ravel())
            ob.data.vertices.foreach_set('co',(Vs[0][i]@MI).astype(np.float32).ravel());ob.data.update()
        for fc in FC(hold):
            for p_ in fc.keyframe_points:p_.interpolation='LINEAR'
        S.frame_set(1);S.render.use_motion_blur=True;S.render.motion_blur_shutter=1.;S.cycles.seed=n;S.render.filepath=R_+f'tmp{os.getpid()}.exr';bpy.ops.render.render(write_still=True);acc=np.nan_to_num(OpenEXR.File(R_+f'tmp{os.getpid()}.exr').channels()['RGBA'].pixels[:,::-1].astype(np.float32));os.remove(R_+f'tmp{os.getpid()}.exr');acc[...,:3]=np.minimum(acc[...,:3],6.)
        d=lambda I,hdr:np.asarray(dn(color=np.ascontiguousarray(I,np.float32),hdr=hdr));c_=d(acc[...,:3],True);a_=np.clip(d(np.repeat(acc[...,3:],3,2),False)[...,0],0,1);np.savez(R_+f'{n}.npz',c=c_.astype(np.float16),a=a_.astype(np.float16),o=np.array([x0,y0]),z=float(np.median(zz)));last=time.time()-t1;print('FLY',n,round(T,2),acc.shape,round(last,2),'s',flush=True)
