"""n4: night in the old pines, light painter. Moon low at the end of the avenue, shafts of it in the ground mist; Kore hunts us between black trunks, weaving, and goes over the lens. We fly backwards in front of her."""
import sys,os;H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H_+'/lib')
from paintcli import *
from flightpaint import *
import pinekind
OUT=re.compile(r'Wineberry|Silver spleenwort|Lantern beds|Seed portraits|example-life|/spark|Daylight|Woodlight|smoke|hill lights|Hollow light',re.I)
def kind(o):
    n=o['name'].split(' < ')[0]
    if OUT.search(n) or not o['painted'] or (n=='?' and o['transparent']):return None
    return pinekind.kind(o,lambda n,o:False)
CAP=H_+'/work/flight/cap/pine2';J_=json.load(open(CAP+'/scene.json'));J=J_['extra']
AZ,EL=322.,8.5;PA=np.array(J['path']);G0=PA[:,4];TT=np.array([0,.5,1,1.5,2,2.5])          # ground under the camera's line, asked from the page
X0,Z0=15008-9*.6157,7764-9*.788          # they start 9 m nearer the moon than the captured walk: behind that walk the ground is not in the capture
cam_line=Path(X0,Z0,0,lambda s:142.,lambda s:15.,lambda s,x,z:0.)
gl_=np.polyfit(TT*15.,G0,1);gy=lambda u:np.interp(u,TT*15.,G0)+gl_[0]*(np.minimum(u,0)+np.maximum(u-37.5,0))          # u = metres along her way
def ground(x,z):return float(gy((x-15008)*.6157+(z-7764)*.788))
def keep(c):          # the avenue towards the moon is open: no bough hangs across it
    x=c[:,0]+J_['eye'][0]-15008;z=c[:,2]+J_['eye'][2]-7764;u=x*.6157+z*.788;l=np.abs(x*.788-z*.6157);h=c[:,1]+J_['eye'][1]-gy(u)
    return ~((l<1.9+.05*np.maximum(-u,0))&(h>1.0)&(h<3+.2*np.maximum(22-u,0)+3))
P=Place(CAP,kind,lift=8.,keep=keep);w=P.w
her=Path(X0,Z0,0,lambda s:142+5.5*math.sin((s-.35)*2.6),lambda s:15.,lambda s,x,z:ground(x,z)+2.75+.25*math.sin(s*2.2))
SUN=sunvec(AZ,EL)
w.mood(dict(sun=SUN,sunc=(4.2,6.6,9.6),sunr=.03,sky=(.060,.048,.175),gnd=(.014,.010,.034),fogc=(.012,.018,.058),sig=.002,fogh=.02,g=.45,skyglow=.03));w.S.spare[0]=.35;w.S.spare[1]=.5
P.light('n4b',16,2)
kore=C.Cast(w,'kore_glide')
def cam(s):
    f=4.3-.7*s-3.6*ease(1.60,2.70,s);t=s+f/15;x,_,z=cam_line.pos(t);u=1.55-.25*ease(1.4,2.5,s);p=her.pos(s);b=(math.sin(AZ*D2),-math.cos(AZ*D2))
    eye=P.at((x,ground(x,z)+u,z));to=P.at((p[0]+6*b[0],p[1]+.45+.7*ease(1.8,2.6,s),p[2]+6*b[1]));return look(eye,to,hfov(48),roll=3*math.sin(s*2.4),near=.12)
SHUT=1/100
def under(x,z,c):          # where the captured ground ends the sky shows below the horizon: it sinks into dark wood instead
    H,W=z.shape;k=np.clip(-P.rays(c,W,H)[...,1]/.10,0,1);k=k*k*(3-2*k)*(z>900);return x*(1-k[...,None])+np.float32((.006,.007,.022))*k[...,None],z
def paint(s,W,H,N):
    q0,q1=her(s),her(s+SHUT);p0,p1=P.at(q0['p']),P.at(q1['p']);c0=cam(s);w.S.time=20+s
    g=P.at((0,ground(*q0['p'][[0,2]]),0))[1];show=np.dot(p0-c0[:3],c0[9:12])>-1.2
    w.thing(0,*kore.at((s+1.5)*30,p0,q0['yaw'],pitch=q0['pitch']*.8,about=(0,0,0))) if show else w.thing(0)
    w.lamps([(tuple(c0[:3]+c0[6:9]*2.2+c0[9:12]*.6+c0[3:6]*1.8),.5,(.42,.34,.60),0.),(tuple(p0+c0[9:12]*1.6+c0[6:9]*.9-c0[3:6]*1.1),.3,(8.,13.,17.),0.),(tuple(p0+c0[9:12]*1.3+c0[6:9]*.8+c0[3:6]*1.2),.3,(10.,17.,22.),0.)]);w.commit()
    MIST=dict(y=g-.2,h=1.1,k=.045,size=8.,sun=(.22,.34,.50),amb=(.0100,.0075,.034),far=110.,deep=.004,reach=140.,v=(.5,.2),fwd=2.6)
    x,z=P.pic(c0,W,H,N,2,2,1);z=crisp(P,z,c0);x,z=under(x,z,c0);x,z=mend(P,x,z,c0);x=moon(P,x,z,c0,AZ,EL,r=.042,k=3.6,halo=.16);x=P.mist(x,z,c0,20+s,MIST);x=smear(P,x,z,c0,cam(s+SHUT),[(p0,(q0['r'],np.array([0,1.,0]),q0['f']),(.95,.75,1.15),p1-p0)] if show else ())
    return grade2(x,1.25,sat=1.06,con=1.06,lo=(1.0,.90,1.20),hi=(.93,1.03,1.02))
if __name__=='__main__':
    for k,s,file in frames('n4'):t=time.time();save(file,paint(s,W,H,N));print(k,'%.2f'%s,'%.1f s'%(time.time()-t),flush=True)
