"""small repairs on finished pictures, so that nothing has to be drawn again. fix(number, picture, other) gives the picture back; other(number) is a neighbour. numbers = film seconds x 24, pictures blue-green-red"""
from fly import *
class Repairs:
    def __init__(s,flow):s.fl=flow;s.S=flow.S;s.way=flow.way;s.H=None;s.X,s.Y=flow.X,flow.Y;s.mist=None
    def fix(s,i,g,other):
        if 1152<=i<=1158:g=s.surface(i,g,other)
        for n in s.NIGHT:
            if n-3<=i<=n+2:g=s.melt(i,g,other,n)
        if 1440<=i<=1468:g=s.stem(i,g)
        if 1740<=i<=1753:g=s.strand(i,g)
        if 2084<=i<=2230:g=s.dust(i,g)
        return g
    def surface(s,i,g,other):
        """leaving the creek: thicker spray over the one picture where water turns into wood"""
        if s.mist is None:
            m=(other(1154).astype(np.float32)+other(1155))/2;q=cv2.resize(m,(480,270),interpolation=cv2.INTER_AREA);n=cv2.GaussianBlur(np.random.default_rng(4).normal(size=(270,480)).astype(np.float32),(0,0),16);s.mist=cv2.resize(cv2.GaussianBlur(q,(0,0),34)*(1+.05*n/n.std())[...,None],(s.fl.W,s.fl.H),interpolation=cv2.INTER_CUBIC)
        k={1152:.10,1153:.34,1154:.78,1155:.78,1156:.50,1157:.25,1158:.08}[i];x=g.astype(np.float32);m=s.mist*(x.mean()/s.mist.mean());return np.clip(x*(1-k)+m*k+.5,0,255).astype(np.uint8)
    def calm(s,x):
        """even dark surfaces (night sky, the dark under water) showed faint steps: where nothing is, the steps are smoothed away. x: light numbers, not yet rounded"""
        b=cv2.GaussianBlur(x,(0,0),9);d=cv2.dilate(np.abs(cv2.GaussianBlur(x,(0,0),1.2)-b).max(2),np.ones((13,13),np.uint8));k=cv2.GaussianBlur(np.clip((5.-d)/2.,0,1),(0,0),6)[...,None];return x*(1-k)+b*k
    NIGHT=(2578,2677)      # the first picture behind the surface, at night
    def melt(s,i,g,other,n):
        """through the water at night: what glowed on the one side melts into the dark of the other side instead of vanishing in one picture"""
        k,q={-3:(.06,n),-2:(.18,n),-1:(.38,n),0:(.38,n-1),1:(.18,n-1),2:(.06,n-1)}[i-n];return np.clip(g*(1.-k)+other(q).astype(np.float32)*k+.5,0,255).astype(np.uint8)
    def stem(s,i,g):
        """the small toadstool behind the moth has a hole in its stem: the good half is mirrored over it. everything is measured on picture 1456 and follows the place in the wood"""
        W,H=s.fl.W,s.fl.H
        if s.H is None:
            c=cam(s.way,1456/24,near=.015);e,X,Y,Z=[A(c[k:k+3],float) for k in(0,3,6,9)];tw=float(c[12]);d=lambda x,y:(lambda v:v/np.linalg.norm(v))(Z+((x+.5)/W*2-1)*tw*X+(1-(y+.5)/H*2)*tw*H/W*Y);D_=A([d(x,y) for x in(172,180,188,196) for y in(1000,1020,1040,1060)]);z=np.median(s.S.w.probe(np.broadcast_to(e,D_.shape),D_)[:,6]*(D_@Z));q=[(80,900),(260,900),(260,1079),(80,1079)];s.H=(np.float32(q),A([e+d(x,y)*z/(d(x,y)@Z) for x,y in q]),z)
        r,P,_=s.H;c=cam(s.way,i/24,near=.015);e,X,Y,Z=[A(c[k:k+3],float) for k in(0,3,6,9)];tw=float(c[12]);v=P-e;zz=v@Z;M=cv2.getPerspectiveTransform(r,np.float32(np.stack([(v@X/zz/tw+1)*W/2,H/2-v@Y/zz/tw*W/2],1)));N=np.linalg.inv(M)
        w=N[2,0]*s.X+N[2,1]*s.Y+N[2,2];x=(N[0,0]*s.X+N[0,1]*s.Y+N[0,2])/w;y=(N[1,0]*s.X+N[1,1]*s.Y+N[1,2])/w;S_=lambda a,b,t:(lambda k:k*k*(3-2*k))(np.clip((t-a)/(b-a),0,1));at=lambda x_,y_:(np.float32((M[0,0]*x_+M[0,1]*y_+M[0,2])/(M[2,0]*x_+M[2,1]*y_+M[2,2])),np.float32((M[1,0]*x_+M[1,1]*y_+M[1,2])/(M[2,0]*x_+M[2,1]*y_+M[2,2])))
        lean=(y-1000)*s.LEAN;u=x-lean;f=g.astype(np.float32);o=f
        a=(S_(s.L-4,s.L+4,u)*(1-S_(s.R-5,s.R+5,u))*S_(s.TOP-4,s.TOP+5,y)*(1-S_(1108,1135,y)))[...,None];q=cv2.remap(f,*at(2*s.R-u+lean,y),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(.62+.38*S_(s.L,s.R,u))[...,None]
        d=np.hypot((x-144)/21,(y-945)/21);b=(1-S_(.80,1.10,d))[...,None];yy,xx=np.nonzero(d<1.6);p=f
        if len(yy):
            a0,a1,b0,b1=yy.min(),yy.max()+1,xx.min(),xx.max()+1;p=f.copy();p[a0:a1,b0:b1]=cv2.GaussianBlur(cv2.inpaint(g[a0:a1,b0:b1].copy(),(d[a0:a1,b0:b1]<1.).astype(np.uint8),9,cv2.INPAINT_TELEA),(0,0),1.6)
        m=s.fl.moth(i/24);k=1-np.clip(m[1]*1.5,0,1) if m else 1.
        return np.clip(o*(1-(a+b-a*b)*k)+(q*a+p*b*(1-a))*k+.5,0,255).astype(np.uint8)
    L,R,TOP,LEAN=119,178,988,.10
    TIP={1740:(701,672),1741:(665,670),1742:(632,662),1743:(597,662),1744:(561,662),1745:(523,664),1746:(479,664),1747:(427,666),1748:(377,674),1749:(321,680),1750:(261,684),1751:(195,698),1752:(127,708),1753:(51,720)}
    def strand(s,i,g):
        """the glowing strand on the great tree ended like a sawn-off tube: now it runs out to a point"""
        tx,ty=s.TIP[i];O=46;L=int(60+4.2*(i-1740));f=g.astype(np.float32);v=(f[...,0]*.6+f[...,2]*.4)-f[...,1];o=f.copy();x0,x1=max(tx-70,0),min(tx+75,s.fl.W);row=np.arange(x0,x1);cx=None;rows=[]
        last=None
        for y in range(ty+L,ty-O-1,-1):      # from below upwards, as long as it is there
            m=cv2.GaussianBlur(v[y:y+1,x0:x1],(7,1),0)[0];m=m-np.median(m)
            if last is not None:m=m*(np.abs(row-last)<34)
            ok=np.nonzero(m>s.VI)[0]
            if len(ok)<4:break
            last=np.average(row[ok],weights=m[ok]);rows.append((last,ok[0]+x0,ok[-1]+x0))
        if len(rows)<20:return g
        rows=rows[::-1];rows=[rows[0]]*9+rows;O=len(rows)-L-1;first=0
        for k,r in enumerate(rows):
            if not r or k<first:continue
            y=ty-O+k;c,a,b=r;t=min(max(k-9,0)/L,1.);half=(b-a)/2*(t**.75)*1.05;l,h=max(a-9,0),min(b+9,s.fl.W-1);xs=np.arange(l,h+1);q=((xs-l)/max(h-l,1))[:,None];fill=f[y,max(l-3,0):l+3].mean(0)*(1-q)+f[y,h-3:h+4].mean(0)*q;j=np.clip((half-np.abs(xs-c))/3+.5,0,1)[:,None]*min(1,t*4);j=j+(1-j)*float(ss(.80,1.,t));o[y,l:h+1]=f[y,l:h+1]*j+fill*(1-j)
        y0=ty-O+first;q=o[y0-10:y0+L,x0:x1];z=f[y0-10:y0+L,x0:x1];ch=np.clip(np.abs(q-z).max(2)/12,0,1)[...,None];ch=cv2.GaussianBlur(ch,(0,0),1.5)[...,None];o[y0-10:y0+L,x0:x1]=q*(1-ch)+cv2.GaussianBlur(q,(0,0),1.3)*ch;return np.clip(o+.5,0,255).astype(np.uint8)
    VI=20.
    HAZE=np.float32([15.,24.,20.])      # what the dust adds to the bark, blue green red
    def dust(s,i,g):
        """seen from farther away the gold dust turned into a weave like gauze: it becomes soft haze, all edges stay"""
        T=i/24;k=float(ss(2084/24,2100/24,T)*(1-ss(2190/24,2230/24,T)))
        if k<.01:return g
        c=cam(s.way,T,near=.015);s.S.linear_light=None;P=[q for q in s.S.specks(T,c) if q[2]=='spore']
        if not P:return g
        W,H=s.fl.W,s.fl.H;e,X,Y,Z=[A(c[j:j+3],float) for j in(0,3,6,9)];tw=float(c[12]);d=P[0][0]-e;z=np.maximum(d@Z,.02);x=((d@X/z/tw+1)*W/8).astype(int);y=((H/2-d@Y/z/tw*W/2)/4).astype(int);ok=(d@Z>.02)&(x>=0)&(x<W//4)&(y>=0)&(y<H//4);m=np.bincount(y[ok]*(W//4)+x[ok],weights=P[0][1][ok],minlength=(W//4)*(H//4)).reshape(H//4,W//4).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),5);m=np.clip(m/max(np.percentile(m[m>m.max()*.05],50),1e-9)*1.6,0,1);m=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*k
        y0,y1=[f(np.nonzero(m[...,0].max(1)>.01)[0]) for f in(np.min,np.max)];q=g[y0:y1+1].astype(np.float32);b=cv2.bilateralFilter(cv2.bilateralFilter(q,11,26,3.2),11,18,3.);b=b*.80+q*.20;thin=float(ss(2094/24,2132/24,T))*.80;b=np.maximum(b-np.clip(m[y0:y1+1]*1.5-.5,0,1)*s.HAZE*thin,b*.7);o=g.copy();o[y0:y1+1]=np.clip(q*(1-m[y0:y1+1])+b*m[y0:y1+1]+.5,0,255);return o
