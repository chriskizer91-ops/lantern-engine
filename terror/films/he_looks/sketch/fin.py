exec(open('/tmp/claude-0/s/937269759220/scratchpad/quality/spore.py').read())
which=sys.argv[1];OUTP='/tmp/claude-0/s/937269759220/scratchpad/sketch/pic'
BALL=dict(squash=.80,lean=.24,lift=-.03,hands=[(-.060,.050,.128),(.060,.050,.128)],feet=[(-.070,.0,.075),(.070,.0,.075)],spike=.55)
def add(t,cam,ex=1.2,spp=3,dst=None,am=1.,lit=(640,360),near_=None):
    w.commit();x=w.shot(cam,1280,720,spp,lit=lit)
    if dst is not None:x=dust(x,cam,dst[0],dst[1],amt=am)
    cv2.imwrite(f'{OUTP}/{t}.png',grade(x,ex,grain=0.)[...,::-1]);print(t,flush=True)
def air(N,lo,hi,seed=5):
    r=np.random.default_rng(seed);lo,hi=A(lo),A(hi);p_=lo+(hi-lo)*r.random((N,3));q=.5+.5*np.sin(p_@A([2.1,1.3,1.7])+1.3*np.sin(p_@A([1.1,2.9,-2.2]))+2*np.sin(p_@A([-1.7,.8,2.6])));k=r.random(N)<q**2.2;return np.c_[p_[k],np.full(k.sum(),.45)]
y=math.radians(95);SUN=A(list(w.S.sun))
if which=='peak':
    clean();w.mood('morning',**{**MORN,'sunc':(62.,35.,12.),'fogc':(.40,.25,.24),'sig':.055,'g':.74});AIR=air(420000,(-3,.05,-3.2),(3,2.4,3.4))
    P=Tr.Pose(A([-.36,.123,1.05]),math.radians(110),**{**BALL,'lean':-.12});P.gaze=(0,.6);him(P)
    for n,e,t,f in(('peak_a',(.2,.50,3.6),(-.3,.95,-.6),66),('peak_b',(-.10,.42,1.75),(1.6,.75,-1.3),66)):add(n,look(A(e),A(t),f,lens=.001,focus=2.2,near=.25),1.0,3,(AIR,SUN*40),am=70.)
    clean();P=crouch(S1,y,**{**BALL,'squash':.90,'lean':-.42,'spike':.7,'open':1.18});P.gaze=(.12,.75);him(P);key(P,1.7,side=-.3,up=.6);e=A([1.62,.20,1.30]);add('tipback',look(e,S1+A([.06,.17,0]),34,lens=.004,focus=float(np.linalg.norm(e-S1)-.08),near=.25))
    clean();o,_=w.ground(-.62,1.72,.30);at=A([-.62,o[1],1.72]);P=Tr.Pose(at,math.radians(-110),**{**BALL,'lean':-.12,'squash':.9});him(P);w.lamps([((-.36,.46,1.43),.08,(.24,.22,.19),0.)]);e=A([-.10,.30,1.15]);add('toadstools',look(e,A([-.85,.38,1.72]),56,lens=.002,focus=float(np.linalg.norm(e-at)),near=.30))
if which=='night':
    clean();w.mood('night');w.gain(0,.6);w.gain(1,1.1);w.gain(2,.55);P=crouch(S1,y,**{**BALL,'open':1.0});P.gaze=gazeto(P,S1+fw(y)*.6+A([0,-.14,0]));him(P);key(P,.085,side=-.3);e=A([2.55,.31,1.97]);cam=look(e,A([.50,.385,1.50]),46,lens=.0035,focus=float(np.linalg.norm(e-S1)-.08),near=.3);add('night_open',cam,2.4)
    P=crouch(S1,y,**{**BALL,'open':.02});P.gaze=(0,-.5);him(P);key(P,.03,side=-.3);add('night_shut',cam,2.4)
    clean();w.mood('night');w.gain(0,.8);w.gain(1,1.4);water(.75,True,.6);w.thing(2,*F.put([F.at(8,(1.02,-.075,1.66),math.radians(95),size=.085,bend=.08),F.at(9,(1.14,-.085,1.76),math.radians(80),size=.08,bend=-.06),F.at(11,(1.10,-.055,1.52),math.radians(110),size=.08,bend=.05),F.at(7,(1.25,-.09,1.62),math.radians(100),size=.085,bend=0.)]));w.lamps([((1.05,.40,1.55),.05,(.05,.075,.13),0.)]);add('fish_asleep',look((1.00,-.060,1.38),(1.06,-.072,1.70),52,lens=.0008,focus=.28,near=.02),2.6,3,lit=None)
    clean();P=Tr.Pose(A([-.441,.123,1.009]),2.2,**BALL);him(P);add('tree',look(A([1.9,.35,2.3]),A([-1.0,1.25,.2]),62,lens=.002,focus=2.,near=.3))
    m0=c0+A([0,.17,0])+s0*.02;o=w.probe([m0+n0*.2],-n0)[0];m0=o[:3].astype(float);nn=o[3:6].astype(float);w.thing(0);w.commit();w.thing(1,*w.moth.real(m0+nn*.012,(.15,1,0),nn,.10,1.45));e=m0+nn*.20+s0*.06+A([0,-.03,0]);w.lamps([(tuple(e+A([-.10,.12,.05])),.04,(.060,.056,.05),0.)]);add('moth',look(e,m0+A([.01,0,0]),42,lens=.001,focus=.19,near=.075),1.05,4,lit=None)
