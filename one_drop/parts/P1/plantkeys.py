"""key pictures of the plant alone (clear background) for P1, from the flower builder's own scene.
   python3 heavy.py 5 2 -- python3 plantkeys.py keys T,T,… [w=1056] [spp=20] [minutes=9]   → data/parts/P1/plant/<T*1000>.npz : c light, premultiplied · a how much it covers · z mean distance ahead (mm)
   python3 plantkeys.py moth|dirs|far                                              → sprites for the moth, the map of what the drop bends where, the blurred things behind the flower
   Everything is built as in a mirror, like the scene, and turned round when saved: all files are the right way round."""
import sys,os,math,time,json,numpy as np;t0=time.time();H='/home/user/lantern-engine/one_drop';FL=H+'/scenes/flower';ME=H+'/parts/P1';OUT=H+'/data/parts/P1/'
A=sys.argv[1:];what=A[0];a=dict(x.split('=') for x in A if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));os.makedirs(OUT+'plant',exist_ok=True)
sys.path[:0]=[ME,H];import path as WAY
TS=[float(x) for x in A[1].split(',')] if what=='keys' else []
name=lambda T:OUT+f"{a.get('dir','plant')}/{round(T*1000):05d}.npz"
if what=='keys':
    TS=[T for T in TS if not os.path.exists(name(T))];os.makedirs(os.path.dirname(name(0)),exist_ok=True)
    if not TS:print('all there');sys.exit()
W_=gf('w',1056);H_=round(W_*804/1920);spp=gf('spp',20)
src=open(FL+'/scene.py').read();i=src.index('# ---------------------------------------------------------------- the lens');mode=a.get('mode','drop' if what=='dirs' or (TS and min(TS)<9.) else 'flower')
light='coarse' in A or what in('moth','dirs','far')
sys.argv=['scene.py',mode,f'w={W_}',f'spp={spp}','raw']+(['coarse'] if light else [])+(['bare'] if what in('moth','dirs','far') or 'bare' in A else [])+(['nomnee'] if 'mnee' not in A else [])
G={'__name__':'flowerscene','__file__':FL+'/scene.py'};exec(compile(src[:i],FL+'/scene.py','exec'),G);S,P,p,unit,mesh,Nodes,OFF=[G[k] for k in('S','P','p','unit','mesh','Nodes','OFF')]
import bpy,mathutils;vl=bpy.context.view_layer;S.render.film_transparent=True;MI=np.array([-1.,1,1])
print('built',round(time.time()-t0,1),'s',flush=True)
cd=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',cd);S.collection.objects.link(co);S.camera=co;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.5;cd.clip_end=1e6
def place(eye,R):X=np.eye(4);X[:3,0]=R[0];X[:3,1]=R[1];X[:3,2]=-R[2];X[:3,3]=eye;co.matrix_world=mathutils.Matrix(X.tolist())
def world2mm(X):return (np.asarray(X,float)-WAY.DROP)*1000*MI
def aim(T,dof=True):
    """the film's camera, told in the mirrored millimetres of the plant"""
    c=WAY.at(T);R=c['R'];eye=world2mm(c['eye']);x,y,z=R[0]*MI,R[1]*MI,R[2]*MI;X=np.stack([-x,y,z]);o=(WAY.DROP-c['eye'])@R.T                       # mirrored: right becomes left, so the picture is flipped when saved
    place(eye,X);cd.angle=2*math.atan(c['tan']);cd.dof.use_dof=dof;cd.dof.focus_distance=c['foc']*1000;cd.dof.aperture_fstop=cd.lens*1e-3/(2*c['ap']*1000);return c
def render(f,passes=True):
    q=S.render.image_settings;q.media_type='MULTI_LAYER_IMAGE';q.file_format='OPEN_EXR_MULTILAYER';q.color_depth='32';S.render.filepath=f;bpy.ops.render.render(write_still=True)
    import OpenEXR;c={}
    for r in OpenEXR.File(f,separate_channels=True).parts:c.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in r.channels.items()})
    os.remove(f);return c
def get(c,n,x='RGB'):return np.nan_to_num(np.stack([c[n+'.'+q] for q in x],-1).astype(np.float32),posinf=0,neginf=0)[:,::-1]
def dn(c,al,no,hdr=True):
    from pyoidn import denoise as D;D=D.denoise if hasattr(D,'denoise') else D;f=lambda x:np.ascontiguousarray(x.astype(np.float32));return np.asarray(D(color=f(c),albedo=f(np.clip(al,0,1)),normal=f(no),hdr=hdr))
