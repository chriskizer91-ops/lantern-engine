# 8-bit Evasion: "A Place to Sit"

The whole story, with every turn and the sound that causes it, is in `story.json` (`story.turns`). This page is the shot list and how a shot is made.

**In one line:** the little monster only wants to sit in the sun, but a small piece of ground keeps sinking under him and follows him about like a puppy, and when it is gone he finds out that the falling was the best part.

**The one rule:** he is with it and the low note plays: it holds him. He is with it and the low note is cut: nothing holds him (thin air, or he hangs by his claws). He is away from it: plain ground, no low note.

## Who is who (same sound = same thing, all the way)

falling kick: his weight coming down · low note: the floor of his friend (down / level / up) · three giant shoves: that floor pushing up · balafon: tips of toes and claws · first tune: his nine-note sitting-down dance · floating voice: his friend's warm breath out of the hole · falling cry: the three blades of grass going down one, two, three (slow: like ears; quick yelp: he has just sat on them, sorry!) · clap: a flat foot slapping down · six ticks: six claws catching the edge, one by one · hiss: earth sliding after him · squeal: cushion, cap or feather slipping past him down the hole · tumble of three kicks: stairs in the cut-open earth, seen from the side · crush (grit): cubes, how rough the two are being together.

## Hard rules

1. Never cover his eyes: no claw, blade, plant, prop or cube in front of them. Under the edge only when we go in with him or his eyes are back within a second.
2. He is never still: breath, sway, blinks (`alive()` does it). Nothing snaps: swell before a hit, ARRIVE on it (`keys(... 'hit')`), then settle. His friend is alive too: `wag`, `droop`, `look`.
3. Every landing, step, look and cut is ON the sound's time to the hundredth of a second (times below and in `song_map.json`, `clock.py`).
4. Funny, tender, a little scary, never mean. He is never angry. Sad for a moment is fine, cruel is not.
5. He stays fur from first to last. Only earth, moss and grass turn into cubes.
6. Do not settle: his name, why blocks happen, whether others like him exist. No teal block.
7. Thin air must be clear at once: a gap under his feet, his shadow or a dark hole below him.
8. A picture must read in half a second on a phone. He is 27 cm tall: come close. Eyes in the upper middle, his friend's three blades in the picture whenever it matters, and something beautiful behind.
9. Every shot moves a little (camera breath is built in), and shot sizes change from cut to cut: wide, close, from inside, from above, from the side.

## Tools (all come with `from kit8 import *`)

`act1.py` is the example. Read it, and look at `kit8.py` for the details.

