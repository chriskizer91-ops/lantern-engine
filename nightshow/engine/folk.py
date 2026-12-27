"""the family: five people in winter clothes, seen from behind.   draw(X,cam,T,where,light,up,under,yaw)"""
import math,numpy as np,ctypes as ct
from stage import C,P,Cam
p_,i_,f_=ct.c_void_p,ct.c_int,ct.c_float
C.folk.argtypes=[p_,i_,i_,f_,f_,i_,p_,f_,p_,p_,i_,p_,p_]
mix=lambda a,b,t:a+(b-a)*t
V=lambda *a:np.array(a,float)
def nl(v,l):return v*(l/(np.linalg.norm(v)+1e-9))
# rgb, cloth, sheen
NAVY=(.055,.075,.14,2,.55);RED=(.34,.045,.040,2,.70);OLIVE=(.13,.15,.065,2,.55);TEAL=(.03,.20,.22,1,.75);SUN=(.62,.34,.035,1,.75)
JEAN=(.045,.060,.115,5,.35);DARK=(.035,.035,.045,5,.35);TAN=(.17,.115,.065,5,.35);BOOT=(.055,.035,.022,0,.5);SKIN=(.42,.25,.17,0,.35)
# who: size, width, what they wear, what the arms do at rest (left, right), how they take part
WHO=[dict(x=0.,h=1.03,w=1.12,coat=NAVY,hem=.76,puff=0,trs=JEAN,hat='cap',hatc=(.16,.16,.18,4,.6),hair=(.05,.032,.022,3,.5),scarf=None,rest=('kid','pocket'),ph=.3,late=.25,jump=.3,one=1,sp=1.),
     dict(x=.80,h=.955,w=.90,coat=RED,hem=.50,puff=0,trs=DARK,hat='long',hatc=None,hair=(.12,.055,.024,3,.7),scarf=(.60,.52,.42,4,.8),rest=('pocket','down'),ph=1.9,late=.35,jump=.2,one=0,sp=1.1),
     dict(x=1.52,h=.945,w=.94,coat=OLIVE,hem=.80,puff=0,trs=DARK,hat='cap',hatc=(.55,.30,.04,4,.7),hair=(.09,.045,.022,3,.5),scarf=None,rest=('pocket','pocket'),ph=4.,late=.15,jump=.7,one=2,sp=1.2),
     dict(x=-.74,h=.82,w=.88,coat=TEAL,hem=.80,puff=1,trs=TAN,hat='short',hatc=None,hair=(.10,.055,.028,3,.6),scarf=(.55,.10,.05,4,.7),rest=('hand','down'),ph=5.,late=.08,jump=.9,one=0,sp=1.2),
     dict(x=-1.36,h=.70,w=.90,coat=SUN,hem=.78,puff=1,trs=JEAN,hat='pom',hatc=(.62,.05,.045,4,.8),hair=(.12,.065,.032,3,.6),scarf=None,rest=('down','hand'),ph=2.4,late=.02,jump=1.,one=0,sp=1.35)]
