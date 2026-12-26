"""THE FINAL NOTE.  the last three and a half minutes of a year, to Christopher's song of the same name.
   put the song at out/the_final_note/music.wav (songs are not kept in this repo), then   python3 lantern.py film the_final_note
   LANTERN_SIZE=1080x1920 before the command makes the tall one

everything hangs on one moment: 2:45.6, where the song falls silent and then opens.  the count runs backwards from it, two beats to a number.
   0:00  ticking, music box      deep inside the great clock
   0:32  single huge hits        frost grows on a night window; each hit is a plume
   1:04  almost nothing          a breath melts a hole, and we see where we are
   1:12  it rises                through the hole, to the lake.  something glows behind the mountains
   1:32  the first drop          back into the clock: all wheels
   2:04  hush                    under the great tree, the clock in the sky
   2:20  the long build          the lake.  the clock comes apart into sparks, and the sparks count
   2:43  the void                the village goes dark; the last number is alone
   2:45  midnight
   3:13  bells, music box        the wish"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../pieces']
from programme import *
SND=f'{OUT}/the_final_note/music.wav'
if not os.path.exists(SND):raise SystemExit('the song is missing: put it at '+SND)
H=Score.open(SND);END=min(H.seconds,208.8)
MID=float(min(H.hits['low'][:,0],key=lambda t:abs(t-165.63)));_i=int(np.argmin(np.abs(H.beats-MID)));back=lambda k:float(H.beats[_i-2*k])+(MID-float(H.beats[_i]))          # k seconds before midnight, on the beat
bar=lambda n:float(H.bars[n]);TALL=OH>OW
LOST=H.M['holes'];VOID=next(a for a,b in LOST if 160<a<MID)                                          # where the music is gone
CLOCK=dict(midnight=MID,deep=6.3)
COUNT=[[bar(76),'shape','rings']]+[[back(k),'word',str(k)] for k in range(10,0,-1)]+[[MID,'burst','2027'],[bar(89)-.4,'shape','spiral'],[bar(91),'word','2027'],[bar(97),'burst','HAPPY NEW YEAR'],[END+.1,'shape','stars']]
def show():
    """the fireworks: what the song sets off by itself, tidied by hand.  the sky keeps the middle free for the words, the fountains rest for four bars, and nothing at all burns over the bells"""
    import choreo
    Q=[dict(q) for q in choreo.Show(dict(H.M),7).Q if MID-.05<=q['t']<bar(97)+.02 and q['kind']!='fount'];o=[];up=[(MID+2.6,bar(88)),(bar(90),bar(97)-.05)]
    for q in Q:
        if q['w']=='sky' and any(a<q['t']<b for a,b in up):
            if TALL:q['v']=1.02+.22*q['v'];q['r']*=.72
            else:q['u']=math.copysign(.92+.40*abs(q['u']),q['u'] or 1);q['v']=.25+.75*q['v']
        o.append(q)
    rainbow=['red','orange','gold','lime','green','teal','blue','violet','rose'];fount=lambda t,d,c,r:[dict(t=t,w='rack',kind='fount',i=i,c=c[i%len(c)],c2=c[i%len(c)],r=r,tilt=0.,dur=d) for i in range(9)]
    return o+fount(MID+.3,bar(87)-MID-.9,rainbow,1.25)+fount(bar(91),bar(97)-bar(91)-.3,['gold','ice','gold'],1.35)
ACTS=[
 dict(piece='clock',a=0.,b=bar(16),stage=[0.,92.],how=dict(midnight=90.),title='The Final Note',y=.80),
 dict(piece='frost',a=bar(16),b=bar(36),join='melt',over=1.6,how=dict(place='K',peak=float(H.hits['low'][np.argmin(np.abs(H.hits['low'][:,0]-51.88)),0]))),
 dict(piece='night',a=bar(36),b=bar(46),join='iris',over=2.6,stage=[bar(36)-2,bar(46)+1],how=dict(what=[dict(piece='clock',stage=[bar(36)-3,END],how=CLOCK,gain=1.5)],where='K',canvas='square',rise=1.,high=.84)),
 dict(piece='clock',a=bar(46),b=bar(62),join='bright',over=.7,stage=[bar(43),END],how=dict(midnight=MID,deep=2.4,warm=1.35)),
 dict(piece='night',a=bar(62),b=bar(70),join='dark',over=1.4,how=dict(what=[dict(piece='clock',stage=[bar(60),END],how=CLOCK,gain=1.5)],where='H',canvas='square',high=.86)),
 dict(piece='night',a=bar(70),b=END,join='melt',over=1.6,how=dict(where='K',fireworks=show(),hush=[VOID,MID],
      what=[dict(piece='clock',a=bar(70)-2,b=bar(75)+1,stage=[bar(60),END],how=CLOCK,gain=1.5),dict(piece='sparks',a=bar(75)+1,b=END+1,join='melt',over=1.6,how=dict(cues=COUNT,gold=1))]))]
F=Programme(H,ACTS,OW,OH,seed=7,fade=(1.2,2.4));F.fps=FPS
