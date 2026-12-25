"""the whale: a humpback's skeleton, bone by bone, with a little of the bowhead's great arched jaw so that it can be strung like a harp.
   measures are metres, for a whale fifteen metres long.   x forward, y to its left, z up.
   7 neck bones, 14 with ribs, 11 of the back, 20 of the tail; 14 pairs of ribs; four fingers in each flipper; none in the flukes, which are only ever light."""
import sys,os,math,pickle,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from sculptor import Clay,Mesh,spline,unit
from paths import BUILD
N=52;NC,NT,NL=7,14,11
def tab(*kv):
    x=[k for k,_ in kv];y=[v for _,v in kv];return np.interp(np.arange(N),x,y)
# ═════ the back: every number changes slowly from head to tail
LC=tab((0,.085),(6,.085),(7,.12),(13,.21),(20,.29),(27,.34),(33,.36),(38,.30),(42,.22),(46,.15),(51,.055))   # length of the body of each bone
WC=tab((0,.40),(6,.33),(10,.29),(20,.31),(30,.35),(35,.35),(40,.28),(45,.20),(51,.07))                      # width
HC=tab((0,.27),(6,.24),(10,.215),(20,.26),(30,.32),(35,.35),(40,.27),(45,.16),(51,.05))                     # height
HS=tab((0,.05),(1,.16),(3,.07),(6,.13),(8,.22),(13,.42),(20,.58),(26,.64),(31,.58),(35,.40),(39,.20),(42,.06),(43,0),(51,0))      # height of the blade on top
LT=tab((0,.20),(1,.26),(6,.20),(7,.20),(12,.22),(18,.26),(20,.36),(22,.48),(26,.52),(31,.42),(35,.22),(38,.07),(39,0),(51,0))      # side wings
CN=tab((0,.13),(6,.12),(12,.12),(20,.10),(30,.07),(38,.045),(42,.02),(51,0))                                 # the tunnel for the spinal cord
GAP=.10
AT=np.zeros(N);x=0.
for i in range(N):AT[i]=x+LC[i]/2;x+=LC[i]*(1+GAP)+.012
SPINE=x   # how long the back is
def kind(i):return 'neck' if i<NC else 'chest' if i<NC+NT else 'back' if i<NC+NT+NL else 'tail'
def vertebra(i,h=.0095):
    r=np.random.default_rng(i+5);l,w,q,hs,lt,cn=LC[i],WC[i]/2,HC[i]/2,HS[i],LT[i],CN[i];K=kind(i);big=min(w/.17,1.);c=Clay(sym=.006,seed=i*1.7+1,lump=.010*big,stri=.0020*big,pit=.006*big,chip=.0045*big)
    j=lambda s=.04:1+r.normal()*s
    # the body: a drum with a waist and two flared lips
    X=np.array([-1,-.93,-.80,-.45,0,.45,.80,.93,1.])*l/2;wa=.86 if K!='neck' else .97;P=np.array([.955,1.,.985,wa+.05,wa,wa+.05,.985,1.,.955]);c.tube([(x,0,0) for x in X],w*P,q*P,n=2.25,k=.02,m=36,ends=.45)
    if l>.10:
        for s in(-1,1):e=s*(l/2-.026);c.cut([(e-.0035,0,0),(e+.0035,0,0)],[w*1.2]*2,[q*1.2]*2,k=.006,m=2,skin=0) if False else None
        for s in(-1,1):   # the growth ring: a seam just behind each lip
            a=np.linspace(-math.pi/2,math.pi/2,17);e=s*(l/2-.030);c.cut([(e,w*1.0*math.cos(t),q*1.0*math.sin(t)) for t in a],[.0055]*17,[.0075]*17,up=(1,0,0),k=.008,m=40)
    if K in('chest','back','tail') and i<44:c.tube([(-l*.40,0,-q*.80),(0,0,-q*.94),(l*.40,0,-q*.80)],[.020*big]*3,[.028*big]*3,k=.05)    # keel underneath
    if i>=44:   # the last ones are just rounded blocks with two little holes
        c.scoop((0,w*.45,q*1.05),(w*.14,q*.5,w*.14),k=.01);c.lump((0,0,0),(w*.97,q*1.02,l*.55),k=.02);return c.mesh(max(h*.55,w/30))
    top=q*.90;roof=q+cn;th=.030*big+.006
    # the arch over the cord
    c.tube([(l*.02,w*.52,top*.80),(l*.0,w*.50+.01,q+cn*.45),(-l*.02,w*.24,roof*1.0+.01),(-l*.04,.0,roof+.045)],[th*1.25,th,th*1.05,th*1.1],[l*.34,l*.27,l*.31,l*.33],up=(1,0,0),k=.045,n=2.6)
    if K=='neck':
        # thin plates with ring-shaped wings, the way a whale's short neck is built
        a=(.8 if i in(0,1) else .55);c.tube([(0,w*.75,q*.45),(-.01,w+lt*.55,q*.55),(-.03,w+lt*.95,q*.10)],[.040*a,.034*a,.03*a],[.030,.026,.02],up=(1,0,0),k=.05,cap=.03);c.tube([(0,w*.72,-q*.45),(0,w+lt*.50,-q*.66),(-.02,w+lt*.95,-q*.30)],[.044*a,.040*a,.034*a],[.032,.030,.02],up=(1,0,0),k=.05,cap=.03)
        c.tube([(-.005,0,roof),(-.02-hs*.2,0,roof+hs+.05)],[.020,.012],[l*.34,l*.22],up=(1,0,0),k=.04,cap=.02,m=14)
        if i==1:c.lump((0,w*.9,0),(.10,q*.7,.05),k=.06)
        return c.mesh(h*.95)
    # the blade: leans back, thin in the middle, thicker and rough at the top
    lean=hs*(.38 if K=='chest' else .22 if K=='back' else .42);b=l*(.36 if K=='chest' else .43)*j();c.tube([(-l*.04,0,roof-.02),(-l*.04-lean*.30,0,roof+hs*.35),(-l*.04-lean*.70,0,roof+hs*.75),(-l*.04-lean,0,roof+hs)],[.034*big+.004,.0165,.0150,.026],[b*1.12,b*.90,b*.97,b*1.12],up=(1,0,0),n=[2.2,2.6,2.6,2.8],k=.055,m=26,skin=.75)
    c.lump((-l*.04-lean*1.0,0,roof+hs-.012),(.025*big,.026,b*1.06),k=.03)
    # the small forward horns that lock one bone to the next
    if 9<i<40:g=ss(9,14,i)*(1-ss(34,40,i));c.tube([(l*.10,w*.30,roof-.01),(l*.36,w*.34+.01,roof+.035+.03*g),(l*.40+.05*g,w*.38+.012,roof+.06+.05*g)],[.016,.013,.011],[.05,.045*g+.012,.03*g+.012],up=(1,0,.6),k=.035,cap=.02)
    if K=='chest':
        # stout wings, high up, each with a cup for a rib
        z0,z1=q*.95,q*.95+.10-.13*((i-7)/13);c.tube([(0,w*.55,z0),(.0,w+lt*.45,z1+.02),(.0,w+lt*.95,z1)],[.050,.038,.048],[l*.30,min(l*.27,.055),min(l*.36,.075)],up=(1,0,0),k=.06,n=2.3,cap=.035);c.scoop((-.01,w+lt+.035,z1-.012),(.035,.05,.05),k=.03);i<14 and c.scoop((l*.45,w*.95,q*.35),(.035,.045,.03),k=.03)
    elif lt>.03:
        # long flat wings, a little forward and drooping, wider at the ends
        f=(1-ss(31,39,i));dz=-.10*lt/.5;c.tube([(0,w*.62,-.01),(l*.02,w+lt*.30,dz*.3),(l*.05*f,w+lt*.72,dz*.7),(l*.07*f,w+lt,dz)],[.040*big,.0195,.0165,.0150],[l*.36,l*.30,l*.37*j(),l*.30*j()],up=(1,0,0),n=[2.2,2.6,2.8,2.6],k=.06,m=28,cap=.05,skin=.8)
        if i>=32:c.cut([(0,w+lt*.16,-.15),(0,w+lt*.16,.15)],[.013,.013],[.018,.018],up=(1,0,0),k=.012,m=2)
    if K=='tail' and i<43:c.tube([(-l*.36,w*.36,-q*.90),(0,w*.34,-q*.99),(l*.36,w*.36,-q*.90)],[.022*big]*3,[.034*big]*3,k=.035)
    return c.mesh(h)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def chevron(i,h=.006):
    k=1-ss(32,44,i)*.75;c=Clay(sym=.004,seed=i+.5,lump=.008*k,pit=.005*k);H=.30*k;c.tube([(0,.085*k,0),(-.01,.060*k,-H*.30),(-.03*k,.0,-H*.55)],[.020*k,.018*k,.018*k],[.050*k,.040*k,.06*k],up=(1,0,0),k=.03);c.tube([(-.03*k,0,-H*.45),(-.05*k,0,-H)],[.018*k,.014*k],[.07*k,.085*k],up=(1,0,0),k=.03,cap=.02);c.lump((0,.085*k,0),(.028*k,.02*k,.045*k),k=.02);return c.mesh(h)
