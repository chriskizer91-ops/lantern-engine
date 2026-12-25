import numpy as np,math,pickle,zlib,json,cv2
from scipy.ndimage import map_coordinates
TAU=math.pi*2
src=open('cloak.py').read();i=src.index('S=lambda a');j=src.index('def capsule(')
def getpose(clip):
    T=24 if clip=='walk' else 72;g=dict(np=np,math=math,TAU=TAU,clip=clip,T=T);exec(src[i:j],g);return g['pose'],T
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
class M:
    def __init__(s):s.V=[];s.F=[];s.C=[];s.m=[];s.n=0
    def add(s,V,F,col,mat=1,ao=1.):
        V=np.asarray(V,float);F=np.asarray(F)
        if F.shape[1]==4:F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
        s.V.append(V);s.F.append(F+s.n);c=np.empty((len(V),3));c[:]=col;s.C.append(np.clip(c*np.asarray(ao).reshape(-1,1) if np.ndim(ao) else c*ao,0,1));s.m.append(np.full(len(V),mat));s.n+=len(V)
def gridF(a,b,wrap=False,flip=False):
    q=[]
    for i in range(a if wrap else a-1):
        for j in range(b-1):i2=(i+1)%a;f=[i*b+j,i2*b+j,i2*b+j+1,i*b+j+1];q.append(f[::-1] if flip else f)
    return np.array(q)
def limb(P,R,n=10,sq=1.,ref=(1,0,0),k=5):
    P=np.asarray(P,float);R=np.asarray(R,float);N=len(P);t=np.linspace(0,N-1,(N-1)*k+1);Q=np.stack([np.interp(t,range(N),P[:,c]) for c in range(3)],1);r=np.interp(t,range(N),R)
    for _ in range(2):Q[1:-1]=Q[1:-1]*.5+(Q[:-2]+Q[2:])*.25
    T_=np.gradient(Q,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9;u=np.cross(T_,ref);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;v=np.cross(T_,u);a=np.arange(n)/n*TAU
    V=Q[None]+(np.cos(a)[:,None,None]*u[None]*sq+np.sin(a)[:,None,None]*v[None])*r[None,:,None]
    V=V.reshape(-1,3);F=gridF(n,len(Q),True);c0=len(V);V=np.concatenate([V,Q[:1],Q[-1:]]);L=len(Q);cap=[[i*L,((i+1)%n)*L,c0,c0] for i in range(n)]+[[((i+1)%n)*L+L-1,i*L+L-1,c0+1,c0+1] for i in range(n)]
    return V,np.concatenate([F,np.array(cap)])
def ball(c,r,n=12,m=8,f=None):
    a=np.arange(n)/n*TAU;b=np.linspace(0,math.pi,m);A,Bb=np.meshgrid(a,b,indexing='ij');q=np.stack([np.sin(Bb)*np.cos(A),np.sin(Bb)*np.sin(A),np.cos(Bb)],-1).reshape(-1,3)
    if f is not None:q=f(q)
    return q*np.asarray(r)+np.asarray(c),gridF(n,m,True)
def bx(c,s,R=np.eye(3)):
    V=[];F=[]
    for ax in range(3):
        for sg in(-1,1):
            u=np.zeros(3);u[ax]=sg;v=np.zeros(3);v[(ax+1)%3]=1;w=np.cross(u,v);k=len(V)
            for p,q in((-1,-1),(1,-1),(1,1),(-1,1)):V.append((u+v*p+w*q)*np.asarray(s)/2)
            F.append([k,k+1,k+2,k+3])
    return np.array(V)@R.T+np.asarray(c),np.array(F)
RED=(.50,.022,.018);LIN=(.23,.012,.012);LEA=(.085,.045,.026);TUN=(.085,.095,.125);FUR=(.62,.57,.50);WOOD=(.17,.095,.05);IRON=(.045,.042,.042);SKIN=(.62,.37,.26);KNIT=(.66,.58,.45);HAIR=(.10,.05,.028)
def lantern(m,top,ang,mat,s=1.):
    ca,sa=math.cos(ang),math.sin(ang);R=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);at=lambda x,y,z:np.asarray(top)+R@(np.array([x,y,z])*s)
    m.add(*limb([at(-.045,0,-.075),at(-.030,0,-.02),at(0,0,0),at(.030,0,-.02),at(.045,0,-.075)],[.0045]*5,5,k=2,ref=(0,1,0)),IRON,mat)
    q=np.array([[-.066,-.066,-.10],[.066,-.066,-.10],[.066,.066,-.10],[-.066,.066,-.10],[0,0,-.062]])*s;V=[];F=[]
    for k in range(4):b=len(V);V+=[q[k],q[(k+1)%4],q[4]];F.append([b,b+1,b+2,b+2])
    m.add(np.array(V)@R.T+top,np.array(F),IRON,mat)
    m.add(*bx(at(0,0,-.105),np.array([.128,.128,.012])*s,R),IRON,mat);m.add(*bx(at(0,0,-.262),np.array([.128,.128,.022])*s,R),IRON,mat);m.add(*bx(at(0,0,-.182),np.array([.098,.098,.142])*s,R),(1.,.56,.17),mat+.5)
    for x in(-1,1):
        for y in(-1,1):m.add(*bx(at(x*.053,y*.053,-.182),np.array([.012,.012,.15])*s,R),IRON,mat)
    return at(0,0,-.18)
