"""Eight Pieces: two minutes that show what the pieces in pieces/ can do, each with a few bars it was made for.
   python3 lantern.py film eight_pieces        (writes its own music first)"""
import os,sys,subprocess
HOME=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HOME,HOME+'/../../pieces']          # not HERE: the next line but one brings a HERE of its own
from acts import ACTS,T0,TOTAL
from programme import *
SND=f'{OUT}/eight_pieces/music.wav'
def sound():
    if not os.path.exists(SND):os.makedirs(os.path.dirname(SND),exist_ok=True);subprocess.run([sys.executable,HOME+'/music.py',SND],check=True)
HOW=dict(clock=dict(midnight=116.03));JOIN=dict(sand='dust',water='melt',ink='dark',land='melt',frost='bright',flock='sweep',clock='iris')
# what one act needs and the others do not.  sand: seen whole until it has melted away.  water: a little more light at first, the words above the moon.  ink: dark words on a white page
MORE=dict(sand=dict(stage=[14.6,31.4]),water=dict(open=2.2,y=.13),ink=dict(y=.565,ink=(.01,.018,.05)))
sound();A=[dict(piece=n,a=T0[i],b=T0[i]+d,title=t,by=by,letters=112,join=JOIN.get(n,'melt'),over=1.6,how=HOW.get(n,{}),**MORE.get(n,{})) for i,(n,d,t,by) in enumerate(ACTS)]
H=Score.open(SND);LAKE=120.1
def show():
    """the fireworks of the last lake: at the sides, so that the year can be read until the light goes; none that would open in the dark"""
    import choreo;o=[]
    for q in choreo.Show(dict(H.M),7).Q:
        if LAKE+.6<=q['t']<126.1 and not(q['kind']=='crown' and q['u']==0):
            q=dict(q)
            if q['kind']=='fan':q['r']*=.6
            if q['w']=='sky':q['u']=math.copysign(max(.92+.40*abs(q['u']),1.15)+.15*(q['r']>1.1),q['u'] or 1);q['v']=.25+.75*q['v']
            o.append(q)
    return o
# the bell goes on striking, but we are out on the lake now
A[-1]['b']=LAKE;A.append(dict(piece='night',a=LAKE,b=TOTAL,join='bright',over=1.5,how=dict(what='sparks',where='K',lean=[0,0],cues=[[LAKE-1.5,'shape','spiral'],[122.,'word','2027']],fireworks=show())))
F=Programme(H,A,OW,OH);F.fps=FPS