# ═════ ribs.  j 0..13.  the curve of each one, seen from its own back bone
RW=np.interp(np.arange(14),[0,1,3,6,9,13],[.70,.98,1.27,1.42,1.36,1.02]);RH=np.interp(np.arange(14),[0,1,3,6,9,13],[1.02,1.52,2.12,2.42,2.28,1.60]);RB=np.interp(np.arange(14),[0,3,8,13],[.10,.34,.62,.86])
def rib_curve(j,n=60):
    i=NC+j;w=WC[i]/2;lt=LT[i];z1=HC[i]/2*.95+.10-.13*(j/13);y0=w+lt+.010;W,H,B=RW[j],RH[j],RB[j];y=lambda k:y0+(W-y0)*k
    P=[(0,y0-.01,z1-.03),(-.015,y(.22),z1+.045),(-.05*B-.02,y(.55),z1+.02),(-.16*B,y(.86),z1-.20*H),(-.36*B,y(1.),z1-.45*H),(-.60*B,y(.95),z1-.68*H),(-.83*B,y(.74),z1-.88*H),(-1.0*B,y(.47),z1-1.0*H)];return spline(P,n)
def rib(j,h=.0085):
    P=rib_curve(j,34);r=np.random.default_rng(j+40);k=np.interp(j,[0,2,8,13],[1.0,1.08,1.,.74]);t=unit(np.gradient(P,axis=0));cen=np.array([0,0,P[:,2].min()*.45]);up=P-cen;up[:,0]=0;up=unit(up)
    c=Clay(seed=j*2.3+20,lump=.012,lumpf=2.,stri=.0026,pit=.006,chip=.004,crack=.008)
    wide=np.interp(np.linspace(0,1,34),[0,.05,.16,.30,.55,.80,.94,1.],[.045,.040,.050,.052,.050,.060,.066,.050])*k*(1.75 if j==0 else 1.30 if j==1 else 1.);thick=np.interp(np.linspace(0,1,34),[0,.05,.16,.30,.55,.80,.94,1.],[.045,.036,.050,.045,.040,.036,.035,.028])*k
    c.tube(P,wide,thick,up=up,n=np.interp(np.linspace(0,1,34),[0,.2,.5,1],[2,2.2,2.5,2.3]),m=64,cap=.045,twist=np.linspace(0,-22,34))
    c.lump(P[0]+(0,.0,-.005),(.056*k,.056*k,.050*k),k=.05)
    if j<9:c.tube([P[2],P[1]*.5+P[0]*.5+(.02,-.06,-.03),P[0]+(.03,-.15,-.085)],[.030,.026,.030],[.030,.026,.028],k=.04,cap=.02)   # the second head, reaching for the bone in front
    a=P[8];c.lump(a+up[8]*.022,(.040*k,.022,.085),k=.05,rot=[np.cross(up[8],t[8]),up[8],t[8]])   # the bump at the bend, where muscle held on
    # a groove along the inner back edge, where the vessels ran
    s=np.cross(up,t);g=P-up*thick[:,None]*.80+s*wide[:,None]*.55;c.cut(g[7:26],[.012]*19,[.012]*19,k=.02,m=40);return c.mesh(h)

