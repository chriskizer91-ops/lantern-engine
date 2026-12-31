"""key pictures of the flower and the moth that sits on it, for the final of P1 (Blender). every picture has its own seeds, is skipped when it is there, and is the same on every machine.
   python3 parts/P1/flora.py T,T,… [layers=PBFN] [w=1920] [over=1.08] [passes=3] [spp=16] [minutes=24] [out=flora] [box=x0,x1,y0,y1 shares of the picture]
   layers  P flower, leaves, vine, drop (cut out where the moth is in front) · B the moth without its feelers (cut out where the flower is in front) · F far feeler · N near feeler · M the whole moth in one
   over    how much wider than the film's picture the key is, so that the frames on both sides find everything in it
   → data/parts/P1/f/OUT/<layer><T*1000>.exr (surf.store): light × cover, cover, distance ahead (mm). the scene is built as in a mirror and turned round when saved"""
import sys,os,math,time,numpy as np;t0=time.time();ME=os.path.dirname(os.path.abspath(__file__));H=os.path.dirname(os.path.dirname(ME));DATA=os.environ.get('ONEDROP_DATA',H+'/data');os.environ['ONEDROP_DATA']=DATA;FD=DATA+'/parts/P1/N';SC=ME+'/scene'
A=sys.argv[1:];a=dict(x.split('=') for x in A if '=' in x);gf=lambda k,d:type(d)(a.get(k,d));DIR=f"{DATA}/parts/P1/f/{a.get('out','flora')}/";os.makedirs(DIR,exist_ok=True);sys.path[:0]=[ME,H,H+'/scenes/woods'];import path as WAY,surf
name=lambda l,T:DIR+f'{l}{round(T*1000):05d}.exr';TS=[float(x) for x in A[0].split(',')];LAY=a.get('layers','PBFN');TODO=[(T,[l for l in LAY if not os.path.exists(name(l,T))]) for T in TS];TODO=[q for q in TODO if q[1]]
if not TODO:print('all there');sys.exit()
OVER=gf('over',1.08);W_=round(gf('w',1920)*OVER/2)*2;H_=round(W_*804/1920/2)*2;spp=gf('spp',16);PASS=gf('passes',3);MI=np.array([-1.,1,1]);M4=np.diag([-1.,1,1,1])
sys.path.insert(0,SC);import bpy,mathutils
sys.argv=['scene.py','drop',f'w={W_}',f'spp={spp}','raw']+[x for x in A if x in('bare','nomnee','nearmnee')]+[f'{k}={v}' for k,v in a.items() if k in('b','clamp','sun','sky')];G={'__name__':'flowerscene','__file__':SC+'/scene.py','FD':FD};exec(compile(open(SC+'/scene.py').read(),SC+'/scene.py','exec'),G);S,P,p,unit,mesh,OFF=[G[k] for k in('S','P','p','unit','mesh','OFF')];G.pop('DW',None)
for ob in [q for q in bpy.data.objects if q.name=='moth']:bpy.data.objects.remove(ob)                                                                   # the one that flew in 01 and 02 is this one now
FINE=[n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name.startswith('FINE')]
for ob in bpy.data.objects:
    if ob.name.startswith('sundisc'):ob.hide_render=True                                                                                                 # the sparks of the sun are drawn afresh for every frame (sparks.py), or they would flicker
    if ob.name.startswith(('far','glint')):ob.visible_camera=False                                                                                       # seen in the drop only; behind the flower they are laid in by the painter
