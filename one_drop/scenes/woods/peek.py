"""small pictures of single parts:  python3 peek.py P_honey_000 P_wist_001 …  → one sheet"""
import bpy,sys,os,math,numpy as np,mathutils,cv2
DW='/home/user/lantern-engine/one_drop/data/woods/';T=os.environ.get('TMPDIR','/tmp')+'/peek';os.makedirs(T,exist_ok=True);NS=[a for a in sys.argv[1:] if a.startswith('P_')];out=[a for a in sys.argv[1:] if not a.startswith('P_')][0];sz=int(os.environ.get('SZ',420))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
with bpy.data.libraries.load(DW+'parts.blend') as(a,b):b.objects=[n for n in NS if n in a.objects]
O={o.name:o for o in b.objects};cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;cam.data.angle=.3
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));S.collection.objects.link(s);s.data.energy=6;s.data.color=(1,.75,.5);s.data.angle=.01;s.rotation_euler=mathutils.Vector((1,-.8,-.75)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.36,.5,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
R=S.render;R.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;R.resolution_x=R.resolution_y=sz;S.view_settings.view_transform='AgX';R.threads_mode='FIXED';R.threads=int(os.environ.get('HEAVY_CORES',2));S.cycles.max_bounces=6;I=[]
for n in NS:
    o=O[n];S.collection.objects.link(o);bpy.context.view_layer.update();c=np.array([o.matrix_world@mathutils.Vector(v) for v in o.bound_box]);lo=c.min(0);hi=c.max(0);m=(lo+hi)/2;r=max(hi-lo)/2*1.08;d=mathutils.Vector((0,-1,.28)).normalized();p=mathutils.Vector(m)+d*r/math.tan(.15);cam.location=p;cam.data.clip_start=r*.01;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();R.filepath=f'{T}/{n}.png';bpy.ops.render.render(write_still=True);S.collection.objects.unlink(o);a=cv2.imread(R.filepath);cv2.putText(a,n,(4,14),0,.45,(255,255,255),1);I.append(a)
k=int(os.environ.get('COLS',5))
while len(I)%k:I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)]),[cv2.IMWRITE_JPEG_QUALITY,92])
