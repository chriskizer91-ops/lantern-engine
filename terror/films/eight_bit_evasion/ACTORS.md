# The actors: how to use them

Written by the people who built them. `fox.py` and `smallones.py` are in `creatures/`, `sway.py` is here. In the film, start from `from clearing import *` (fox is `FX`, smallones is `Q`).

## The foxes (creatures/fox.py)

```
import fox as FX   (not *)
cub=FX.Fox('cub',w.y); mum=FX.Fox('mother',w.y)   # ground: a function (x,z)->height, a number, or None (flat, at the height of `at`). hairs= (cub 36000, mother 104000; use hairs=45000 for her in wide shots), seed=. Another size: mum.size=4.6 right after making her. Cub about 35 cm to the ear tips, mother about 1.54 m.
v,f=cub.pose(at,yaw,**knobs)  -> show(things=[(v,f)]) or far=[(v,f)]. yaw 0 looks to +z, +90 degrees to +x. look=point (world), much=0..1. For pairs, and for the four paws (front, front, hind, hind), the one at -x comes first. Lengths are in the cub's metres and grow with size.

POSES: STAND SIT CROUCH(play bow) STALK POUNCE TUCK LAND LIE CHIN SNIFF CURLED. {**FX.SIT,'jaw':.7} changes one knob, FX.K_(...) makes your own.
BODY: hip front (1 standing, 0 on the belly) crouch height lift turn shift=(x,z) bend arch pitch roll twist squash stretch long plump breath ruffle wind=(x,y,z). NEW: blade=(l,r) shoulder blades push up (.008 is a lot), elbow 0..1 elbows out when low on the ground.
HEAD: neck=(yaw,nod) head=(yaw,nod,tilt) ears earturn eartip open 0..1 gaze=(x,y) brow jaw 0..1 tongue 0..1 squint. NEW: smile 0..1 (cheeks, lower lids and mouth corners up; 1 = laughing, eyes shut in two upward arcs; .3 to .6 is friendly); open=0,smile=.5 smiles in her sleep; soft=1 (half-shut lids stay kind, 0 = straight, cross); level 0..1 (neck keeps its angle to the horizon); whiskers=0 for wide shots; seen=eye point of the camera, for profiles, so that the pupil shows.
TAIL: tail tailcurl tailside tailbend wag tails(5 x (side,up)).  PAWS: paws(4 x offset) pawturn toe hock free, world(4 x (x,y,z,yaw)) with hold 0..1.

BETWEEN POSES: FX.change(T,(t,pose),(t,pose),...) takes little steps, no paw is dragged. FX.flow(T,(t,pose),...) goes through without stopping. Turning on the spot: K_(turn=t,shift=s,paws=FX.footing(t,s,kind),pawturn=t).
ON HER WAY (gives at and yaw too, so cub.pose(**...)): cub.trot / walk / run / sneak(T,way,yaw,speed=,t0=,to=(t1,metres[,soft,soft_out]),dist=,base=,stride=,high=). way: a Path, or a start place plus yaw. to= stands at t0, sets off, and stands again at t1.
 - walk(...,heavy=): weight in the back (mother 1, cub .6 by default).
 - NEW sneak(T,way,yaw,speed=.16,to=(6.,.70),paw=1 or -1,wait=.93): head still, belly low, one front paw waits in the air once per round. paw picks which one: +1 the front paw on her +x side, -1 the other. Take the one the lens sees. Begins and ends in STALK (base=FX.STAND: from standing).
 - cub.pounce(T,t0,a,b,land=t1,high=.11,wig=1.,after=FX.CROUCH): t0 hind paws leave the ground, land = front paws touch b. Keep land-t0 near .36. She lies flat and wiggles before t0-.45.
 - FX.wiggle(T,t0=,much=1.,f=3.1).

THE MOTHER
L=mum.laid(at,yaw,FX.CURLED); mum.pose(at,yaw,**L,...) asleep, breath from FX.breathing(T).
fn=lambda t: mum.getup(np.clip((t-t0)/4.5,0,1),asleep=L)   # 3.5 to 6 s, same at and yaw as asleep. In u: .16 head up, .35-.40 slow blink, .44-.60 looks back to her +x side with a small smile, .49-.78 hind paws step under her, .83-.98 shake (shake=0 leaves it out, turn=-1.15 the way she ends up facing).
at2,yaw2=mum.stood(at,yaw): walk, trot or STAND go on exactly from there.
mum.lower(u,at,yaw,to,base=): her nose comes down to a point; gap=0. touches. Best look there: add open=.9, smile=.3.

HIM ON HER (new, use this instead of ride):
P=mum.rider(fn,T,at=at,yaw=yaw,to=camera_eye,**his kit8 knobs); show(w,T,P,far=[mum.pose(at,yaw,**FX.lag(fn,T))])
fn: a function t -> her knobs (if it is a walk it brings at and yaw itself, so leave them out), or a plain dict for a still. Both hands and feet hold her real skin, and he comes a little late.
 to= point he turns his face to; turn= extra; along 0 hips .. 1 shoulders (.5); hold 1 lies close, 0 sits up; late=0 stiff; size=.
 on='head': at the edge of her brow, along=.8. Sitting still there, with claws showing over her eyes: P=FX.ride(posed(kit8.SIT,A([0,0,0]),0.),mum.crown(at,yaw,fore=1.,**knobs)); fore 0 is the old place between the ears.
 mum.saddle(at,yaw,along=,deep=,level=,**knobs) and mum.back(u,at,yaw) with FX.ride are still there.

LAST, ALWAYS: d=FX.lag(fn,T) (tail and ears come after), then d=FX.living(d,T,seed=0) (breath, blinks, ears). Give rider the plain fn, not the lagged one.
PLACES: cub.nose/eyes/face(at,yaw,**d).
```

