"""python3 boards.py          are all words inside the picture, and how high are the letters (of 720)?   opens no place, takes a second
   python3 boards.py fit N x y [px]   finds a place for board N so that it stands round (x,y) of the picture (0..1, y down) at its facing second, stays inside and keeps its letters 34 to 62 high"""
from fly import *;import itertools
W_=way()
def corners(word,T,W=1280,H=720):
    a,b,text,at,h,facing,*more=word;e,d,f,u,r,v=W_.at(T);c=cam(W_,T);e,X,Y,Z=[A(c[i:i+3],float) for i in(0,3,6,9)];tw=float(c[12]);m=stage._mask(text);mh,mw=m.shape;ys,xs=np.where(m>60);sc=h/72.;q=PLACE(at,facing+(T-facing)*(more[0] if more else 0.));P=[q[0]+q[1]*(x-mw/2)*sc-q[2]*(y-mh/2)*sc for x,y in((xs.min(),ys.min()),(xs.max(),ys.min()),(xs.max(),ys.max()),(xs.min(),ys.max()))];o=[]
    for p_ in P:z=(p_-e)@Z;o.append(((p_-e)@X/max(z,1e-3)/tw*.5+.5,.5-(p_-e)@Y/max(z,1e-3)/tw*.5*W/H) if z>.02 else (9,9))
    o=A(o);l=(np.linalg.norm((o[3]-o[0])*[W,H])+np.linalg.norm((o[2]-o[1])*[W,H]))/2*72/(ys.max()-ys.min());tilt=math.degrees(math.atan2((o[1]-o[0])[1]*H,(o[1]-o[0])[0]*W));return o,l,tilt
def judge(w,n=13):
    a,b=w[0]+.25,w[1]-.25;L=[corners(w,t) for t in np.linspace(a,b,n)];O=A([l[0] for l in L]);return O[...,0].min(),O[...,0].max(),O[...,1].min(),O[...,1].max(),min(l[1] for l in L),max(l[1] for l in L),max(abs(l[2]) for l in L)
if __name__=='__main__':
    if len(sys.argv)<2:
        for i,w in enumerate(stage.WORDS):
            x0,x1,y0,y1,l0,l1,ti=judge(w);n=len(w[2].split());need=n*.3+1;print(i,f"{w[0]:.1f}-{w[1]:.1f} {w[2].split(chr(10))[0][:26]:27} across {x0:.2f}..{x1:.2f} down {y0:.2f}..{y1:.2f} letters {l0:.0f}..{l1:.0f} tilt {ti:.0f}  time {w[1]-w[0]-.5:.1f} s for {n} words (needs {need:.1f})",'' if x0>.03 and x1<.97 and y0>.03 and y1<.97 and l0>=33 else '  <-- LOOK')
    else:
        i=int(sys.argv[2]);X0,Y0=float(sys.argv[3]),float(sys.argv[4]);px=float(sys.argv[5]) if len(sys.argv)>5 else 46;w=stage.WORDS[i];best=None;e,d,f,u,r,v=W_.at(w[5]);tw=math.tan(math.radians(f)/2)
        fol=[float(sys.argv[6])] if len(sys.argv)>6 else (0.,.25,.45,.6,.75,.85)
        for fo in fol:
          for D_ in np.geomspace(.22,3.4,16):
            for fx,fy in itertools.product((X0-.05,X0,X0+.05),(Y0-.05,Y0,Y0+.05)):
                for p_ in(px*.88,px):
                    h=p_/1280*2*tw*D_;at=('see',round((fx*2-1)*tw*D_,3),round((1-fy*2)*tw*D_*9/16,3),round(D_,3));q=judge((*w[:3],at,h,w[5],fo),6);s=max(0,.045-q[0])+max(0,q[1]-.955)+max(0,.05-q[2])+max(0,q[3]-.95)+max(0,35-q[4])/60+max(0,q[5]-62)/90+q[6]/300+abs(fx-X0)*.2+abs(fy-Y0)*.2+fo*.035
                    if best is None or s<best[0]:best=(s,at,round(h,5),fo,[round(float(v),2) for v in q])
        print(i,best)