if which=='side':
    clean();ST=stair(hairs=12000);w.commit();starts=[(p_+n0*.004+A([0,-.004,0]),R) for p_,R in zip(ST,(.064,.058,.046,.034))];LP,v=suns(-6,12,1.2);SP=spores(starts,320000,fall=.30);w.gain(0,.05);w.gain(1,.26);w.gain(2,.22);SUNL=(tuple(LP),.030,(9.,5.4,2.5),0.)
    def at_(u,r=.375):h=n0*math.cos(math.radians(-6))-s0*math.sin(math.radians(-6));q=c0+h*r-s0*.34*u;q[1]=.123;P=Tr.Pose(q,math.atan2(-(q-c0)[0],-(q-c0)[2]),**{**BALL,'squash':.86,'lean':.12,'spike':.8});return P
    cam=look(c0+n0*.43+A([0,.10,0])+s0*-.05,c0+A([0,.012,0])+s0*.01,42,lens=.0012,focus=.40,near=.235)
    for t,u in(('pov_shadow',0.),('pov_half',.42),('pov_lit',1.)):him(at_(u));w.lamps([SUNL]);add(t,cam,1.25,3,(SP,LP),am=4.5,lit=None)
    e=c0+s0*.26+n0*.10+A([0,.02,0]);w.thing(0);add('dust',look(e,c0+n0*.055-s0*.05+A([0,.005,0]),46,lens=.0010,focus=.27,near=.03),1.2,4,(SP,LP),2.0,lit=None)
    q=c0+n0*.27-s0*.26;q[1]=.123;P=Tr.Pose(q,math.radians(118),**{**BALL,'lean':.10,'squash':.86,'open':1.05});P.gaze=(.75,-.25);him(P);w.lamps([SUNL,(tuple(q+s0*.55+n0*.05+A([0,.42,0])),.08,(.20,.18,.155),0.)]);e=A([.177,.384,.75]);add('beside',look(e,A([-.44,.25,.93]),52,lens=.0018,focus=.62,near=.09),1.2,4,(SP,LP),2.4,lit=None)
if which=='fish':
    LK=[((1.05,.55,1.70),.10,(1.15,1.03,.92),0.),((.95,.12,1.55),.05,(.14,.14,.14),0.)]
    for t,op in(('from_fish',1.12),('from_fish_shut',.03)):
        clean();water(.8,True,.8);P=crouch(A([.60,.105,1.69]),math.radians(92),lean=.62,hands=[(-.125,.010,.080),(.125,.010,.080)],spike=.7,open=op);P.gaze=(0,-.45);him(P);w.lamps(LK);w.thing(2,*F.put([F.at(9,(.862,-.045,1.735),math.radians(160),pitch=-.05,roll=.1,size=.065,bend=.4)]))
        P0=crouch(A([.60,.105,1.69]),math.radians(92),lean=.62);add(t,look((.92,-.10,1.66),P0.out(P0.body((0,.19,.07)))+A([0,-.03,0]),74,near=.01),1.5,4,lit=None)
if which=='gold':
    clean();w.mood('morning',**{**MORN,'sunc':(74.,42.,14.),'fogc':(.46,.29,.24),'sig':.055,'g':.76});AIR=air(700000,(-2.6,.05,-3.0),(2.8,2.2,3.0))
    for n,e,t,f in(('peak_a',(.2,.50,3.6),(-.3,.95,-.6),66),('peak_b',(-.10,.42,1.75),(1.6,.75,-1.3),66)):add(n,look(A(e),A(t),f,lens=.0,focus=2.2,near=.25),1.25,3,(AIR,SUN*40),am=900.)
if which=='empty':
    clean();w.thing(2);src=open(HH+'/shots.py').read();i=src.index('def s03b');k=src[i:src.index('def s03c')];print(k)
    c_=k[k.index("look("):];c_=c_[:c_.index(",near")]+",near=.02)";water(.6,True,.6);add('creek_empty',eval(c_),1.4,3,lit=None)