def frame(clip,f,pose,T):
    P=pose(f);m=M();r=P['root'];ln=P['lean'];w=1 if clip=='walk' else 0;ph=f/24*TAU
    for h,kn,an,pitch in P['legs']:
        m.add(*limb([h,h*.45+kn*.55+[0,.012,0],kn,kn*.45+an*.55,an],[.085,.078,.062,.060,.052],10,k=2),TUN,1,.7)
        c,s=math.cos(pitch),math.sin(pitch);d=np.array([0,c,s]);u=np.array([0,-s,c]);top=kn*.42+an*.58
        m.add(*limb([top,an*.8+top*.2,an-u*.015],[.074,.066,.064],10,k=2),LEA,1);m.add(*limb([an-u*.02-d*.055,an-u*.030+d*.05,an-u*.040+d*.145,an-u*.045+d*.185],[.052,.056,.050,.028],10,k=2),LEA,1);m.add(*limb([top+u*.018,top-u*.022],[.086,.084],12,k=2),FUR,1)
    b=np.array([r[0],0,r[2]]);sk=S_=math.sin
    zz=np.linspace(0,1,15);a=np.arange(20)/20*TAU;A,Z=np.meshgrid(a,zz,indexing='ij');rr=np.interp(Z,[0,.35,.52,.75,.93,1.],[.235,.185,.150,.168,.125,.06])*(1+.05*np.sin(A*7)*(1-Z)**1.5);yy=ln*ss(.3,1,Z);swing=w*np.sin(ph)*np.cos(A)*.05*(1-ss(0,.5,Z))
    m.add(np.stack([b[0]+np.cos(A)*rr*1.04,yy+np.sin(A)*rr*.80+swing,b[2]+.52+Z*.80],-1).reshape(-1,3),gridF(20,15,True),TUN,1);m.add(*limb([b+[-.01,ln*.3,.93],b+[.01,ln*.3,.968]],[.166,.164],18,.82,(0,1,0),2),LEA,1);m.add(*bx(b+[0,ln*.3+.137,.95],(.05,.012,.045)),(.62,.42,.14),1)
    for i,(sh,el,ha) in enumerate(P['arms']):
        ha=np.array(ha);m.add(*limb([sh,el,ha*.85+el*.15],[.066,.054,.046],9,k=3),TUN,1);m.add(*limb([ha*.70+el*.30,ha*.80+el*.20],[.056,.057],10,k=2),FUR,1)
        d=(ha-el)/np.linalg.norm(ha-el);m.add(*ball(ha+d*.01,(.044,.050,.047),10,7),LEA,1);m.add(*limb([ha-[0,0,-.02],ha+[(-.035 if i==0 else .035),.018,.035]],[.02,.015],6,k=2),LEA,1)
    hd=P['head'].copy();nd=P['nod'];cn,sn=math.cos(nd),math.sin(nd);RH=np.array([[1,0,0],[0,cn,sn],[0,-sn,cn]]);H=lambda V:np.asarray(V)@RH.T+hd
    def face(q):q=q.copy();q[:,0]*=1-.16*ss(.0,-1,q[:,2]);return q
    V,F=ball((0,.012,0),(.082,.092,.108),16,12,face);m.add(H(V),F,SKIN,1);V,F=ball((0,.104,-.012),(.0135,.018,.020),8,6);m.add(H(V),F,(.70,.36,.25),1)
    for x in(-1,1):
        V,F=ball((x*.031,.0935,.016),(.0085,.006,.0105),8,6);m.add(H(V),F,(.03,.02,.018),1);V,F=limb([(x*.017,.099,.040),(x*.034,.099,.045),(x*.050,.090,.038)],[.004,.0055,.003],5,k=2);m.add(H(V),F,HAIR,1);V,F=ball((x*.047,.075,-.022),(.022,.016,.016),8,6);m.add(H(V),F,(.74,.34,.26),1)
    for k,x in enumerate(np.linspace(-1,1,7)):V,F=limb([(x*.045,.050,.112),(x*.072,.096,.085),(x*.088,.082,.030),(x*.090,.070,-.035-.02*abs(x))],[.020,.022,.018,.006],7,k=3);m.add(H(V),F,HAIR,1)
    for zc,rad,tk in((-.112,.098,.034),(-.150,.118,.036)):
        a=np.arange(22)/22*TAU;V=[];n=8
        for t in a:
            for p in np.arange(n)/n*TAU:R_=rad+math.cos(p)*tk*1.0;V.append((math.sin(t)*R_*.98,math.cos(t)*R_*.94+.012,zc+math.sin(p)*tk*.85+.012*math.sin(t*2+zc*40)))
        q=[[i*n+j,((i+1)%22)*n+j,((i+1)%22)*n+(j+1)%n,i*n+(j+1)%n] for i in range(22) for j in range(n)];m.add(np.array(V)*[1,1,1]+hd*[1,1,1],np.array(q),KNIT,1)
    # the hood: a deep cowl that falls to a soft point behind
    nu,nv=33,18;u=np.linspace(-1,1,nu);v=np.linspace(0,1,nv);U,Vv=np.meshgrid(u,v,indexing='ij');ang=U*math.radians(142);W=np.interp(Vv,[0,.12,.45,.75,1.],[.118,.136,.142,.098,.012]);Hh=np.interp(Vv,[0,.12,.45,.75,1.],[.158,.176,.172,.118,.014]);yb=np.interp(Vv,[0,.12,.45,.75,1.],[.150,.128,.0,-.125,-.232]);cz=np.interp(Vv,[0,.45,.75,1.],[.0,.0,-.012,-.085])
    lag=w*.012*np.sin(ph*2-1.2);wr=.007*np.sin(U*11+Vv*9)+.006*np.sin(Vv*17-U*5);X=np.sin(ang)*(W+wr);Zz=np.cos(ang)*(Hh+wr)+cz-lag*Vv**2*3;Yy=yb+.034*np.cos(ang)*(1-Vv)**2-.012*np.abs(U)**3*(1-Vv);low=ss(.72,1,np.abs(U));X*=1-.18*low;Zz-=.02*low
    m.add(H(np.stack([X,Yy,Zz],-1).reshape(-1,3)),gridF(nu,nv),RED,0);rim=np.stack([X[:,0],Yy[:,0],Zz[:,0]],1);m.add(*limb(H(rim),[.0125]*nu,6,k=1,ref=(0,1,0)),(.44,.02,.016),0)
    # the short shoulder cape
    na,nz=49,12;t=np.linspace(math.radians(20),TAU-math.radians(20),na);z=np.linspace(0,1,nz);A,Z=np.meshgrid(t,z,indexing='ij');rr=np.interp(Z,[0,.25,.6,1.],[.112,.190,.262,.300]);fo=np.sin(A*13)*.6+np.sin(A*8+1)*.5;rr=rr*(1+fo*.045*ss(.3,1,Z));zd=1.375-np.interp(Z,[0,.25,.6,1.],[0,.045,.155,.275])+.05*np.cos(A)*Z*0;bk=ss(.2,1,-np.cos(A));zd-=.05*bk*Z**2;sw=w*.014*np.sin(ph*2-1.6)*Z**2
    m.add(np.stack([b[0]+np.sin(A)*rr*1.03,ln*.95-.008+np.cos(A)*rr*(.80+.08*Z)-sw,b[2]+zd+sw*.6],-1).reshape(-1,3),gridF(na,nz),RED,0);m.add(*ball(b+[0,ln+.150,1.300],(.021,.012,.021),10,6),(.85,.58,.18),1)
    # crook with its lantern / the villagers' hand lantern
    rh=P['hands'][0];tl=.05*w*math.sin(ph+.6);sx=lambda z:rh+np.array([.018,.030-(z-rh[2])*tl*0+(z-rh[2])*.045,z-rh[2]])
    pts=[sx(z) for z in(.07,.6,1.05,1.45,1.70)];p0=pts[-1];hk=[p0+np.array([0,.155-math.cos(t)*.155,math.sin(t)*.150]) for t in np.linspace(.35,math.pi*1.22,9)];m.add(*limb(pts+hk,[.017,.0165,.0165,.0165,.0165]+[.0165]*5+[.014,.012,.011,.009],8,k=3),WOOD,3)
    sg=(.16*w*math.sin(ph*2+2.4)+(.03*math.sin(f/72*TAU*2) if not w else 0));L1=lantern(m,hk[-3]+[0,.0,-.012],sg,3,1.12);L2=lantern(m,rh+[0,.012,-.045],sg*1.2,4,1.12);return m,L1,L2
