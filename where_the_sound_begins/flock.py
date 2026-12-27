"""The birds. They are the thoughts in the poem, so once, in the second verse, they fly in its words.
python3 flock.py  →  build/flock_<part>.npy, 30 a second: x y z vx vy vz flap"""
import numpy as np,os,json,sys
HERE=os.path.dirname(os.path.abspath(__file__));FPS=30
def curl(p,t,s):
    """a slow turning wind without holes or piles"""
    x,y,z=p[:,0]*s,p[:,1]*s,p[:,2]*s;A=np.sin(y+t*.31)+np.cos(z*1.3-t*.23)*.7+np.sin(z*2.1+x*.6+t*.4)*.4;B=np.sin(z+t*.27)+np.cos(x*1.2+t*.19)*.7+np.sin(x*2.3+y*.7-t*.37)*.4;D=np.sin(x+t*.33)+np.cos(y*1.4-t*.21)*.7+np.sin(y*2.2+z*.5+t*.29)*.4;return np.stack([A,B*.55,D],1)
def words(lines,n,seed,size=1.):
    """points along handwriting: per bird (line, x, y); x in letter heights"""
    from PIL import Image,ImageDraw,ImageFont;import cv2
    f=ImageFont.truetype(HERE+'/fonts/LaBelleAurore.ttf',220);g=np.random.default_rng(seed);P=[];tot=0;masks=[];spans=[]
    for l in lines:
        w=int(f.getlength(l))+200;im=Image.new('L',(w,480));d=ImageDraw.Draw(im);d.text((80,70),l,font=f,fill=255);a=np.array(im)>110;d2=cv2.distanceTransform(a.astype('u1'),cv2.DIST_L2,5);a&=d2>=1.2;masks.append(a);tot+=a.sum();sp=[];x=80
        for wd in l.split(' '):q=f.getlength(wd+' ');sp.append((x,x+q));x+=q
        spans.append(sp)
    for k,a in enumerate(masks):
        y,x=np.nonzero(a);m=max(1,int(round(n*len(x)/tot)));i=g.choice(len(x),m,replace=m>len(x));P.append(np.stack([np.full(m,k),(x[i]+g.uniform(-.5,.5,m)-a.shape[1]/2)/220,-(y[i]+g.uniform(-.5,.5,m)-230)/220],1))
    P=np.concatenate(P)[:n];P=np.concatenate([P,P[g.integers(0,len(P),n-len(P))]]);return P,[[((u-m.shape[1]/2)/220,(v-m.shape[1]/2)/220) for u,v in s] for s,m in zip(spans,masks)]
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def fly(name,t0,t1,n,start,goal,seed,vmax=16.,flapf=3.2):
    """goal(t,p,v) → pull; a bird turns gradually and never stops flying"""
    g=np.random.default_rng(seed);p,v=start(g);p=p.astype('f8');v=v.astype('f8');ph=g.uniform(0,1,n);rate=g.uniform(.8,1.2,n)*flapf;m=int((t1-t0)*FPS);out=np.lib.format.open_memmap(f'{HERE}/build/flock_{name}.tmp.npy','w+','f4',(m,n,7));dt=1/FPS;sv=v.copy()
    for f in range(m):
        t=t0+f*dt;a,lim,drag=goal(t,p,v,g);v+=a*dt;v*=np.exp(-drag*dt) if np.ndim(drag)==0 else np.exp(-drag*dt)[:,None];s=np.linalg.norm(v,axis=1)+1e-6;v*=(np.minimum(s,lim)/s)[:,None];p+=v*dt;sv+=(v-sv)*.12;ph+=rate*dt*(.55+.45*np.sin(t*.7+rate*9));out[f,:,:3]=p;out[f,:,3:6]=sv;out[f,:,6]=ph%1
    out.flush();os.replace(f'{HERE}/build/flock_{name}.tmp.npy',f'{HERE}/build/flock_{name}.npy');print(name,out.shape,flush=True)
# ---- 1: out of the grass, across the evening sky, gone (74 to 96 s) ----
RISE=(73.5,96.);NR=5200
def rise():
    W=json.load(open(HERE+'/stage.json'))['rise'];c0=np.array(W['from']);way=np.array(W['way'],float);tt=np.array(W['t'],float)
    def start(g):
        r=np.sqrt(g.uniform(0,1,NR))*W['r'];a=g.uniform(0,6.283,NR);p=np.stack([c0[0]+r*np.cos(a)*1.6,np.full(NR,.2),c0[2]+r*np.sin(a)],1);return p,g.normal(size=(NR,3))*.01
    g0=np.random.default_rng(5);wake=75.2+g0.gamma(2.2,.42,NR)+0;own=g0.normal(size=(NR,3))*np.array(W['size']);from scipy.interpolate import PchipInterpolator as PI;path=PI(tt,way)
    def goal(t,p,v,g):
        up=(t>wake);c=path(min(max(t,tt[0]),tt[-1]));k=ss(0,2.5,t-wake)[:,None];tw=np.array([np.sin(t*.8),0,np.cos(t*.8)]);o=own*(1+.45*np.sin(t*.9+own[:,:1]*.12));d=c+o-p;a=d*.55*k+curl(p,t*1.6,.085)*13*k;a[:,1]+=np.where(up,14*np.exp(-(t-wake)*1.5),0);a[~up]=0;return a,np.where(up,17,1e-3),.55
    fly('rise',*RISE,NR,start,goal,5)