- `class my(Shot)`: `name,a,b,wood,light`, `setup(s)` once, `draw(s,T)` → sets the picture with `show(w,T,...)` and returns `cam(eye,to,fov,T)`. End the file with `ALL=[...]`. Times are seconds in the song. The docstring's first line is the caption in the shot list.
- Metres; y up; **the camera mostly looks toward −z; yaw 0 faces the camera (+z), +90° faces +x (right)**. `w.y(x,z)` is the height of the ground.
- **Him:** poses are dicts: `STAND TIPTOE SIT CROUCH UP FALL HANG LIE CURL BALL FEATHER OHNO LOOKDOWN SHY LISTEN`; change one with `{**SIT,'open':.5,'gaze':(x,y)}`. Keys: yaw lean tilt squash hands feet (his left is −x) open gaze(−1..1, + = his right on screen when he faces us) spike smile(1 … −1) lift pitch(−1.57 on his back, +1.57 on his nose) roll. `keys(T,(t,pose),(t,pose,'hit'),...)` moves between them. `posed(alive(d,T),at,yaw,look=place)` makes the body. `limping(T,t0,Path(w,[(x,z),...]),length=.105)` walks in the song's own shuffle. `dance(T,notes,at,yaw)` the nine-note dance. `hanging(h,d,deep,look=)` hangs in a hole with claws on the edge: deep .112 eyes and quills show, .06 down to the mouth, .22 just claws. `tick(T,[six times])` for `claws=`: each claw comes down on its tick.
- **His friend:** `friend=dict(x=,z=,yaw=,floor=-.2, droop=[0..1]*3, wag=, look=place, lean=-1..1 (which way the lip swells when it slides), cubes=0|.015|.03|.06|.12, shake=, half=.18, blades=True)`. floor < 0 a hole, 0 level (only the three blades show), > 0 a block of ground standing up. `w.fr.h` or `w.fr.frame(x,z,yaw,half,deep)` is its frame: `h['c']` middle of the mouth, `h['up']`, `fwd(h)`, `side(h)`; `w.fr.tip`, `w.fr.root` of the last blade. Holes look best when the camera is .35–.6 m above the ground.
- **The earth cut open** (every tumble, and the bed room): `Cut(w.y,x,z,yaw)`, `stairs(k,u0,step,wide,room,tall)` → squares and sitting places, `cut.open(R)` in `far=[...]`, `cut=cut`, `more=under(w,cut)`; `cut.at(u,v,d)` = right, down, toward us; he sits at d −.20. `cut.cubes(R,.06,reach,center)` in `loose=[...]` instead of `cut.open` = the same earth in cubes, a real side-on game. `bumps(T,times,places)` hops from place to place landing on each time.
- **Things:** `w.things.cushion(at,yaw)`, `.cap(at,yaw)` (stool, top at 9 cm), `.feather(at,yaw,R=,size=,curl=,T=)` in `things=[...]`. `moved(vf,at,R,size)`, `join`. `disc(at,to,r,col,glow)` a moon. `ring(at,r)` a ring on still water. `w.cub.pose(at,yaw,breath=)` the sleeping fox cub (wood A only; she lies at (.67,.4055,.173), yaw .055).
- **Big things:** `from giant import Tower,Chasm`: three mossy 1 m blocks (`t.pose(high)`, `t.top(high)`, `t.cubes(high,u,fly,t)`), and the bottomless opening.
- **Cubes:** `crushed(w,place,radius,L)` in `crush=` cuts the wood itself into cubes: L 1 = 1.5 cm, 2 = 3, 3 = 6, 4 = 12, 5 = 24, 6 = 48. `pulse(T,[(hit,how much)],radius)` makes the radius jump out on hits and heal. `crumbs(T,t0,place,n,size,speed,up)` thrown-up bits in `loose=[...]`. Sizes ready per light: late 1,2 · low 1–6 · blue 3,4,5 · moon (B) 1,2 · moon (C) 2–6 · fresh 1,2,3 · day 2–6.
- **Light:** `key=` a soft light on his face (.35–.8; at night 1–2), or `(place,strength)`. `more=[(place,size,(r,g,b),0.)]`. `gaps=[((x,z),height above ground,radius)]` opens the leaves for the sun or moon there (each light has standard ones in `GAPS`; a shot that gives its own replaces them). `roof(w,place,radius)` in `far` + a gap = everything in shade but one patch of sun.
- `cam(eye,to,fov,T,near=)`: things nearer than `near` are not seen (use it to look past a leaf).

## Looking at your work

```
THREADS=1 python3 film.py still name:12.3,12.9 name2     # → ../../out/look/name_name2.jpg   (says if something covers his eyes)
THREADS=1 python3 film.py strip name 15                  # → ../../out/look/strip_name.jpg   (movement at a glance)
python3 film.py list
```
Only four drawings run at a time on this machine; the command waits for a free place by itself. Keep one command to 3–5 stills. **Never run other heavy things, never more than one drawing yourself.** The first picture of a run takes about 15 s (opening the wood), then 5–9 s each.

## Punches in the editing table

Each act file may end with `BLOW=[(t, zoom, shake)]`, e.g. `(47.95,.06,8)`: a quick push-in and a shake exactly on a hit. Few and only on real landings. No flashes.

## Shots

Each act is one file. `a` and `b` of the shots must join without a hole. Ideas for cameras are ideas: change them if the picture is better, never change the times.

### act1.py · wood C `late` · 0 – 23.94 (done, the example)
patch 0 · sinks 2.35 · runup 6.67 · thinair 7.99 · down 9.68 · knock 11.67 · tiptoe 13.30 · first 15.94 · innocent 18.64 · airwalk 20.94