# ═════ the head.  x=0 where it meets the neck, 4.45 at the tip
ZR=lambda x:np.interp(x,[0,.6,1.,1.4,1.9,2.4,2.9,3.4,3.9,4.25,4.45],[.30,.52,.58,.66,.74,.75,.66,.47,.19,-.06,-.22])   # the arch: the neck of the harp
def arch(x):
    k=np.array([-.12,-.06,0,.06,.12]);return float(np.mean([ZR(x+q) for q in k]))
SKULL=4.45
def skull(h=.009):
    c=Clay(sym=.012,seed=77,lump=.018,lumpf=1.5,stri=.0032,strif=30,stril=1.3,pit=.0075,pitf=19,chip=.008,chipf=4.5,crack=.012,crackf=5.)
    X=np.array([1.05,1.35,1.8,2.3,2.8,3.3,3.75,4.1,4.32,4.45]);up=(0,0,1)
    # upper jaw: a long roof on each side, sloping to its thin outer edge
    a=np.array([.40,.42,.40,.355,.30,.235,.170,.110,.070,.030]);y=np.array([.52,.50,.455,.395,.335,.265,.195,.130,.080,.040]);dr=np.array([.13,.13,.135,.13,.115,.10,.08,.05,.03,.01]);roll=np.array([-17,-20,-23,-24,-24,-23,-20,-15,-10,0])
    c.tube([(x,b,arch(x)-d) for x,b,d in zip(X,y,dr)],a,[.055,.060,.062,.060,.056,.052,.048,.042,.036,.025],up=up,twist=roll,n=[2.2,2.4,2.6,2.7,2.7,2.6,2.5,2.4,2.2,2.],k=.10,m=60,cap=.06)
    c.tube([(x,b+aa*.55,arch(x)-d-aa*.36-.02) for x,b,d,aa in zip(X[1:-1],y[1:-1],dr[1:-1],a[1:-1])],.045,.040,k=.09,m=48,cap=.08)   # thicker outer rim, where the strings hang
    for q,g in((-.45,.016),(.05,.013),(.48,.012)):c.tube([(x,b+aa*q,arch(x)-d-aa*q*.40+t_*.80) for x,b,d,aa,t_ in zip(X[1:8],y[1:8],dr[1:8],a[1:8],[.060,.062,.060,.056,.052,.048,.042])],.030,g,k=.07,m=40,cap=.3)
    R=np.random.default_rng(8)
    for _ in range(26):
        x=R.uniform(1.4,3.7);q=R.uniform(-.75,.8);b,aa,d=np.interp(x,X,y),np.interp(x,X,a),np.interp(x,X,dr);z=arch(x)-d-aa*q*.40+.052;r_=R.uniform(.007,.014);c.cut([(x-.05,b+aa*q,z+.012),(x+.03,b+aa*q,z-.012)],[r_,r_*.7],k=.012,m=4)
    # the two long bars down the middle, opening round the blowhole
    PX=[1.12,1.30,1.52,1.80,2.15,2.6,3.2,3.8,4.25,4.50];PY=[.175,.235,.255,.225,.165,.115,.085,.064,.045,.030];c.tube([(x,b,arch(x)+.035) for x,b in zip(PX,PY)],[.040,.052,.060,.062,.060,.054,.048,.042,.034,.022],[.05,.066,.076,.080,.078,.070,.062,.052,.040,.024],k=.035,m=60,cap=.05,n=2.3)
    c.cut([(1.22,0,1.1),(1.50,0,1.1),(1.85,0,1.1)],[.6]*3,[.12,.17,.05],k=.05,m=14) if False else None
    c.scoop((1.60,0,arch(1.6)+.02),(.17,.30,.42),k=.06)                                                     # the blowhole
    c.cut([(1.9,0,arch(1.9)+.12),(2.6,0,arch(2.6)+.10),(3.4,0,arch(3.4)+.09),(4.2,0,arch(4.2)+.06)],[.040,.030,.022,.014],[.10,.085,.07,.05],k=.03,m=40)   # the long channel between them
    c.tube([(1.0,0,.16),(1.6,0,arch(1.6)-.32),(2.4,0,arch(2.4)-.27),(3.2,0,arch(3.2)-.21),(3.9,0,arch(3.9)-.14),(4.2,0,arch(4.2)-.10)],[.10,.075,.060,.048,.036,.02],[.17,.15,.13,.11,.08,.05],k=.13,m=48,cap=.06)    # keel under the roof
    c.tube([(1.06,.085,arch(1.06)+.03),(1.22,.075,arch(1.22)+.052),(1.42,.062,arch(1.42)+.030)],[.060,.058,.040],[.045,.045,.026],k=.035,cap=.05,n=2.6)                                                # nose bones
    # above the eyes: two broad wings, the widest part of the skull
    c.tube([(.80,.22,.44),(.90,.56,.40),(1.00,.92,.26),(1.06,1.24,.055),(1.07,1.38,-.05)],[.30,.245,.225,.285,.29],[.10,.075,.055,.070,.085],up=(0,0,1),n=[2.2,2.4,2.6,2.6,2.4],k=.12,m=40,cap=.06)
    c.scoop((1.06,1.42,-.16),(.20,.135,.17),k=.05)                                                          # the eye sat under here
    c.lump((1.31,1.31,-.035),(.06,.055,.08),k=.06);c.lump((.82,1.34,-.05),(.065,.07,.07),k=.06)
    # brain case and the great sloping shield behind it
    c.lump((.46,0,.06),(.47,.38,.50),k=.12);c.tube([(.99,0,arch(1.)+.045),(.72,0,.585),(.42,0,.47),(.10,0,.235),(-.02,0,.13)],[.17,.33,.56,.76,.70],[.05,.055,.065,.075,.07],k=.09,n=2.8,m=34)
    c.tube([(1.0,.15,arch(1.)+.06),(.74,.33,.62),(.44,.56,.51),(.14,.80,.29),(-.02,.92,.05)],[.040,.048,.055,.060,.055],[.055,.060,.065,.065,.06],k=.06,m=36,cap=.05)      # its raised edge
    c.tube([(.88,0,.655),(.5,0,.565),(.16,0,.33)],[.024,.026,.03],[.05,.045,.04],k=.05,cap=.05)             # and the ridge down its middle
    c.lump((.02,.62,-.10),(.36,.30,.13),k=.13);c.lump((-.065,.115,-.045),(.085,.155,.10),k=.03);c.cut([(-.35,0,.115),(.35,0,.10)],[.085,.07],[.075,.06],k=.03,m=4)
    # cheek: back corner, the arm that reaches forward under the eye, and the foot that carries the lower jaw
    c.tube([(.30,.44,-.05),(.18,.82,-.09),(.24,1.10,-.19),(.46,1.27,-.185),(.72,1.335,-.13),(.90,1.36,-.10)],[.20,.21,.19,.120,.075,.045],[.19,.16,.145,.105,.065,.045],k=.11,m=40,cap=.05,n=2.3)
    c.tube([(.20,.80,-.10),(.17,.92,-.28),(.12,1.0,-.45),(.05,1.04,-.60)],[.27,.25,.205,.13],[.17,.135,.100,.060],up=(1,0,.35),k=.13,cap=.07,n=2.4);c.scoop((.40,.98,-.58),(.24,.17,.17),k=.07);c.tube([(.02,.70,.05),(.0,.86,-.12),(.02,.95,-.30)],[.16,.15,.10],[.08,.075,.05],up=(1,0,0),k=.12,cap=.06)
    c.tube([(1.26,1.33,-.02),(1.08,1.42,-.10),(.90,1.37,-.115)],[.018]*3,[.024]*3,k=.03)                   # the thin bone under the eye
    c.scoop((.52,.86,.16),(.21,.40,.23),k=.12)                                                              # the hollow for the jaw muscle
    # roof of the mouth, and the two ear bones like shells
    c.tube([(.40,.27,-.30),(.95,.26,-.14),(1.5,.20,.09),(2.0,.13,.30)],[.13,.13,.10,.05],[.10,.09,.06,.03],k=.12,m=30,cap=.06)
    c.lump((.27,.37,-.43),(.085,.075,.135),k=.02,skin=.3);c.scoop((.27,.44,-.45),(.04,.035,.09),k=.02)
    return c.mesh(h)
