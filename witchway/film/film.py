"""Follow Me Down: Io walks through Wickhollow at night, picks a moonpetal and shares it.
   the shots: where the camera is, who moves, what is said. Times are film seconds; the cuts sit on the bars of the song (music.py)
   F=Film(); F.picture(t) -> the finished picture"""
import sys,os,re,math,time,copy,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'..','engine'),HERE]
import moon as M,look as K,town,witch,folk,plants,game,music
from shapes import place,unit
NF=168; FPS=24; W,H=1920,816; ss=lambda a,b,x: float(K.ss(a,b,x)); mix=lambda a,b,k: np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def wob(t,k,s=1.): return math.sin(t*1.13*s+k*2.1)*.5+math.sin(t*2.07*s+k*4.7)*.3+math.sin(t*3.31*s+k*1.3)*.2
def flick(t,k): return 1+.10*math.sin(t*9.1+k*3.7)*math.sin(t*5.3+k)+.06*math.sin(t*17.3+k*1.9)+.05*math.sin(t*2.1+k*.7)
HERB=np.array([-4.0,0,6.95]); IO_H=(-4.01,6.55); SMITH=(-4.0,-5.75)    # the moonpetal, where Io kneels, where Hilde stands
CUT=[0.,6.42,9.38,15.04,18.04,21.04,24.04,27.04,30.04,33.04,36.04,39.04,42.04,45.04,48.03,51.03,54.02,60.02,music.LONG]
def take(name,path,to,frm=0.,yaw=None,moves=(),rest='Walk',**k): return dict(name=name,fps=FPS,**{'from':frm},to=to,path=[list(map(float,p)) for p in path],moves=[list(q) for q in moves],rest=rest,**({'yaw':yaw} if yaw else {}),**k)
TAKES=[
 take('boots',[[-1,6.75,15.75],[0,6.45,15.05],[1.5,6.0,14.05],[3.2,5.45,12.9]],3.2),
 take('gate',[[-1,5.6,13.2],[0,5.25,12.55],[2,4.45,11.3],[4,3.9,9.95],[6,3.55,8.5]],5.8,rest='Walk with fire',look=[[0,0],[1.5,.35],[3.2,.35],[4.2,-.3],[5.8,-.3]]),
 take('west',[[-1,3.0,6.9],[0,2.3,6.75],[1.5,1.2,6.6],[3.2,0.0,6.5]],3.2,rest='Walk with fire',look=[[0,0],[.8,-.35],[2.2,-.2],[3.,.2]]),
 take('pass',[[-1,2.6,6.8],[0,1.9,6.7],[1.5,.8,6.55],[3.2,-.45,6.5]],3.2,rest='Walk with fire',look=[[0,0],[1.,.4],[3.,.45]]),
 take('far',[[-1,8.1,.6],[0,7.4,.6],[1.5,6.3,.6],[3.2,5.05,.6]],3.2,rest='Walk with fire'),
 take('kneel',[[-9,*IO_H],[9,*IO_H]],6.3,yaw=[[-9,0],[9,0]],moves=[[0,'Gather herbs']],rest='Stand',pre=2.5),
 take('hold',[[-9,-4.35,6.25],[9,-4.35,6.25]],3.3,yaw=[[-9,.32],[9,.32]],rest='Walk with fire',look=[[0,.25],[1.2,.25],[2.4,-.1],[3.3,-.1]],nod=[[0,.12],[1.2,.12],[2.4,-.10],[3.3,-.10]],step=[[0,.12]]),
 take('arrive',[[-1,-3.3,-1.75],[0,-3.55,-2.45],[1,-3.76,-3.20],[2,-3.945,-3.84],[3,-4.,-4.05],[4,-4.,-4.05],[5,-4.,-4.05]],3.3,rest='Walk with fire',step=[[1.7,1],[2.7,.12]]),
 take('listen',[[-9,-4.0,-4.05],[9,-4.0,-4.05]],9.3,yaw=[[-9,math.pi],[20,math.pi]],rest='Walk with fire',look=[[0,0],[3,.05],[5,-.05]],nod=[[0,-.12],[4,-.08],[9,-.12]],step=[[0,.12]]),
 take('share',[[-9,-4.0,-4.05],[9,-4.0,-4.05]],5.4,yaw=[[-9,math.pi],[20,math.pi]],moves=[[-.7,'Moonlight']],rest='Walk with fire'),
 take('away',[[-1,5.0,10.1],[0,4.85,9.4],[1.3,4.65,8.5],[2.6,4.45,7.7],[4.0,4.45,7.66],[5.0,4.45,7.64],[5.3,4.44,7.60],[6.3,4.33,7.05],[9.,3.9,5.0]],17.3,yaw=[[-1,math.pi+.13],[1.9,math.pi+.13],[2.9,math.pi+.80],[4.2,math.pi+.80],[5.2,math.pi+.13],[20,math.pi+.13]],moves=[[1.15,'Glance back'],[5.2,'Walk with fire']],rest='Walk with fire',step=[[2.4,1],[2.9,0],[4.0,0],[4.5,1]]),
]
# nothing grows this close to the lens: x y z and how far
LENS=[(*mix((3.98,.74,11.75),(3.93,.78,11.05),k),1.15) for k in(0,.5,1)]+[(*((1-k)**2*np.array([3.93,.78,11.05])+2*k*(1-k)*np.array([6.1,5.5,11.5])+k*k*np.array([6.1,9.2,22.])),.9) for k in(.05,.1,.2,.3,.45,.6)]+[(*mix((5.95,.92,15.1),(4.55,1.62,11.7),k),.55) for k in(0,.33,.66,1)]+[(*mix((6.55,.15,16.1),(6.45,.17,15.6),k),.5) for k in(0,1)]
GIVE=dict(boots=0,away=0,share=0)   # where her arms swing or hang, the cloak lies over them; anywhere else it makes room
def lines():
    """the words are the game's own: the title poem and what Hilde says. Read from his game, never kept here"""
    import json; from paths import TITLES
    I=json.load(open(TITLES+'/overlays.json'))['_intro_lines']; D=json.load(open(game.G+'/rules.bin')); D=(D.get('D') or next(v['D'] for v in D.values() if isinstance(v,dict) and 'D' in v))['hilde']; herbs,poem=' '.join(I[4:7]).replace("'",'’').split('... '); a,b=poem.split(', ',1); parts=lambda t: re.findall(r'[^.!?]+[.!?]+',t); q=lambda t: '“'+t.strip().replace("'",'’')+'”'
    g=parts(D['greet'][0]); h=parts(D['thanks'][0]); return [(.9,3.3,I[0]),(3.7,6.2,I[1]),(6.8,9.1,I[2]),(24.3,26.95,herbs+'…'),(27.5,29.8,a+','),(42.15,43.65,q(''.join(g[:2]))),(43.8,47.9,q(''.join(g[3:]))),(48.5,50.8,'…'+b),(51.3,53.8,q(''.join(h[:3]))),(55.6,59.4,I[8],.43)]