### act2.py · wood A `low` · 23.94 – 47.95 (the fallen log; orange evening sun)
The log lies along x behind the open needles: its front is at about z .45, bark, moss and small shelves on it. Open ground around (.05,1.6), y about .39. Build your own broad shelf mushrooms (half discs, warm orange-brown with a pale rim, 16–24 cm wide) going up its front, big enough for him to sit on, at heights he can hop to.
- **shelves** 23.94–26.45: he thinks a hole cannot climb. Hops UP two shelves (24.15, 24.32 the top one) and DOWN two (24.47, 24.65); each shelf dips and swings like a gong key. Sits on a broad one in the sun, wiggles in, eyes half shut. His friend waits below on the ground, three blades looking up.
- **gives** 26.45–29.95: 26.45 the shelf gives way under him, bump onto the next, 26.64 that one too. 27.95 kick: he ends up hanging. 28.94 clap: the low note is gone, he hangs from the last shelf by ONE claw (all others open, use `claws=`), swinging a little; 29.15 one bell note: the claw goes *ting* and slips a bit. He looks down. The dark square is exactly below him.
- **stairs2** 29.95–32.47: 29.95 he falls into it, 30.31 a small bump. The earth cut open from the side: 31.15, 31.46, 31.64 three stairs, 31.95 THUMP: moss and earth fly up in cubes as big as his foot (6 cm).
- **ears** 32.47–35.95: he has limped off. Behind him the three blades droop one, two, three (32.47, 32.56, 32.65) like ears. He stops, turns, really looks at it for the first time. He steps left, it steps left (33.3, 33.6). He bends over it. 35.00 warm air blows all his fur and quills straight up (`spike` 1.6, arms lift); he likes it and leans in. 35.67 it lifts him onto his toes. (kick 34.65: a small heavy step.) The most important shot of the act: two characters, faces to us.
- **sunlog** 35.95–39.95: 35.95 dropped in up to the eyes; looks up: the last sun is high on the bare wood. Climbs out; sneaks to the log on the shuffle, looks back at it; 39.30, 39.46, 39.65, 39.80 four toes, four shelves up. For the blink of an eye he sits in the last sun, blissful.
- **sorry** 39.95–42.64: 39.95 down: he has landed on the three blades, flat. 40.47 they droop. He is so sorry. With one claw he straightens them, one after the other (41.3, 41.7, 42.1); each springs up. Close and tender.
- **dark** 42.64–43.95: last big kick, he falls in and hangs. We look past him down into the hole: the red light of his eyes goes down and down and finds no bottom (deep hole 4 m, a red lamp sinking). 43.0 a slow cold breath comes up (his fur blows up, pale blue light), he looks away quickly.
- **cub** 43.95–47.15: hanging by his hands at the edge he feels his way along: six careful claws (43.96, 44.15, 44.33, 44.46, 44.65, 44.82). At the corner he meets a sleeping face: the fox cub in her round bed of moss. He looks at her bed. He looks at the dark under his feet. He would like one too. She breathes slowly. (Put the hole beside her, about (.55,.95); she is at (.67,.17) on the moss.)
- **cork** 47.15–47.95: 47.15 the whole edge rattles (`shake`), 47.30, 47.45, 47.64, 47.81 four shoves push him up higher each time, and at the last he flies out like a cork. The cub sleeps on.

### act3.py · wood A `low` · 47.95 – 63.95 (the seat game: one joke, three times, growing. grit: cubes of 3–6 cm, at the end 12–24)
- **moss1** 47.95–50.45 and **moss2** 50.45–51.95: 47.95 he lands bottom first on a soft moss cushion. Bliss! for a fifth of a second. 48.15 yelp: the three blades beside it are squashed flat, one, two, three. The floor goes (about 48.7), 48.94–49.31 six claws; 49.15 squeal: his cushion slips past him into the dark, he looks after it. 50.45 bump, 50.64 harder bump. He climbs out. 51.16, 51.30, 51.46, 51.65, 51.81 tests the ground with one toe, five times. Firm. He nods. Behind his shoulder stand three blades of grass.
- **cap1** 51.95–54.45, **cap2** 54.45–55.95: a better seat, a red toadstool cap as a stool. This time we are DOWN in the hole looking up: a square of sky, 51.95 his bottom comes, 53.15 the cap comes past the lens, then two eyes look over the edge after it. 54.45 he falls, 54.65 is no bump: something sets him down very gently. He looks at his own bottom. Toe pokes 55.16, 55.30: at the second the toe goes straight through; he looks at us.
- **feather1** 55.95–58.45, **feather2** 58.45–59.95: the last thing he has: one big soft feather. He puts it down with great care, sits (55.95), 56.15 yelp, 57.15 it slides down the hole. 58.45, 58.64 two bumps. Pokes 59.16, 59.30, 59.46, 59.65, 59.81: this time with his eyes wide open, looking round behind him after every poke; the three blades go round with him and are always behind his back.
- **wild1** 59.95–61.30, **wild2** 61.30–63.15: it goes wild with joy like a puppy: it races round and round him (a full circle in about .8 s, leaning into the bend) and the wood jumps up in cubes, the biggest so far. 61.30, 61.46, 61.65, 61.81: he is left on one thin pillar of cubes in a ring of nothing and bounces four times to stay on top. High, wide camera for this one.
- **stairs3** 63.15–63.95: the cut-open earth, now all in cubes (`cut.cubes`), three stairs 63.15, 63.45, 63.64. The act ends exactly on 63.95.

