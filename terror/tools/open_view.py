"""where in the Hollow can a camera stand?   python3 tools/open_view.py X Y Z [FOV]     X Y Z: what it should look at (metres)
   tries places all round it and prints the ones with nothing close to the lens and a free line to the target. in your own code: from open_view import view"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/../films/bitcrushed_terror')
from kit import *
def view(w,eye,to,fov,far=.6,n=(14,8)):
    """0..1: how much of the picture is free of things nearer than far"""
    eye=np.asarray(eye,float);f=np.asarray(to,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);h=math.tan(math.radians(fov)/2);d=np.array([f+r*x+u*y for x in np.linspace(-1,1,n[0])*h for y in np.linspace(-1,1,n[1])*h*9/16]);d/=np.linalg.norm(d,axis=1,keepdims=True);a=np.repeat(eye[None],len(d),0);return float(np.mean(w.sees(a,a+d*far)))
if __name__=='__main__':
    at=np.array([float(v) for v in sys.argv[1:4]]);fov=float(sys.argv[4]) if len(sys.argv)>4 else 50.;w=world([0]);R=[]
    for D_ in(.6,.9,1.3,1.9,2.8):
        for k in range(24):
            for up in(.05,.2,.5,1.):
                a=k*math.pi/12;e=at+[math.sin(a)*D_,up*D_*.6,math.cos(a)*D_]
                if e[1]<gy(e[0],e[2])+.05:continue
                R.append((view(w,e,at,fov)*float(w.sees([e],[at+(e-at)*.12])[0]),D_,*e))
    for r in sorted(R,reverse=True)[:12]:print(f'free {r[0]:.2f}   distance {r[1]:.1f}   camera ({r[2]:.2f}, {r[3]:.2f}, {r[4]:.2f})')