def jaw_curve(n=60):return spline([(.16,1.05,-.735),(.45,1.17,-.75),(1.0,1.34,-.71),(1.8,1.42,-.64),(2.6,1.27,-.61),(3.3,.95,-.64),(3.9,.55,-.70),(4.35,.22,-.77),(4.60,.075,-.82)],n)
def jaw(h=.009):
    """one lower jaw, the longest single bone any animal has.  bows outward like the side of a harp"""
    c=Clay(seed=31,lump=.014,lumpf=1.6,stri=.0032,strif=30,stril=1.2,pit=.0065,pitf=20,chip=.005,crack=.011,crackf=6.);P=jaw_curve(40);q=np.linspace(0,1,40)
    c.tube(P,np.interp(q,[0,.05,.15,.4,.7,.92,1.],[.15,.13,.105,.100,.092,.075,.05]),np.interp(q,[0,.05,.15,.4,.7,.92,1.],[.19,.175,.175,.168,.150,.125,.08]),up=(0,0,1),n=2.35,twist=np.interp(q,[0,.3,.7,.9,1],[0,8,14,30,48]),m=64,cap=.08)
    c.lump((.13,1.04,-.735),(.175,.195,.17),k=.10);c.tube([(.05,1.045,-.80),(.18,1.07,-.90),(.46,1.16,-.90)],[.11,.105,.06],[.07,.07,.04],k=.11,cap=.07);c.scoop((.30,1.24,-.74),(.03,.05,.12),k=.05);c.tube([(.86,1.28,-.62),(.80,1.31,-.51),(.70,1.325,-.425)],[.040,.028,.020],[.26,.16,.075],up=(1,0,0),k=.13,cap=.05)
    c.scoop((.42,1.03,-.73),(.05,.07,.16),k=.05)
    t=unit(np.gradient(P,axis=0));hh=np.interp(q,[0,.15,.4,.7,.92,1.],[.19,.175,.168,.150,.125,.08]);c.cut((P+np.c_[np.zeros(40),np.zeros(40),hh*.985])[13:38],[.014]*25,[.020]*25,k=.02,m=50)
    for u in(15,19,23,26,29,32,34):c.cut([P[u]+(-.05,.10,hh[u]*.70),P[u]+(.05,.03,hh[u]*.50)],[.013,.010],k=.014,m=4)
    return c.mesh(h)