### act4.py · wood B `blue`, from 75.94 `moon` · 63.95 – 79.95 (the stream. big round stone in the pool: top y about .245 at (.68,.62); bank around (1.7,1.8), y about .28; water y about .02)
- **still** 63.95–67.95: everything has stopped, every cube is gone and so is the sun. Blue evening, quite still, his hole in the bank, nothing. 64.94, 65.03, 65.10 three claws come over the edge, only one hand. Then his eyes. He looks at the place where the sun was. 65.31, 66.65, 67.65: he goes down three ledges to the stream, small, on tiptoe. No cushion, no cap, no feather, no sun. Leave air. Maybe two shots.
- **monster** 67.95–68.46: it was waiting below. He lands so hard that all his quills stand up and buzz (tremble 40 times a second, small). Close, from below, eyes blazing: for a third of a second he looks like a real monster. 68.31 big blocks jump up around him.
- **search** 68.46–71.95: both got a terrible fright. It lies flat (level, blades down). He looks at his claws. Oh no. He looks for it behind a stone and under a leaf, on the shuffle. It creeps along right behind his heels, just as worried (hiss 68.7, 70.7).
- **race** 71.95–74.45: he steps back and falls into it: there you are! The blades spring up. They race off side by side along the bank, long, long, short. From 72.7 the low note is gone: it stops at the water's edge, he runs on, over the black pool, on nothing, his mirror picture under him. 73.6 he looks down.
- **stone** 74.45–75.94: the big round stone in the middle opens just in time: 74.45 bump, 74.64 deeper bump. Two eyes look out of the stone, and beside them three blades of grass.
- **moon** 75.94–78.81 (light `moon`): everything is clean, moonlight, a pool like a mirror. The floor in the stone is gone and he hangs by his claws. He waits for the bad thing. It does not come. 76.46 one claw touches the water: a ring. 76.94–77.31 six ticks. 77.46 another ring. He looks at us.
- **please** 78.81–79.95: he taps the stone seven times (78.81, 78.96, 79.15, 79.31, 79.46, 79.65, 79.81). Well? He is asking for it.

### act5.py · 79.95 – 95.95 (B `moon` to 87.15, then C `moon`, mostly inside the earth)
- **stroll** 79.95–84.47: 79.95 plop! the first fall he asked for, and he comes up beaming. Now a walk along the stream. 80.47 the three blades bow and lean against him. He holds one foot out and waits, it slides under. He stops, it stops. He hops (83.95 kick), it hops. Two shots if you like.
- **bow** 84.47–87.15: 84.47 they bow again and his eyelids bow too. It has been a long day. Slower and slower steps, a yawn. The moon in the pool.
- **falls3** 87.15–87.95 (C `moon`, cut-open earth): 87.15, 87.44, 87.64 the three deepest stairs. We fall with him. He squeezes his eyes shut and waits for the bump.
- **bed** 87.95–90.31: it does not come. A soft room at the bottom. He opens one eye. Under him is his moss cushion (big enough to lie on: use several or size 1.6), under his head his red cap, over him his feather. It never took them away: it was making his bed. 88.47 the blades sigh. 88.9 the floor sinks again, bed and all, gently, and for the first time his six claws do not grab: his hands lie open.
- **rock** 90.31–94.65: 90.31, 90.65, 91.95 the bed rocks him like a tide. Five warm breaths go through his fur (90.95, 91.03, 91.15, 91.46, 91.65). High above a square of stars, and the three blades look in over the edge. He curls up, nose under his arm like the fox cub (but the thin red line of his eyes stays in sight). 92.97 the low note goes: he floats a finger above the bed. 93.25 the quietest second: he pats the earth wall once. Lids sink until only a thin red line is left. Two or three shots: from the side with the shaft and the moonbeam, close, from above.
- **climb** 94.65–95.95: wide awake, he has an idea. Climbs the wall, a foot on every note (94.65, 94.95, 95.15, 95.31, 95.46, 95.65, 95.81), out at the top.