What is not right yet:

```
- Everything was judged on contact sheets and by numbers, never as a running film with the song.
- Eyes: at open .2 to .3 she still looks a bit sly for an instant. That is fine inside a blink, but do not hold it. Seen from above at his claw, open .4 to .6 looks sad or stern, so stay at .8 or more there.
- In exact profile the open eye still shows a brown rim of eyeball, because I put no fur over it. The seen= knob brings the pupil round but does not hide the rim. I did not look again at the far eye when she looks up.
- The shake is the fastest thing she does: her ear tips move about 21 cm and her tail tip 27 cm from one picture to the next (at 24 pictures a second and 4.5 s for the get-up), and the painter has no motion blur. If it flickers, make the get-up longer or use shake=.6.
- Get-up: the hind paw on her -x side still dips up to about 3 cm (at her size) into her own belly fur at u .60 to .63. I could not see it from the cameras I tried.
- Sneak: in the first and last step the lifted leg's elbow still comes down close to the floor.
- rider(on='head'): his claws disappear in her fur from the front. For a still, ride with crown(fore=1) looks better.
- Asleep: a small dark hole in the middle of the ring from straight above, and the shoulder is a little straight from behind.
- In the run the legs stretch up to 15 percent for an instant in flight.
- She knows nothing about other things: plants stick through her side in the wood, and her tail or paws would go through him or a log. The gaits were only drawn on a flat floor, and the wind knob was never looked at.
- The mother is about 2 million points. A pose takes about .2 to .5 s for the cub and .3 to .6 s for the mother, up to 1.1 s when the machine is busy, plus .1 to .3 s for rider.
- The sheet curl3.jpg is older than the last small face changes; its body shape is the same.
```

### New since the critics (fox.py)