# ═════ flippers.  every bone in its own place along the arm: s outward, c toward the front edge
def arm():
    """[(name, from, to, half width, half thickness)], in arm space (s, c)"""
    A=[('humerus',(0,0),(.52,.02),.150,.125),('radius',(.58,.095),(1.66,.120),.092,.058),('ulna',(.58,-.115),(1.56,-.135),.070,.050)]
    W=[(1.76,.17),(1.77,.05),(1.71,-.075),(1.68,-.19),(1.87,.115),(1.86,-.02),(1.83,-.13)];A+=[('wrist',(s-.05,c),(s+.05,c),.056,.036) for s,c in W]
    F=[(5,[(1.96,.185),(2.6,.27),(3.2,.23)]),(9,[(1.96,.080),(2.9,.150),(3.9,.08),(4.72,-.22)]),(9,[(1.95,-.045),(2.9,-.030),(3.8,-.17),(4.45,-.45)]),(5,[(1.92,-.165),(2.6,-.24),(3.15,-.44)])]
    for q,(n,P) in enumerate(F):
        C=spline(np.c_[np.array(P),np.zeros(len(P))],200);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];w=np.linspace(1.,.34,n)**1.15;w/=w.sum();e=np.r_[0,np.cumsum(w)]*L[-1];at=lambda u:np.array([np.interp(u,L,C[:,0]),np.interp(u,L,C[:,1])])
        for k in range(n):g=.030*(1-k/n*.6);z=np.interp(k/(n-1),[0,1],[.062,.024])*(.9 if q in(0,3) else 1);A.append(('finger',tuple(at(e[k]+g)),tuple(at(e[k+1]-g*.3)),z,z*.62))
    return A
