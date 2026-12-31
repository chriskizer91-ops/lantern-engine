"""where is the flower round the drop? final (unmirrored) coordinates. quick, plain skins"""
import sys,pickle,numpy as np,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/moth']
from bl import *;from kit import exr,develop
D=H+'/data/moth/flower/';SC='/tmp/claude-0/s/325160146313/scratchpad/moth/';os.makedirs(SC,exist_ok=True)
OFF=np.array([.45,.35,-.45]);P=pickle.load(open(D+'plant_c.pkl','rb'));fresh();setup(960,402,4,threads=2)
def fl(m):v=(m['v']+OFF)*[-1,1,1];return dict(v=v,f=m['f'][:,::-1])
def M(c):n=Nodes('p');n.out(n.node('ShaderNodeEmission',{'Color':n.mix(n.node('ShaderNodeLayerWeight').outputs['Facing'],(*c,1),tuple(.25*x for x in c)+(1,))}));return n.mat
cs=[(1,.6,.1),(1,.25,.1),(.7,.2,.5),(.3,.6,1),(.2,.9,.4),(.9,.9,.2),(.5,.3,1),(1,.5,.8),(.4,1,1),(.7,.5,.2),(.9,.2,.9)]
for i,m in enumerate(P['corolla']):mesh('c',fl(m),M(cs[i]))
for i,m in enumerate(P['thread']):mesh('t',fl(m),M([.5*x+.4 for x in cs[i]]))
for m in P['anther']:mesh('a',fl(m),M((.6,.4,.1)))
for m in P['knob']:mesh('a',fl(m),M((.2,.5,.1)))
for q in P['leaf']:mesh('l',fl(q[1]),M((.1,.3,.1)))
for q in P['stem']:mesh('l',fl(q[1]),M((.3,.2,.1)))
d=np.load(D+'drop_raw.npz');v=d['v']*1.;print('drop',v.min(0),v.max(0));mesh('d',fl(dict(v=v,f=d['f'])),M((.2,.3,1)))
E=np.array([-7.0,-1.,.2]);hh=float(sys.argv[1]) if len(sys.argv)>1 else 7.
p=math.radians(3);L=np.array([0,math.cos(p),-math.sin(p)]);camera(E-L*124,E,fov=2*math.degrees(math.atan(hh/2*1920/804/124)))
shoot(SC+'pp.exr');develop(exr(SC+'pp.exr'),'pp',folder=SC,keep=False,bloom=0,grain=0,vignette=0)