SAY=lines()
class Film:
    def __init__(s,fine=1.,say=False,size=(W,H)):
        s.W,s.H=size; s.m=m=M.Moon(); M.D.moon_tune(2,5); s.T=T=town.Town(m,fine,say=say,clear=LENS,paths=[[p[1:] for p in k['path']] for k in TAKES if k['name'].split('@')[0] in('boots','gate','away')]); s.io=witch.Witch(m); s.R={k:(witch.calm(J,s.io.h,s.io.id),E) for k,(J,E) in witch.record(TAKES).items()}; s.R['kneel']=(witch.calm(s.R['kneel'][0],s.io.h,s.io.id,1.5,witch.CLOAK),s.R['kneel'][1]); s.hil=folk.hilde(m); s.ag=folk.Folk(m,'agnes',('body','before_face','hair','before_brow','hat'),ghost=True); s.br=folk.Folk(m,'bram',('body','before_face','hair','cap','moth'),ghost=True)
        m.mat('moonpetal',M.LEAF,rough=.42,spec=.03,trans=.75,em=(.012,.016,.030),grain=.05,gscale=400.); s.fl=[]; y=float(T.ground(HERB[:1],HERB[2:])[0]); s.herb=np.array([HERB[0],y+.005,HERB[2]])
        for i in range(NF+1): s.fl.append(m.put(T.solid(plants.moonpetal(1,i/NF),i<NF),place(s.herb,.35))); m.move(s.fl[-1],on=0)
        s.cutf=m.put(T.solid(plants.moonpetal(1,1.,skip=(0,))),place(s.herb,.35)); m.move(s.cutf,on=0); s.sp=m.put(T.solid(plants.sprig(),True),np.eye(4)[:3]); m.move(s.sp,on=0); s.other=[m.put(T.solid(plants.moonpetal(6+i,o)),place((p[0],float(T.ground(np.array([p[0]]),np.array([p[2]]))[0]),p[2]),(i+3)*1.7)) for i,(p,o) in enumerate((((-5.0,0,6.85),.35),((-3.05,0,6.35),.2),((-5.35,0,6.0),.6)))]
        s.L=[dict(l) for l in T.lamps]; s.dust=np.random.default_rng(8).uniform(0,1,(420,6)); s.last=None; s.n=0; m.commit()
        if say: print('film ready',round(time.time()-T.t,1),'s',flush=True)
    # ---- small tools for the shots
    def io_(s,name,t,lift=.012,knife=True,turn=0.,**face):
        """turn: her head and everything on it, in radians, to her left"""
        J,E=s.R[name]; f=np.clip(t*FPS,0,len(J)-1.001); i=int(f); k=f-i; J=J[i]*(1-k)+J[i+1]*k; e=E[i]*(1-k)+E[min(i+1,len(E)-1)]*k; J=J.reshape(79,3,4).copy(); J[:,1,3]+=lift; s.turned(J,turn); s.io.give=GIVE.get(name,1.); s.io.grow=name=='share'; s.io.slim=name=='kneel'; s.at=s.io.pose(J); s.e=e; 
        if not s.dry: s.io.show(1,knife); s.io.face(**face)
        s.shown['io']=1; s.palm=s.at('haL',np.array([.062,.034,.030])); return s.palm
    def turned(s,J,turn):
        if not turn: return
        B=s.io.U['bones']; i=s.io.id['head']; on=[i]
        for k,b in enumerate(B):
            if b['p'] in on: on.append(k)
        c=J[i,:,:3]@s.io.h[i]+J[i,:,3]; q=np.array([[math.cos(turn),0,math.sin(turn)],[0,1,0],[-math.sin(turn),0,math.cos(turn)]]); J[on,:,:3]=q@J[on,:,:3]; J[on,:,3]=(J[on,:,3]-c)@q.T+c
    def walks(s): return s.e[:3]
    def fire(s,p,k,t,size=.17):
        """the violet flame over her hand"""
        q=p+np.array([0,.035,0]); s.lamps.append((q+[0,.07,0],.035,np.array([.62,.16,1.])*(.42*k*flick(t,3)),.7)); s.fx.append(lambda img,c,z,fo,ap: K.flame(img,c,z,q,size*(.75+.25*k),t,((.36,.03,.95),(.62,.20,1.),(.95,.72,1.)),power=1.9*k,seed=3,focus=fo,ap=ap))
    def bloom(s,i,k): 
        """the plant itself, i 0..1 how far awake"""
        if i is None: return
        j=int(round(np.clip(i,0,1)*NF)); s.want[s.fl[j]]=1; s.petal=max(s.petal,k*5); s.lamps.append((s.herb+[.02,.50,.10],.05,np.array([.42,.55,1.])*k*.6,.5))
    def hand(s,p,k=1.,to=(0,0,1.),tilt=.50,size=1.):
        """the picked flower, standing on her palm, its face turned to the place `to`"""
        d=np.asarray(to,float)-p; X=place(p,math.atan2(d[0],d[2])); c,q=math.cos(tilt),math.sin(tilt); X[:,:3]=X[:,:3]@np.array([[1,0,0],[0,c,-q],[0,q,c]])*size; s.want[s.sp]=1; s.dry or s.m.move(s.sp,X); s.petal=max(s.petal,min(k*3,1.6)); s.lamps.append((p+np.array([.01,.30,.05]),.05,np.array([.46,.58,1.])*k*.7,.6)); s.flower=p+np.array([.01,.17,.02])
    def motes(s,c,r,n,t,col,size=.0022,up=.05,seed=0,k=1.):
        """dust and pollen adrift around c, within r"""
        a=s.dust[seed:seed+n]; p=np.stack([(a[:,0]+t*.012*(a[:,3]-.5)+.012*np.sin(t*.9+a[:,4]*40))%1,(a[:,1]+t*up*(.4+a[:,5])/(2*r[1]))%1,(a[:,2]+t*.012*(a[:,4]-.5)+.012*np.cos(t*.7+a[:,3]*40))%1],1); e=np.minimum(1,np.minimum(p,1-p).min(1)*8); s.dots.add(np.asarray(c)+(p-.5)*2*np.asarray(r),size*(.6+a[:,5]),np.asarray(col)*(e*(.35+.65*np.sin(t*(1+a[:,3]*2)+a[:,4]*30)**2)*k)[:,None])
    def sparks(s,p,t,since,n=90,v=1.,seed=1,dur=1.5,power=1.,every=0.):
        """from the forge: thrown at `since` (or without end, one after another, if every>0)"""
        r=np.random.default_rng(seed); a=r.uniform(0,1,(n,6)); b=since+(a[:,0]**2)*.35 if not every else a[:,0]*every; age=t-b if not every else (t-b)%every; life=dur*(.45+.55*a[:,1]); ok=(age>0)&(age<life); th=a[:,2]*6.283; sp=v*(.5+1.3*a[:,3]); d=1.6; f=(1-np.exp(-d*age))/d; P=np.asarray(p)+np.stack([np.cos(th)*sp*.55*f+.05*np.sin(age*7+a[:,4]*20),(1.1+1.7*a[:,4])*v*f-.45*age**2*(1-.8*(every>0)),np.sin(th)*sp*.55*f+.05*np.cos(age*6+a[:,5]*20)],1); g=(1-age/life).clip(0,1); V=np.stack([np.cos(th)*sp*.55,(1.1+1.7*a[:,4])*v-.9*age,np.sin(th)*sp*.55],1)*np.exp(-d*age)[:,None]; s.dots.add(P[ok],.0036,(np.array([9.,3.4,.8])*(g**.8)[:,None]*power)[ok],V[ok]*.022)
    def flames(s,t,near=30.):
        for i,(p,z,k) in enumerate(s.T.flames):
            if k=='candle': s.fx.append(lambda img,c,zz,fo,ap,p=p,i=i: K.flame(img,c,zz,p,.075,t,power=2.2,seed=i,focus=fo,ap=ap,sway=.7))
        for i,(dx,h,dz) in enumerate(((0,.62,0),(.20,.46,.06),(-.22,.50,.05),(.09,.38,.12),(-.10,.34,.14))): s.fx.append(lambda img,c,zz,fo,ap,q=np.array([-4.60+dx,.96+dz*.4,-8.40+dz]),h=h,i=i: K.flame(img,c,zz,q,h*(1+.12*math.sin(t*3+i*2)),t*1.25,((.95,.18,.02),(1.,.42,.08),(1.,.80,.42)),power=1.3,foot=0,seed=10+i,focus=fo,ap=ap,sway=1.8))
    # ---- the film
    def shot(s,n,t,q):
        """n: which shot, t: seconds since the cut, q 0..1. -> eye, target, field of view, sharp at (a place or metres), softness"""
        g=lambda x,z: float(s.T.ground(np.array([x]),np.array([z]))[0]); lamp=lambda p,c,r=.12,f=0.: s.lamps.append((np.asarray(p,float),r,np.asarray(c,float),f)); io=s.io_; pi=math.pi
        if n==0:   # moon and castle, then down onto the village
            k=ss(.12,1.,q); s.wisps(t,3.7); return mix((7.6,7.6,24),(6.7,5.2,18.6),k),mix((-5.6,29.5,-29),(1.4,4.6,-4.),k),mix(40,42,k),60.,.002
        if n==1:   # boots on wet stone
            p=io('boots',t+.10,knife=False); s.motes((5.8,.5,12),(1.6,.5,2.),50,t,(.9,.6,.3)); lamp((6.0,.9,16.6),(1.1,.75,.42),.25); return mix((6.55,.15,16.1),(6.45,.17,15.6),q),mix((5.45,.45,11.),(5.0,.42,11.),q),33,s.walks()+[0,.25,0],.018
        if n==2:   # through the gate, and there it is
            p=io('gate',t,smile=.5,knife=False); s.fire(p,s.e[4],t); w=s.walks(); k=q; s.motes(w+[0,.9,-1.5],(2.2,.8,2.),70,t,(.9,.6,.3)); return mix((5.95,.92,15.1),(4.55,1.62,11.7),k),mix((4.45,.95,10.),(1.6,1.75,1.),ss(0,1,k)),mix(37,41,k),w+[0,.8,0],.0075
        if n==3:   # her face, by her own light
            p=io('west',t,knife=False,look=(.35*math.sin(t*1.2)+.1,-.05),smile=.55,lid=s.blink(t,1.7)); s.fire(p,s.e[4],t); w=s.walks(); lamp(w+[-1.4,1.5,.9],(.75,.46,.26),.25); s.motes(w+[.3,.9,0],(1.2,.7,.8),50,t,(1.,.65,.3)); return w+mix((-1.62,.92,.34),(-1.42,.98,.40),q),w+[0,.98,.02],33,w+[-.10,1.02,0],.016
        if n==4:   # the dead are up too
            p=io('pass',t,smile=.4,knife=False,turn=-.75*ss(.5,1.5,t)); s.fire(p,2.*s.e[4],t); lamp(s.walks()+[.35,1.5,-1.1],(.34,.22,.30),.15); s.dry or s.br.pose('idle',t+1.); y=g(3.55,1.); a=ss(.0,.35,q)*.9; s.dry or s.br.stand((3.95,y+.04+.015*math.sin(t*1.6),1.30),mix(-1.9,-1.45,q),fade=.92); s.shown['br']=1; lamp((3.95,y+.8,1.30),(.10,.42,.55),.2,.5); s.motes((3.9,.8,1.3),(.6,.8,.6),60,t,(.25,1.,1.3),up=.10); return mix((4.75,1.02,-1.25),(4.95,1.02,-1.0),q),mix((2.0,.80,5.),(1.55,.80,5.),q),36,mix(2.75,7.6,ss(.35,.75,q)),float(mix(.004,.012,ss(.35,.75,q)))
        if n==5:   # from the graves
            io('far',t,smile=.4,knife=False); s.fire(s.palm,2.2*s.e[4],t,.24); lamp(s.walks()+[-.6,1.5,-1.],(.60,.36,.46),.2); s.dry or s.ag.pose('idle',t+2.); y=g(-1.35,-12.); s.dry or s.ag.stand((-1.55,y+.05+.02*math.sin(t*1.3),-11.7),mix(-.35,-.05,q),fade=.95); s.shown['ag']=1; lamp((-1.55,y+.7,-11.7),(.12,.5,.65),.2,.6); s.motes((-1.6,y+.6,-11.9),(.9,.7,.8),70,t,(.25,1.,1.3),up=.09); return mix((-2.75,y+.95,-15.1),(-2.45,y+1.02,-14.5),q),mix((-1.15,y+.50,-9.),(-1.35,y+.42,-9.),q),38,1/mix(1/3.2,1/15.,ss(.42,.78,q)),.0075
        if n==6:   # the moonpetal wakes
            o=.45*ss(.08,1.,q)+.55*ss(.08,1.,q)**1.6; s.bloom(min(o,1-1/NF),.02+.16*o*o); f=s.herb; lamp(f+[-1.1,1.5,-1.6],np.array([.55,.72,1.35])*(.25+1.1*ss(0,.35,q)),.05,.5); s.motes(f+[0,.35,0],(.45,.35,.35),110,t,(.5,.7,1.5),size=.0011,up=.045,k=.3+.9*o); return f+mix((.50,.36,.70),(.38,.42,.72),q),f+mix((.0,.285,.02),(.01,.315,.02),q),28,f+[.02,.34,.05],.030
        if n==7:   # she kneels to it
            p=io('kneel',mix(.05,1.35,q)**1.,smile=.6,look=(0,.8),lid=.18); s.bloom(1.,.17); f=s.herb; s.motes(f+[0,.45,0],(.8,.5,.6),110,t,(.5,.7,1.5),size=.0014,up=.05); lamp(f+[.9,.7,.5],(.16,.13,.18),.2); return f+mix((.75,.34,.98),(.62,.36,1.00),q),f+mix((-.02,.74,-.30),(-.02,.52,-.30),ss(-.15,.75,q)),41,mix(1.1,1.42,ss(.1,.7,q)),.012
        if n==8:   # its light on her face
            p=io('kneel',mix(1.15,2.05,q),smile=mix(.6,.95,ss(.2,.8,q)),look=(.0,mix(.95,.7,q)),lid=max(.12,s.blink(t,1.3)),brow=.35,nose=.3); s.bloom(1.,.20); f=s.herb; h=s.at('head'); s.motes(f+[0,.5,0],(.5,.35,.4),90,t,(.5,.7,1.5),size=.0010,up=.05); lamp(f+[.55,.45,.30],(.05,.055,.075),.15); s.lamps.append((h+[.05,-.10,.42],.06,np.array([.46,.58,1.])*.055,0.)); return f+mix((.24,.44,.50),(.19,.47,.46),q),h+[0.02,.135,.04],33,h+[.03,.13,.19],.013
        if n==9:   # cut and lifted
            u=mix(1.55,2.62,ss(.0,1.,q)*.35+q*.65); p=io('kneel',u,smile=.8,look=(.1,.8),lid=.15); f=s.herb; c=ss(2.18,2.28,u); 
            if c<=0: s.bloom(1.,.18)
            else: v=ss(2.18,2.55,u); s.want[s.cutf]=1; q0=s.palm+[-.01,.01,.0]+np.array([-.051,-.073,-.009])*(1-v); s.hand(q0,.155+.045*v,f+[.2,.5,.9],.15,.935+.065*v); l=s.lamps[-1]; s.lamps[-1]=(mix(f+[.02,.50,.10],l[0],v),)+tuple(l[1:]); s.petal=.9-.3*v; s.lamps.append((f+[0,.3,.05],.03,np.array([.42,.55,1.])*.08*v,.4))   # from its stem into her hand
            s.motes(f+[.05,.4,0],(.45,.4,.35),120,t,(.5,.7,1.5),size=.0011,up=.08,k=1.+1.2*c); lamp(f+[.9,.8,.6],(.14,.12,.16),.2); return f+mix((.12,.52,.92),(.22,.56,.90),q),mix(f+[.03,.305,-.05],f+[.12,.345,-.12],ss(.4,1.,q)),34,s.palm+[0,.04,.05],.022
        if n==10:   # it is quiet. she holds it up
            p=io('hold',t,smile=.7,look=(mix(.6,.1,ss(.35,.6,q)),mix(.35,-.15,ss(.35,.6,q))),lid=max(.06,s.blink(t,1.15)),knife=False); h=s.at('head'); w=s.walks(); s.hand(p+[0,.02,0],.24,w+[.36,.7,1.35]); l=s.lamps[-1]; s.lamps[-1]=(l[0]+np.array([0,.08,.03]),)+tuple(l[1:]); s.motes(w+[.1,1.05,.3],(.8,.6,.5),100,t,(.5,.7,1.5),size=.0013,up=.05); lamp(w+[1.2,1.0,1.3],(.30,.20,.14),.2); return w+mix((.42,.66,1.42),(.30,.70,1.28),q),w+mix((.02,1.03,.0),(.0,1.05,.0),q),39,h+[.04,.05,.15],.014
        if n==11:  # the forge
            p=io('arrive',t,smile=.6,knife=False); s.hand(p+[0,.02,0],.20,(-1.5,1.2,-2.6)); s.smith('emote',t+3.25,0.,look=(.0,0.),smile=.6); s.sparks((-4.6,1.25,-8.2),t,-.10,n=230,v=1.55,power=1.4,dur=2.); s.sparks((-4.6,1.25,-8.2),t+3.,0,n=70,v=1.,every=1.9,seed=5,dur=1.7); b=1+1.5*math.exp(-max(t-.02,0)*1.8)*ss(-.05,.12,t); s.forge=b; lamp((-2.4,1.9,-3.9),(.50,.30,.17),.3); lamp((-3.0,1.7,-4.2),(.92,.70,.56),.2); return mix((-1.35,1.02,-2.35),(-1.62,1.08,-2.72),q),mix((-3.75,1.20,-5.55),(-3.85,1.20,-5.45),q),37,(-4.0,1.2,-5.75),.0025
        if n in(12,15):   # Hilde
            io('listen' if n==12 else 'share',t+(.3 if n==12 else 2.9),knife=False,smile=.8); 
            if n==12: s.hand(s.palm+[0,.02,0],.22,(-3.5,1.2,-3.5)); tk=.55*math.sin(t*10)**2*(.8+.2*math.sin(t*4.1))*(ss(.15,.27,t)-ss(1.35,1.5,t)+ss(1.85,1.97,t)-ss(2.9,3.,t)); s.smith('talk',t+.1,tk,look=(.35,.55),smile=.75,lid=s.blink(t,1.6))
            else: s.hand(s.palm+[0,.02,0],.22,(-3.5,1.2,-3.5)); l=.5+.5*math.sin(t*13); s.smith('happy',t+.35,(.45+.45*l)*(ss(.05,.25,t)-ss(2.2,2.7,t)),look=(0,.3),smile=1.,lid=ss(.02,.16,t)*(1-ss(2.35,2.6,t))); s.petals(t+3.,1.,(-3.55,1.22,-4.42))
            s.sparks((-4.6,1.25,-8.2),t+3.,0,n=60,v=1.,every=1.9,seed=5,dur=1.7); s.forge=.42; lamp((-3.15,1.70,-4.35),np.array([.82,.66,.55])*(1.05 if n==12 else 1.3),.2); a=(-3.38,1.20,-4.32) if n==12 else (-3.55,1.22,-4.42); return mix(a,np.array(a)+[.02,.01,-.14],q),mix((-3.93,1.17,-5.75),(-3.95,1.24 if n==15 else 1.20,-5.75),q),37 if n==15 else 35,(-3.95,1.32,-5.62),.012
        if n==13:   # she listens
            p=io('listen',t+3.3,knife=False,smile=mix(.45,.75,ss(.4,.9,q)),look=(-.12,-.55),lid=s.blink(t,.9),brow=.5); s.hand(p+[0,.02,0],.25,(-4.45,1.4,-5.7),.28); s.smith('talk',t+3.1,.5*max(0,math.sin(t*10)),smile=.3); s.motes((-4,1.1,-3.9),(.9,.6,.6),60,t,(.9,.6,.4),size=.0014); lamp((-4.6,1.6,-5.0),(.42,.24,.12),.25); return mix((-4.50,1.42,-5.72),(-4.44,1.40,-5.62),q),(-3.99,1.02,-4.0),31,(-4.0,1.05,-4.18),.015
        if n==14:  # moonlight, shared
            p=io('share',t,knife=False,smile=.8,look=(0,-.4),lid=s.blink(t,2.3)); k=1+2.2*ss(.3,1.2,t)*(1-.35*ss(2.2,3.,t)); s.hand(p+[0,.02,0],.26*k,(-1.9,1.2,-5.4),.35); s.smith('talk',t+6.2,0.,look=(.2,-.1),smile=.7,brow=.6); s.petals(t,ss(.5,1.3,t)); s.sparks((-4.6,1.25,-8.2),t+3.,0,n=50,v=1.,every=1.9,seed=5,dur=1.7); lamp((-2.3,1.8,-4.1),(.42,.31,.29),.3); return mix((-1.72,1.10,-5.52),(-1.90,1.12,-5.48),q),(-4.05,1.08,-4.78),33,2.45,.009
        # the path, the castle, the moon: his title picture, awake. Then up and away
        t2=t if n==16 else t+CUT[17]-CUT[16]; lk=ss(2.0,2.6,t2)*(1-ss(4.6,5.2,t2)); p=io('away',t2,knife=False,smile=.6+.35*lk,look=(.7*lk,0),lid=s.blink(t2,3.9)); s.fire(p,max(s.e[4],.0)*(1.),t2); w=s.walks(); s.wisps(t2); s.motes(w+[-.5,.9,-1.5],(2.6,.9,2.4),90,t2,(.9,.62,.32)); lamp(w+[-1.1,1.35,1.5],np.array([.62,.42,.30])*(1+1.3*lk),.25)
        if n==16: return mix((3.98,.74,11.75),(3.93,.78,11.05),q),mix((3.12,2.80,3.0),(3.05,2.95,3.0),q),47,w+[0,.95,0],.0045
        k=ss(0.,1.,min(q*1.55,1)); dr=t*(1-ss(0,1.5,t))/(CUT[17]-CUT[16]); return (1-k)**2*np.array([3.93,.78,11.05])+2*k*(1-k)*np.array([6.1,5.5,11.5])+k*k*np.array([6.1,9.2,22.])+dr*np.array([-.05,.04,-.70]),mix((3.05,2.95,3.0),(1.2,10.6,-2.),k)+dr*np.array([-.07,.15,0.]),mix(47,44,k),mix(4.,40.,ss(0,.35,k)),mix(.0045,.002,k)
    def smith(s,clip,t,talk=0.,look=(0.,0.),smile=.6,lid=0.,brow=0.):
        if s.dry: return
        s.hil.pose(clip,t); s.hil.stand((SMITH[0],float(s.T.ground(np.array([SMITH[0]]),np.array([SMITH[1]]))[0])+.01,SMITH[1]),.10); s.shown['hil']=1; k=tuple(round(float(v),2) for v in(lid,*look,smile,talk,brow))
        if k!=getattr(s,'hk',None): s.hk=k; s.m.retex('hilde_face',folk.hildeface(s.hil.skin,k[0],(k[1],k[2]),k[3],k[4],k[5]))
    def petals(s,t,k,eye=None):
        """moonlight goes from the flower to the smith's heart"""
        r=np.random.default_rng(6); n=150; a=r.uniform(0,1,(n,6)); u=((t*.36+a[:,0])%1); A=getattr(s,'flower',np.array([-3.8,1.4,-4.3])); B=np.array([SMITH[0],1.08,SMITH[1]+.25]); e=u*u*(3-2*u); th=a[:,1]*6.283+u*5.5+t*.4; R=.30*np.sin(np.pi*u)**.8*(.4+a[:,2]); d=unit(B-A); sx=unit(np.cross(d,[0,1,0])); up=np.cross(sx,d); P=A+(B-A)*e[:,None]+sx*(np.cos(th)*R)[:,None]+up*(np.sin(th)*R+.18*np.sin(np.pi*u))[:,None]; k=k if eye is None else k*K.ss(.70,1.05,np.linalg.norm(P-np.asarray(eye),axis=1)); s.dots.add(P,.0030*(.5+a[:,3]),np.array([1.5,2.0,4.2])*(np.sin(np.pi*u)**.6*(.4+.6*np.sin(t*5+a[:,4]*20)**2)*k)[:,None])
    def wisps(s,t,wake=None):
        """wake: from this moment they come on, one after another"""
        for i,p in enumerate(((1.2,1.5,-1.5),(-1.8,1.1,2.4),(6.8,1.3,1.4),(2.2,1.0,-6.2),(-6.,1.6,1.5),(4.9,1.7,-3.4),(.2,2.0,-9.))): q=np.array(p)+[.5*wob(t*.6,i),.22*wob(t*.8,i+9),.5*wob(t*.55,i+4)]; k=(.6+.4*math.sin(t*1.3+i*2))*(1. if wake is None else ss(wake+.28*(o:=(1,4,2,0,5,3,6).index(i)),wake+.28*o+.6,t)); s.lamps.append((q,.05,np.array([.10,.55,.62])*(.5*k),.8)); s.dots.add(q,.030,np.array([.5,2.6,2.9])*k); s.dots.add(q,.085,np.array([.05,.30,.36])*k)
    def blink(s,t,at): return ss(at-.09,at,t)*(1-ss(at+.05,at+.16,t))
    def which(s,T): return int(np.clip(np.searchsorted(CUT,T+1e-6,'right')-1,0,len(CUT)-2))
    dry=False
    def light(s,T,keep=8,spp=2,clean=1,seed=1,half=1,more=2,verbose=False,dry=False):
        """the raw light at film time T"""
        n=s.which(T); a,b=CUT[n],CUT[n+1]; t=T-a; s.lamps=[]; s.fx=[]; s.dots=K.Dots(); s.want={}; s.shown={}; s.dry=s.io.dry=dry; s.forge=1.; s.petal=.2; s.focus,s.ap=3.,.01; q=t/(b-a); eye,to,fov,foc,ap=s.shot(n,t,q)
        hh=.0 if n==0 else .0025*(1-ss(0,1.5,t)) if n==17 else .0025; eye=np.asarray(eye,float)+hh*np.array([wob(T,1),wob(T,2),wob(T,3)]); to=np.asarray(to,float)+hh*2.2*np.array([wob(T,4),wob(T,5),wob(T,6)]); s.cam=M.look(eye,to,float(fov)); zf=np.asarray(foc,float); s.focus=max(float((zf-eye)@s.cam[9:12]) if zf.ndim else float(zf),.12); s.ap=ap; s.t=T
        if dry: return None
        if n!=s.last:
            s.m.fresh(); s.last=n
            for p,b in s.T.bushes: s.m.move(b,on=int(not(n in(16,17) and np.hypot(p[0]-3.9,p[2]-11.4)<2.1)))
        for f in s.fl+[s.cutf,s.sp]: s.m.move(f,on=int(f in s.want))
        if 'io' not in s.shown: s.io.show(0)
        for k in('hil','ag','br'):
            if k not in s.shown: s.m.move(getattr(s,k).inst,on=0)
        s.flames(T); L=list(s.lamps)
        for i,l in enumerate(s.L): f=(flick(T,i)-1)*l['flick']*.7+1; L.append((l['p'],l['r'],l['c']*f*(s.forge if l['kind'] in('forge','heat') else 1),l['fog']))
        e=s.petal*.10; s.m.mat('leaf',M.LEAF,rough=.90 if n==6 else .45,spec=.010 if n==6 else .035,trans=.55); s.m.mat('moonpetal',M.LEAF,rough=.42,spec=.03,trans=.75,em=(.42*e,.56*e,1.*e),grain=.05,gscale=400.); s.m.setmats(); s.m.lamps(L); s.m.commit();
        return s.m.shot(s.cam,s.W,s.H,spp=spp,lit=1,clean=clean,keep=keep,seed=seed,half=half,more=4 if n==6 else more,t=T,verbose=verbose)
    def finish(s,x,aux,cam0=None,cam1=None,seed=0):
        """from light to picture"""
        return s.later()(x,aux,cam0,cam1,seed)
    def later(s):
        """everything the finish needs from this moment, so it can run beside the next picture"""
        q=copy.copy(s); q.fx,q.dots=list(s.fx),s.dots; return q.finish_
    def finish_(s,x,aux,cam0,cam1,seed=0):
        z=K.ahead(s.cam,np.minimum(aux[...,6],3000.),s.W,s.H).astype(np.float32); x=np.maximum(x,0)
        x=K.edges(x)
        if cam0 is not None: x=K.moveblur(x,aux[...,6],cam0,cam1,keep=np.clip(aux[...,7],0,1))
        x=K.soften(x,z,s.focus,s.ap); [f(x,s.cam,z,s.focus,s.ap) for f in s.fx]; s.dots.paint(x,s.cam,z,s.focus,s.ap); x=K.glow(x); T=s.t; n=s.which(T); k=1.75*(1+.05*ss(0,1.5,T-CUT[17]) if n==17 else EXPO.get(n,1.))
        end=1-ss(CUT[-1]-1.9,CUT[-1]-.35,T); k*=ss(-.05,1.0,T)*end; dim=1-.62*ss(61.2,63.2,T) if n==17 else 1.; y=K.grade(x,k*dim,seed=seed)
        for a,b,txt,*c in SAY:
            if a<=T<=b: K.say(y,txt,s.H*.058,c[0] if c else .5,.885,ss(a,a+.35,T)*(1-ss(b-.35,b,T)),shade=.8)
        if n==17: title(y,T,end)
        return y
    def camat(s,T): s.light(T,dry=True); return s.cam
    def picture(s,T,warm=0,seed=None,**k):
        """warm: how many times to look first (after a cut, or for a single still)"""
        s.n+=1; seed=int(round(T*FPS))*17+3 if seed is None else seed; n=s.which(T); d=.25/FPS; c0=s.camat(max(T-d,CUT[n])); c1=s.camat(min(T+d,CUT[n+1]-1e-4))
        for i in range(warm): s.light(T,seed=seed+100+i,clean=None,**k)
        x,a=s.light(T,seed=seed,**k); return s.finish(x,a,c0,c1,seed)