def pose(q,T,u,world):
    """rows for the painter.  u: arms 0 down .. 1 in the air.  world: how to turn a place beside us into our own space"""
    R=[];M=[]
    def mat(c):M.append([*c[:3],c[3],c[4],0,0,0]);return len(M)-1
    def cone(m,a,b,ra,rb,k=.03,z=1.):R.append([*a,*b,ra,rb,m,k,z,0,0,0,0,0])
    def egg(m,a,r,tilt=0.,k=.03):R.append([*a,*r,tilt,0,m,k,1,1,0,0,0,0])
    def cut(m,y,sgn,wave=0.):R.append([0,y,0,0,0,0,sgn,wave,m,0,1,2,0,0,0,0])
    w=q['w'];ph=q['ph'];sx=.010*math.sin(T*1.1+ph)+.006*math.sin(T*.63+ph*2);px=.020*math.sin(ph*3)+.006*math.sin(T*.5+ph);hs=1+(1-q['h'])*.75;br=.004*math.sin(T*1.9+ph)
    look=.32+.10*math.sin(T*.37+ph)+.12*u;turn_=.05*math.sin(T*.41+ph*1.7);bend=.030*(math.sin(ph*5)>0)
    t=mat(q['trs']);egg(t,(px,.88,.0),(.138*w,.11,.096))
    for s in(-1,1):kn=V(s*.092*w+px*.5,.49,-.012-(bend if s>0 else 0));an=V(s*(.102+.012*math.sin(ph))*w,.10,.022);cone(t,(s*.080*w+px,.88,.005),kn,.088*w,.064*w,.05);cone(t,kn,an,.064*w,.056*w,.03)
    cut(t,q['hem']+.075,-1.)
    b=mat(BOOT)
    for s in(-1,1):x=s*(.102+.012*math.sin(ph))*w;cone(b,(x,.15,.022),(x,.05,.022),.056,.056,.02);cone(b,(x,.045,.030),(x+s*.022,.036,-.135),.050,.042,.03)
    c=mat(q['coat']);hem=q['hem'];cx=lambda y:mix(px,sx,(y-.8)/.6)
    cone(c,(-.150*w+sx,1.395,.0),(.150*w+sx,1.395,.0),.064,.064,.06);egg(c,(sx,1.31,.010),(.195*w+br,.135,.118+br),0,.07);cone(c,(sx,1.30,.004),(cx(1.05),1.05,.004),.160*w+br,.150*w,.07,.74);cone(c,(cx(1.05),1.05,.004),(px,hem-.02,.008),.150*w,(.180+.050*(1.0-hem))*w,.05,.84)
    if not q['puff']:egg(c,(sx,1.425,.088),(.108,.058,.052),.3,.03)
    else:cone(c,(-.06+sx,1.452,.025),(.06+sx,1.452,.025),.062,.062,.04)
    cut(c,hem,1.,.006)
    hands=[]
    for s,rest in zip((-1,1),q['rest']):
        sh=V(s*.185*w+sx,1.385,.0);el=V(s*.262*w+sx,1.125,.030);wr=V(s*.250*w+sx,.885,-.045)
        if rest=='pocket':el=V(s*.300*w+sx,1.130,.060);wr=V(s*.205*w+sx,.945,-.075)
        if rest=='kid':el=V(-.40,1.235,.03);wr=V(-.585,1.075,.075)                              # a hand on the smaller one's shoulder
        if rest=='hand':wr=world(s);el=(sh+wr)/2+V(-s*.01,-.04,.07)
        uu=u*(1. if q['one']==0 or (q['one']==1)==(s==1) else 0.);a=uu*uu*(3-2*uu);wv=.06*math.sin(T*6.5*q['sp']+ph+s)
        e2=V(s*.315*w+sx,1.585,-.045);w2=V(s*(.235+.12*q['jump'])*w+sx+wv,1.86,-.075);L1=mix(np.linalg.norm(el-sh),.272,a);L2=mix(np.linalg.norm(wr-el),.262,a);eb=el*(1-a)+e2*a+V(s*.17,0,-.05)*4*a*(1-a);eb=sh+nl(eb-sh,L1);wb=wr*(1-a)+w2*a+V(s*.12,0,-.10)*4*a*(1-a);wb=eb+nl(wb-eb,L2)
        cone(c,sh,eb,.064,.055,.045);cone(c,eb,wb,.055,.047,.03);hands.append((s,eb,wb,rest,a))
    g=mat((q['hatc'] or q['scarf'] or (.06,.06,.07,4,.5)))
    for s,eb,wb,rest,a in hands:
        if rest=='pocket' and a<.12:continue
        d=nl(wb-eb,1.);m=wb+d*.062;cone(g,wb+d*.012,m,.041,.040,.02,.8);cone(g,wb+d*.030,wb+d*.060+V(-s*.036,0,-.018),.020,.017,.015)
    if q['scarf']:
        f=mat(q['scarf']);egg(f,(sx,1.468,.012),(.094,.050,.088),.12,.03);cone(f,(sx+.040,1.455,.092),(sx+.062+.01*math.sin(T*1.3),1.15,.140),.026,.031,.02,.55)
    hc=V(sx*1.5+.0,1.640,.006+.055*look*.6)
    k=mat(SKIN);cone(k,(sx,1.43,.012),(hc[0],1.60,.012),.052,.050,.02);egg(k,hc,(.075*hs,.106*hs,.092*hs),-look,.02)
    for s in(-1,1):egg(k,hc+V(s*.077*hs,-.004,.004),(.012,.030*hs,.020*hs),-look,.01)
    h=mat(q['hair']);up=V(0,math.cos(look),math.sin(look))                                     # the crown of a head that looks up leans back
    if q['hat']=='long':egg(h,hc+V(0,.020,.014),(.086*hs,.106*hs,.100*hs),-look,.03);cone(h,hc+V(0,.02,.040),(sx*1.2+.012*math.sin(T*.9+1),1.335,.112),.088,.078,.05,.62);cone(h,hc+V(-.03,-.04,.055),(sx-.055,1.29,.110),.055,.034,.04,.6);cone(h,hc+V(.03,-.04,.055),(sx+.060,1.31,.108),.055,.036,.04,.6)
    else:e_=.90 if q['hat'] in('cap','pom') else 1.;egg(h,hc+V(0,.014,.012),(.082*hs*e_,.104*hs,.099*hs*e_),-look,.02);cut(h,hc[1]-.060*hs,1.,.006);(cut(h,hc[1]+.018,-1.) if q['hat'] in('cap','pom') else None)
    if q['hat'] in('cap','pom'):
        o=mat(q['hatc']);egg(o,hc+up*.030*hs,(.091*hs,.101*hs,.103*hs),-look,.02);cone(o,hc+up*.075*hs,hc+up*.118*hs,.055*hs,.030*hs,.04);R.append([0,0,0,0,0,0,0,0,o,0,1,3,0,0,0,0]);cut(o,hc[1]+.002-.0*hs,1.,.0)
        o2=mat(tuple(np.array(q['hatc'][:3])*.80)+q['hatc'][3:]);egg(o2,hc+up*.016*hs,(.097*hs,.027*hs,.108*hs),-look,.01)
        if q['hat']=='pom':m=mat((.80,.74,.66,6,.9));egg(m,hc+up*.158*hs,(.040,.040,.040),0,.01)
    return np.ascontiguousarray(np.array(R,np.float32)),np.ascontiguousarray(np.array(M,np.float32))
