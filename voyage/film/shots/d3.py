"""d3: the great fall, a few metres away, light painter and falling water drop by drop (lib/fallwater.cpp). Kore sweeps along the water into the low sun and draws her hand through it."""
import sys,os;H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H_+'/lib')
from paintcli import *
from flightpaint import *
import fallset,fallwater
from wood import look,light
DET=float(os.environ.get('DET','1'));w=fallset.build(DET);P=object.__new__(Place);P.w=w
S=np.array([.80,.40,.43]);S/=np.linalg.norm(S)
SUNC=(17.,15.3,12.6);SKY=(.26,.48,.68)
w.mood(dict(sun=S,sunc=SUNC,sunr=.02,sky=SKY,gnd=(.05,.11,.13),fogc=(.12,.30,.36),sig=.0032,fogh=.01,g=.6,skyglow=.0));w.S.spare[0]=0.
light(w,'d3_%g_%d_%s'%(DET,w.count,'_'.join('%.2f'%v for v in (*S,*SUNC,*SKY))),10,2)
kore=C.Cast(w,'kore_glide',dark=.030,glow=1.2,skin=.62)
SLOW=.60;T0=40.;V_=9.6
X_=lambda s:V_*(s-1.02)
def mid(s):return np.array([X_(s),4.35+.85*(1-ease(-.5,1.0,s))+1.25*ease(1.35,2.9,s),1.35+.67*(1-ease(-.2,.55,s))+1.1*ease(1.9,3.0,s)**1.5])
step=lambda s:44+22*s
nail=[(a,n) for nm,a,n in kore.parts if nm=='nail'][0]
def tips(s):
    q=kore.raw(step(s))[0][nail[0]:nail[0]+nail[1]];q=q[q[:,0]>0].mean(0);m=mid(s);return np.array([m[0]+q[2],m[1]+q[1],m[2]-q[0]])
ts=np.arange(-.6,3.2,1/48);HT=np.array([[*tips(s),ease(-.05,.45,s)*(1-.0*s)] for s in ts])
def cam(s):
    q=lambda K:float(np.interp(s,[k[0] for k in K],[k[1] for k in K]))
    def sm(K):return sum(g*float(np.interp(s+d,[k[0] for k in K],[k[1] for k in K])) for d,g in GA)/GS
    m=mid(s);x=sm([(-.6,-5.5),(0,-4.25),(.6,-2.0),(1.05,.3),(1.6,3.7),(2.6,10.4),(3.2,14.4)]);z=sm([(-.6,5.3),(0,5.1),(1.1,4.45),(2.6,4.8),(3.2,5.1)]);y=sm([(-.6,3.0),(0,3.1),(1.,3.45),(2.6,3.9),(3.2,4.1)])
    to=m+np.array([-.15+.75*ease(.2,1.8,s),.05,-.15]);return look((x,y,z),to,hfov(27+4.*ease(.6,1.8,s)-3*ease(1.9,2.7,s)),roll=-1.6+3.6*ease(.7,2.2,s),lens=.006,focus=float(np.linalg.norm(m-[x,y,z])),near=.12)
GA=[(d,math.exp(-(d/.16)**2)) for d in np.linspace(-.35,.35,15)];GS=sum(g for _,g in GA)
FL=fallwater.Fall(lod=float(os.environ.get('LOD','1.6')),slow=SLOW,shut=1/100,S=S,sunc=(15.2,14.3,12.5),amb=(.105,.31,.36),deep=(.002,.032,.040))
FL.hand(T0+SLOW*ts,HT)
MIST=dict(base=.80,hb=1.6,veil=.11,air=.0011,wake=4.5,bow=.0,sun=(1.0,.96,.86),amb=(.022,.060,.072))
SHUT=1/110
def heaven(P,x,z,c0,s):
    """the open sky towards the low sun: torn cloud with bright edges, silver and pale gold"""
    H,W=z.shape;k=(z>680).astype(np.float32)
    far=(ss_(70.,150.,z)*(1-k))[...,None];x=x*(1-far)+x*np.float32([.40,.56,.64])*far  # hills and firs: cool shapes against the light
    if k.mean()<1e-4:return x
    k=cv2.GaussianBlur(k,(0,0),max(.6,W/2400));h=W//2,H//2;d=P.rays(c0,*h);mu=np.clip(d@np.float32(S),0,1);e=np.maximum(d[...,1],0)+.16;u=d[...,0]/e*3.1+s*.02;v=d[...,2]/e*3.1;F=lambda a_,b_,q,o,g=0.:fallset.fbm(a_*q,b_*q*1.4,g,o,150)*1.7;wu=u+.10*F(u,v,1.6,3,7.);wv=v+.10*F(u,v,1.6,3,11.)
    C=lambda a_,b_:ss_(-.42,.75,F(a_,b_,.42,3)+.55*F(a_,b_,1.4,3,2.)+.30*F(a_,b_,4.2,3,3.));c=C(wu,wv);t=C(wu+.30,wv+.16);rim=cv2.GaussianBlur(np.clip(.8*(c-t)+.30,0,1).astype(np.float32),(0,0),W/500);g4=mu**10;g30=mu**40
    base=np.float32([.16,.52,.64])*(1-g4[...,None])+np.float32([3.4,2.9,1.9])*g4[...,None]+np.float32([9.,7.6,5.0])*g30[...,None];dark=np.float32([.08,.19,.25])+np.float32([1.0,.95,.74])*g4[...,None];lit=np.float32([2.2,2.05,1.65])*(.35+1.9*g4+3.*g30)[...,None]
    o=base*(1-.88*c[...,None])+c[...,None]*(dark+lit*(rim*rim)[...,None]);hz=np.exp(-np.maximum(d[...,1],0)/.13)[...,None];o=o*(1-.75*hz)+.75*hz*(np.float32([.62,1.05,1.10])*(1-g4[...,None])+np.float32([4.2,3.6,2.4])*g4[...,None]);o=cv2.resize(cv2.GaussianBlur(o.astype(np.float32),(0,0),W/900),(W,H),interpolation=cv2.INTER_LINEAR);return x*(1-k[...,None])+o*k[...,None]