### act6.py · wood C `moon`, from 107.45 `first` · 95.95 – 111.95 (the diving game, and the present)
Ant hill: middle (−.33,.29), top 1.3 m. Seat (.75,2.95).
- **dive1** 95.95–99.95: he jumps in from the edge, on purpose, rolled up like a ball: 95.95 splash of cubes (6–12 cm). 96.15 yelp. 98.45 and 98.64 the hardest two bumps. He comes up beaming, 99.15, 99.30, 99.46, 99.65, 99.80: he stands halfway up the ant hill and taps his toe five times: here, come here! It hisses into place below. (2–3 shots.)
- **dive2** 99.95–103.95: 99.95 he dives and is caught, bigger cubes. 100.15 yelp. 102.45 fall, 102.64 set down softly. 103.15, 103.30, 103.46, 103.65, 103.80: he stands on the very top, tiny against the big moon, taps: here! A red cap and a tuft of moss fly up with the cubes.
- **hangair** 103.95–107.45: 103.95 the highest dive stops in mid air after .15 s. He hangs there on nothing, arms out, and has seen something: the night is over, high on the dead tree sits the first bit of sun (a small warm patch: use `gaps` up there or a warm lamp). 104.94–105.31 he stretches, six claws, one after another. Much too far. Below the three blades look up at him, then at the light, then at him. It remembers what he wanted.
- **shove** 107.45–107.95 (`first`): 107.45, 107.64, 107.80 the floor comes up to him, past the grass, past the foxgloves, each block bigger than the last. Close on him, the ground arrives under his bottom and carries him up, world falling away. Swell before each shove.
- **tower** 107.95–109.9: from far away: a tower of three huge mossy blocks (`Tower(w.y,.55,2.6,.25)`, high 3.05), blue shadow below, gold above, and on top, in the only sun in the wood, he sits. The widest picture of the film. Leave it time, slow camera. Tested cameras: from (.2,1.9,7.4) looking at (.45,2.0,2.6) fov 46 shows the lower blocks; from (−1.6,3.6,5.6) at (.55,2.9,2.6) shows him.
- **beside** 109.9–111.95: close on top. He is happy all through. Earth trickles off the sides (crumbs, hiss 108.7, 110.7). He does not hear it. He looks beside him, to share it (left, right). Nobody. He looks down: it is what he is sitting on.

### act7.py · wood C `pale` to 118.65, then `fresh` · 111.95 – 128.05 (it is gone)
- **crumble** 111.95–112.40, then **patch2** –115.95: 111.95 the tower goes to crumbs under him (Tower.cubes with fly, or sinking) and is flat ground. The sun has come down with him: one warm patch on the needles, the SAME camera as the first picture (`act1.patch`). Moss, cap and feather lie about. There are NO three blades (`blades=False`, or no friend at all). 112.46 … he does his dance (`dance(T,TUNE2,...)`) and sits, and the ground holds. He waits to sink. He looks down. He moves over a little, in case it needs room, and pats the free place beside him.
- **drop** 115.95–118.65: just before, he stands up; at 115.95 he drops his bottom on the ground as hard as he can. Thump. A little dust. Nothing. It settles. He puts his head on the ground and listens (`LISTEN`). He scratches at it very softly (117.3, 117.6, 117.9), as at a closed door. The saddest and the funniest at once. Lots of empty room around him.
- **runup2** 118.65–119.95: the same run up the ant hill as `act1.runup`, same camera: 118.65, 118.80, 118.97, 119.17, (stumble 119.31), 119.45, 119.64, 119.80 the jump.
- **in** 119.95–122.45: and he falls in! At the seat of `thinair` (top of the ant hill) three blades spring up. 120.6 the floor goes: he does not pedal any more, he lies back on thin air with his feet crossed, hands behind his head: somebody has him.
- **catch2** 122.45–127.15: 122.45, 122.64 bump, bump, it catches him. (124.65–125.94 no floor again: he swims in the air on his back.) 125.95 kick. Play between the two, new ideas welcome, simple and readable.
- **stairs4** 127.15–128.05: the cut-open earth: 127.15, 127.45, 127.64 on his bottom like a child, 127.95 the last thump is there, and he throws up his arms.

