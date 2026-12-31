import sys,numpy as np;sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/flower']
import plant as p,bpy,math;from bl import *;from kit import exr,develop
import cv2
fresh();FAST='fast' in sys.argv;S=setup(*((800,500,8) if FAST else (960,600,24)),threads=1 if FAST else None,denoise=True)
w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1)
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.05;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(50),0,math.radians(30));bpy.context.scene.collection.objects.link(o)
n=Nodes('p');b=n.node('ShaderNodeBsdfPrincipled',{'Base Color':(.9,.45,.03,1),'Roughness':.45,'Subsurface Weight':0. if FAST else 1.,'Subsurface Radius':(1,.6,.2),'Subsurface Scale':.4});n.out(b);M=n.mat
g=Nodes('g');g.out(g.node('ShaderNodeBsdfDiffuse',{'Color':(.05,.05,.05,1)}))
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 3)
V=[(0,-60,20),(60,-10,20),(30,-40,50),(-50,30,30)]
for i,e in enumerate(V):
    age=[.1,.3,.6,1.][i]
    m,pl=p.corolla(np.random.default_rng(3+i),age=age,crumple=[0,0,.2,.9][i]);z=np.array([(i-1.5)*26,0,0]);R=p.basis((.3*(i-1.5),-.75,.35),(0,.4,1));mesh('c',p.moved(m,R,z),M)
bm=p.bud(np.random.default_rng(5));mesh('b',p.moved(bm,p.basis((0,-.5,.8),(0,1,.5)),(13,0,0)),M);a=p.anther(np.random.default_rng(5));a['v']=a['v']*4;mesh('a',p.moved(a,p.basis((1,-.2,.3),(0,-1,0)),(0,0,20)),M)
camera((0,-150,40),(0,0,2),fov=36)
shoot('/tmp/claude-0/s/325160146313/scratchpad/a.exr')
develop(exr('/tmp/claude-0/s/325160146313/scratchpad/a.exr'),'a',folder='/tmp/claude-0/s/325160146313/scratchpad',keep=False)