ss_=fallset.ss
def fill(x,z,good):
    """what is not good takes the colour and distance of the good dots round it"""
    H,W=z.shape;k=good.astype(np.float32);l=np.log(np.minimum(z,1e3));a=np.dstack([x,l])*k[...,None];o=np.dstack([x,l]).astype(np.float32);left=k<.5;s=1;A,B=a,k
    while left.any() and s<W:
        s*=2;A=cv2.resize(A,(max(1,W//s),max(1,H//s)),interpolation=cv2.INTER_AREA);B=cv2.resize(B,(max(1,W//s),max(1,H//s)),interpolation=cv2.INTER_AREA);u=cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR);v=cv2.resize(B,(W,H),interpolation=cv2.INTER_LINEAR);m=left&(v>.04);o[m]=u[m]/v[m][:,None];left&=~m
    return o[...,:3],np.exp(o[...,3])
def paint(s,W,H,N,keep={}):
    t=[time.time()];m0,m1=mid(s),mid(s+SHUT);d=(mid(s+.02)-mid(s-.02))/.04;pitch=-math.atan2(d[1],math.hypot(d[0],d[2]))*.8;yaw=math.pi/2+math.atan2(-d[2],d[0])
    c0,c1=cam(s),cam(s+SHUT);w.S.time=T0+s;w.thing(0,*kore.at(step(s),m0,yaw,pitch=pitch,about=(0,0,0)))
    # the white water throws light on her from its side, and the bright pool a little from below
    w.lamps([(tuple(m0+[1.0,.9,-1.5]),.5,(4.0,4.9,5.0),0.),(tuple(m0*.45+c0[:3]*.55+np.array([.8,.9,0])),.4,(36.,27.,21.),0.)]);w.commit()
    x,z=P.pic(c0,W,H,N,2,2,1);x=heaven(P,x,z,c0,s);t.append(time.time());z=crisp(P,z,c0);t.append(time.time());FL.shadow(w,m0)
    # she and the place come apart, so that water can stand between and behind her with clean edges
    R=np.array([[0,0,1.],[0,1.,0],[1.,0,0]]);d=P.rays(c0,W,H);Q=d*np.minimum(z,1e3)[...,None]+c0[:3]-np.float32(m0);on=np.ones(z.shape,np.uint8)
    for a_,h_ in zip(R,(1.5,1.3,2.0)):on&=(np.abs(Q@np.float32(a_))<h_)
    on&=((Q[...,2]+m0[2])>-.75).astype(np.uint8);e3=np.ones((3,3),np.uint8);core=cv2.erode(on,e3) if W>1000 else on;xf,zf=fill(x,z,core);xb,zb=fill(x,z,1-cv2.dilate(on,np.ones((5,5),np.uint8)))
    far_=np.where(cv2.dilate(on,np.ones((9,9),np.uint8))>0,zf,0.);k=f32(on);k=cv2.GaussianBlur(k,(3,3),0) if W>1000 else k
    bod=[(m0,R,(9,9,9),m1-m0)];k3=np.dstack([k]*3);zs=np.where(far_>0,far_,20.);k3=smear(P,k3,zs,c0,c1,bod);y=smear(P,xf*np.dstack([k]*3),zs,c0,c1,bod);k=k3[...,0];y=y/np.maximum(k3,1e-3);far_=np.where(cv2.dilate((k>.002).astype(np.uint8),e3)>0,np.where(far_>0,far_,float(np.linalg.norm(m0-c0[:3]))),0.)
    xb=smear(P,xb,zb,c0,c1);t.append(time.time())
    x=FL.draw(P,xb,zb,c0,c1,T0+SLOW*s,MIST,her=(y,far_,k));t.append(time.time());print(FL.count,'drops',*('%.1f'%(b-a) for a,b in zip(t,t[1:])),flush=True)
    return grade2(x,.70,sat=1.14,con=1.22,lo=(.92,1.,1.05),hi=(1.02,1.,.98))
if __name__=='__main__':
    for k,s,file in frames('d3'):t=time.time();save(file,paint(s,W,H,N));print(k,'%.2f'%s,'%.1f s'%(time.time()-t),flush=True)
