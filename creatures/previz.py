"""cheap look at a movement: threads only, no light, no water"""
import sys;import os;_h=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_h+'/../engine',_h]
from whale_motion import *;from deep import *
def sketch(A,cam,W,H,bone=True,wake=None):
    out=np.zeros((H,W,3),np.float32);aux=np.zeros((H,W,7),np.float32);aux[...,6]=1e4;T=[]
    for i,(X,N,k,al) in enumerate(A.L):T.append(lines(X,shade(X,N,cam,seed=i,far=.05)*dict(body=1.2,wing=1.5,fluke=1.6)[k],.006))
    if bone:
        C=A.c.C[None,:380:6];T.append(lines(C,np.ones(C.shape)*np.array([1.,.6,.2])*2,.02));
        for cv,g in A.J['arm']:T.append(lines(cv.C[None],np.ones((1,)+cv.C.shape)*np.array([1.,.6,.2]),.015))
        for a,b,w in strings(A.J):T.append(np.array([[*a,*b,1.,.6,.2,1.,.6,.2,.006,0,0,0]],np.float32))
    if wake is not None:T.append(wake)
    T=f32(np.concatenate(T));D.deep_threads(p(cam),W,H,len(T),p(T),p(f32((.02,.02,.02))),p(aux),p(out),ct.c_float(.6));return grade(out,1.2,bl=.08,vig=0,grain=0)
def stretch(A):
    """do the bones keep their distance? largest change of the gap between neighbours, in mm"""
    v=np.array([q[0] for q in A.J['v']]);return np.linalg.norm(np.diff(v,axis=0),axis=1)
if __name__=='__main__':
    path=Path([(-60,0,0),(60,0,0)]);A=None;I=[];G=[];bar=3.38
    for f in range(12):
        t=f/12*bar;P=swim(path,20+3.0*t,TAU*t/bar,t=t,breath=breath_of(t,6.7))
        if A is None:A=Alive(P,n=90,m=170,wm=40,fm=30)
        A.move(P);c=np.array([20+3.0*t-4.5-40-20,0,0.]);cam=look(c+[0,22,1.5],c,50);I.append(sketch(A,cam,560,315));G.append(stretch(A))
    G=np.array(G);print('bones: biggest change in any gap through a stroke',round(float((G.max(0)-G.min(0)).max()*1000),1),'mm')
    save(_h+'/../out/swim.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,12,3)]))