```
FACES, ready to mix into any pose
FX.STARTLED   somebody hugs her: eyes round with pale yellow-white all round, pupil half as big, brows high, ears half back, cheeks blown up, fur on end. Not angry.
              d={**FX.STAND,**FX.STARTLED,'gaze':(0,.35)}
FX.CURIOUS    big pupils, level brows, a small smile, ears a little forward. For both foxes; never stern.
              d={**FX.SIT,**FX.CURIOUS,'head':(0,0,.12),'look':him}
 Going into one over 4 pictures: keys(T,(t,FX.K_(**calm)),(t+.13,FX.K_(**{**calm,**FX.STARTLED}))) , no jump. K_ gives both sides every knob.
 They replace open brow smile ears earturn ruffle squint: put your own values AFTER them. gaze, look, head, eartip stay yours.
 Blink inside them: 'open':0.05 for a picture or two.

THEIR KNOBS, each alone (all 0 = as before, except pupil and brows: 1 = as before)
 wide 0..1      the lids go right back and the eye comes forward; above .35 the white shows. wide=1 takes away the mother's heavy lids.
 pupil 1        times as wide: pupil=.5 fright, 1.33 curious, up to 1.6. Use it instead of her_pupils() in hide8 (with pupil or wide set, her_pupils does nothing).
 browlift 0..1  the pale brow patches go up, clear of the eye: browlift=.5
 browtilt -1..1 + the inner ends up (worried, startled), - the outer ends up; about -.85 is level.
 brows 0..1     how pale the patches are: brows=0 melts them into the fur.
 cheeks 0..1    blown up.
 sleep 0..1     asleep: brow patches dark, soft and higher, the lid line thick. FX.CURLED has sleep=1 (so hill() and hillk() have it, and getup() takes it away as the eyes open). Any other pose with shut eyes: {**pose,'open':0.,'sleep':1.}. Do not use it for a blink.

THE TAIL LIES ON THE GROUND
 taillay=[(x,z),...]  places in the world, from her rump to beyond the tip (as many as you like, one is enough). It comes down from her rump, follows the real ground, bends along the line; the end of the line bends the tip.
 tailfull 0..1        thin at the root, thickest in the middle, a pointed white tip. Also without taillay.
 tailfree 0..1        1 lets go of the line (tail, tailcurl ... count again). Same taillay in both poses, tailfree 0 to 1. FX.change() and mum.getup(asleep=...) do that by themselves; keys() does not.
 The red hill: hill(w,T,taillay=[(-.25,1.50),(-.50,1.62),(-.75,1.60),(-.95,1.42)],tailfull=1.)   (a path to climb, in front of the ant hill; the white tip bends back and lies in the sun. With a last point like (-1.02,1.62) it lies straight, but the tip is in the shade and grey)
 She must stay in one place (at, yaw) while it lies: the first picture at a new place takes about .3 s more.
 A sitting cub at (x,z), yaw about 0: taillay=[(x+.10,z-.10),(x+.15,z),(x+.10,z+.08),(x,z+.10)] round her feet. Her tail is 25 cm long, the mother's 33 cm times her size (1.09 m at 3.3).
 living() and lag() still move the tip a little. tails[4]=(side,up) flicks it.

REPAIRED
 - The breaking head: with eartip other than 0 the ears of a long body (CURLED, run) stood too far forward (16 cm at her size) and cut into her forehead. Now they stay behind the round forehead, always; ear twitches never move the head.
 - The skin under the fur is dark red now (under white: dark cream) and has no sheen: gaps vanish. Do NOT darken it again yourself (Slide in hide3 did: v[runs[0][1],6:9]*=.3, take it out). A few hairs more in the bare corners beside the eyes.
 - In the home picture the tips of her ears are cut by the upper edge: that is the framing. Whole, they are pointed.
```

## The moving plants and the blade of grass (sway.py)

```
from sway import Sway,clump,shake,runs,peep,body,view,behind,breathing,blade,pinch,grip

ONCE PER SHOT (about 4 s)
s=Sway(w,(x,z),radius=2.4,clumps=[clump('fern',(x,z),n=3,seed=5,wide=.10,size=.6,curls=False)],clear=[(x,z,r)])
  clump: n plants copied from the wood to a new place; wide = half across in metres; wood='C' takes them from another wood; curls=False leaves out the rolled-up shoots (always do this where a face comes up). clear = take plants away there. Clumps and clearings exist only in pictures that ask for this Sway.
s.leaves(x,z,r=.28) = height of the leaf line there, for her eyes just above the leaves.

EACH PICTURE, before it is painted
show(w,T,P,things=[blade,cub],far=[s.mesh(T,wind=.5,shakes=(),push=(),stop=None)])
  mesh() returns an empty mesh, it has already moved the wood's own plants. A picture that does not call it gets the untouched wood.
  wind: 0 nothing, .5 soft day, 1 windy; or dict(strength=.5,dir=(dx,dz),speed=1.4,breath=0..1,gusts=[(t,1.)]). A gust reaches the middle (x,z) at t and rolls on as a wave. No gusts unless written.
  shakes: [shake(x,z,r=.28,strength=.7,at=t0)] = six shoves on the song's six ticks (0,.075,.15,.22,.295,.37 after t0). ticks=(0,) = one shove. Three ferns, further and further away: strength 1,.7,.45. Use .5-.7 for a gentle rustle.
  runs([(t0,x0,z0),(t1,x1,z1)],radius=.17,strength=1.,after=.10) in shakes = somebody runs through unseen.
  stop=t or stop=(from,until): all swing up to rest, one small nod, completely still .6 s later; after `until` the wind comes back softly. hard=True = frozen, leaning, within about five pictures.

HER HEAD COMES UP (make once per shot)
push=peep(head,c,s,out=(t_up,t_down)); s.mesh(T,...,push=push)
  head(t) returns [middle of head, eye, eye, nose], e.g. d=look(t); [cub.face(at,yaw,**d),*cub.eyes(at,yaw,**d),cub.nose(at,yaw,**d)]
  c = what cam() gave. out = the times between which both eyes must be free. ALWAYS give out. The leaves open 2-3 pictures before t_up.
Any other body: push=lambda t:[body(fox_mesh(t),grow=.012,top=None),view(eyes_middle(t),c,r=.07)].

HIS BLADE OF GRASS
line=behind(P0,eye,high=.17,ground=w.y)   (once; P0 his pose at rest, eye the lens place. In the wide home shot high=.48)
b=blade(line,eye,T,of=s,wind=<same wind as mesh>,breath=breathing(T),stop=<same stop>,size=.52)   -> into things=[b]. .005 s
  size .52 close, .55-.6 in the wide home shot. his body with the breath: squash=1.06-.07*breathing(T). breathing(T,every=2.4,seed).
  him=P if he has moved since behind(). nudge=[(t,(dx,dz),1.)] a knock. guard=0 when nobody sits behind it. foot=False without the little leaves at its foot.
  holding: P with his hand up beside the blade, then b=blade(...,hold=(pinch(P,hand=1),k 0..1),letgo=t) and
  with grip(w,P,eye,k,hand=1) as claws: show(w,T,P,things=[b,claws],far=[...])   (closes his claws round it; after letgo it springs back, swings and settles)
```

