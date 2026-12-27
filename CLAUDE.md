# Lantern: guide for Claude

Christopher (GitHub `chriskizer91-ops`) can't code and uses a phone. He sends a song or an idea; you run this and send back a finished video. Creative choices are yours unless he makes them. Explain in plain words, prove with pictures and simple numbers.

Christopher's artist name is **noiz**, and every film is signed **NOIZY STUDIO PRODUCTIONS** (with a Z and a Y, never "Noise").

## Start (about half a minute)

```
sh setup.sh            # python parts, compiles 6 C files, opens the 9 places (2.5 GB on disk)
python3 lantern.py help
```

`sh setup.sh K H` opens only the places you name. A song film uses K, H, E and G.

## He gives you a song

1. `python3 lantern.py listen song.mp3`, then look at `out/<song>/what I heard.png`. Are the beat marks even? Do quiet and huge land where you would expect? If the speed is clearly double or half, or he says it feels wrong, pass `--bpm` / `--meter`.
2. `python3 lantern.py song song.mp3 --title "…" --stills 24`, then look at `stills.jpg`.
3. Full film: same command without `--stills`, add `--phone` for a small copy. Run it in the background; it takes about 1 s of processor time per picture. If it is stopped, the same command carries on where it left off. Change the show, though, and you must use a new `--out` folder, or the old pieces are reused.
4. Send him the film and the phone copy. Never commit films or songs to this repo.

The look is chosen in `render.open_film`: `storm` if the song is heavy and has three or more long holes in the bass, else `fireworks`. Force it with `--style`. The third look, `--style duel` (the angel and the Maw), is never chosen by itself.

He hears things you can't. Ask him where it felt right.

## Rules learned the hard way

- **Memory:** two workers at 1080p use about 4–5 GB together. Do not run Blender or a third worker beside them on an 8 GB machine.
- `picture(T)` returns the same buffer every time. Copy it before drawing the next one.
- A burst first shows one picture after its time, so the sound is put 33 ms later. Keep that.
- Bright scenes: the sky lifts everything. `Film.adapt` closes the eye; faces (G) also need their light held back (`face` in `choreo.py`).
- Words are easiest to read over dark ice (y about .34–.42 in the opening shot) or in the empty sky.
- Light in a place is about 7 times brighter on screen than the number you type (exposure). New solid things (`tris`) want colours of .001–.05, glowing lines .1–.5.
- Anything solid drawn over the ice must clear the ice mask under it, or reflections show through.
- Flashing: keep full-screen flashes to 3 a second at most. `python3 tests/flash.py film.mp4` measures it.
- **Motion:** Christopher saw the storm elk's headbanging as a glitch, and wants no reindeer in the duel look. Nothing solid should snap on a beat. Let it swell *before* the hit and arrive on it (`swell`, `bite` in `duel.py`), and put the sharpness into light, teeth and cuts. Nothing may jump: every count that grows needs `ss()` around each step.
- He likes abstract, patterned, too big to understand. Glimpses first, the whole thing late.
- Look at full-size stills of the busiest moments before a full render. A render is an hour; a still is a second.

## How it works

Every place was rendered once in Blender/Cycles with **each group of lamps as its own picture** (`lay`: groups × 3 × H × W, half floats), plus colour, surface direction and distance. A film picture is a weighted sum of those layers, moved by the camera through the distance map, with people, snow, smoke, fire, northern lights and fireworks painted in at the right depth. That is why it is fast without a graphics card.

