"""Eight Pieces: two minutes that show what the pieces in pieces/ can do, each with a few bars it was made for.
   python3 lantern.py film eight_pieces        (writes its own music first)"""
import os,sys,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../../pieces']
from acts import ACTS,T0,TOTAL
from programme import *
SND=f'{OUT}/eight_pieces/music.wav'
def sound():
    if not os.path.exists(SND):os.makedirs(os.path.dirname(SND),exist_ok=True);subprocess.run([sys.executable,HERE+'/music.py',SND],check=True)
HOW=dict(clock=dict(midnight=116.03));JOIN=dict(sand='dust',water='melt',ink='dark',land='melt',frost='bright',flock='sweep',clock='iris')
sound();A=[dict(piece=n,a=T0[i],b=T0[i]+d,title=t,by=by,join=JOIN.get(n,'melt'),over=1.6,how=HOW.get(n,{})) for i,(n,d,t,by) in enumerate(ACTS)]
# the bell goes on striking, but we are out on the lake now
A[-1]['b']=LAKE=120.1;A.append(dict(piece='night',a=LAKE,b=TOTAL,join='bright',over=1.5,how=dict(what='sparks',where='K',say='2027',shapes='spiral',fireworks=LAKE+.3)))
F=Programme(Score.open(SND),A,OW,OH);F.fps=FPS