def armbone(a,seed,h=None):
    n,p,q,w,t=a;p=np.array([p[0],p[1],0.]);q=np.array([q[0],q[1],0.]);L=np.linalg.norm(q-p);big=w/.15;c=Clay(seed=seed,lump=.010*min(big*1.5,1),stri=.0022*min(big*2,1),pit=.006*min(big*2,1),chip=.003,crack=.006*min(big*2,1));up=(0,0,1);m=lambda k,o=0:p+(q-p)*k+np.array([0,o,0])
    if n=='humerus':c.tube([m(0),m(.2),m(.55),m(.85),m(1.)],[w*1.05,w*.95,w*.86,w*1.05,w*1.02],[t*1.1,t*1.0,t*.72,t*.72,t*.66],up=up,n=2.3,cap=.07);c.lump(m(-.02),(w*.98,t*1.18,.13),k=.05);c.lump(m(.20,w*.72),(.07,.08,.12),k=.06)
    elif n=='radius':c.tube([m(0),m(.12),m(.5,.02),m(.88,.012),m(1.)],[w*.92,w*.86,w*.92,w*1.18,w*1.12],[t*1.15,t,t*.80,t*.86,t*.8],up=up,n=2.5,cap=.035)
    elif n=='ulna':c.tube([m(0),m(.12),m(.5,-.012),m(.88,-.008),m(1.)],[w*1.05,w*.86,w*.78,w*1.10,w*1.06],[t*1.15,t,t*.82,t*.9,t*.85],up=up,n=2.4,cap=.03);c.tube([m(.03),m(.02,-.10),m(-.06,-.19)],[.075,.075,.05],[t*.9,t*.6,t*.4],up=up,k=.06,cap=.04)
    elif n=='wrist':c.lump(m(.5),(w,t,w*.92),k=.02)
    else:c.tube([m(0),m(.1),m(.5),m(.9),m(1.)],[w*1.02,w*.98,w*.70,w*.94,w*.96],[t*1.02,t*.98,t*.74,t*.94,t*.92],up=up,n=2.3,cap=min(.03,L*.2))
    return c.mesh(h or max(min(w/13,.0095),.0032))
def scapula(h=.010):
    """the shoulder blade: a great open fan.  the arm hangs from its narrow end at 0,0,0"""
    c=Clay(seed=12,lump=.011,stri=.0035,strif=26,pit=.004,chip=.008,crack=.009);A=np.linspace(-62,62,9)
    for k,a in enumerate(A):r=.86-.10*abs(a/62)**2;d=np.array([math.sin(math.radians(a)),0,math.cos(math.radians(a))]);s=np.array([d[2],0,-d[0]]);c.tube([d*.03+(0,0,0),d*.30+(0,.012,0),d*.62+(0,.03,0),d*r+(0,.05,0)],[.055,.085,.13,.17],[.048,.030,.019,.022],up=(0,1,0),k=.05,n=2.6,cap=.03,m=26)
    c.lump((0,0,-.01),(.075,.10,.13),k=.06);c.scoop((0,-.01,-.12),(.06,.075,.10),k=.03);c.tube([(.05,.02,.04),(.24,.055,.10),(.36,.07,.09)],[.045,.04,.03],[.02,.017,.015],up=(0,1,0),k=.04,cap=.03);return c.mesh(h)
def sternum(h=.009):
    c=Clay(sym=.01,seed=50);c.tube([(.24,0,0),(.12,0,0),(-.05,0,0),(-.30,0,-.01),(-.52,0,0)],[.16,.26,.20,.085,.05],[.035,.045,.045,.035,.025],k=.05,cap=.05);c.scoop((.30,0,0),(.09,.2,.09),k=.05);return c.mesh(h)
def hipbone(h=.006):
    c=Clay(seed=66,lump=.007);c.tube([(-.20,0,0),(-.07,.025,0),(.04,.03,.005),(.21,-.01,0)],[.022,.032,.036,.020],[.016,.020,.022,.014],cap=.03);c.tube([(.0,.03,0),(-.01,.085,-.01)],[.03,.018],[.016,.012],k=.04,cap=.02);return c.mesh(h)
