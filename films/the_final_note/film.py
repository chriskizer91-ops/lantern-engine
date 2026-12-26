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
LOST=H.M['holes'];VOID=bar(82)                                                                       # where the music is gone: the bar before midnight
CLOCK=dict(midnight=MID,deep=6.3,moon=bar(34));side=lambda wide,tall:tall if TALL else wide
COUNT=[[bar(76),'shape','rings']]+[[back(k),'word',str(k)] for k in range(10,0,-1)]+[[MID,'burst','2027'],[bar(89)-.4,'shape','spiral'],[bar(91),'word','2027'],[bar(97),'burst','HAPPY NEW YEAR'],[END+.1,'shape','stars']]
def show():
    """the fireworks: what the song sets off by itself, tidied by hand.  midnight is the largest of all; the sky keeps the middle free for the words; the fountains rest for four bars; nothing burns over the bells but gold, falling at the sides"""
    import choreo
    Q=[dict(q) for q in choreo.Show(dict(H.M),7).Q if MID+.05<=q['t']<bar(97)-.02 and q['kind']!='fount'];o=[];sky=lambda t,kind,u,v,r,c='gold',**k:dict(t=t,w='sky',kind=kind,u=u,v=v,r=r,c=c,c2=c,**k)
    Q+=[dict(q) for q in choreo.Show(dict(H.M),7).Q if abs(q['t']-MID)<.05 and q['w']!='sky' and q['kind']!='fount']
    Q+=side([sky(MID,'chrys',0,.68,1.75),sky(MID,'crown',-.70,.54,1.5),sky(MID,'crown',.70,.54,1.5)],[sky(MID,'chrys',0,.80,1.35),sky(MID,'crown',-.46,.60,1.15),sky(MID,'crown',.46,.60,1.15)])
    for q in Q:
        if q['kind']=='fan' and q['t']>MID+1:
            if not bar(90)<q['t']<bar(92):continue                                                  # the crossed fans belong to midnight, and once more, smaller, to the return of the year
            q['r']*=.6
        if q['w']=='sky' and q['t']<MID+1.05:q['lift']=0.                                          # no rocket climbs through the silence
        if q['w']=='sky' and q['t']>MID+.05:
            if q['t']>MID+1.9:
                if TALL:q['u']*=.62;q['v']=.96+.12*q['v'];q['r']*=.58
                else:q['u']=math.copysign(max(.92+.40*abs(q['u']),1.15)+.12*(q['r']>1.1),q['u'] or 1);q['v']=.25+.75*q['v']
            elif TALL:q['u']*=.62
        o.append(q)
    o+=side([sky(bar(97),'chrys',0,.62,1.1),sky(bar(97),'crown',-1.2,.75,1.1),sky(bar(97),'crown',1.2,.75,1.1)],[sky(bar(97),'chrys',0,.80,.9),sky(bar(97),'chrys',-.5,.95,.7),sky(bar(97),'chrys',.5,.95,.7)])
    rainbow=side(['red','orange','gold','lime','green','teal','blue','violet','rose'],['orange','orange','red','gold','green','blue','violet','rose','rose']);fount=lambda t,d,c,r:[dict(t=t,w='rack',kind='fount',i=i,c=c[i%len(c)],c2=c[i%len(c)],r=r,tilt=0.,dur=d) for i in range(9)]
    return o+fount(MID+.3,bar(87)-MID-.9,rainbow,1.25)+fount(bar(91),bar(97)-bar(91)-.3,['gold','ice','gold'],1.35)
# where the eye goes.  the first and the last camera are measured, so that what is seen through the breath, and the clock over the tree, stay exactly where they are while the picture around them changes
LEAN=side([0,0],[-.3,.3])      # wide: the near tree at the left edge frays when the camera steps sideways
LAKE=side([[bar(36)+1.,0,0,.864],[bar(46)+1,0,.17,.72]],[[bar(36)+1.,-.005,0,.823],[bar(46)+1,0,.10,.80]])
TREE=[[bar(62)-.7,0,-.05,.70],[bar(70)+.4,0,side(.22,.016),.98]]
LAST=side([[bar(70)+.4,-.0022,.1794,.6255],[bar(75)+1,0,0,.95],[VOID,0,.15,.79],[MID,0,.15,.79],[MID+3.4,0,0,.95],[bar(97),0,0,.985],[END,0,.07,.88]],
          [[bar(70)+.4,-.0113,.068,.7833],[bar(75)+1,0,0,.95],[VOID,0,.11,.82],[MID,0,.11,.82],[MID+3.4,0,0,.96],[bar(97),0,0,.985],[END,0,.02,.95]])
ACTS=[
 dict(piece='clock',a=0.,b=bar(16),stage=[0.,92.],how=dict(midnight=90.,warm=1.6,moonlight=1.9),title='The Final Note',y=side(.80,.71),letters=side(86,122)),
 dict(piece='frost',a=bar(16),b=bar(36),join='melt',over=1.6,how=dict(place='K',near=1.08,away=[bar(36)-1.3,bar(36)+.85],peak=float(H.hits['low'][np.argmin(np.abs(H.hits['low'][:,0]-51.88)),0]))),
 dict(piece='night',a=bar(36),b=bar(46),join='late',over=2.6,stage=[bar(36)-2,bar(46)+1],how=dict(what=[dict(piece='clock',stage=[bar(36)-3,END],how=CLOCK,gain=1.5)],where='K',canvas='square',rise=1.,high=.84,view=LAKE,lean=LEAN,dawn=[bar(36)+.6,bar(40)])),
 dict(piece='clock',a=bar(46),b=bar(62)+.2,join='bright',over=.8,open=1.8,stage=[bar(43),END],how=dict(midnight=MID,deep=2.4,warm=2.2,moonlight=1.8,moon=bar(34))),
 dict(piece='night',a=bar(62)+.2,b=bar(70),join='dark',over=1.1,how=dict(what=[dict(piece='clock',stage=[bar(60),END],how=CLOCK,gain=1.5)],where='H',canvas='square',high=.86,view=TREE)),
 dict(piece='night',a=bar(70),b=END,join='melt',over=1.6,how=dict(where='K',lean=LEAN,high=side(1.,.94),fireworks=show(),hush=[VOID,MID],gather=[bar(76),VOID],view=LAST,
      what=[dict(piece='clock',a=bar(70)-2,b=bar(75)+1,stage=[bar(60),END],how=CLOCK,gain=1.5),dict(piece='sparks',a=bar(75)+1,b=END+1,join='melt',over=1.6,gain=1.4,how=dict(cues=COUNT,gold=1))]))]
F=Programme(H,ACTS,OW,OH,seed=7,fade=(1.2,2.4));F.fps=FPS