S.render.use_persistent_data=True;S.cycles.use_denoising=False;vl.cycles.denoising_store_passes=True;vl.use_pass_mist=True;m_=S.world.mist_settings;m_.falloff='LINEAR'
if what=='keys':
    for ob in [q for q in bpy.data.objects if q.name.startswith('moth')]:bpy.data.objects.remove(ob)                                           # the moth is drawn fresh for every frame (moth.py)
    for ob in bpy.data.objects:
        if ob.name.startswith(('far','glint')):ob.visible_camera=False                                                                     # seen in the drop only
        if ob.name.startswith('sundisc'):ob.hide_render=True                                                                               # the sparks of the sun are drawn fresh for every frame (sparks.py)
    # ---- the twig and the vine go on beyond the edges of still 02, so that they are there when the picture opens
    twigm=bpy.data.materials['twig'];vinem=bpy.data.materials['vine'];FADE=[]
    for m in(twigm,vinem):                                                                                                                  # far away the twig is thinner than a pixel and goes
        t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];s=o.inputs[0].links[0].from_socket;mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(s,mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);mx.inputs[0].default_value=1.;FADE.append(mx.inputs[0])
    vine2=vinem.copy();vine2.name='vine2';[setattr(n.inputs[0],'default_value',1.) for n in vine2.node_tree.nodes if n.type=='MIX_SHADER' and not n.inputs[0].links]
    tw=P['twig'];ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(tw,axis=0),axis=1))]);r=np.random.default_rng(5)
    def tube(C,r0,r1,uv0,sides=24,wob=.05,end=True):
        n=len(C);t=np.linspace(0,1,n);rr=(r0+(r1-r0)*t)*(1+wob*np.sin(t*41)*np.minimum(1,t*8)+wob*.7*np.sin(t*77+1)*np.minimum(1,t*8))
        if end:rr=rr*np.sqrt(np.clip((1-t)*n/3.,.02,1))
        m,_=p.tube_along(C,rr,sides);m['uv']=m['uv'].copy();m['uv'][:,1]=uv0+m['uv'][:,1]*(1 if uv0>=0 else 1);return m
    e=tw[-1];d=unit(tw[-1]-tw[-4]);up=p.bez([e,e+d*30,e+d*78+[5,3,0],e+d*125+[16,2,4],e+d*168+[13,-5,0]],90);G['put']('twig_up',tube(up,1.5*G['P'].get('K',1.18),.55,ln[-1]),twigm)
    e=tw[0];d=unit(tw[0]-tw[3]);dn_=p.bez([e,e+d*12,e+d*30+[2,2,0],e+d*52+[7,1,0]],40);G['put']('twig_dn',tube(dn_,2.3*1.18,1.6,1000.,end=True),twigm)
    q=p.bez([up[38],up[38]+[-9,-6,12],up[38]+[-24,-4,30],up[38]+[-33,2,44]],30);G['put']('twig_side',tube(q,.9,.4,2000.),twigm)
    # the vine comes from the great trunk on the left, passes under the flower, out of the picture of still 02, and climbs the twig
    A3=np.array([-.765,.33,.99]);L0=P['vine']+OFF;v0=L0[0];vt=unit(L0[0]-L0[4]);leafm={q.name:q for q in bpy.data.materials};pair=[(m['v'].mean(0),m) for _,m,_,_,_ in P['leaf'][1:3]]
    EXT=[]
    def extension(d):
        """d metres away: the loop under the flower is lifted slowly towards the shoot of still 03 while it shrinks"""
        for o in EXT:bpy.data.objects.remove(o)
        EXT.clear();m=float(WAY.ss(math.log(1.1),math.log(5.5),math.log(d)));mix=lambda a,b:np.array(a,float)*(1-m)+np.array(b,float)*m
        W=[A3,A3+[.20,-.10,.16],mix((-.36,-.17,1.435),(-.34,-.17,1.45)),mix((-.14,-.065,1.352),(-.13,-.07,1.425)),mix((-.01,-.01,1.322),(-.035,-.02,1.432))];B=[world2mm(q) for q in W]+[v0+vt*42+np.array([0,0,-6*(1-m)]),v0]
        C=p.bez(B,8) if False else None;from scipy.interpolate import splprep,splev;t,_=splprep(np.array(B).T,s=0,k=3);C=np.stack(splev(np.linspace(0,1,260),t),1)[::-1];l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);C=np.stack([np.interp(np.linspace(0,l[-1],260),l,C[:,j]) for j in range(3)],1)
        wv=np.linspace(0,1,260);C=C+np.stack([0*wv,2.2*np.sin(wv*47)+13*np.sin(wv*15+.5),2.6*np.sin(wv*39+1)+13*np.sin(wv*19+2.2)*np.minimum(1,wv*3)],1)*np.minimum(1,wv*12)[:,None]*np.minimum(1,(1-wv)*12)[:,None];tb,_=p.tube_along(C,(1.72+.6*wv)*(1+.05*np.sin(wv*90)),16);tb['uv']=tb['uv'].copy();tb['uv'][:,1]=-tb['uv'][:,1];o=mesh('ext_vine',tb,vine2);EXT.append(o)
        rr=np.random.default_rng(9)
        for k,u in enumerate((.36,.50,.63,.76,.88,.19,.43,.57,.70,.82)):
            j=int(u*259);T_=unit(C[j]-C[j-2]);sd=unit(np.cross(T_,[.1,-1.,.2])+rr.normal(0,.25,3))
            for sg in(1,-1):
                c0,mm=pair[(k+(sg>0))%2];X=unit(sd*sg-T_*.35+[0,0,.18]);N=unit(np.array([.25,-.35,.9])-X*(np.array([.25,-.35,.9])@X));sc=rr.uniform(.72,.98)*(1.-.10*k/4 if k<5 else .52)
                b_=mm['v']-c0;ax=unit(np.linalg.svd(b_[::37],full_matrices=False)[2][0]);nn=unit(np.linalg.svd(b_[::37],full_matrices=False)[2][2]);bb=np.cross(nn,ax);R=np.stack([X,np.cross(N,X),N],1)@np.stack([ax,bb,nn]);L_=np.abs(b_@ax).max();o=mesh('ext_leaf',dict(v=b_@R.T*sc+C[j]+X*(L_*sc+2.5),f=mm['f'],uv=mm['uv']),leafm['leaf1' if (k+(sg>0))%2==0 else 'leaf2']);EXT.append(o)
    last=0;import resource
    for T in TS:
        if os.path.exists(name(T)):continue
        if time.time()-t0+last>gf('minutes',9.)*60:print('time is up');break
        t=time.time();c=aim(T,'sharp' not in A);dd=c['d']*1000;extension(c['d']) if c['d']>.45 else None;f=1-float(WAY.ss(math.log(3.5),math.log(7.5),math.log(c['d'])));[setattr(q,'default_value',f) for q in FADE]
        m_.start=max(0,dd-350);m_.depth=700+max(0,dd-600)*1.2;S.cycles.seed=int(T*1000)%99991;q=render(f"{OUT}tmp_{os.getpid()}.exr");C=get(q,'Combined','RGBA');al,no=get(q,'Denoising Albedo'),get(q,'Denoising Normal','XYZ');mi=np.nan_to_num(next(v for k,v in q.items() if 'Mist' in k)).astype(np.float32)[:,::-1]
        a_=C[...,3:];I=C[...,:3];ok=I.mean(-1);med=__import__('cv2').medianBlur(ok.astype(np.float32),3);hot=ok>8*med+1.5;I=np.where(hot[...,None],I*(med/np.maximum(ok,1e-6))[...,None],I)
        J=dn(I,al,no);aa=np.concatenate([a_,mi[...,None]*0+(mi[...,None]),0*a_],-1);AA=dn(aa,al,no,hdr=False);z=m_.start+np.clip((AA[...,1]-(1-AA[...,0]))/np.maximum(AA[...,0],.02),0,1)*m_.depth
        np.savez(name(T),c=J.astype(np.float16),raw=I.astype(np.float16),a=np.clip(AA[...,0],0,1).astype(np.float16),z=z.astype(np.float32));last=time.time()-t;print('KEY',T,'d',round(c['d'],3),round(last,1),'s',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',flush=True)

if what=='far':                                                                                                                             # what hangs blurred behind the flower in still 02: every cluster as its own picture, seen by the camera of 02 through a pinhole
    c=aim(WAY.T2,False);fs=[ob for ob in bpy.data.objects if ob.name.startswith('far') and not ob.hide_render];ys=np.array([ob.matrix_world.translation.y for ob in fs]);xs=np.array([ob.matrix_world.translation.x for ob in fs]);keep=ys>80;gr={}
    for ob,y,x,k in zip(fs,ys,xs,keep):
        if not k:continue
        g=next((q for q in gr if abs(q[0]-y)<160 and abs(q[1]-x)<220),None)
        if g is None:g=(y,x);gr[g]=[]
        gr[g].append(ob)
    for ob in bpy.data.objects:
        if ob.type=='MESH':ob.visible_camera=False
    S.cycles.samples=24;O=[]
    for g,obs in gr.items():
        for ob in obs:ob.visible_camera=True
        C=get(render(OUT+'tmp_far.exr'),'Combined','RGBA');ce=np.mean([ob.matrix_world.translation[:] for ob in obs],0)
        for ob in obs:ob.visible_camera=False
        ys_,xs_=np.where(C[...,3]>.01);print('far',g,len(obs),ce.round(),len(ys_),flush=True)
        if len(ys_):y0,y1,x0,x1=max(0,ys_.min()-2),ys_.max()+3,max(0,xs_.min()-2),xs_.max()+3;O.append((C[y0:y1,x0:x1],[x0,y0],ce*MI,W_))
    np.savez(OUT+'far.npz',n=len(O),**{f'c{i}':o[0].astype(np.float16) for i,o in enumerate(O)},**{f'o{i}':np.array(o[1]) for i,o in enumerate(O)},**{f'p{i}':o[2] for i,o in enumerate(O)},w=W_)
if what=='dirs':                                                                                                                            # where a line of sight through the drop goes: the world is painted with its own directions
    c=aim(0.,False);bl=bpy.data.materials.new('black');bl.use_nodes=True;t=bl.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');h_=t.nodes.new('ShaderNodeEmission');h_.inputs[1].default_value=0;t.links.new(h_.outputs[0],o.inputs[0])
    for ob in bpy.data.objects:
        if ob.type=='MESH' and ob.name!='drop':
            if ob.name.startswith(('far','glint','moth','sundisc')):ob.hide_render=True
            else:ob.data.materials.clear();ob.data.materials.append(bl)
        if ob.type=='LIGHT':ob.hide_render=True
    m=bpy.data.objects['drop'].data.materials[0].node_tree;m.nodes.clear();o=m.nodes.new('ShaderNodeOutputMaterial');g=m.nodes.new('ShaderNodeBsdfRefraction');g.inputs['Roughness'].default_value=0;g.inputs['IOR'].default_value=1.333;m.links.new(g.outputs[0],o.inputs[0])
    w=bpy.data.worlds.new('d');S.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();tc=t.nodes.new('ShaderNodeTexCoord');ma=t.nodes.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=(.5,.5,.5);ma.inputs[2].default_value=(.5,.5,.5);t.links.new(tc.outputs['Generated'],ma.inputs[0]);bg=t.nodes.new('ShaderNodeBackground');t.links.new(ma.outputs[0],bg.inputs[0]);o=t.nodes.new('ShaderNodeOutputWorld');t.links.new(bg.outputs[0],o.inputs[0])
    k=4;S.render.resolution_x=960*k;S.render.resolution_y=402*k;S.render.use_border=True;S.render.use_crop_to_border=True;x0,x1,y0,y1=.40,.60,.10,.72;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=1-x1,1-x0,1-y1,1-y0;S.cycles.samples=16
    C=get(render(OUT+'tmp_dirs.exr'),'Combined','RGBA');np.savez(OUT+'dirs.npz',c=C.astype(np.float32),x0=round(x0*960*k),y0=round(y0*402*k),k=k,h=402*k);print(C.shape,C[...,:3].max())
if what=='moth':                                                                                                                            # the moth of the stills with wings that beat: 12 moments of one beat, back towards us
    import inspect,far;src=inspect.getsource(far.build);src=src[src.index("    S=8;"):src.index("    # other shoots")];import textwrap
    for ob in bpy.data.objects:
        if ob.type=='MESH':ob.hide_render=True
    S.render.resolution_x=S.render.resolution_y=288;S.cycles.samples=40;G['OFF']=OFF;E=dict(G);E.update(g=G,np=np,math=math,cv2=__import__('cv2'));O=[];at=np.array([143.,800.,43.]);v=unit(at+[0,600,0])
    for k in range(13):
        for ob in [q for q in bpy.data.objects if q.name.startswith('moth')]:bpy.data.objects.remove(ob)
        u=k/12*2*math.pi;f=13. if k==12 else 22-46*math.cos(u);f2=9. if k==12 else 18-38*math.cos(u-.5);exec(textwrap.dedent(src.replace('(fw,13,7),(hw,9,-3)',f'(fw,{f:.3f},7),(hw,{f2:.3f},-3)')),E)
        ob=bpy.data.objects['moth'];x=unit(np.cross(v,[0,0,1.]));R=np.stack([x,np.cross(x,v),v]);place(at-v*1000,R);cd.dof.use_dof=False;cd.angle=2*math.atan(95/1000.);cd.clip_start=.5;C=get(render(OUT+'tmp_moth.exr'),'Combined','RGBA');O.append(C)
    np.savez(OUT+'moth.npz',c=np.stack(O).astype(np.float16),size=190.);print(np.stack(O).shape)
