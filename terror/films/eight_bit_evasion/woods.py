"""the stages of this film: the three pine woods, each in several lights, and the same places cut into blocks of eight sizes. w=stage('A','night'); light_up(w,'dawn')"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../engine',HERE+'/../../creatures',HERE]
from pine import *
UNIT=.0075      # block sizes: 0 = 0.75 cm, 1 = 1.5, 2 = 3, 3 = 6, 4 = 12, 5 = 24, 6 = 48, 7 = 96
# x and z of the box each size is cut in; how high it goes (bigger blocks need the treetops cut away, or it is night down there)
BOX={1:[((-2.2,-.6,-2.0),(2.2,2.5,4.2),.4)],2:[((-3.8,-.7,-3.6),(3.8,3.0,4.6),.45)],3:[((-6.5,-.9,-7.),(6.5,3.8,6.5),.5)],4:[((-13,-1.2,-14),(13,5.,12),.5)],5:[((-22,-1.5,-24),(22,3.55,18),.42)],6:[((-24,-1.9,-26),(24,3.35,20),.36)],7:[((-24,-1.9,-26),(24,2.8,20),.30)]}
REACH={0:.55,1:1.55,2:2.9,3:5.0,4:11.5}      # how far each size of block goes in a wide picture
MOODS8={}       # (wood, name of the light): what it is. filled in by the film
def light_up(w,name):
    """change the light. everything about it is worked out once and kept"""
    if getattr(w,'now',None)==name:return w
    q=MOODS8[w.letter,name];w.mood('morning',**q['sky']);g=q.get('gain',{});w.S.spare[0],w.S.spare[1]=q.get('clouds',(0,2.));light(w,f"{name}{'_x' if w.tag else ''}{w.tag}",q.get('rays',24),2)
    for L in w.levels:
        f=f'{w.dir}cut{w.tag}_{name}_{L}.npy';c=w.blk[L];E=np.zeros((len(c),54),np.float32);w.cubes(L,c)
        if os.path.exists(f):D.wood_putcE(w.w,L,p(f32(np.load(f))))
        else:t=time.time();w.bakecubes(L,16 if L<4 else 40,2);D.wood_getcE(w.w,L,p(E));np.save(f,E.astype(np.float16));print('light on blocks',w.letter,name,L,f'{time.time()-t:.0f}s',flush=True)
    w.commit();w.now=name;w.day=q;return w
def stage(letter,mood,leave=(),tag='',levels=range(1,8),box=BOX):
    w=pine(letter,unit=UNIT,leave=leave,verbose=False);w.blk={};w.unit=UNIT;w.reach=dict(REACH);w.tag=tag;w.levels=list(levels)
    for L in w.levels:
        f=f'{w.dir}cut{tag}_{L}.npy'
        if os.path.exists(f):c=np.load(f)
        else:c=np.concatenate([w.voxels(L,*b) for b in box[L]]);np.save(f,c);print('blocks',letter,L,len(c),flush=True)
        w.blk[L]=c
    light_up(w,mood);return w
SOLID=(DUFF,BRK,WOD,STO,MOS)
def heights(w,lo=(-4.6,-4.6),hi=(4.6,4.6),n=231,top=3.,name='ground',solid=SOLID,soft=.6):
    """how high you can stand: gives a function of x, z. top: look from how high up (under the log or on it)"""
    f=f'{w.dir}{name}{w.tag}.npy';gx,gz=np.linspace(lo[0],hi[0],n),np.linspace(lo[1],hi[1],n)
    if not os.path.exists(f):
        X,Z=np.meshgrid(gx,gz,indexing='ij');H=np.full(n*n,-.6);t=np.full(n*n,top,float);todo=np.arange(n*n);xz=np.stack([X.ravel(),Z.ravel()],1)
        for _ in range(60):
            o=w.probe(np.c_[xz[todo,0],t[todo],xz[todo,1]],(0,-1,0));hit=o[:,6]>=0;ok=np.isin(o[:,7],solid)&hit;H[todo[ok]]=o[ok,1];go=hit&~ok;t[todo[go]]=o[go,1]-.002;todo=todo[go]
            if not len(todo):break
        np.save(f,H.reshape(n,n))
    H=np.load(f).astype(np.float32);H=cv2.GaussianBlur(H,(0,0),soft) if soft else H
    def y(x,z):
        u=(x-lo[0])/(hi[0]-lo[0])*(n-1);v=(z-lo[1])/(hi[1]-lo[1])*(n-1);i=min(max(int(u),0),n-2);j=min(max(int(v),0),n-2);a,b=u-i,v-j;return float((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
    return y