# ---- 2: the words (103 to 140 s) ----
WRITE=(100.5,141.);NW=19000
LINES=['thoughts drift through you','like violins in fog','like wings across a widening sky','soft, unhurried, passing through']
def write():
    J=json.load(open(HERE+'/words.json'));S=json.load(open(HERE+'/stage.json'))['write'];P,sp=words(LINES,NW,3);g0=np.random.default_rng(8);ln=P[:,0].astype(int)
    lo=[i for i,q in enumerate(J) if q['word']=='thoughts'][1];seq=J[lo:];k=0;when=np.zeros(NW)
    for l,line in enumerate(LINES):
        for j,wd in enumerate(line.replace(',','').split(' ')):
            t=seq[k]['a'];k+=1;u,v=sp[l][j];q=(ln==l)&(P[:,1]>=u-.02)&(P[:,1]<v-.0);when[q]=t+.45*(P[q,1]-u)/(v-u+1e-6)
    when[when==0]=when[when>0].mean();size=np.array(S['size'])[ln];X=P[:,1]*size;Y=P[:,2]*size+np.array(S['y'])[ln];Zd=np.array(S['z'])[ln];sway=g0.uniform(0,6.28,NW);dep=g0.normal(size=NW)*.5;away=g0.normal(size=(NW,3))*np.array([26,7,14]);wr=when-g0.uniform(.2,2.4,NW);end=np.array(S['end'])[ln]+g0.gamma(2,.5,NW)+.03*X
    def start(g):p=np.stack([g.normal(size=NW)*26-250,g.normal(size=NW)*7+44,g.normal(size=NW)*14+128],1);return p,np.tile([12.,0,0],(NW,1))+g.normal(size=(NW,3))
    from scipy.interpolate import PchipInterpolator as PI;path=PI(S['t'],np.array(S['way'],float))
    def goal(t,p,v,g):
        on=ss(-1.6,.55,t-wr)*(1-ss(0,1.6,t-end));on=on[:,None];dx=S['drift']*(t-S['t0']);wv=np.sin(X*.09-t*1.1)*.55+np.sin(X*.21+t*.8)*.22;T=np.stack([X+dx,Y+wv+np.sin(t*2.3+sway)*.07,Zd+dep+np.sin(X*.06+t*.5)*1.6],1);T+=S['at']
        c=path(np.clip(t,S['t'][0],S['t'][-1]));fr=(c+away*(1+.4*np.sin(t*.6+sway)[:,None])-p)*.42+curl(p,t*1.5,.07)*15;d=T-p;want=d*3.2;m=np.linalg.norm(want,axis=1,keepdims=True)+1e-6;want*=np.minimum(m,24)/m;want[:,0]+=S['drift'];pull=(want-v)*4.6
        return fr*(1-on)+pull*on,np.full(NW,31.),.5*(1-on[:,0])
    fly('write',*WRITE,NW,start,goal,8)
# ---- 3: everything comes back, and the birds draw the lids of the eye (222 to 243 s) ----
LID=(221.,244.);NL=15000
def lid():
    """from the two corners inwards, along the lids: many above, few below"""
    import score
    S=json.load(open(HERE+'/stage.json'))['lid'];g0=np.random.default_rng(9);a,b,h=S['a'],S['b'],S['h'];up=g0.uniform(0,1,NL)<.70;f0=g0.uniform(-1,1,NL);sg=np.sign(f0);f0=np.abs(f0);th=np.abs(g0.normal(size=NL))**1.3;lash=g0.uniform(0,1,NL)<.26;hh=h+g0.normal(size=NL)*4
    come=222.6+g0.uniform(0,4.6,NL)+.6*g0.gamma(1.5,.5,NL);out=g0.uniform(30,230,NL);oz=g0.normal(size=NL)*(6+.16*out)
    def edge(s):q=1-np.abs(s)**2.15;return np.where(up,b*q**.92,-b*.80*q**1.05)
    def place(t):
        k=np.clip((t-come)/3.4,0,1);k=k*k*(3-2*k);g=1+(f0-1)*k-.006*np.clip(t-come-3.4,0,99);fl=sg*np.clip(g,0,1);x=fl*a+sg*out*(1-ss(0,.30,(t-come)/3.4));z=edge(fl)+oz*(1-ss(.0,.45,(t-come)/3.4));thick=np.where(up,2.4+5.6*(1-fl**2),1.0+1.5*(1-fl**2));sp=th*thick;lz=np.where(lash,sp*2.4+3,sp-1);x=x+np.where(lash,fl*lz*.9,0);z=z+np.where(up,1.,-1.)*lz;yw=np.radians(score.where(min(t,236.))[3]);return np.stack([np.cos(yw)*x+np.sin(yw)*z,hh,-np.sin(yw)*x+np.cos(yw)*z],1)
    def start(g):p=place(LID[0]);return p,(place(LID[0]+.1)-p)*10
    def goal(t,p,v,g):T=place(t);w=(place(t+.1)-T)*10+(T-p)*2.2;return (w-v)*4+curl(p,t,.05)*4,np.full(NL,95.),0.
    fly('lid',*LID,NL,start,goal,9)
_M={}
PARTS=dict(rise=RISE,write=WRITE,lid=LID)
def at(T):
    """every bird in the air at T: rows for painter.birds, without size and shade"""
    out=[]
    for k,(a,b) in PARTS.items():
        if a<=T<b-.05 and os.path.exists(f'{HERE}/build/flock_{k}.npy'):
            if k not in _M:_M[k]=np.load(f'{HERE}/build/flock_{k}.npy',mmap_mode='r')
            q=np.clip((T-a)*FPS,0,len(_M[k])-1.001);i=int(q);f=q-i;A=np.array(_M[k][i]);B=np.array(_M[k][i+1]);C=A+(B-A)*f;C[:,6]=A[:,6]+((B[:,6]-A[:,6])%1)*f;out.append((k,C))
    return out
if __name__=='__main__':
    for k in (sys.argv[1:] or ['rise','write','lid']):globals()[k]()
