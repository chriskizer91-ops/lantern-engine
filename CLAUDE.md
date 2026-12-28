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

Same listener, different painter: Christopher's driving game (the `Hollow-Creek-` repo, version 11) runs without a screen as a film set, and the trucks do exactly what the choreography says. First film: `films/apesanteur.js` ("Apesanteur", dark French rap, 95 bpm).

Needs the `Hollow-Creek-` repo beside this one (or `HOLLOW_CREEK=` its folder), Playwright with Chromium, and `apt-get install -y libegl-mesa0 libgl1-mesa-dri` (Mesa draws about five times faster than Chrome's own software renderer). The game itself is never changed: a patched copy goes to the temp folder.

```
python3 lantern.py listen song.mp3
node drive/render.js apesanteur out/song/song.json out/apesanteur --workers 3     # pictures, 1920x864, 30 a second; carries on where it stopped
python3 drive/finish.py out/apesanteur song.mp3 --phone                           # title, bars, sound, film.mp4 and a phone copy
```

The same with the slow camera (below): `node drive/render.js apesanteur_slow out/song/song.json out/apesanteur_slow --workers 3`, or `--slow 24` with any film. Always a new folder.

`--shots drop2,moon` draws only those. To redo a shot after changing it, delete its pictures (`show.json` lists the times). `--part 48:53` on `finish.py` makes a short piece.

| File | What it does |
|---|---|
| `kit.js` | Everything a film needs inside the game, as `K`. `Stunt` puts a truck on `path(s)` to the centimetre, and the game's own springs, dirt and leaning do the rest. `air:[{a,b,g,flip,roll,spin,nose}]` is a flight that touches down exactly at `b`. Cameras: `track` (rides beside), `stand` (on the ground, turning), `bolt` (screwed to the truck). `land`, `splash`, `burst`, `flame`, `dust`; `once(id,at,s,fn)`; `thump(T)` follows the low drums; `flash`, `expo`, `lampK` |
| `studio.js` | Opens the game, patches it, loads the kit |
| `slow.js` | The slow camera and the ribbons of light (below) |
| `places.md` | 88 places and moments in the game worth filming, with exact coordinates, read from its code |
| `films/*.js` | A film: `K.LOOKS` (light), then `shot(id, from, to, {look, trucks, each, cam, key, warp})`. `s` is the stunt clock, 0 at `key`; `warp` slows time down without moving the landing |
| `render.js`, `finish.py` | Pictures, then the film |
| `films/hollow_creek.js`, `hollow_creek_ideas.md` | First stills and three written plans for the film that goes with the game |
| `films/high_country.js`, `films/high_country_mend.py` | The serene film to "Harp and Flute" (below), and its last touches on finished pictures |
| `films/views.js` | 32 calm views in the game, lens, truck and light, each checked against the ground. Copy from here |
| `looks.js`, `nature.js`, `rings.js`, `plucks.js`, `speed.js`, `patches.json` | Light, living air, rings on water, the harp's notes, the quick hands (below) |
| `set.js` | Keeps a set open on a port, for trying things: opening takes a minute, a picture less than a second |

### The slow camera (`slow.js`)

A game takes one snapshot per picture. The slow camera takes 24 or more moments inside one picture and adds them up as light, before the glow and the exposure. Spray turns to silk, edges are clean, shadows are soft, and the lens can be as wide as you like. It costs 15 to 60 seconds of drawing per picture instead of one, so use it for big moments or short films.

In a shot: `slow:{n:24, shutter:.5, lens:.012, on:0, near:1.6, sun:.012}`. `n` moments; `shutter` .5 is cinema, .7 suits water, 1 is dreamy; `lens` is half the lens's width in metres (.01 beside a wheel, .03 for a truck, .1 for a row of trucks); `on` is what is sharp: a truck's number, a point, `K.lensPoint(metres)`, or a function of `T,s` that gives one of them, which is a focus pull. `slow:false` keeps a shot quick.

Ribbons of light: in `each`, `const p=K.lamps3(truck)` says where its lamps are and `K.ribbon('name',p.tailL,{col,w,k,life})` leaves a line in the air there. Things stand in front of it and behind it as they should. `K.lamps=[...K.glow('name',4)]` lets it light the ground. `K.rib.clear()` wipes them. A film that begins with `/* on other` is a new version of that film (`apesanteur_slow.js`).

- Fast things close to the lens need more moments (`n:40`), or lamps draw combs instead of lines.
- For a ring of light the camera must stand higher than the lamps; from their own height it is only a line.
- In a set, `K.slowK=.3` draws a quick rough version of a slow shot.
- The game counts in steps of 1/240 s and a moment is shorter. Whatever a film reads from a truck (`K.lamps3`) must come through `K.asDrawn`, or it lags behind the picture. Dust thrown loosely in `each` counts once per picture, in `K.once` always.
- After changing `kit.js`, `slow.js` or `studio.js`, close the set and open a new one.

### Serene films (`films/high_country.js`)

Christopher wants these "absolutely beautiful scenic and Serene": no jumps, no hits, no flashes, no shaking lens. The picture that comes back is **the portrait: the whole SUV**, always the same size, place and lens, muddier each time, in another landscape (they did not like coming back to the door).

- `portrait(id,a,b,x,z,yaw,{look,dirt})` in the film does that picture. The sun belongs at the truck's side, or it becomes a black shape and the mud is lost.
- Mud: `dirt:[[amount, wet, colour, sand], tread, wheel wet]`; colour +1 red clay, -1 black peat. Clean is `[[0,0,0,0],0,0]`.
- Light: `look:{like:'hc_rose',sunDir:[yaw,height]}`. Eight looks from night blue to night blue: hc_blue rose morning noon gold copper dusk night. `looks.js` says what every number does and how far it may go.
- `harp:{eye,at,fov,far}` in a shot lets a ring open on the water for every pluck of the harp (`plucks.js`, made for this one song). Best with the lens 1.5 to 3 m over the water and the rings 4 to 20 m away. `calm:.9` takes the wind off the water.
- `K.birds`, `K.motes`, `K.mist`, `K.snowfall`, `K.spindrift` are explained at the top of `nature.js`. Seeds shine only towards the sun.
- `fade:1.1` in a shot melts it into the next one. `render.js` draws the extra pictures into `tails`, `finish.py` melts them. `lines:[…]` in `K.WORDS` is quiet lettering, `open` and `close` the seconds of dark at both ends.
- `K.fast` leaves out what the adding hides, about twice as quick. `--piece 120` shares long shots among the workers and lets a stopped shot go on in the middle.
- Pieces of one scene can differ by about 1 % in brightness where they meet. `finish.py` finds those places in `eye.txt`, says so ("join in clean at 602") and evens them out.
- A scene drives exactly the same way every time (`K.fresh` wipes the game's memory of tyres, ripples and spray before each one), so pieces and redrawn pictures join to the millimetre. If you add something to a scene that keeps a memory, wipe it there too. `turn:[a,b,c,d]` in a shot is the angle its wheels start at.
- Look at the beginning and the end of every scene, not only its middle (`fade` lets a scene run on longer than its bars). Reeds stand in front of the lens there, trucks lean, tracks begin in the open.
- Night into day needs a long melt (2.9 s); 1.1 s feels like a hit.
- Calm films: `finish.py … --key 300 --crf 19`. With a whole new picture every two seconds the still scenes tick faintly. `calm:1` on a line of `K.WORDS` puts out the stars behind it (they read as accents on small letters).
- Small faults in finished pictures can be mended in minutes instead of drawn again: `films/high_country_mend.py` (sparkle in a mirror, puddles in ruts that snap, a hop or a jump of light at a join). It writes a second folder, `finish.py` runs on that one. `python3 drive/nod.py out/high_country 2355 2530` finds hops of the whole picture.
- Before sending, let several fresh eyes go through the finished film scene by scene, and one sceptic check what they found. That found ten things after I had called it good.
- To redo a scene, delete its pictures in `pictures` and in `tails`.
- `K.track` and `K.stand` tilt the lens a little on every bass drum. In a calm film say `{hand:0,thump:0}`. `K.rehearse` does not show it (no drums there), only the drawn pictures do.

**Close scenes are what they love most** ("very high detailed shots of the SUV doing SUV things which is what the game is about"): lens .5 to 2 m over the ground, 3 to 7 m away, wheel, spring and water or sand at work, slow (`warp` .4 to .6), and a wide quiet landscape behind. Put one between every two or three big views. Six to copy from in `high_country.js`: `creek` and `wade` (bow wave, spray), `black` and `grip` (water running off, a wheel climbing or dropping while the body stays level), `rise` (out of the lake), `bite` (sand off the tread).

- `mirror:1` in a shot gives the truer mirror: sun, mountains, dunes and spray stand upside down in the water, wheel arches are dark. The game itself only mirrors what is near. Use it wherever still water fills the picture (not where silver water should stand out against a golden dune, as in `rise`). Its code stands before `creek`, with `crest` (foam on the bow wave), `inside` (a small lamp in the wheel arch) and `slide` (the lens gives way slowly).
- The ground keeps real tracks only within about 819 m of the middle of the map (x and z). Further out the wheels leave nothing.
- `init` in a shot may dig a rut or wipe moss from the ground before the truck comes (`grip`, `rise`). It stays for the rest of that worker's set.
- Judge stills at full size. Fine stripes in water, woven dots in mirrors and trembling ripples do not show on a sheet. Trembling shows only in a run of pictures: draw 16 in a row.
- Stripes in calm water come from three places: lapping rows by the shore, sand ripples on the lake bed (two separate painters, 17 cm apart), and the mirror's search. `patches.json` calms all of them; the ripples only under the big lake at (470,-265). To see which it is, draw once without water (`hcWaterDraw=()=>{}`) and measure the distance between the stripes.
- Glass: the game draws it as random dots. With the slow camera a window is there as a whole or not at all in each moment (`patches.json`, "clear glass"), so it adds up to smooth glass. The same trick works for anything the game dithers.
- On a slope soft sand gives way in front of the wheels instead of lifting them: the truck sinks a little deeper with every metre, to its belly after five seconds. `firm:.12` in a shot says how deep a tyre may cut (see `bite`). A still drawn after a short run-up does not show it: measure `Math.max(...GAME.car.wheels.map(w=>w.mlZ))` at the end of a scene, or look at its last picture drawn from the start.
- Patches are put in when a set or a worker opens. After changing `patches.json`, open a new set.
- A long drawing: three workers draw about 7 pictures a minute, the whole film takes most of a day. `eye.txt` belongs to `pictures`: throw both away or neither. To stop `render.js`, end node first (`kill -9`), then its browsers, or it opens new ones.

Learned the hard way:

- `K.rehearse(shot)` drives a shot without painting and reports crashes, trucks through the ground, a hidden or tiny truck. All 75 shots take 11 seconds. Always do it first.
- The game's eye adapts to brightness. The picture maker starts it fresh at every cut. A lone still drawn on an open set carries over the brightness of the picture before, and lies.
- Put landings on real drums: compare them with `hits` in `song.json`, not only with the beat grid.
- Trucks coming at the lens need thin air (`fogDen` about .0004), or their own headlights turn the fog into a pale film over them.
- At night keep `LOOK.con` under 1.05, or the shadows go black.
- Trucks clear bushes and yuccas from their own path by themselves. `clear:[[x,z,r]]` also keeps plants and shore reeds out from in front of the lens: close up a reed is a brown block.
- Lightning (`strobe` in the film) flickers twice. Two strikes within a second make four flashes: give the second one `again=0`.
- The game sows desert plants square by square while you drive. `K.plants` puts them all there before the first picture of a scene, or yuccas pop up during its first second. If anything else appears late, compare a scene's 1st, 10th and 40th picture.
- After big landings trucks hug the ground (`hug:0` turns that off).
- From straight above, tracks begin where the truck was put down: give the shot enough `pre` seconds to drive in from outside the picture.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.