EXPO={0:1.05,6:.95,8:.95}   # 17 eases in: it goes on from 16 without a cut
_logo={}
def title(y,T,end):
    """his own logo, in the finer cut of the same lettering"""
    h,w=y.shape[:2]; a=ss(62.4,63.9,T)*end; b=ss(66.2,67.4,T)*end
    if a>0:
        if 'big' not in _logo: _logo['big']=logo(w,h)
        rgb,al,gl=_logo['big']; y+=gl*a*(.9+.1*math.sin(T*2.2)); y*=1-(al*a)[...,None]; y+=rgb*(al*a)[...,None]
    if b>0: K.say(y,'NOIZY STUDIO PRODUCTIONS',h*.050,.5,.755,b,(.96,.91,1.),shade=.7)
    np.clip(y,0,1,out=y)
def letters(tx,S):
    from PIL import Image,ImageDraw
    f=K.font('logo',S); d=S/43.; im=Image.new('L',(int(f.getlength(tx))+S,int(S*1.5)),0); ImageDraw.Draw(im).text((S//2,int(S*.12)),tx,font=f,fill=255); a=cv2.GaussianBlur(np.asarray(im,np.float32)/255,(0,0),d*.72); a=np.clip((a-.48)*d*1.1+.5,0,1); y=np.where(a.max(1)>.1)[0]; x=np.where(a.max(0)>.1)[0]; return a[y[0]-9:y[-1]+9,x[0]-9:x[-1]+9]
def logo(w,h):
    col=np.zeros((h,w,3),np.float32); al=np.zeros((h,w),np.float32); gl=np.zeros((h,w,3),np.float32); u=h/816.
    for tx,wide,cy,stops,glow in(('Witch Way',.60,.515,((1.,.97,.995),(.985,.90,1.),(.90,.79,.985),(.80,.60,.93)),1.),('Follow Me Down',.235,.262,((1.,.93,.68),(1.,.88,.56),(.98,.78,.42),(.90,.62,.28)),.35)):
        a=letters(tx,int(h*.62)); sc=w*wide/a.shape[1]; a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); hh,ww=a.shape; A=np.zeros((h,w),np.float32); y0,x0=int(h*cy-hh/2),(w-ww)//2; A[y0:y0+hh,x0:x0+ww]=a; big=glow>.5; e=(5. if big else 2.6)*u
        d=cv2.distanceTransform((A<.5).astype(np.uint8),cv2.DIST_L2,5); ed=np.clip(e+.5-d,0,1); sh=np.roll(np.roll(ed,int(round((9 if big else 4)*u)),0),int(round((3 if big else 1.5)*u)),1); v=np.clip((np.arange(h,dtype=np.float32)-y0)/hh,0,1)[:,None]*np.ones((1,w),np.float32); c=np.stack([np.interp(v,[.05,.34,.62,.92],[q[i] for q in stops]) for i in range(3)],-1).astype(np.float32)
        i=np.minimum(cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5),4*u); i=cv2.GaussianBlur(i,(0,0),1.1*u); lit=-(cv2.Sobel(i,cv2.CV_32F,1,0)*.35+cv2.Sobel(i,cv2.CV_32F,0,1))*-.10; c=np.clip(c*(1+.22*np.clip(lit,-1,.6)[...,None]),0,1)
        for m,k in((sh,np.array([.40,.05,.24],np.float32)),(ed,np.array([.055,.02,.085],np.float32)),(A,c)): m3=m[...,None]; col=col*(1-m3)+k*m3; al=np.maximum(al,m)
        gl+=((cv2.GaussianBlur(A,(0,0),14*u)*.26+cv2.GaussianBlur(A,(0,0),52*u)*.42)*glow)[...,None]*np.array([.52,.16,.80],np.float32)
    return col,al,gl
if __name__=='__main__':
    sheet=os.path.join(HERE,'..','out','stills','sheet.jpg'); os.path.exists(sheet) and os.remove(sheet)
    # python3 film/film.py 3.2 10.5 -> quick stills, for looking at
    quick='--full' not in sys.argv; ts=[float(a) for a in sys.argv[1:] if not a.startswith('--')]; size=(960,408) if quick else (W,H); F=Film(.6 if quick else 1.,True,size); R=[]; os.makedirs(os.path.join(HERE,'..','out','stills'),exist_ok=True)
    for t in ts: a=time.time(); y=F.picture(t,warm=2 if quick else 5,half=0); y=(y[:,:,::-1]*255+.5).astype(np.uint8); cv2.imwrite(os.path.join(HERE,'..','out','stills',f'{t:06.2f}.jpg'),y,[1,95]); R.append(y); print(t,round(time.time()-a,1),'s',flush=True)
    if quick:
        while len(R)%3: R.append(R[0]*0)
        cv2.imwrite(os.path.join(HERE,'..','out','stills','sheet.jpg'),np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,90])
