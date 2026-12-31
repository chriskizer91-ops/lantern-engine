"""python3 shot.py 1 out                 → out/13_brain_cells.png (2.2 GB, 15 s; through heavy.py)
sh light.sh test                      → a quick look with half of the points in data/brain/try/test.png (1.6 GB)
options: orb= up= (degrees round the knot) zoom= (share of the distance) ex= con= col= …
from nothing: gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC lens.c -o liblens.so -lm; sizes.py; get_swc.py; knots.py (finds the knot); all_lines.py; get_inside.py 10206,11134,11009,13842,35663,46077,24867 .2; choose.py; prep.py; trunk.py; shot.py"""
from prep import *
sc=float(sys.argv[1]);name=sys.argv[2];OPT=dict(a.split('=') for a in sys.argv[3:]);opt=lambda k,d:type(d)(OPT.get(k,d))
PAL=ramp([(0,(.045,.026,.20)),(.25,(.13,.065,.36)),(.45,(.46,.18,.30)),(.6,(.95,.33,.14)),(.78,(1.42,.59,.16)),(1,(1.95,1.08,.42))])
_t=pd.read_pickle(D+'/table.pkl').set_index('bodyId').somaLocation;SL={int(b):np.array(_t[int(b)])*.008 for b in np.load(D+'/somas.npy')[:,0]};THIN=opt('thin',1)
def load(b):
    z=np.load(f'{OUTD}/{b}.npz');c={k:z[k] for k in z}
    if b=='crowd':c['tr']=np.load(OUTD+'/crowd_trunk.npy');c['bt']=np.load(OUTD+'/crowd_bouton.npy')
    if THIN>1:
        n=len(c['P']);m=np.random.default_rng(int(c['P'].shape[0])).random(n)<1/THIN;c={k:v[m] if len(v)==n else v for k,v in c.items()};c['a']=c['a']*THIN
    return c
warm=lambda P:(opt('far',.16)+(1-opt('far',.16))*np.exp(-(np.linalg.norm(P-HUB,axis=1)/opt('wr',36.))**1.3)+opt('core',.25)*np.exp(-((P-AIM)**2).sum(1)/9.**2)).astype(np.float32)
get=load
def pulse(b,P,n,size,seed,rr=(.12,.9)):
    """a signal just passing: n short swellings of light on the sharp, thin branches of cell b"""
    S0=swc(b);x,y,z=CAM.see(S0[:,:3]);m=np.where((np.abs(z-ZF)<9)&(x>40)&(x<W-40)&(y>30)&(y<H-30)&(S0[:,3]>rr[0])&(S0[:,3]<rr[1])&(np.hypot(x-960,y-402)>230))[0]
    if not len(m) or not n:return 0.
    c=S0[np.random.default_rng(seed+b).choice(m,n),:3];w=np.zeros(len(P),np.float32)
    for q_,s in zip(c,np.random.default_rng(b).uniform(*size,n)):w=np.maximum(w,np.exp(-((P-q_)**2).sum(1)/s**2))
    return w
def paint(c,k,h0,h1,W=1.,cyt=.05,mito=3.2,skin=1.,shade=.25,ball=None,w=0.):
    """colour and brightness of one cell. h0,h1 heat of hair-thin and thick parts; W warmth/brightness by place"""
    v=c['den']>0;h=size(c['r']);d=(c['den'].astype(np.float32)-1)/254;hasin=c['hin'];e=np.where(v,(cyt+mito*np.maximum(d,0)**2.4)*(.25+h),np.where(hasin,skin*(.25+.4*h),.25+h))*k*W;ht=h0+h1*h*W+np.where(v,.22*(d-.35),0)
    if ball is not None:ht=ht+ball;e=e*(.3+ball/max(float(ball.max()),1e-6)*.92)
    ht=ht+opt('pw',.45)*w;e=e*(1+opt('pe',4.)*w)
    r=np.where(v,shade,np.where(hasin&(c['r']>.22),.04,np.minimum(c['r'],np.where(hasin,.25,9))));return dict(P=c['P'],N=c['N'],a=c['a'],r=r.astype(np.float32),heat=(np.clip(ht,0,1)*255).astype(np.uint8),emi=e.astype(np.float32))