What is not right yet:

```
- The blade still touches the edge of an eye in some cameras. In a wide test shot (52 degree lens, size .6) his eyes measured only .82-.97; .925 in a gust in the close example. Never over the pupil in the sheets I looked at, but check each shot's camera with seen(); a smaller size or him=P helps.
- While he holds the blade it still crosses his outer eye if the camera is on his left side. Film the holding from the front.
- Letting go: for one picture (about .03 s) the blade passes over the edge of one eye.
- Rustle at strength 1 is violent (tips 7 cm), and at 30 pictures a second there are barely two pictures per tick, so it can look like jitter. Use .5-.7.
- Running through unseen is modest: it reads as a wave, but not strongly in a wide shot.
- peep needs the out= times. Without them tall ferns may never open. The opening is quick (2-3 pictures), and a few small leaves near her turn fast as she sinks.
- The hard stop is as asked (frozen leaning) and still looks like a frozen photograph. Use the normal stop.
- Fern 21 in wood B has a small frond growing out of the bark; it is like that in the built wood, not caused by the movement.
- Not re-drawn after the last changes: rustle, run, grip, blade_gust, seen_wide, floor and stop sheets are from slightly earlier versions of today. The order test and the last stretch test were run only in wood C with the final file; A and B were measured before that.
- Everything was judged on contact sheets and by measuring, not yet as a running film with the song, and at small size (560x315, 2 samples).
```

## The bird and the snail (creatures/smallones.py)

