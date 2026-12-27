"""d6, hush: the fallen giant in the pine wood, a fox asleep against it. Light painter; nothing moves but mist, light and a very slow camera."""
import sys,os;H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H_+'/lib')
from paintcli import *
from wpaint import *;import pinekind,re
OUT=re.compile(r'Wineberry|Silver spleenwort|Lantern beds|Seed portraits',re.I)
import json;_J=json.load(open(H_+'/work/wonders/cap/fox2/scene.json'));_f=_J['extra']['fox'];FOX=(_f[0]-_J['eye'][0],_J['extra']['gF']-_J['eye'][1],_f[1]-_J['eye'][2]);NEAR=re.compile(r'/rush|Wood rushes|/cap\||/chanterelle|/violet|/toadstool|/tuft|/seedling|/sorrel|/wintergreen|/sprout|^\? <',re.I)
def what(o):
    k=pinekind.kind(o,lambda n,o:None if OUT.search(n) else False)
    if k is not None and NEAR.search(o['name']):k['drop']=lambda P,r=.95 if o['name'][0]=='?' else .52:clumps_near(P,FOX,r,cell=50)          # nothing stands in front of him
    if k is not None and o['name'].startswith('Nurse log'):k['col']=(.40,.66,.66)          # its red wood shouted louder than the fox
    return k
P=Place(H_+'/work/wonders/cap/fox2',what,lift=6.);w=P.w;J=P.J['extra'];s_=J['s'];c,d=math.cos(s_['turn']),math.sin(s_['turn'])
def Lo(x,z,h):return P.at((s_['x']+x*c+z*d,J['gF']+h,s_['z']-x*d+z*c))
def Ld(x,y,z):return (x*c+z*d,y,-x*d+z*c)
fx=(.67,.173);SUN=Ld(-.75,.36,-1.)
def sd(az,el):a,b=math.radians(az),math.radians(el);return Ld(math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b))
w.mood(dict(sun=sd(-58,17),sunc=(27.,11.5,4.6),sunr=.02,sky=(.62,.86,1.85),gnd=(.16,.17,.30),fogc=(.20,.22,.42),sig=.010,fogh=.02,g=.7,skyglow=.12));w.S.spare[0]=.55;w.S.spare[1]=.5
P.light('d6e',int(os.environ.get('RAYS','6')),2)
MIST=dict(y=5.58,h=.34,k=.60,size=2.4,sun=(3.0,1.40,.62),amb=(.15,.19,.38),far=60.,deep=.018,v=(.20,.08),reach=40.)
GRADE=dict(ex=1.22,sat=.92,con=1.14)
def V_(az,r,h,t_,f,**k):a=math.radians(az);return look(Lo(fx[0]+r*math.sin(a),fx[1]+r*math.cos(a),h),Lo(*t_),f,near=.12,**k)
def cam(s):
    u=s/2.52;k=u+.04*math.sin(2*math.pi*u)/math.pi;return V_(-36+9*k,2.22-.36*k,.80-.08*k,(fx[0]-.12+.06*k,fx[1],.285-.045*k),45,lens=.006,focus=1.95-.32*k)
if __name__=='__main__':
    import time
    for k,s,file in frames('d6'):t=time.time();save(file,draw(P,cam,s,W,H,N,MIST,**GRADE));print(k,'%.1f s'%(time.time()-t),flush=True)