GR=G['G'];put=G['put'];exec(open(ME+'/vines.py').read())                                                                                                                         # what joins this flower to the one in the wood: twig, vine, leaves
PLANT=lambda:[ob for ob in bpy.data.objects if ob.type=='MESH' and not ob.name.startswith(('far','glint','sundisc')) and ob not in OBJ]
OBJ=[]
import moth;S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=3;o=dict(mirror=True,whole=True,card=.60,glow=gf('glow',0.));o.update({k:float(v) for k,v in a.items() if k in('thin','thinb','yaw','roll','ex','ey','ez')});M=moth.build(o);OBJ=M['obj'];nm=lambda ob:ob.name.split('.')[0]
i=[k for k,ob in enumerate(OBJ) if nm(ob)=='feeler'];j=next(k for k,ob in enumerate(OBJ) if nm(ob) in('leg','leghair'));FEEL=[OBJ[i[0]:i[1]],OBJ[i[1]:j]];BODY=[ob for ob in OBJ if ob not in FEEL[0] and ob not in FEEL[1]];card=bpy.data.objects['card'];_s=[l['i'] for l in M['legs']]+[next(k for k,ob in enumerate(OBJ) if nm(ob)=='belly')];LEG=[OBJ[x:y] for x,y in zip(_s,_s[1:])]
S.render.use_persistent_data=True;S.render.film_transparent=True;S.cycles.film_transparent_glass=False;S.cycles.use_denoising=False;vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True;vl.use_pass_mist=True;m_=S.world.mist_settings;m_.falloff='LINEAR';S.cycles.sample_clamp_indirect=gf('ci',0.);S.cycles.max_bounces=gf('b',14);S.cycles.samples=spp
cd=bpy.data.cameras.new('cam');co=bpy.data.objects.new('cam',cd);S.collection.objects.link(co);S.camera=co;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.5;cd.clip_end=1e6
def aim(T):
    """the film's camera, told in the mirrored millimetres of the plant"""
    c=WAY.at(T);R=c['R'];X=np.eye(4);X[:3,0]=-R[0]*MI;X[:3,1]=R[1]*MI;X[:3,2]=-R[2]*MI;X[:3,3]=(c['eye']-WAY.DROP)*1000*MI;co.matrix_world=mathutils.Matrix(X.tolist());cd.angle=2*math.atan(c['tan']*OVER);cd.dof.use_dof=True;cd.dof.focus_distance=c['foc']*1000;cd.dof.aperture_fstop=cd.lens*1e-3/(2*c['ap']*1000);return c
BASE={ob.name:np.array(ob.matrix_basis) for ob in OBJ};import still as ST                                                                                 # how the moth moves
def pose(obs,M):
    Q=M4@M@M4
    for ob in obs:ob.matrix_basis=mathutils.Matrix((Q@BASE[ob.name]).tolist())
BOX=[float(v) for v in a['box'].split(',')] if 'box' in a else None;x0,x1,y0,y1=0,W_,0,H_
if BOX:x0,x1,y0,y1=round(BOX[0]*W_),round(BOX[1]*W_),round(BOX[2]*H_),round(BOX[3]*H_);R_=S.render;R_.use_border=R_.use_crop_to_border=True;R_.border_min_x,R_.border_max_x=1-(x1-.1)/W_,1-(x0+.1)/W_;R_.border_min_y,R_.border_max_y=(H_-y1+.1)/H_,(H_-y0+.1)/H_
import OpenEXR,cv2;TMP=f'{DIR}tmp{os.getpid()}.exr';fmt=S.render.image_settings
def shoot():
    fmt.media_type='MULTI_LAYER_IMAGE';fmt.file_format='OPEN_EXR_MULTILAYER';fmt.color_depth='32';S.render.filepath=TMP;bpy.ops.render.render(write_still=True);ch={}
    for q in OpenEXR.File(TMP,separate_channels=True).parts:ch.update({k.split('ViewLayer.')[-1]:v.pixels for k,v in q.channels.items()})
    os.remove(TMP);return ch
