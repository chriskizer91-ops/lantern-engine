"""the lenses of the eye, drawn one by one, so that each can first be a loose round light in the dark and then find its place in the comb.
   every light keeps one place, one size, one colour of its own at every moment; at the end they are the very lenses of the moth's eye as Blender draws them"""
from warp import *;ZO=W/960                                                                                   # everything counted in pixels was tried at 960 across
from scipy.spatial import cKDTree
def _facets():
    z=np.load(HERE+'/data/moth/parts/eye.npz');r=z['rnd'];b=np.r_[0,np.flatnonzero((np.diff(r)!=0)|(np.abs(np.diff(z['ax'],axis=0)).sum(1)>1e-6))+1];e=np.r_[b[1:],len(r)];rr=z['rr'];c=np.array([z['v'][i:j][rr[i:j]<=rr[i:j].min()+1e-6].mean(0) for i,j in zip(b,e)]);ax=z['ax'][b]
    YAW,ROLL=math.radians(43.),math.radians(18.);F0=np.array([math.cos(YAW),-math.sin(YAW),0]);L0=np.array([-math.sin(YAW),-math.cos(YAW),0]);c_,s_=math.cos(ROLL),math.sin(ROLL);MR=np.array([[c_,0,-s_],[0,1,0],[s_,0,c_]])@np.stack([F0,L0,[0,0,1.]],1)
    return c@MR.T+E,ax@MR.T,r[b]                                                                                       # the eye's own middle is EYE in moth axes, and EYE sits at E
C3,AX3,RN=_facets()
def project(P,c,w=W,h=H):R=frame_of(c);q=(P-c['eye'])@R.T;f=w/2/math.tan(math.radians(c['fov'])/2);return np.stack([w/2+q[:,0]/q[:,2]*f,h/2-q[:,1]/q[:,2]*f],1),q[:,2]
def comb(c,pad=60*ZO):
    """lenses in view: index, place in the picture, the vectors to their eight neighbours"""
    x,z=project(C3,c);out=np.einsum('ij,ij->i',AX3,c['eye']-C3);k=np.where((out>0)&(x[:,0]>-pad)&(x[:,0]<W+pad)&(x[:,1]>-pad)&(x[:,1]<H+pad))[0];d,j=NB
    return k,x[k],x[j[k,1:]]-x[k][:,None]
NB=cKDTree(C3).query(C3,k=9)
@njit(cache=True)
def paintlights(I,x,dv,col,m,rad,edge,prof,own,tex):
    """lights: x place, dv to the neighbours, col, m 0 = soft disc as an open lens draws it … 1 = lens of the comb, rad of the disc in pixels, edge softness.
       own: what makes each disc its own: 0 how much of all this, 1 bright rim, 2 3 lit from one side, 4 5 the barrel of the lens cuts it, 6 7 8 a second point of light close by (place, strength). tex: dust and faint rings of the lens opening, the same in every disc"""
    h,w=I.shape[:2];np_=len(prof)-1;nt=tex.shape[0]
    g3=np.zeros(3);fringe=np.array([-.014,0.,.020])
    for i in range(len(x)):
        big=0.
        for k in range(8):big=max(big,math.hypot(dv[i,k,0],dv[i,k,1]))
        k0=own[i,0];wide=1+edge[i]+k0*(.03+own[i,8]*math.hypot(own[i,6],own[i,7]));r=max(rad[i]*wide+1.5,big*.62+1.5) if m[i]>0 else rad[i]*wide+1.5;X=x[i,0]-.5;Y=x[i,1]-.5
        for v in range(max(0,int(Y-r)),min(h,int(Y+r)+2)):
            for u in range(max(0,int(X-r)),min(w,int(X+r)+2)):
                dx=u-X;dy=v-Y;R=max(rad[i],.5);q=math.sqrt(dx*dx+dy*dy)/R;g=0.;g3[:]=0.
                if m[i]<1:
                    e2=2*edge[i]
                    if k0<=.001:t=min(max((1+edge[i]-q)/e2,0.),1.);g3[:]=t*t*(3-2*t)*(.80+.20*min(q,1.)**3)
                    else:
                        for tw in range(2):
                            ws=own[i,8]*k0 if tw else 1.;
                            if ws<=.01:continue
                            a=dx/R-(own[i,6] if tw else 0.);b=dy/R-(own[i,7] if tw else 0.);q=math.sqrt(a*a+b*b);qa=q*(1+k0*.012*math.cos(7*math.atan2(b,a)+.6))
                            if qa>1.1+edge[i]:continue
                            cu=min(max((1.12-math.hypot(a+own[i,4]*k0,b+own[i,5]*k0))/e2+.5,0.),1.);cu=cu*cu*(3-2*cu)
                            if cu<=0:continue
                            ta=min(max((a+1.05)/2.1*(nt-1),0.),nt-1.001);tb=min(max((b+1.05)/2.1*(nt-1),0.),nt-1.001);ia=int(ta);ib=int(tb);fa=ta-ia;fb=tb-ib;tx=(tex[ib,ia]*(1-fa)+tex[ib,ia+1]*fa)*(1-fb)+(tex[ib+1,ia]*(1-fa)+tex[ib+1,ia+1]*fa)*fb
                            body=.80+.20*min(q,1.)**3+k0*(tx+own[i,1]*(math.exp(-((q-.93)/.075)**2)-.22)+.55*(own[i,2]*a+own[i,3]*b));body=max(body,.12)*cu*ws/(1+.6*own[i,8]*k0)
                            for k in range(3):t=min(max((1+edge[i]-qa*(1+k0*fringe[k]))/e2,0.),1.);g3[k]+=t*t*(3-2*t)*body
                if m[i]>0:
                    s=0.
                    for k in range(8):s=max(s,2*(dx*dv[i,k,0]+dy*dv[i,k,1])/(dv[i,k,0]**2+dv[i,k,1]**2))
                    a=s*np_*.8;j=int(a);p=0.
                    if j<np_:p=prof[j]*(1-(a-j))+prof[j+1]*(a-j)
                    for k in range(3):g3[k]=g3[k]*(1-m[i])+p*m[i]
                for k in range(3):I[v,u,k]+=col[i,k]*g3[k]
