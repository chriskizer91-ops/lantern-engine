"""the hours of the day in this film. he follows the sun for one day and one night, so the light has a reason.
   az: where the sun stands, 0 behind the camera, + to the right; el: how high. (the camera mostly looks toward -z)"""
import math
def sun(az,el):a,e=math.radians(az),math.radians(el);return (math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e))
_=lambda az,el,sunc,sunr,sky,gnd,fogc,sig,fogh,g,glow:dict(sun=sun(az,el),sunc=sunc,sunr=sunr,sky=sky,gnd=gnd,fogc=fogc,sig=sig,fogh=fogh,g=g,skyglow=glow)
LIGHT={
 ('C','late'):  dict(sky=_(-52,27,(34.,20.,8.8),.012,(.95,.92,1.15),(.30,.24,.20),(.52,.40,.30),.045,.12,.72,.10),ex=1.25),      # gold, late in the afternoon
 ('A','low'):   dict(sky=_(-38,13,(36.,16.5,6.0),.014,(.75,.68,1.00),(.26,.18,.18),(.50,.30,.26),.055,.12,.72,.14),ex=1.35),       # orange, creeping up the bare wood
 ('B','blue'):  dict(sky=_(-150,6,(1.6,1.0,1.1),.03,(.40,.52,.98),(.08,.09,.14),(.13,.17,.33),.055,.14,.60,.10),ex=1.75),         # the sun has just gone
 ('B','moon'):  dict(sky=_(-38,38,(2.6,3.5,5.4),.010,(.075,.105,.225),(.020,.024,.045),(.045,.065,.135),.05,.12,.68,.05),ex=2.5),
 ('C','moon'):  dict(sky=_(-32,36,(2.6,3.5,5.4),.010,(.080,.110,.235),(.022,.026,.048),(.045,.065,.135),.05,.12,.68,.05),ex=2.5),
 ('C','first'): dict(sky=_(58,9,(40.,21.,9.5),.012,(.34,.46,.88),(.09,.10,.14),(.24,.24,.40),.06,.12,.74,.16),ex=1.65),           # blue shadow below, the first gold above
 ('C','pale'):  dict(sky=_(48,24,(26.,20.,13.5),.012,(.92,1.02,1.30),(.26,.25,.24),(.46,.46,.50),.040,.12,.70,.10),ex=1.20),        # clean and still
 ('C','fresh'): dict(sky=_(40,40,(33.,26.,16.),.011,(1.05,1.15,1.45),(.30,.28,.24),(.46,.47,.50),.042,.12,.70,.10),ex=1.08),
 ('C','day'):   dict(sky=_(28,52,(38.,31.,20.),.011,(1.25,1.32,1.55),(.36,.33,.24),(.48,.48,.46),.036,.12,.68,.10),ex=1.0),
}
