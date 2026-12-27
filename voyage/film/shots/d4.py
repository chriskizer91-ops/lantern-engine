"""d4: the owl altar in the oldest pines, last light coming low between the trunks behind it, a heavy push in past the wooden owl that guards it. Light painter."""
import sys,os;H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H_+'/lib')
from paintcli import *
from wpaint import *;import pinekind
P=Place(H_+'/work/wonders/cap/owl2',lambda o:pinekind.kind(o),lift=6.);w=P.w;g=P.J['extra']['gT']
at=lambda x,z,h:P.at((12524+x,g+h,6072+z))
w.mood(dict(sun=(.38,.20,-1.),sunc=(40.,17.,6.4),sunr=.02,sky=(.40,.55,1.05),gnd=(.16,.15,.22),fogc=(.26,.26,.44),sig=.010,fogh=.02,g=.7,skyglow=.12));w.S.spare[0]=.55;w.S.spare[1]=.5
def lamps(s):
    f=[1+.10*math.sin(s*9.1+i*2.1)+.07*math.sin(s*14.7+i*5.3) for i in range(3)]
    w.lamps([(tuple(at(0,.6,1.6)),.12,tuple(f[0]*v for v in (3.2,1.45,.45)),.06),(tuple(at(-1.9,1.9,1.1)),.07,tuple(f[1]*v for v in (1.3,.55,.16)),.03),(tuple(at(1.9,1.9,1.1)),.07,tuple(f[2]*v for v in (1.3,.55,.16)),.03)])
lamps(0.);P.light('d4',10,2)
MIST=dict(y=5.9,h=1.6,k=.035,size=9.,sun=(4.4,1.9,.75),amb=(.095,.11,.20),far=110.,deep=.003,reach=140.,v=(.5,.2))
GRADE=dict(ex=.80,sat=1.10,con=1.22)
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def cam(s):
    # low and heavily in toward the altar; the wooden owl that guards it slides by on the right, nearly at arm's length
    u=s/2.53;k=.88*u+.12*ez(0,1,u);return look(at(-5.9+3.1*k,20.6-8.6*k,1.02+.34*k+.018*math.sin(s*2.3)),at(.10-.1*k,0,3.15+.1*k),55+1.*k,near=.12,roll=.010*(1-u)-.004)
if __name__=='__main__':
    import time
    for k,s,file in frames('d4'):t=time.time();lamps(s);save(file,draw(P,cam,s,W,H,N,MIST,**GRADE));print(k,'%.1f s'%(time.time()-t),flush=True)
