"""a quick look at the shapes, no fine skin.  python3 peek.py wide|macro|side [spp]"""
import sys,pickle,numpy as np,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/flower']
import plant as p,bpy;from bl import *;from kit import exr,develop;import grow as G
O='/tmp/claude-0/s/325160146313/scratchpad/';what=sys.argv[1];spp=int(sys.argv[2]) if len(sys.argv)>2 else 10
P=pickle.load(open(H+'/data/flower/plant_c.pkl','rb'));fresh();setup(1200 if what!='side' else 900,502 if what!='side' else 700,spp,threads=2)
w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.17,.24,1)
l=bpy.data.lights.new('s','SUN');l.energy=6;l.color=(1,.75,.5);l.angle=.01;o=bpy.data.objects.new('s',l);import mathutils;o.rotation_euler=mathutils.Vector(G.SUN.tolist()).to_track_quat('Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def M(col,tr=.5):n=Nodes('p');d=n.node('ShaderNodeBsdfDiffuse',{'Color':col});t=n.node('ShaderNodeBsdfTranslucent',{'Color':col});n.out(n.node('ShaderNodeMixShader',[tr,d,t]));return n.mat
n=Nodes('petal');c=n.ramp(n.attr('age'),[(0,(.95,.60,.06)),(.4,(.92,.40,.015)),(.75,(.85,.19,.01)),(1,(.62,.06,.02))]);n.out(n.node('ShaderNodeMixShader',[.5,n.node('ShaderNodeBsdfDiffuse',[c]),n.node('ShaderNodeBsdfTranslucent',[c])]));pet=n.mat
for k in('corolla','bud'):
    for m in P[k]:mesh(k,m,pet)
y=M((.9,.6,.1,1),.3);g=M((.25,.4,.18,1),.2);lf=M((.10,.22,.10,1),.35)
for m in P['thread']+P['anther']:mesh('t',m,y)
for m in P['knob']+P['ovary']+[q[1] for q in P['stem']]:mesh('o',m,g)
for q in P['leaf']:mesh('leaf',q[1],lf);mesh('rim',q[2],g)
a=np.linspace(0,np.pi,40);mesh('drop',p.tube_along(np.stack([0*a,0*a,-np.cos(a)*2],1),2*np.sin(a)+.001,40,False,up=(1,0,0))[0],M((.3,.5,.9,1)))
pit=math.radians(6);d=np.array([0,math.cos(pit),-math.sin(pit)])
if what=='wide':camera(-d*600,(0,0,0),fov=2*math.degrees(math.atan(75*2.388/600)))
elif what=='macro':camera(-d*160,(0,0,0),fov=2*math.degrees(math.atan(4.5*2.388/160)))
elif what=='mid':camera(-d*300,(0,0,0),fov=2*math.degrees(math.atan(25*2.388/300)))
else:camera((300,-60,60),(-10,0,5),fov=22)
shoot(O+f'p_{what}.exr');develop(exr(O+f'p_{what}.exr'),f'p_{what}',folder=O,keep=False)