# ═════ all of it, together
def bones(fine=1.,verbose=True):
    """every mesh, carved once and kept.  {name: Mesh}"""
    f=f'{BUILD}/whale_{fine:g}.pkl';src=open(os.path.abspath(__file__)).read().split('# ═════ all of it, together')[0]+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine','sculpt.cpp')).read()
    if os.path.exists(f):
        k,B=pickle.load(open(f,'rb'))
        if k==hash_(src):return B
    B={}
    for i in range(N):B[f'v{i}']=vertebra(i,.0066/fine)
    for i in range(32,46):B[f'c{i}']=chevron(i,.0055/fine)
    for j in range(14):B[f'r{j}']=rib(j,.0066/fine)
    B['skull']=skull(.0075/fine);B['jaw']=jaw(.0085/fine);B['blade']=scapula(.0080/fine);B['breast']=sternum(.008/fine);B['hip']=hipbone(.005/fine)
    for k,a in enumerate(arm()):B[f'a{k}']=armbone(a,100+k*1.7,max(min(a[3]/15,.0075),.0032)/fine)
    pickle.dump((hash_(src),B),open(f,'wb'),protocol=4)
    if verbose:print(f'{len(B)} different bones, {sum(len(m.f) for m in B.values()):,} triangles')
    return B
def hash_(s):import hashlib;return hashlib.md5(s.encode()).hexdigest()
class Curve:
    """a line through space with a smooth frame along it: forward, left, up"""
    def __init__(s,P,n=400,roll=0.,up=(0,0,1)):
        C=spline(P,n);s.C=C;s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];f=-unit(np.gradient(C,axis=0));u=np.broadcast_to(np.asarray(up,float),f.shape);y=unit(np.cross(u,f));z=np.cross(f,y);r=np.radians(np.interp(np.linspace(0,1,n),np.linspace(0,1,len(roll)),roll) if np.ndim(roll) else np.full(n,roll))[:,None];s.F=np.stack([f,y*np.cos(r)+z*np.sin(r),z*np.cos(r)-y*np.sin(r)],2)   # columns x y z
    @classmethod
    def made(k,C,F):
        s=k.__new__(k);s.C=C;s.F=F;s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];return s
    def at(s,d):
        p=np.array([np.interp(d,s.L,s.C[:,k]) for k in range(3)])
        if d<0:p=s.C[0]+s.F[0][:,0]*-d
        if d>s.L[-1]:p=s.C[-1]-s.F[-1][:,0]*(d-s.L[-1])
        F=np.stack([[np.interp(d,s.L,s.F[:,i,j]) for j in range(3)] for i in range(3)]);x=unit(F[:,0]);y=unit(F[:,1]-x*(F[:,1]@x));return p,np.stack([x,y,np.cross(x,y)],1)
def rot(ax,deg):a=math.radians(deg);c,s=math.cos(a),math.sin(a);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
FLIP=np.diag([1.,-1.,1.])
REST=dict(spine=[(0,0,1.10),(-.75,.03,1.56),(-1.9,.10,2.04),(-3.3,.22,2.30),(-4.9,.34,2.26),(-6.6,.30,1.90),(-8.3,.02,1.40),(-9.9,-.55,.95),(-11.3,-1.30,.62),(-12.5,-2.25,.42),(-13.1,-2.9,.36)],head=(25.,-4.,3.),gape=4.,
    floor=.11,arm=[[(0,0,0),(-.22,.50,-.30),(-.62,1.25,-.52),(-1.25,2.10,-.62),(-2.1,2.95,-.66),(-3.1,3.55,-.68)],[(0,0,0),(-.38,.46,-.32),(-1.05,1.02,-.52),(-1.95,1.60,-.62),(-3.0,2.10,-.66),(-4.1,2.40,-.68)]])
def rib_move(j,b,fan=0.):
    """a breath: each rib swings out and forward about its own head, the long middle ones most.  (turn, shift)"""
    k=b*np.interp(j,[0,2,6,10,13],[.35,.8,1.,.9,.6]);R=rot('x',4.6*k)@rot('y',-3.2*k+fan);h=rib_curve(j,9)[0];return R,h-R@h
