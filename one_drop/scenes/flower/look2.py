import sys,numpy as np;sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/flower']
import plant as p,bpy,math;from bl import *;from kit import exr,develop
O='/tmp/claude-0/s/325160146313/scratchpad/'
fresh();S=setup(1000,560,12,threads=2)
w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.2,.24,.3,1)
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.03;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(50),0,math.radians(30));bpy.context.scene.collection.objects.link(o)
n=Nodes('p');b=n.node('ShaderNodeBsdfPrincipled',{'Base Color':(.9,.45,.03,1),'Roughness':.45});n.out(b);M=n.mat
sd=int(sys.argv[1]);ages=[.1,.1,.1,.4,.7,1.]
D=[((0,-1,.25),(0,.2,1)),((1,-.15,.2),(0,.2,1)),((-.6,-.7,.4),(0,.2,1)),((.4,-1,.0),(0,.2,1)),((-1,-.4,.1),(0,.2,1)),((.8,-.8,.3),(0,0,1))]
for i,(z,y) in enumerate(D):
    m,pl=p.corolla(np.random.default_rng(sd+(0 if i<3 else i)),age=ages[i],crumple=[0,0,0,.1,.4,1.][i]);c=np.array([(i%3-1)*34.,0,(17 if i<3 else -17)])
    R=p.basis(z,y);mesh('c',p.moved(m,R,c-R@pl['throat']),M)
camera((0,-300,0),(0,0,0),fov=20)
shoot(O+'b.exr');develop(exr(O+'b.exr'),'b',folder=O,keep=False)
