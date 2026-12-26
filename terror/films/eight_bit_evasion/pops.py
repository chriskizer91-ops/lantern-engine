"""does anything jump? goes through EVERY picture of the film without painting it and follows him, his friend and the camera.
   python3 pops.py [A|B|C | shot names]      a jump: something moves far in one picture, and hardly at all in the picture before and after"""
from film import *
import film as FM
LOG={}
def quiet(w):
    """nothing is painted: the stage swallows what it gets"""
    for n in('thing','loose','commit','crush','lamps','gaps'):setattr(w,n,lambda *a,**k:None)
def loud(w,keep):
    for n in('thing','loose','commit','crush','lamps'):w.__dict__.pop(n,None)
    w.gaps=keep
NO=(np.zeros((3,12),np.float32),A([[0,1,2]]).astype(np.uint32))
def scr(C,p):
    d=A(p,float)-C[:3];z=d@C[9:-4][:0].sum() if False else None;x,y,f=C[3:6],C[6:9],C[9:12];t=C[12];q=max(d@f,1e-3);return A([d@x/q/t/2+.5,.5-d@y/q/t/2*16/9])
def follow(S,st):
    s=st.shot(S);w=s.w;g=w.gaps;him0=type(w.him).pose;fr0=Friend.pose;O=[];type(w.him).pose=lambda q,P,**k:(LOG.__setitem__('P',P),NO)[1]
    def fp(q,x,z,yaw,floor=-.2,**k):LOG['fr']=(x,z,yaw,floor);return fr0(q,x,z,yaw,floor=floor,**k)
    Friend.pose=fp;quiet(w)
    try:
        for T in times(S,1):
            LOG.clear();C=np.asarray(s.draw(T),float);P=LOG.get('P');q=dict(T=T,cam=C[:3].copy(),aim=C[9:12].copy())
            if P is not None:
                e=[scr(C,P.out(P.body(E+A([0,0,.036])))) for E in EYE];m=(e[0]+e[1])/2;big=np.linalg.norm(e[0]-e[1])
                q.update(eyes=m,size=A([big]),body=A([P.yaw,P.lean,P.tilt])*.4,squash=A([P.squash]),handL=scr(C,P.out(P.body(P.hands[0])) if False else P.out(P.hands[0])),handR=scr(C,P.out(P.hands[1])),footL=scr(C,P.out(P.feet[0])),footR=scr(C,P.out(P.feet[1])),gaze=A(P.gaze,float)*.10,spike=A([P.spike])*.2)
            if 'fr' in LOG:x,z,y,f=LOG['fr'];q.update(friend=A([x,z]),floor=A([max(f,-.45)]))
            O.append(q)
    finally:type(w.him).pose=him0;Friend.pose=fr0;loud(w,g)
    return O
LIM=dict(cam=.05,aim=.04,eyes=.035,size=.02,body=.12,squash=.10,handL=.06,handR=.06,footL=.06,footR=.06,gaze=.12,spike=.12,friend=.10,floor=.06)
def jumps(O):
    R=[]
    for n,lim in LIM.items():
        for k in range(1,len(O)):
            if n not in O[k] or n not in O[k-1]:continue
            v=lambda i:np.linalg.norm(O[i][n]-O[i-1][n]) if 0<i<len(O) and n in O[i] and n in O[i-1] else 0.
            a=v(k);b=max(v(k-1),v(k+1))
            if a>lim and a>2.2*b+.25*lim:R.append((O[k]['T'],n,a,b))
    return R
if __name__=='__main__':
    q=sys.argv[1:];L=order([S for S in shots() if not q or S.name in q or S.wood in q]);st=Stages(blocks='wild1' in [S.name for S in L]);t0=time.time()
    for S in L:
        try:O=follow(S,st)
        except Exception as e:print(S.name,'could not be followed:',type(e).__name__,e,flush=True);continue
        for T,n,a,b in sorted(jumps(O),key=lambda r:r[0]):print(f'{S.name:10s} {T:7.2f}  {n:7s} moves {a:.3f} in one picture (before/after {b:.3f})',flush=True)
    print(len(L),'shots,',round(time.time()-t0),'s')