### act8.py · wood C `fresh` · 128.05 – 143.95 (the feather, and he flies the same way)
The feather's way along the voice: held note 128.05, steps UP at 128.97, slides DOWN at 129.65, steps down 130.67, slides away 131.70. His own way is the same line, 8 seconds later: 136.05, 136.97, 137.65, 138.67, 139.65. Write ONE function for the line and use it twice.
- **feather** 128.05–131.95: morning sun falls into the hole; it breathes out and the feather comes up on the warm air; he follows it with both eyes, all the way (his eyes above the edge, or sitting beside). It was not falling. It was floating.
- **practise** 131.95–135.95: he practises being a feather: arms wide, on tiptoe, long, long, short, tilt left, tilt right, bottom. His friend slides along underneath, just in case (hiss 132.7, 134.7).
- **leap** 135.95–136.65: 135.95 he jumps, arms wide; 136.05 the breath takes him.
- **float** 136.65–140.94 (2–3 shots): under him it opens as wide as the clearing with no bottom (`Chasm(w.y,.55,3.0,.15,1.65)`, hole in `friend=dict(blades=False,floor=0,x=..,cut=[c.hole])` or `pit.holes`). He goes the feather's way step for step. Sunbeams reach into it. His claws stay open. Seen from high above (tiny over the deep), and close to his face, and once from below against the sky. His face must be seen: use `FEATHER` with pitch about .5 and the camera a little below or level with him. The bottomless must read: look steeply down, let it get dark.
- **grab** 140.94–143.95: 140.94–141.31 the claws remember and grab the air, six times. He looks down. Far below little cubes gather and climb towards him: 141.46, 142.65 two big steps, from 142.81 on every step of the shuffle, a rising floor of cubes growing in size. It is coming to catch him. His arms go up in joy.

### act9.py · wood C `day` · 143.95 – 159.95 (the game of catch, and he gives the present back)
- **catch** 143.95–147.95: 143.95 bump! everything is cubes. 144.15 the blades duck, and he ducks his quills in the same instant. Both peep out. That was funny. 144.65, 144.81, 144.95 he throws it his things, moss, cap, feather; 145.31 hop, 145.45 himself after them. 146.45, 146.65 bump, bump.
- **catchb** 147.95–152.66: 147.95 again; 148.15 they duck again, on purpose. 148.65, 148.81, 148.95 it throws them back out, moss, cap, feather, and the feather sticks between his quills. 149.14 he hops in, 150.45 falls, 150.65 is set down softly. 151.95 last landing. Full sun, cubes everywhere, the happiest place in the film. 2–3 shots.
- **nono** 152.66–155.45: he bounces up and hangs in the air. The three blades look at the sun, then at him. He knows this. Last time it was gone afterwards. He waves both hands: no, no, no. He dances out of the way on tiptoe, on nothing (every step of the shuffle). It slides under him. He dances back. It slides back.
- **shove2** 155.45–155.95: 155.45, 155.65, 155.81 one, two, three, up again.
- **tower2** 155.95–158.65: the same tower, the whole wood in full sun. The best seat in the world. He does not even look at it. 156.7 the first earth trickles off the side, and this time he hears it: he looks down, puts a hand on the moss.
- **giveup** 158.65–159.95: he has turned his back to the sun, jumped up as high as he can (from about 158.1), and at 158.65 drops his bottom right in the middle. The top gives way, the tower goes back down into the ground, and he goes down with it, holding on. 158.94 last clap. Cubes, then dust, then quiet.

### act10.py · wood C `late` · 159.95 – 164.8, then the signature
- **last** 159.95–162.31: the first picture again, same camera. He looks left, he looks right. No hole. We see what he does not see: three blades of grass. 160.46 … the dance (`TUNE3`), and sits. The ground holds. Half a second of nothing.
- **home** 162.31–163.95: the ground sinks one step. His eyes grow. 162.65 one more. The sun comes down into the hole with him and lies on his face. A place to sit. The blades lean over him. One toe taps, once.
- **gone** 163.95–167.5: the floor is gone and so is he, hands open, two red eyes going down and looking up at us. The feather stays behind in the sunbeam for a moment, and goes after him. NOIZY STUDIO PRODUCTIONS.
