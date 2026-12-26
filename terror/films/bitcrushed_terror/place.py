"""the stage for Bitcrushed Terror: Honeysuckle Hollow, one more honeysuckle by the boulder, morning light, and the same place cut into blocks of eight sizes."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../engine',HERE+'/../../creatures',HERE]
from wood import *
DATA=os.environ.get('HOLLOW',os.path.realpath(HERE+'/../../places/ready/hollow'))
if not os.path.exists(DATA+'/scene.json'):import hollow as _h;_h.unpack('hollow')
def az(a,e):a,e=math.radians(a),math.radians(e);return (math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e))
MORN=dict(sun=az(75,54),sunc=(36.,24.,13.),sky=(1.45,1.4,1.95),gnd=(.5,.40,.50),fogc=(.42,.38,.62),sig=.034,g=.60)
# places that matter (metres)
M0=np.array([-.42,.075,1.80])          # where the monster stands
FL=np.array([-.17,.315,1.93])          # the flower it wants
VINE=np.array([-1.69,.0284,.61]);BLOOM=VINE+[-.09,1.24,.366];CAPS=np.array([-1.0,.42,1.66])
def second_vine():
    o=np.array([-.242,.645,.188]);d=np.array([-.30,0,.05]);a0=math.atan2(o[2],o[0]);a1=math.atan2(d[2],d[0]);a=-(a1-a0);c,s=math.cos(a),math.sin(a);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);T=np.eye(4);T[:3,:3]=R;T[:3,3]=FL-R@o;B=np.eye(4);B[:3,3]=-VINE;return T@B
UNIT=.0075      # block sizes: 0 = 0.75 cm, 1 = 1.5, 2 = 3, 3 = 6, 4 = 12, 5 = 24, 6 = 48, 7 = 96
BOX={0:[((-2.25,.75,.45),(-1.25,1.75,1.4),.4),((-1.5,-.3,1.15),(.45,.95,2.65),.4)],1:[((-2.6,-.4,-.4),(1.6,1.9,3.6),.4)],2:[((-3.8,-.4,-3.2),(3.8,2.6,4.6),.45)],3:[((-6.5,-.6,-8),(6.5,3.8,5.5),.5)],4:[((-13,-1,-16),(13,6.5,6),.5)],5:[((-22,-1,-26),(22,3.55,8),.42)],6:[((-24,-1.5,-28),(24,3.35,8),.36)],7:[((-24,-1.5,-28),(24,2.8,8),.30)]}
REACH={0:.55,1:1.55,2:2.9,3:5.0,4:11.5}      # how far each size of block goes in a wide picture
def world(levels=range(8)):
    w=hollow(DATA,unit=UNIT,skip=('Moon moth •','Nectar proboscis'),extra=[(range(5,11),second_vine())],verbose=False);w.mood('morning',**MORN);w.blk={};w.unit=UNIT;w.reach=dict(REACH)
    import resource
    light(w,'hollow',40,2)
    for L in levels:
        f=f'{DATA}/cut_{L}.npz'
        if os.path.exists(f):z=np.load(f);w.cubes(L,z['c']);D.wood_putcE(w.w,L,p(f32(z['E'])));w.blk[L]=z['c']
        else:
            t=time.time();c=np.concatenate([w.voxels(L,*b) for b in BOX[L]]);w.cubes(L,c);w.bakecubes(L,20 if L<5 else 48,2);E=np.zeros((len(c),54),np.float32);D.wood_getcE(w.w,L,p(E));np.savez(f,c=c,E=E);w.blk[L]=c;print('blocks',L,len(c),f'{time.time()-t:.0f}s',flush=True)
    w.gain(2,.55);w.commit();return w

def heights():
    """how high the ground is (stones and roots count, leaves and grass do not). gives a function of x, z"""
    f=f'{DATA}/ground.npy';n=161;g=np.linspace(-4,4,n)
    if not os.path.exists(f):
        w=hollow(DATA,unit=UNIT,verbose=False);X,Z=np.meshgrid(g,g,indexing='ij');H=np.zeros(n*n)-.2;top=np.full(n*n,.95);todo=np.arange(n*n);xz=np.stack([X.ravel(),Z.ravel()],1)
        for _ in range(40):
            o=w.probe(np.c_[xz[todo,0],top[todo],xz[todo,1]],(0,-1,0));hit=o[:,6]>=0;solid=np.isin(o[:,7],(0,18,33))&hit;H[todo[solid]]=o[solid,1];go=hit&~solid;top[todo[go]]=o[go,1]-.002;todo=todo[go]
            if not len(todo):break
        np.save(f,H.reshape(n,n))
    H=cv2.GaussianBlur(np.load(f).astype(np.float32),(0,0),.7)
    def y(x,z):u=(x+4)/8*(n-1);v=(z+4)/8*(n-1);i=min(max(int(u),0),n-2);j=min(max(int(v),0),n-2);a,b=u-i,v-j;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
    return y