if __name__=='__main__':
    OUT=[];lan=[];meta={}
    for clip,step in(('walk',1),('idle',4)):
        pose,T=getpose(clip);d=pickle.load(open(f'cloak_{clip}.pkl','rb'));na,nz=72,36;gi=np.linspace(0,d['NA']-1,na);gj=np.linspace(0,1,nz)**.92*(d['NZ']-1);GI,GJ=np.meshgrid(gi,gj,indexing='ij');fr=[]
        for f in range(0,T,step):
            G=d['A'][f].reshape(d['NA'],d['NZ'],3);C=np.stack([map_coordinates(G[...,c],[GI,GJ],order=3,mode='nearest') for c in range(3)],-1).reshape(-1,3);PP=pose(f);rt=PP['root'];zz=(C[:,2]-rt[2]-.52)/.80;rr=np.interp(zz,[-.3,0,.35,.52,.75,.93,1.],[.250,.250,.205,.180,.185,.14,.10]);yy=PP['lean']*ss(.3,1,zz);dx=C[:,0]-rt[0];dy=C[:,1]-yy;rho=np.sqrt((dx/(rr*1.04))**2+(dy/(rr*.80))**2)+1e-6;k=np.where((zz>-.45)&(rho<1.02),1.02/rho,1.);k=1+(np.minimum(k,1.6)-1)*ss(-.45,-.1,zz);C[:,0]=rt[0]+dx*k;C[:,1]=yy+dy*k;m,l1,l2=frame(clip,f,pose,T);mm=M();mm.add(C,gridF(na,nz),RED,0)
            V=np.concatenate([C]+m.V);fr.append(V);lan.append([*l1,*l2]);F=np.concatenate([mm.F[0]]+[q+len(C) for q in m.F]);col=np.concatenate([mm.C[0]]+m.C);mat=np.concatenate([mm.m[0]]+m.m)
        meta[clip]=[len(OUT),len(fr)];OUT+=fr
    P=np.stack(OUT);print('verts',P.shape,'tris',len(F),'mats',np.unique(mat),P.min((0,1)).round(2),P.max((0,1)).round(2))
    Q=np.round(P/2.4*32767).astype(np.int16);dl=Q.copy();dl[1:]-=Q[:-1];raw=dl.transpose(0,2,1).astype('<i2').tobytes();a=np.frombuffer(raw,np.uint8).reshape(-1,2);pk=a[:,0].tobytes()+a[:,1].tobytes()
    keep=~((F[:,0]==F[:,1])|(F[:,1]==F[:,2])|(F[:,0]==F[:,2]));F=F[keep]
    blob=pk+F.astype('<u2').tobytes()+np.round(np.sqrt(col)*255).astype(np.uint8).tobytes()+np.round(mat*2).astype(np.uint8).tobytes();z=zlib.compress(blob,9);open('walker.bin','wb').write(z);json.dump(dict(nv=P.shape[1],nf=len(P),nt=len(F),clips=meta,lan=np.round(np.array(lan),3).tolist()),open('walker.json','w'));print('bytes',len(blob),len(z))
    from quick import view
    vis=lambda ms:np.isin(mat[F[:,0]],ms);cc=(np.sqrt(col)*255)[:,::-1]
    def pic(k,az,ms,W=330,H=470,sc=225,cy=.86):
        s=vis(ms);im=view([(P[k],F[s],(0,0,0))],az,8,W,H,sc,cy);return im
    import quick
    def pic(k,az,ms,W=330,H=470,sc=225,cy=.86):
        s=vis(ms);G=[]
        fc=cc[F[s][:,0]];uq,iv=np.unique(fc.round(),axis=0,return_inverse=True)
        for q in range(len(uq)):G.append((P[k],F[s][iv.reshape(-1)==q],tuple(uq[q])))
        return view(G,az,8,W,H,sc,cy)
    A=[0,1,1.5,3,3.5];B=[0,1,1.5,4,4.5]
    cv2.imwrite('shots/walker.jpg',np.vstack([np.hstack([pic(k,az,ms) for k,az,ms in((0,0,A),(6,60,A),(12,120,A),(18,180,A),(3,215,A))]),np.hstack([pic(24,180,A),pic(26,150,B),pic(2,90,B),pic(8,200,A,330,470,900,1.42),pic(8,140,B,330,470,900,1.42)])]),[1,93])