from pyoidn import denoise as dn
dn=dn.denoise if hasattr(dn,'denoise') else dn;ca=lambda x:np.ascontiguousarray(x,np.float32)
def light(T,l,keep=.03):
    """several passes: what only one pass saw is noise; then the last noise is taken out"""
    L=[];Al=No=Aa=Mi=0
    for k in range(PASS):
        S.cycles.seed=100003*(1+k)+round(T*1000)*7+'PBFNM'.index(l);ch=shoot();g=lambda q,x:np.nan_to_num(np.stack([ch[q+'.'+y] for y in x],-1).astype(np.float32),posinf=0,neginf=0);C=g('Combined','RGBA');L.append(C[...,:3]);Aa=Aa+C[...,3]/PASS;Al=Al+g('Denoising Albedo','RGB')/PASS;No=No+g('Denoising Normal','XYZ')/PASS;Mi=Mi+np.nan_to_num(next(v for n,v in ch.items() if 'Mist' in n)).astype(np.float32)/PASS
    L=np.stack(L);m=L.mean(-1);I=L.mean(0)
    if PASS>=3:hi=m.max(0);rest=(m.sum(0)-hi)/(PASS-1);bad=hi>5*rest+.8;w=np.ones(m.shape,np.float32);y,x=np.where(bad);w[m.argmax(0)[y,x],y,x]=0;I=(L*w[...,None]).sum(0)/w.sum(0)[...,None]
    g=dict(albedo=np.clip(np.asarray(dn(color=ca(np.clip(Al,0,1)))),0,1),normal=np.clip(np.asarray(dn(color=ca(np.clip(No*.5+.5,0,1))))*2-1,-1,1),clean_aux=True);D=np.asarray(dn(color=ca(I),hdr=True,**g));B=np.asarray(dn(color=ca(np.repeat(np.clip(Aa,0,1)[...,None],3,2)),**g))                 # the guides are cleaned first: else their grain stays in the cover
    return D*(1-keep)+I*keep,np.clip(B[...,0]*(1-keep)+Aa*keep,0,1),Mi,Aa
import resource,gc;last=0;rss=lambda:round(int(open('/proc/self/statm').read().split()[1])*4096/1e9,2)
if 'stats' in A:
    def st_(*x):print('   stat',rss(),str(x[0])[:150] if x else '',flush=True)
    bpy.app.handlers.render_stats.append(st_)
print('built',round(time.time()-t0,1),'s',rss(),'GB',flush=True);del M;P.clear();G.clear();gc.collect();[im.buffers_free() for im in bpy.data.images if im.source=='FILE' and not im.packed_file];print('cleared',rss(),'GB',flush=True)
for T,ls in TODO:
    if time.time()-t0+last>gf('minutes',24.)*60:print('time is up');break
    tk=time.time();c=aim(T);d=c['d'];dd=d*1000;setting(d);ST.dress(T,c,globals());PL=PLANT()
    for n in FINE:n.outputs[0].default_value=1-.45*float(WAY.ss(math.log(.17),math.log(.55),math.log(d)))
    m_.start=max(0,dd-350);m_.depth=700+max(0,dd-600)*1.2
    for l in ls:
        if os.path.exists(name(l,T)):continue
        t=time.time();see,hold=dict(P=(PL,BODY+FEEL[1]),B=(BODY,PL),F=(FEEL[1],PL),N=(FEEL[0],BODY),M=(OBJ,PL))[l]
        for ob in PL+OBJ:ob.visible_camera=ob in see or ob in hold;ob.is_holdout=ob in hold
        I,al,mi,aa=light(T,l);z=np.where(aa>.02,m_.start+np.clip((mi-(1-aa))/np.maximum(aa,.02),0,1)*m_.depth,0);surf.store(name(l,T),np.clip(I[:,::-1],0,6e4),al[:,::-1],z[:,::-1],(x0,y0,W_,H_));print('KEY',l,T,'d',round(d,3),I.shape,round(time.time()-t,1),'s',rss(),'most',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',round(os.path.getsize(name(l,T))/1e6,2),'MB',flush=True)
    last=time.time()-tk
if os.path.exists(DIR+'then.txt'):                                                                                                                       # more to do in the same turn of the queue: one line of arguments, taken off the list
    q=open(DIR+'then.txt').read().split('\n');q=[x for x in q if x.strip()]
    if q:open(DIR+'then.txt','w').write('\n'.join(q[1:]));sys.stdout.flush();os.execv(sys.executable,[sys.executable,os.path.abspath(__file__)]+q[0].split())