def draw(X,c,T,where,lc,up,under=False,yaw=0.,best=3,sky=(.0050,.0046,.0115)):
    H,W=X.shape[:2];where=np.asarray(where,float);lc=np.asarray(lc,float);U=-1. if under else 1.
    pl=lambda q:where+V(q['x']*math.cos(yaw),0,q['x']*math.sin(yaw));order=sorted(range(len(WHO)),key=lambda i:-abs(WHO[i]['x']))
    # two that hold hands meet in the middle
    A,B=WHO[4],WHO[3];mid=V((A['x']+B['x'])/2,.60,-.03)
    for i in order:
        q=WHO[i];u=float(up(q));jy=.15*abs(math.sin(T*5.2*q['sp']+q['ph']))*u*(q['jump']>.45);at=pl(q);at[1]=jy;d=V(at[0]-c.px,at[1]*U+.9*U-c.py,at[2]-c.pz);z=d@V(c.fx,c.fy,c.fz)
        if z<.8:continue
        k=c.f/z;sx=c.cx+k*(d@V(c.rx,c.ry,c.rz));sy=c.cy-k*(d@V(c.ux,c.uy,c.uz));r=k*1.25*q['h'];rx=k*.72*q['h'];x0,y0=max(0,int(sx-rx)),max(0,int(sy-r));x1,y1=min(W,int(sx+rx)+1),min(H,int(sy+r)+1)
        if x1-x0<2 or y1-y0<2:continue
        R,M=pose(q,T,u,lambda s:V((mid[0]-q['x'])/q['h'],mid[1]/q['h'],mid[2]/q['h']));w,h=x1-x0,y1-y0;O=np.empty((h,w,4),np.float32);L=np.array([*(lc*1.05),0,.34,-.94,*sky,*(lc*.11+np.array([.0022,.0017,.0045])),*(lc*.035+np.array(sky)*.45)],np.float32);a=np.array([*at,yaw,q['h']],np.float32)
        C.folk(P(O),w,h,float(x0),float(y0),1 if under and H<1500 else 2 if under or k*q['h']*1.75>420 else best,ct.byref(c),U,P(a),P(R),len(R),P(M),P(L));O=np.nan_to_num(O,nan=0.,posinf=0.,neginf=0.);Q=X[y0:y1,x0:x1];Q*=1-O[...,3:];Q+=O[...,:3]