```
Put /home/user/lantern-engine/terror/creatures on sys.path, then: from smallones import *
CAUTION: short names (bow, hop, hide, duck, peep, crawl, bob, trail, quick, mixed). ideas.py has its own hide(). If a scene has one of them, use `import smallones as Q`.

ACTORS (build once, keep): b=Bird() (1 s), s=Snail() (0.01 s). pose() returns (v,f) for show(w,T,P,things=[...]). Always pass ground=w.y. at=(x, w.y(x,z), z). yaw 0 faces +z.

THE MAIN JOKE, one call each (new, replaces the old 'duck if T<.. else peep' recipe, which jerked and froze):
b.pose(at,.30,ground=w.y,**hide(T,t,t_up,t_down,style='flat',how=.9,look=.55,seed=2.,home=.42))
s.pose(at,.55,ground=w.y,hand=-1,**shide(T,t,t_up,t_down,late=0.,seed=2.,how=.85,which=1))
They stand there alive, are down on the hit t, look out again from t_up, are gone at t_down. style 'flat' (behind moss) or 'ball'. late=.75: one eye stays outside that long. which = the eye that stays; the one nearer the lens is 0 when yaw is +, 1 when yaw is -.

STAGING RULES:
- Bird: never flat from the front. Yaw .25 to .6 (or minus), and home with the same sign as yaw (yaw -.45: home=-.35).
- Bird close beside him: home=.20, look=.42 and 14 cm or more to his side, or its beak crosses his eye.
- Snail looks away from the sun, or its eyes throw round shadows on its shell. Light 'late' and 'moon': yaw .4 to 1.2 with hand=-1. 'fresh': yaw -.4 to -1.2 with hand=1. hand puts the spiral on the side toward us.
- Wide pictures (like the approved one): snail size 1.5 to 1.8, in front on open needles.
- Dark wood: show(..., more=[glim(place_of_snail, eye_of_camera, .7)]) gives it a small light of its own.

BIRD KNOBS: pose(at,yaw, turn=0, nod=0, tilt=0, look=None, much=1, side=0, bow=0, lean=0, roll=0, crouch=0, stretch=0, puff=0, flat=0, thin=0, flick=0, fan=0, wings=0, spread=None, flap=0, beak=0, blink=0, wide=0, breath=.5, air=0, tuck=None, squash=1, sway=0, feet=None, ground=None, shine=(-.35,.62,.70), size=1.5, dy=0). turn + = toward its +x side (radians), nod + = beak down, side 1/-1 = looks with only that eye, wings 0..1 or a pair, blink 1 = shut.

SNAIL KNOBS: pose(at,yaw, pull=0, stalks=1, eyes=1, feelers=1, look=None, much=1, sway=(0,0), turn=0, nod=0, rise=0, bend=0, wave=0, tilt=0, pitch=0, lag=0, shell=0, smile=.7, mouth=1, hand=1, way=None, s0=0, ground=None, shine=(-.35,.62,.70), size=1, breath=.5). New: mouth 0..1, hand 1/-1, much may be a pair (one per eye). At pull=1 the shell tips over and lies there with its spiral showing.

HELPERS (functions of time T, return knobs; join with mixed(a,b,...)):
Bird: fidget(T,seed,much=1,look=1,every=1.15,home=.42) | duck(T,t,style='ball',fright=1,d=.12,seed=0) | peep(T,t_up,t_down,how=.85,style='ball',look=.55,seed=0,home=0) | bow(T,t,hold=.45,deep=.9,down=.26,up=.34,seed=0) | bob(T,t,n=1,every=.36,deep=.55) | hop(T,t0,a,b,dur=.27,high=None,yaw=None,ready=.16) | hops(T,t0,[places],every=.42,yaw0=None). hop and hops give at and yaw themselves: b.pose(ground=w.y,**hops(...)). yaw0 = where it faces before the first hop.
Snail: sfidget(T,seed,much=1,every=2.3,lean=(.58,.42)) | sduck(T,t,fright=1,late=0,which=1,seed=0), put it after sfidget or crawl in mixed() | speep(T,t_up,t_down,how=.75,first=0,look=.9,seed=0,lean=(.45,.40)) | crawl(T,path,t0=0,t1=None,speed=.020,s0=.05,beat=.95,see=None,seed=0): s.pose(ground=w.y,hand=-1,**crawl(T,path,.2,6.,speed=.03,see=eye)); see = the lens or his face, its eyes turn there in turns | trail(T,path,t0,t1,speed,s0,long=.30,wide=.013,size=1): the wet track, a mesh of its own for things=[...], same path and numbers as crawl.

SCENE OF both_late.jpg (T0=1): b.pose(q(-.140,.06),.25,ground=w.y,**hide(T,1.,1.95,9.,'flat',home=.20,look=.42)); s.pose(q(.135,.235),.55,ground=w.y,hand=-1,**shide(T,1.,1.95,9.)); w.things.cushion(q(-.140,.200,-.010),.4,size=1.12). q(x,z,up) is measured from SEAT, he stands at q(.03,-.20). Camera eye SEAT+(0,.21,1.08), aimed at SEAT+(0,.118,.1), fov 29. In wood B moon the moss for the bird needs size 1.42.
```

What is not right yet:

```
WHAT DOES NOT LOOK RIGHT YET
- Judged on still strips only, never as a moving film. The fast moments (the late eye zipping in, the head darts) should be seen in motion.
- Snail with one eye out (shide with late, start of speep): the root of the stalk lies as a brown flap across the lower part of the shell. Small, but visible from close.
- The shadow of the snail's eyes on its shell is avoided by staging, not solved. With the wrong yaw for the light it comes back (see n6.jpg in the same folder).
- The snail's far eye often shows mostly its lid. Use look= when both eyes matter.
- The snail's skin in full daylight, very close, is still a little like clay. By moonlight and in the evening it is right.
- The track behind the snail is subtle: a grey film, hardly noticeable in a wide shot.
- Bird flat from the front still has little face, and the beak throws a grey shadow down the bib. Staging again (yaw and home). In peep it passes through that view now and then.
- In a quick blink, one picture can look like a frown.
- Bird as a ball, seen from the front quarter: a small dark patch of the far shoulder shows at the edge of the white bib.
- Wings: fine for a fright, not good enough for flight. Only hops, no walking.
- In wide_fresh.jpg the snail stands in front of the yellow mushrooms of the wood and mixes with them: choose another place.

NOT LOOKED AT: hops over steep ground; crawl followed by a fright (only checked in numbers, no jump); glim() outside the moon scene; both_late beyond 6 s. The flat pose still lets a few feather tips into the ground, as before.
The hops, wide and first close sheets were drawn before the very last small changes (level of the lids, home knob, timing of the late eye), which should not change those poses.
```