def measure():
    """colour of every lens and the shade across a lens, taken from the key pictures themselves"""
    f=K_+'honey.npz'
    if os.path.exists(f):z=np.load(f);return z['col'],z['prof'],z['have']
    col=np.zeros((len(C3),3));have=np.zeros(len(C3),bool);P=[]
    for h_ in KEYS[0][::-1][:5]:
        I,_,X=key('K',0,h_);n,m=X.shape;c=camh(0,h_);k,x,dv=comb(c,0);s=m/W;x=x*s;dv=dv*s;ok=(x[:,0]>3)&(x[:,0]<m-3)&(x[:,1]>3)&(x[:,1]<n-3);J=cv2.GaussianBlur(I,(0,0),1.2 if h_<.6 else .7);u=cv2.remap(J,(x[:,0]-.5).astype(np.float32)[None],(x[:,1]-.5).astype(np.float32)[None],cv2.INTER_LINEAR)[0];xi=np.clip(x.astype(int),0,[m-1,n-1]);ok&=X[xi[:,1],xi[:,0]]==4;t=ok&~have[k];col[k[t]]=u[t];have[k[t]]=True
        if h_<.6:                                                                                                       # the shade: brightness of every pixel against the middle of its lens
            for i in np.where(ok&(u.mean(1)>.05))[0]:
                r=int(np.hypot(*dv[i].T).max()*.62);yy,xx=np.mgrid[-r:r+1,-r:r+1];cx,cy=x[i]-.5;px,py=np.round(cx).astype(int)+xx,np.round(cy).astype(int)+yy;g=(px>=0)&(px<m)&(py>=0)&(py<n);dx,dy=px[g]-cx,py[g]-cy;q=np.max(2*(dx[:,None]*dv[i,:,0]+dy[:,None]*dv[i,:,1])/(dv[i]**2).sum(1),1);g2=q<1;P.append(np.stack([q[g2],I[py[g][g2],px[g][g2]].mean(1)/u[i].mean()],1))
    P=np.concatenate(P);b=np.linspace(0,1.25,51);w=np.digitize(P[:,0],b)-1;prof=np.array([np.median(P[w==i,1]) if (w==i).sum()>20 else np.nan for i in range(40)]);prof=np.where(np.isnan(prof),np.nanmax(prof),prof);prof=np.concatenate([prof,np.zeros(11)]);np.savez(f,col=col,prof=prof,have=have);return col,prof,have

def opening():
    """the opening of the lens, as it shows in every soft light: faint rings, a little dust, a slight unevenness. mean 0"""
    n=192;r=np.random.default_rng(21);y,x=np.mgrid[0:n,0:n]/(n-1)*2.1-1.05;q=np.hypot(x+.03,y-.02);t=.020*np.sin(q*34+1.)*np.exp(-((q-.62)/.30)**2)+.012*np.sin(q*71);o=cv2.GaussianBlur(r.normal(size=(n,n)),(0,0),16);t=t+.05*o/np.abs(o).max()
    for _ in range(9):a,b,s_=*(r.uniform(-.8,.8,2)),r.uniform(.012,.045);d=np.hypot(x-a,y-b);t=t-r.uniform(.04,.13)*np.exp(-(d/s_)**2)+.03*np.exp(-((d-1.7*s_)/(.5*s_))**2)
    return (t-t[q<.95].mean()).astype(np.float64)
