"""the one block he kept, awake: a glowing cube the size of a sugar lump with two dark eyes and two feet.
   rows=bit(at,yaw,…) for Wood.loose; lamp(at) is the light it gives"""
import numpy as np,math
TEAL=np.array([.02,.75,.70]);WARM=np.array([1.,.62,.22])
def _R(y,x,z):
    cy,sy,cx,sx,cz,sz=math.cos(y),math.sin(y),math.cos(x),math.sin(x),math.cos(z),math.sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def bit(at,yaw=0.,h=.0135,open=1.,gaze=(0,0),lean=0.,tilt=0.,squash=1.,feet=1.,glow=1.,col=TEAL,step=0.,sad=0.):
    """at: where its feet are · h half its size · open 0 asleep .. 1 · feet 0 folded away .. 1 · step: walking, whole steps · sad 0..1 eyes hang"""
    B=_R(yaw,lean,tilt);col=np.asarray(col,float);w=1+(1-squash)*.5;o=[]
    def cube(p,s,c,e,r=.2):o.append(np.concatenate([np.asarray(at)+B@np.asarray(p,float),B[:,0]*s[0],B[:,1]*s[1],B[:,2]*s[2],c,e,[r,0.]]))
    lift=.42*h*feet;y=lift+h*squash;cube((0,y,0),(h*w,h*squash,h*w),col,col*(.75*glow),.16)
    if feet>.05:
        for s in(-1,1):f=max(math.sin(math.pi*2*(step+(.5 if s>0 else 0))),0);cube((s*.45*h,.20*h+.35*h*f*(step!=0),.10*h+.3*h*f*(step!=0)),(.24*h,.22*h*feet,.30*h),col*.45,col*.18*glow)
    e=max(open,.07);z=h*w+.05*h
    for s in(-1,1):
        x=s*.40*h+gaze[0]*.14*h;yy=y+.10*h+gaze[1]*.14*h-.10*h*sad;cube((x,yy,z),(.17*h,.32*h*e,.05*h),np.full(3,.004),np.zeros(3),.10)
        if e>.45:cube((x-.05*h,yy+.14*h*e,z+.05*h),(.055*h,.065*h,.02*h),np.full(3,.9),np.full(3,1.1))
    return np.array(o,np.float32)
def lamp(at,k=1.,h=.0135,col=TEAL):c=np.asarray(at,float)+[0,h*2.6,0];return (tuple(c),h*1.1,tuple(np.array([.02,.75,.70] if col is TEAL else col)*.050*k),0.)
def hop(u,a,b,high=.05):
    """between two places: u 0..1 → where it is, how squashed"""
    a,b=np.asarray(a,float),np.asarray(b,float);u=min(max(u,0),1);k=min(max((u-.15)/.7,0),1);p=a+(b-a)*(k*k*(3-2*k));p[1]+=4*high*k*(1-k);return p,(1-.30*math.sin(math.pi*u/.15) if u<.15 else 1.12-.12*abs(2*k-1) if u<.85 else 1-.28*math.sin(math.pi*(u-.85)/.15))