| File | What it does |
|---|---|
| `engine/song.py`, `listen.c` | Listener. Onsets in 37 bands → tempo by self-similarity → every tempo walks the song at once (bar-pointer Viterbi) → beats settled on the exact start of each sound → bar lines from bass and chord changes → parts, loudness, repeats, hits, tune |
| `engine/choreo.py` | `Show(M)` turns hits into fireworks, `film(M,…)` adds cameras and words. This is where the taste lives |
| `engine/storm.py`, `storm.c` | The heavy look. `Story(M)` reads the song: `holes` (bass gone, world freezes), `blows` (big hits: camera, giant, jaws), `bolts` (lightning), `grow(T)` 0…1 how far the story has come. `Giant`, `Jaws`, `cracks`, `pit`, `strike`, then `plan` for the cameras |
| `engine/duel.py`, `duel.c` | The angel and the Maw. `Blades` builds everything from rings of blades (`ring(c, frame, angle, radius, length, lean, curl, width…)`). `Wheel` the sky, `Lake` the mouth, throat and frost crystals, `under` the rings below the ice, `rows` the closing teeth. `film` finds the three long silences (reveal, before, after) and hangs the story on them |
| `engine/stagehand.py` | `Film`: `.lake .square .valley .faces` shots, `.say` words, `.picture(T)` |
| `engine/fireworks.py`, `fw.c`, `sky.c` | Fireworks, their light on snow and ice, reflections, smoke, the elk of light |
| `engine/engine.py`, `light.py`, `paint.c` | Places, relighting, people, snow, glow, lettering |
| `engine/sound.py`, `drums.py` | Instruments and firework drums from pure arithmetic, for films that write their own music |
| `engine/render.py` | Pieces of 120 pictures, one worker per processor, joined with `-c copy` |
| `engine/places.py` | `pack` / `unpack` places (EXR, DWAB: about 30 MB each, 0.3 of 255 average difference) |

### Fireworks list

`dict(t=seconds, w='sky', kind, u, v, c, c2, r)`: u −1…1 left to right, v 0…1 low to high, r size.
`dict(t, w='rack', kind, i, c, c2, r, tilt)`: i 0…8, the nine racks on the ice.
Sky kinds: peony chrys willow kamuro crown ring saturn palm pip salute strobe crackle spider crossette heart sun snow text (`txt`, `hold`). Rack kinds: comet mine fan spray fount (`dur`).
Colours: gold amber red orange lime green teal blue violet rose white silver ice. Do not stack many sky bursts at the same u,v; `Show.spot` keeps them apart.

### Places and their lamps

A cabin and porch · B bridge · C square at dusk · D sun stone on the hill · E the valley from above · F lantern close-up · G faces round the fire · H square under the great tree · K the frozen lake. Lamp groups are listed in `places/packed/<letter>.json` under `groups`. `f.I[group]=strength`.

### A film by hand

Copy `films/midnight_on_the_ice`. `cues.py` is the fireworks and the clock, `film.py` the shots (must define `F` with `.SH`, a total, fps and `.picture(T)`), `music.py` writes the wav. Then `python3 lantern.py film <name>`.

### A new place

In `blender/` (needs `pip install bpy pyoidn OpenEXR`): copy `sK.py`, build with `Stage` (`stage.py`) and `assets.py`, put lamps in groups, then `python3 sX.py 2560 1440 160`. At that size render in two halves (`HALF=0/2`, `HALF=1/2`, then `python3 join.py X 2560 2`) to stay inside 8 GB. `python3 bake.py X`, `python3 ../engine/places.py pack X`. If fireworks should show there, give it an entry in `Show.AIM` in `fireworks.py`.

## Driving films (`drive/`)

Same listener, different painter: Christopher's driving game (the `Hollow-Creek-` repo, version 11) runs without a screen as a film set, and the trucks do exactly what the choreography says. First film: `films/apesanteur.js` ("Apesanteur", dark French rap, 95 bpm, desert, storm). Second: `films/pan.js` ("Pan", steel drum and deep bass, 122 bpm: trucks play a steel pan the size of a valley, on flooded salt). Third: `films/pan2.js` ("Pan 2", the same song as a night-time tropical drift: palms, mud and water, stars, road flares, no drum, no ramps, and neon blue tracks that light up on the drum at 1:11). Fourth: `films/saltpan.js` ("Salt Pan", 30 seconds for the release of the game of that name: one whole day on the pan, and five trucks write the name in blue light). Its music is cut out of "Pan" by `films/saltpan.py`.