c=get(MAIN);Z=[paint(c,1.25,.14,.72,warm(c['P']),cyt=.03,shade=.5,skin=1.2,w=pulse(MAIN,c['P'],2,(1.5,2.5),opt('ps',1)))]
for b,k,h0,h1 in [(11134,.36,0,.44),(11009,.7,.03,.42),(13842,.6,.02,.40),(35663,.6,.03,.4),(46077,.6,.02,.42),(24867,.6,.02,.42)]:c=get(b);bd=np.clip((c['r']-.32)/.45,0,1);Z.append(paint(c,k*opt('nb',1.),h0+(0 if b==11134 else opt('bd',.28)*{11009:.62,24867:.5}.get(b,1.)*bd*bd*(3-2*bd)),h1,w=np.maximum(pulse(b,c['P'],opt('np',2),(1.2,2.6),opt('ps',1)),opt('bp',.55)*pulse(b,c['P'],2,(3.,4.5),opt('pt',4),(1.1,4.)) if b==11134 else 0.)))
for b,k in [(10016,.2),(10729,.22),(17605,.22),(12521,.18)]:Z.append(paint(get(b),k*opt('md',1.),-.05,.5))
def far_right(c):u=CAM.see(c['P'])[0];ax=np.clip((u-1290)/260,0,1);return (ax*ax*(3-2*ax)).astype(np.float32)
for i,b in enumerate(AXON):c=get(b);ax=far_right(c);m=ax>0;c={q:v[m] for q,v in c.items()};g=paint(c,opt('ax',.75)*(1.3,.8,1.,.6,.9,.7,.8)[i]*ax[m],-.05,(.6,.4,.5,.62,.45,.5,.4)[i]);g['r']=g['r']*ax[m];Z.append(g)
rs=np.random.default_rng(opt('ss',8));som=np.load(D+'/somas.npy');BIGS=(537004,10112,11551,10403,10284,16606,15422)
for b,x,y,dz in som:
    b=int(b);c=get(b)
    if not len(c['P']) or (b not in BIGS and rs.random()>opt('sn',.5)):continue
    k=float(np.exp(rs.normal(-.1,.6)))*(opt('sf',1.3) if dz>40 else 0. if dz<-16 else .42);l=np.linalg.norm(c['P']-SL[b],axis=1)
    if b in BIGS:
        ax=far_right(c);m=(l<16)|(ax>0);c={q:v[m] for q,v in c.items()};l=l[m];k=k*np.clip((16-l)/8,0,1)+opt('ax',.75)*ax[m]      # the body, and the long arm where it leaves for the middle of the brain
    fade=np.maximum(np.clip((16-l)/8,0,1),ax[m]) if b in BIGS else 1.;hs=float(rs.normal(.30,.055))*float(np.interp(dz,[-14,-13,12,60,150],[.55,1,1,.8,.6]));Z.append(paint(c,k*opt('so',.33),.1,.3,ball=(hs*np.exp(-(np.maximum(l-2.2,0)/2.2)**2)).astype(np.float32)));Z[-1]['r']=(Z[-1]['r']*fade).astype(np.float32)
c=load('crowd');n=len(c['ids']);rg=np.random.default_rng(4);B=np.exp(rg.normal(-.2,opt('cs',.9),n))*(rg.random(n)<opt('cn',.6))*opt('cr',.06);w=c['den']/255.*np.clip(c['tr']/128.-.3,0,1);h=size(c['r']);e=B[c['cell']]*(opt('tw',.12)+(1-opt('tw',.12))*c['tr']/255.)*(.2+h)*(1+opt('sp',8.)*w)*np.interp(c['z']-ZF,[-60,-12,10,60,200,400],[.3,1,1,.8,.6,.5])*(1+opt('hair',2.)*np.clip(1-(c['r']-.1)/.3,0,1));bt=c['bt']/255.;e=e*(1+opt('bt',2.5)*bt)*np.minimum(1,.45/np.maximum(c['r'],.1))
u=CAM.see(c['P'])[0]*(CAM.w/CAM.f)*ZF/CAM.w;e=e*(1+opt('left',3.)*np.clip((CAM.w/2/CAM.f*ZF-70-u)/14,0,1))      # beyond the edge of the lobula plate only the crowd is there: more of it is lit
e=e*(1-np.exp(-1.2*np.minimum(c['r'],.5)))/(1-np.exp(-1.2*np.minimum(c['r'],.16)))      # dim cells add light and hardly shade what is behind
m=e>0;Z.append(dict(P=c['P'][m],N=c['N'][m],a=c['a'][m],r=np.minimum(c['r'],.16)[m],heat=(np.clip(opt('ch',.05)+opt('hh',.3)*h+opt('bh',.26)*bt+.5*w,0,1)*255).astype(np.uint8)[m],emi=e[m].astype(np.float32)));say('crowd',(B>0).sum(),m.sum()/1e6);del c
S=pack(Z);del Z;say('patches',len(S['P'])/1e6);G=shine(S,PAL)
# the camera may leave its place: orb degrees round the knot, up degrees, zoom = share of the distance
_a,_b=np.radians(opt('orb',0.)),np.radians(opt('up',0.));_z=opt('zoom',1.);_d=-CAM.R[2]*np.cos(_a)*np.cos(_b)+CAM.R[0]*np.sin(_a)*np.cos(_b)+CAM.R[1]*np.sin(_b);CA2=Cam(AIM+_d*ZF*_z,AIM,CAM.R[1],FOV);Z2=ZF*_z
I,al,n=look(CA2,S,G,PAL,Z2,CA2.f*AP/CAM.f*_z,cuts=[Z2-3,Z2+3,Z2+14] if opt('cuts',1) else None,far=ZF+360,scale=sc,rim=.35,mu=.6,lit=opt('lit',.5),fres=opt('fres',.6),deep=opt('deep',22.),floor=opt('floor',.05),veil=opt('veil',.25),occ=.45,kspec=opt('ks',.05),kc=(.62,.42,.80),kdif=.05);say(n,I.max(),np.percentile(I,[10,50,99]))
o=name=='out';develop(I,'13_brain_cells' if o else name,exposure=opt('ex',.95),contrast=opt('con',1.45),bloom=opt('bl',.08),colour=opt('col',1.05),keep=o,folder=None if o else D+'/try')
if not o:np.save(D+'/try/last.npy',I.astype(np.float16))
import resource;say('memory GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
