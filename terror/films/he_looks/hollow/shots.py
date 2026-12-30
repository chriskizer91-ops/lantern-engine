"""every kept picture of the Hollow scouting, one function each.   python3 shots.py NAME NAME ...   (python3 shots.py list)"""
import sys,os
HH=os.path.dirname(os.path.abspath(__file__));os.environ['HOLLOW']=os.path.realpath('/home/user/chriskizer91-ops/digital-studio-/terror/places/ready/hollow');os.environ['OUT']=HH+'/out';sys.path.insert(0,HH+'/films/bitcrushed_terror')
exec(open(HH+'/base.py').read(),globals())
FC=A([-.37798,.24540,.76381]);FN=A([.06798,0,.99769]);FS=A([FN[2],0,-FN[0]])          # the fungus on the root: place, which way it faces, sideways
def shelves(hairs=16000):w.thing(3,*join(velvet(FC-FN*.004,FN,.055,1,hairs=hairs),velvet(FC+A([0,.055,0])-FN*.012+FS*.045,FN,.042,2,hairs=hairs),velvet(FC+A([0,-.045,0])-FS*.05,FN,.036,3,hairs=hairs//2)))
def moth(at,head,up,flap=.15,size=1.):w.thing(1,*w.moth.real(at,head,up,flap,size))
def full(n,cam,ex,spp=4,**k):pic(n,cam,ex,spp=spp,lit=None,**k)
def lean(**k):P=crouch(A([.60,.105,1.69]),math.radians(92),lean=.62,hands=[(-.085,-.01,.115),(.085,-.01,.115)],spike=.7,open=1.12,**k);P.gaze=(0,-.45);return P
def bank(S,yd):y=math.radians(yd);P=crouch(S,y);P.gaze=gazeto(P,S+fw(y)*.55+A([0,-.12,0]));him(P);key(P,1.9,side=-.3);return P
def s01a():bank(S1,95);full('01a_creek_front',look((1.865,.313,1.396),(.749,.181,1.683),42,lens=.004,focus=1.27,near=.3),1.15)
def s01b():bank(S2,80);full('01b_creek_tree',look((1.692,.273,2.858),(.747,.214,2.385),46,lens=.004,focus=1.17,near=.3),1.1)
def s01c():
    shelves();P=Tr.Pose(A([-.441,.123,1.009]),-4.208,spike=.6,open=1.1,lean=.06,hands=[(-.09,.05,.10),(.10,.10,.09)]);P.gaze=gazeto(P,FC+FN*.05);him(P);w.lamps([((-.05,.70,1.05),.08,(.40,.36,.32),0.),((.05,.45,.95),.05,(.07,.065,.06),0.)]);pic('01c_he_finds_the_fungus',look((.177,.384,.75),(FC+P.out(P.body((0,.17,.06))))/2,54,lens=.003,focus=.56,near=.08),1.4,spp=4)
def _dive():w.S.sig=.012;P=crouch(S1,math.radians(95));him(P);key(P,2.2,side=0,up=.8,d=.5);T=S1+A([0,.15,0]);return T,A([4.89,20.,3.52])-T     # an open line through the leaves, 20 m up to him
def s02a():T,d=_dive();pic('02a_through_leaves_12m',look(T+d*.60,T+A([.15,0,0]),34,up=(-1,0,0)),1.35)
def s02b():T,d=_dive();full('02b_above_3m',look(T+d*.14,T+A([.22,0,0]),44,up=(-1,0,0)),1.35)
def s03a():water(.5);w.thing(2,*F.put(school()));full('03a_fish_through_water',look((.82,.22,1.44),(1.00,-.04,1.66),36,lens=.003,focus=.38,near=.05),1.2)
def s03b():water(.6,True,.6);w.thing(2,*F.put(school()+[F.at(7,(1.035,-.035,1.555),math.radians(75),size=.075,bend=-.3)]));full('03b_beside_a_fish',look((1.10,-.055,1.455),(1.02,-.045,1.66),62,lens=.0012,focus=.16,near=.015),1.6,5)
def s03c():shelves(20000);w.lamps([(tuple(FC+FN*.22+FS*.12+A([0,.22,0])),.03,(.060,.054,.048),0.),(tuple(FC-FS*.20+A([0,.05,0])+FN*.05),.03,(.010,.008,.014),0.)]);full('03c_fungus_macro',look(FC+FN*.120+FS*.012+A([0,.048,0]),FC+FN*.030+A([0,.004,0]),50,lens=.0006,focus=.085,near=.01),1.35,5)
def s03d():full('03d_gills_from_below',look((-.885,.42,1.945),(-.99,.565,1.73),66,lens=.0014,focus=.24,near=.03),1.05)
def s03e():e=FL+A((-.10,.055,.17));w.lamps([(tuple(e+A([0,.22,.05])),.04,(.055,.050,.043),0.)]);full('03e_trumpet',look(e,FL+A([-.03,0,.03]),44,lens=.0010,focus=.13,near=.02),1.3)
def s03f():u=A([-.45,.62,.62]);u/=np.linalg.norm(u);m=FL+A([-.012,.03,.012]);moth(m,A([.1,.75,-.55]),u,.38);e=m+u*.155+A([.03,-.02,0]);w.lamps([(tuple(e+A([-.05,.2,.05])),.04,(.045,.041,.036),0.)]);full('03f_moth_on_flower',look(e,m,44,lens=.0008,focus=.15,near=.02),1.2)
def s03g():water(.6);full('03g_duckweed',look((1.33,.075,1.90),(1.50,.025,1.72),46,lens=.0010,focus=.25,near=.03),1.35)
def s03h():full('03h_web_and_spider',look((2.60,.96,2.36),(2.79,1.10,2.14),50,lens=.0014,focus=.29,near=.03),1.2)
LEANL=[((1.05,.55,1.70),.10,(1.15,1.03,.92),0.),((.95,.12,1.55),.05,(.14,.14,.14),0.)]
def s04a():water(.8,True,.8);P=lean();him(P);w.lamps(LEANL);w.thing(2,*F.put([F.at(9,(.862,-.045,1.735),math.radians(160),pitch=-.05,roll=.1,size=.065,bend=.4)]));full('04a_from_the_fish',look((.92,-.10,1.66),P.out(P.body((0,.19,.07)))+A([0,-.03,0]),74,near=.01),1.5,5)
def s04b():water(.4);P=lean();him(P);w.lamps(LEANL);full('04b_from_the_water',look((1.06,.05,1.60),P.out(P.body((0,.19,.07)))+A([0,-.03,0]),58,lens=.0025,near=.01),1.25)
def s04c():
    shelves();P=Tr.Pose(FC+FN*.225+A([0,.128-FC[1],0]),math.atan2(-FN[0],-FN[2]),spike=.6,open=1.15,lean=.12);P.gaze=(0,-.05);him(P);w.lamps([(tuple(FC+FS*.16+A([0,.22,0])),.04,(.060,.055,.048),0.),(tuple(FC-FS*.18+A([0,.12,0])),.04,(.020,.018,.016),0.)]);full('04c_from_the_fungus',look(FC+FN*.030+A([0,.022,0])+FS*.082,P.out(P.body((0,.19,.08)))+A([0,-.01,0]),80,lens=.0010,focus=.15,near=.008),1.4,5)
def _claw():
    P=crouch(A([.60,.108,1.69]),math.radians(92),lean=.46,hands=[(-.085,.0,.115),(.050,-.075,.205)],spike=.65,open=1.12);t=P.out(A(P.hands[1])+A([0,-.03,.03]));w.thing(2,*F.put([F.at(9,t+A([.075,-.012,-.03]),math.atan2(-.075,.03),size=.075,bend=.2),F.at(7,t+A([.05,-.03,.075]),math.atan2(-.05,-.075),size=.065,bend=-.3),F.at(12,t+A([.16,-.02,.05]),math.atan2(-.16,-.04),size=.08,bend=.3),F.at(8,t+A([.13,-.05,-.12]),math.atan2(-.13,.12),size=.07,bend=-.2),F.at(11,t+A([.24,-.04,-.05]),math.atan2(-.2,.06),size=.075,bend=.2)]));w.lamps([((1.25,.75,1.45),.10,(.75,.68,.62),0.)]);return P,t
def s05a():P,t=_claw();him(P);water(.5,True,.6);full('05a_claw_and_fish_under',look(t+A([.19,-.05,-.12]),t+A([.03,-.002,.0]),66,lens=.0008,focus=.2,near=.03),1.6,5)
def s05b():P,t=_claw();P.gaze=gazeto(P,t+A([.09,.05,0]));him(P);water(.45);full('05b_claw_in_the_water',look((1.50,.44,1.36),(.76,.125,1.68),46,lens=.002,focus=.78,near=.1),1.25)
ALL=[n[1:] for n in list(globals()) if n[0]=='s' and n[1:3].isdigit()]
if sys.argv[1:]==['list']:print(ALL)
else:
    for n in sys.argv[1:] or ALL:clean();globals()['s'+n]()