Needs the `Hollow-Creek-` repo beside this one (or `HOLLOW_CREEK=` its folder), Playwright with Chromium, and `apt-get update; apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri` (Mesa draws about five times faster than Chrome's own software renderer; if one of the four is missing it is not used, and the log says "slow renderer"). The game itself is never changed: a patched copy goes to the temp folder.

```
python3 lantern.py listen song.mp3
python3 drive/sky/make.py                                                         # once per machine, before a film with painted skies: about 70 MB each, two minutes a sky
node drive/render.js apesanteur out/song/song.json out/apesanteur --workers 3     # pictures, 1920x864, 30 a second; carries on where it stopped
python3 drive/finish.py out/apesanteur song.mp3 --phone                           # title, bars, sound, film.mp4 and a phone copy
```

`--shots drop2,moon` draws only those. To redo a shot after changing it, delete its pictures (`show.json` lists the times). `--part 48:53` on `finish.py` makes a short piece.

| File | What it does |
|---|---|
| `kit.js` | Everything a film needs inside the game, as `K`. `Stunt` puts a truck on `path(s)` to the centimetre, and the game's own springs, dirt and leaning do the rest. `air:[{a,b,g,flip,roll,spin,nose}]` is a flight that touches down exactly at `b`. Cameras: `track` (rides beside), `stand` (on the ground, turning), `bolt` (screwed to the truck). `land`, `splash`, `burst`, `flame`, `dust`; `once(id,at,s,fn)`; `thump(T)` follows the low drums; `flash`, `expo`, `lampK` |
| `studio.js` | Opens the game, patches it, loads the kit |
| `films/*.js` | A film: `K.LOOKS` (light), then `shot(id, from, to, {look, trucks, each, cam, key, warp})`. `s` is the stunt clock, 0 at `key`; `warp` slows time down without moving the landing |
| `render.js`, `finish.py` | Pictures, then the film |
| `set.js` | Keeps a set open on a port, for trying things: opening takes a minute, a picture less than a second |
| `models.js` | The model shop: meshes from code (`K.tube`, `K.lathe`, `K.join`…), materials (`K.mat`), things in the scene (`K.props`), lamps (`K.lamps`), ground of our own (`K.grounds`). Emptied and filled again for every picture |
| `parts/*.js` | Things a film can switch on; each file begins with its own list of what it can do. `sky` five real skies (`look:{sky:'dusk',sunAz}`), `salt` the flooded plain and its mirror (`flood:1`), `pan` the steel drum, hand size and valley size, `light` halos, crystal towers, light on the water, trails, `isle` palms, rocks, the player, birds, `lens` film camera and depth of field (`film:1`, `K.lens`), `ramp` chrome ramps and whole jumps (`K.jump`), `race` drifts and duels said the way a stunt coordinator says them (`K.drive({at,yaw,V,turn})`, `K.after`), `spray` curtains, ropes, drops, clods and haze off the wheels (`flood:{spray,big,mist,dirt}`), `shore` palms, reeds, posts, road flares, torches, fog, `glass` water on the lens (`K.wetLens`), mud on trucks (`K.mudDirt`). Mud flat, tyre tracks and neon tracks are in `salt` (`flood:{mud}`, `K.tracks`). `*.patch.js` beside them change the game's own shaders |

`drive/salt-pan/` is the hand-over for the game **Salt Pan** (Hollow Creek 11 made into a flooded salt flat with a tropical island, built in another session): `PROMPT.md` to paste, `BRIEF.md` for the builder, `pictures/` to match, `skies/` the film's skies packed for a phone (`pack.py`).

Learned the hard way:

- `K.rehearse(shot)` drives a shot without painting and reports crashes, trucks through the ground, a hidden or tiny truck. All shots of a film take 10 to 40 seconds. Always do it first.
- The game's eye adapts to brightness. The picture maker starts it fresh at every cut. A lone still drawn on an open set carries over the brightness of the picture before, and lies.
- Put landings on real drums: compare them with `hits` in `song.json`, not only with the beat grid.
- Trucks coming at the lens need thin air (`fogDen` about .0004), or their own headlights turn the fog into a pale film over them.
- At night keep `LOOK.con` under 1.05, or the shadows go black.
- Trucks clear bushes and yuccas from their own path by themselves. `clear:[[x,z,r]]` also keeps plants out from in front of the lens.
- Lightning (`strobe` in the film) flickers twice. Two strikes within a second make four flashes: give the second one `again=0`.
- After big landings trucks hug the ground (`hug:0` turns that off).
- `K.rehearse` does not see two trucks flying through each other. Work out the smallest distance between them over the shot; keep it above 3 m.
- Seen from straight above, water shows its dull floor. `flood:{mirror:14}` keeps the sky in it: the trucks then drive in the sky.
- `DEVW.off.far=1` takes the game's far hills away. The flat salt runs from x -28000 to 28000 and z -1000 to -32500; stay in the middle of it.
- For a picture on its head use `flip:true` in the shot, not a camera held upside down (the water mirror goes black).
- `K.lampK`, `c.lampK` (one truck) and `dark:true` now rule the beams of every truck. Headlights mirrored in water or steel are always brighter than the lamps themselves: `lampK` .05 to .3 there, or `dark:true` for trucks that follow.
- A ring of light (`K.ripple`) follows the ground, ramps included, and stands up like a curtain under one. Give it `y:-.04` (flat water).
- Trucks over the bumps of the steel valley slam. Take a line between two notes (angles 1.309, 2.37), not across them.
- `lift:pump` over about .25 makes a parked truck hop by itself: he sees that as a glitch.
- In `K.track` the camera follows the direction of travel. A truck that stands still and sways (`sw`) whips it round: `sw:0`.
- A camera that rises out of the big drum passes the height (150 to 420 m) where a hollow mirror turns its picture over, and the whole steel flashes: `valley(glow,{soft:.09})` there.
- Low sun straight into the lens over steel: `film:{streak:0}`, or a flat grey bar lies across the picture.
- `K.WORDS` also takes `fade:[a,b]` (the picture goes to black) and `mix:[[t,seconds]]` (a soft cut).
- Run `tests/flash.py` on the full-size film too: a small rough one hides flicker.
- Six reviewers with one skeptic each, on the finished pictures, found 26 real faults in a film that looked done. Worth it every time, before the last render.
- A film that needs skies says so: `K.open=()=>K.sky.load([...])`. Every worker holds its own copy, about 2.5 GB each with all parts: three workers on 16 GB, no more.
- **Night over wet mud:** headlights make flat beige pools on the ground. `K.lampK` .1 to .3, `film:{glare:1.4}` or less.
- Night skies are placed by what is in them: `look.skyAt:{milky:yaw}` (or `moon`, `storm`). Look where the camera points, then put the Milky Way there.
- Straight down at dusk is murky brown. A slanting view from above keeps the burning sky in the water. At night straight down works: the trucks drive among the stars.
- `K.wetLens` runs on the stunt clock: never use it in or just before slow motion (a brown smear hangs over the picture), and keep its mud near 0 at night.
- `K.flood.mist` above .5 with several trucks one behind the other turns into smog with a hard edge: .3 there.
- A wave of light over a whole valley needs a short tail (`tail:5`), or it fills up and looks like a ball.
- Rough things must not mirror sharp clouds: streaks of sunset on a flat bumper look like planks of wood (`lnEnv` in `lens.js` blurs them now).
- `K.tracks` are emptied at every cut, `K.flood` is not.
- **Lamps on, ground dark:** `face` in a look (3 to 6) makes the lamp faces brighter than their beams. With `K.lampK` divided by the same number the lamps look on, and no beige pool lies on the mud.
- At night the ground wants `flood:{mud:1}` and `bars` .35 or less: dry bars of mud and the mounds under palms burn white in lamps and moonlight. Seen from above, or in a calm mirror, `bars:0`; palms beside the moon `bank:0`.
- Clods (`flood:{dirt}`) look like black paper against the sky. At .02 or less none are made.
- Water sheets thin out where they land and where they fold (`spray.js`). A big close curtain wants `shut:.17, glass:.6`: real ropes of water. With a slow shutter it turns into fog. `spray` also makes the drops fewer: raise `fine` with it. `ropes` .25 in slow motion, or strings of water look like scratches.
- Drops on the lens (`K.wetLens`) stand still while everything rushes, and read as clods over dark water. Leave them out of fast night shots.
- Stars in water from high up: `ripple:.02, swell:.05`, written after `top()`. With more they break into dirt.
- `K.tracks` with `grow` alone lights only one wheel line at its head; with `mid` and `reach` both.
- An `edge` lamp has a fixed place in the world. When the truck turns it stands in the open as a coloured spot: let it die.
- Two shots in a row of the same trucks from nearly the same side are a jump cut, even with another size. Go to the other side, or to a long lens (`fov` .40: five trucks under a huge moon).
- A whip pan into a dark sky needs `K.expo` to rise with it. Two shots of the same movement need the same light: measure the mean brightness on both sides of the cut.
- Far palms vanish at 900 m: `palms({...,far:2000})` when the camera pulls back.
- First review of PAN 2: 56 faults, all real. The second, after fixing them: 29 more. Plan for two rounds. `K.rehearse` and stills find none of these.
- By day water is a lagoon only with `scat` (`salt.js`: what deep water gives back) and a bed of white sand; without it it goes green. `reef()` in `films/saltpan.js` paints depth on two centimetres of water, `pool()` is really knee deep.
- Low sun turns shadows brown. `film:{shade:[1.02,.80,1.55]}` makes them plum.
- The eye adapts slowly inside a shot: a sunrise in one take gets darker instead of brighter. Lift `K.expo` with the sun.
- Writing with trucks: letters of single lines, kern L and T, round every sharp corner by hand (two wheel lines cross at a point).
- `thump` on the aim of a camera beside the trucks throws the whole picture up on a drum: he sees a glitch. `thump:0` there.
- The sun belongs in a gap. Turn the look by a degree or two (`dayl(NORTH-.034,…)`) until the disc stands free of trucks and roof racks from the first picture to the last. With the sun under 5 degrees keep `hour()` under 4.6: above it the sky's glow stands higher than the disc, and there are two suns.
- Water deeper than about .2 m makes the spray shoot out of the rim. For the look of depth take half the depth and twice the `tint`.
- Two trucks, the camera behind the second: it drives through the sheets of the first. `flood:{spray:.16, fine:3}`, drops instead of sheets.
- Trucks that write: every stroke must end where the truck can leave without crossing the next letter. A ring of light born inside a word reads as an O; let it start outside.
- `hour()` and `K.keys` stand still for a moment at every key: put a key where a colour changes too fast.
- First review of SALT PAN (30 seconds): 58 findings, 50 real. A stranger could not tell it was about a game: say it in words.
- Second review: 21 more, 20 real, a third of them brought in by the repairs. After it a last look, old pictures against new: one jump cut.
- Tall sheets of water in slow motion look like torn plastic film. `flood:{spray:1, sheet:.2, ropes:0, fine:2}`: a cloud of beads instead.
- The same truck in the same place on both sides of a cut twists, and two paints there look like one truck that changes colour. Let the near truck change (red, then white), and carry one of them over the next cut.
- `K.ripple` is wavy on purpose. For a clean neon ring take `K.mark`.
- `K.lampK` dims the tail lights too: raise `face` with it.
- Before a full render `cp` nothing and delete nothing: move the old pictures of a shot into a folder beside `pictures/`; one can compare, and go back.
- Stopping `set.js` takes `kill`, then `kill -9`: the browser closes at the first, but the port stays taken until the second.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.