def place(P=REST):
    """where every bone goes: [(mesh name, 3x3, place, seed)], and the frames other things hang on"""
    c=P.get('curve') or Curve(P['spine'],roll=P.get('roll',0.));O=[];J={};J['breath']=P.get('breath',0.)
    p0,R0=c.at(-.06);h=P['head'];RS=R0@rot('y',-h[0])@rot('z',h[1])@rot('x',h[2]);O.append(('skull',RS,p0+RS@np.array([.05,0,.03])));sk=O[-1];J['skull']=(sk[1],sk[2]);piv=np.array([.14,0,-.66])
    for s in(1,-1):Rj=RS@rot('y',P['gape']);M=np.diag([1.,s,1.]);O.append(('jaw',Rj@M,sk[2]+RS@piv-Rj@piv));J['jaw']=(Rj,O[-1][2])
    J['v']=[]
    for i in range(N):
        p,R=c.at(AT[i]);J['v'].append((p,R));O.append((f'v{i}',R,p))
        if 32<=i<46:q=R@np.array([-LC[i]*.55,0,-HC[i]*.5-.05]);O.append((f'c{i}',R,p+q))
    for j in range(14):
        p,R=J['v'][NC+j]
        Rb,pb=rib_move(j,J['breath'],P.get('fan',0))
        for s in(1,-1):M=np.diag([1.,s,1.]);O.append((f'r{j}',R@M@Rb,p+R@M@pb))
    p,R=J['v'][NC+1];O.append(('breast',R@rot('y',-6),p+R@np.array([.25,0,-1.62-.0])))
    p,R=J['v'][NC+NT+NL-1]
    for s in(1,-1):O.append(('hip',R@np.diag([1.,s,1.]),p+R@np.array([.1,.42*s,-.95-0.])))
    J['arm']=[];p,R=J['v'][NC+2]
    for q,s in enumerate((1,-1)):
        S=np.array([-.02,1.36*s,-1.30]);sh=p+R@S;M=np.diag([1.,s,1.]);Rb=R@M@rot('x',17)@rot('y',-24);O.append(('blade',Rb,sh+R@np.array([0,0,.10])));W=np.array(P['arm'][q],float)*[1,s,1];W=sh+(W@R.T if P.get('armbody') else W);W[:,2]=np.maximum(W[:,2],P.get('floor',-1e9)+.04*np.exp(-np.arange(len(W))*.6)) if 'floor' in P else W[:,2];cv=Curve(W,200,up=R@np.array(P['armup'][q])*1. if P.get('armbody') else P.get('armup',(0,0,1)));cv.L0=cv.L
        J['arm'].append((cv,s));sg=np.sign(cv.at(.1)[1][:,1]@R[:,0])
        for k,a in enumerate(arm()):
            m0,m1=np.array(a[1]),np.array(a[2]);m=(m0+m1)/2;e,F=cv.at(m[0]);out=-F[:,0];front=F[:,1]*sg;up=np.cross(out,front);B=np.stack([out,front,up],1)     # arm space: s, c, n
            O.append((f'a{k}',B,e+B@np.array([0,m[1],0])-B@np.array([m[0],m[1],0])))
    return O,J

# ═════ the harp: 47 strings, as many as a concert harp has.  every rib is strung like a bow; the rest hang in the mouth, from the arch to the jaws
def strings(J):
    """[(top, bottom, which)] longest first, so string 0 is the lowest note.  which: ('rib',j,side) or ('mouth',k,side)"""
    S=[]
    for j in range(14):
        p,R=J['v'][NC+j];Rb,pb=rib_move(j,J.get('breath',0.));C=rib_curve(j,60)@Rb.T+pb
        for s in(1,-1):M=np.diag([1.,s,1.]);S.append((p+R@M@(C[9]+[.0,-.035,-.045]),p+R@M@(C[55]+[.01,-.035,.0]),('rib',j,s)))
    RS,ps=J['skull'];Rj,pj=J['jaw'];Jc=jaw_curve(200)
    for k in range(10):
        x=1.42+k*.292;a=np.interp(x,[1.05,1.35,1.8,2.3,2.8,3.3,3.75,4.1,4.32,4.45],[.40,.42,.40,.355,.30,.235,.170,.110,.070,.030]);y=np.interp(x,[1.05,1.35,1.8,2.3,2.8,3.3,3.75,4.1,4.32,4.45],[.52,.50,.455,.395,.335,.265,.195,.130,.080,.040])+a*.55;d=np.interp(x,[1.05,1.8,2.8,3.75,4.45],[.13,.135,.115,.08,.01])+a*.36+.05;i=int(np.argmin(abs(Jc[:,0]-x-.06)))
        for s in ((1,-1) if k<9 else (1,)):
            M=np.diag([1.,s,1.]) if k<9 else np.diag([1.,0,1.]);S.append((ps+RS@M@np.array([x,y,arch(x)-d]),pj+Rj@(np.diag([1.,s,1.])@(Jc[i]+[0,-.03,.15]) if k<9 else np.array([Jc[-1][0]-.10,0,Jc[-1][2]+.10])),('mouth',k,s)))
    S.sort(key=lambda q:-np.linalg.norm(q[0]-q[1]));return S
GOLD=np.array([1.,.60,.24]);ROSE=np.array([1.,.115,.075]);DEEP=np.array([.16,.42,1.])
def string_colour(k):
    """on a real harp every C is red and every F is dark, so that the player can find the way.  string 0 is a C"""
    return ROSE if k%7==0 else DEEP if k%7==3 else GOLD
