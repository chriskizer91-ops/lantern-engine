"""one picture for each direction the film could take after the first draft: python3 ideas.py hide|awake|stone [width]
hide = "You Can't See Me" · awake = "Are You Awake?" · stone = "Everybody Waves but the Stone". The stories are in IDEAS.md"""
import sys,os
os.environ.setdefault('THREADS','4')
import film,numpy as np
from kit8 import *
from kit8 import _h
from neighbours import *
W=int(sys.argv[2]) if len(sys.argv)>2 else 960;H=W*9//16;SPP=int(os.environ.get('SPP','3'));OUT=ROOT+'/out/look/'
def still(w,name,c,ex=1.):
    print(name,'eyes',seen(w,c));x=w.shot(c,W,H,SPP,lit=(600,338));cv2.imwrite(OUT+f'idea_{name}.jpg',grade(x,w.q['ex']*ex,grain=0.)[...,::-1],[1,94])
def hide():
    """he stands behind one thin stem and is sure nobody can see him. everybody has come out to look"""
    w=world('C','fresh',blocks=False);sx,sz=SEAT;gy=w.y(sx,sz);T=3.2;c=Cub();big=Cub(hairs=150000,seed=5);B=Small('B')
    eye=A([sx-.06,gy+.25,sz+1.42]);to=A([sx-.03,gy+.205,sz-.1])
    d=P_(squash=1.06,hands=[(-.088,.072,.055),(.088,.072,.055)],feet=_h(.038,0,.035),spike=.55,smile=-.35,gaze=(0,.02),lean=-.02);P=posed(d,A([sx,gy,sz]),0.)
    m=(P.out(P.body(EYE[0]))+P.out(P.body(EYE[1])))/2;l=eye-m;p=m+l*.12;g=w.y(p[0],p[2])
    stem=act5().stalk([(p[0]+.016,g-.01,p[2]),(p[0]-.004,g+.12,p[2]),(p[0]+.0045,p[1]+.02,p[2]),(p[0]-.022,p[1]+.17,p[2]+.01)],eye,size=.52,shine=.02)
    at=lambda x,z,up=0.:A([x,w.y(x,z)+up,z]);cu=fox(c,at(sx+.31,sz-.36,.050),-.10,size=1.2,only='head',nod=-.10,gaze=(-.75,-.05));mum=fox(big,A([sx-.22,w.y(.35,1.5)-.14,.92]),.16,size=3.7,awake=False,shine=0)
    bird=bow(B.take('dipper'),.12,at(sx-.34,sz-.05),.05,1.5);cush=w.things.cushion(at(sx+.47,sz+.16,-.004),.4,size=.9);snail=moved(B.take('snail'),at(sx+.46,sz+.16,.066),rot(2.6),2.8)
    show(w,T,P,things=[bird,cush,snail,stem],far=[cu,mum],key=.5,gaps=[((sx,sz-.1),0,.8),((sx-.5,1.4),.3,1.1)]);still(w,'hide',cam(eye,to+A([-.02,.012,0]),38.5,T,hand=0,lens=.0030,focus=np.linalg.norm(m-eye)),.76)
def awake():
    """the cub sleeps under everything he has brought her. he sits a hand away and waits"""
    w=world('A','low',blocks=False);c=w.cub;K=A([.67,.4055,.173]);T=4.4;B=Small('B');v,f=c.pose(K,.055,breath=.4);H_=K+HEAD
    at=lambda x,z,up=0.:A([x,float(w.probe(A([[x,.75,z]],float),(0,-1,0))[0,1])+up,z]);P=posed(alive({**SHY,'spike':.75,'smile':.7,'squash':.92,'feet':SIT['feet'],'lift':-.024},T,.3),A([.305,.435,.52]),.42,look=H_+A([0,.0,.1]));P.open=1.
    cap=w.things.cap(H_+A([.035,.050,-.040]),.3,R=rot(.3,-.30,-.22),size=.86);cush=w.things.cushion(A([.56,.425,.40]),.2,size=.80);fea=w.things.feather(A([.985,.545,.36]),0.,R=rot(-.4,-1.0,.12),size=1.25);sn=moved(B.take('snail'),H_+A([.030,.136,-.050]),rot(2.9),2.4)
    show(w,T,P,things=[(v,f),cap,cush,fea,sn],key=.6,more=[(H_+A([.05,.22,.62]),.12,A([1,.95,.85])*.030,0.)],gaps=[((.05,1.75),.0,.45),((.6,.5),.0,.8)]);import act4;pit.holes([act4.weed(.37,.60,.17),act4.weed(.36,.80,.06)]);w.commit();still(w,'awake',cam(A([.56,.66,1.62]),A([.515,.555,.25]),35,T,hand=0),1.12)
def stone():
    """he waves to the big round stone in the pond. it wears the hat he has brought it"""
    import act4
    a5=act5();w=world('B','moon',blocks=False);T=84.6;top=float(w.probe(A([[.62,.60,.55]],float),(0,-1,0))[0,1])
    eye=A([1.18,.60,3.05]);x=A([1.30,w.y(1.30,1.70),1.70]);S=A([.62,top,.55])
    d=P_(squash=1.08,lift=.02,hands=[(-.115,.075,.07),(.190,.265,.05)],feet=_h(.055,.006,.03),spike=.95,lean=-.04,tilt=-.10,smile=.8,gaze=(-.62,.02));P=posed(alive(d,T,.3),x,-.62);P.open=1.
    cap=w.things.cap(S+A([0,-.012,0]),.4,R=rot(.4,.05,.16),size=1.5);fea=w.things.feather(P.out(P.body((.05,.27,-.02))),0.,R=rot(.5,-1.2,-.2),size=.8)
    show(w,T,P,things=[cap,fea],far=[a5.mirror(),a5.glints(eye,(.60,1.42),.060,.085,T,14)],key=1.15,gaps=[((.7,.9),0.,1.7),((1.75,1.75),0.,1.1)]);pit.holes(act4.CLEAR);w.commit();still(w,'stone',cam(eye+A([0,.03,.12]),A([.95,.285,1.2]),41,T,hand=0),1.0)
def act5():import act5 as a;return a
if __name__=='__main__':
    for n in (sys.argv[1] if len(sys.argv)>1 else 'hide,awake,stone').split(','):globals()[n]()
