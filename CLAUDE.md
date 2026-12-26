# Lantern: guide for Claude

Christopher (GitHub `chriskizer91-ops`) can't code and uses a phone. He sends a song or an idea; you run this and send back a finished video. Creative choices are yours unless he makes them. Explain in plain words, prove with pictures and simple numbers.

## Start (about half a minute)

```
sh setup.sh            # python parts, compiles 6 C files, opens the 9 places (2.5 GB on disk)
python3 lantern.py help
```

`sh setup.sh K H` opens only the places you name. A song film uses K, H, E and G. The shadows look uses none; open just K to satisfy the check.

## He gives you a song

1. `python3 lantern.py listen song.mp3`, then look at `out/<song>/what I heard.png`. Are the beat marks even? Do quiet and huge land where you would expect? If the speed is clearly double or half, or he says it feels wrong, pass `--bpm` / `--meter`.
2. `python3 lantern.py song song.mp3 --title "…" --stills 24`, then look at `stills.jpg`.
3. Full film: same command without `--stills`, add `--phone` for a small copy. Run it in the background; it takes about 1 s of processor time per picture. If it is stopped, the same command carries on where it left off. Change the show, though, and you must use a new `--out` folder, or the old pieces are reused.
4. Send him the film and the phone copy. Never commit films or songs to this repo.

The look is chosen in `render.open_film`: `storm` if the song is heavy and has three or more long holes in the bass, else `fireworks`. Force it with `--style`. Never chosen by themselves: `--style shadows` (something plucked and a deep bass, or when he asks for light and shadow) and `--style duel` (the angel and the Maw, for heavy songs with long silences).

He hears things you can't. Ask him where it felt right.

**New looks:** he wants this tool to grow with each song. Talk through ideas first, then show him a few seconds of each new scene, with the song on it, before drawing a whole film.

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
| `engine/ears.py` | Closer listening for the shadows look: every pluck with its note, every bass slam with how long it rings, the long voice as one line. Kept in `song.json` under `ears` |
| `engine/shadow.py`, `shadow.c` | The shadows look. `Stage.draw(q)` paints one moment; `Heard` answers questions about the song; `Harp` the strings and walls; `Film` the scenes and `plan()` which picks them |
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

### The shadows look

No places and no Blender: light is worked out exactly, so it is clean and needs no noise removal.

- Things in front of the lamp are drawn on a map as the lamp sees them (`GW` x `GW`, from -`R` to `R`). In the haze, everything along one direction out of the lamp lights every line of sight in one plane, so the whole beam-and-shadow picture is one matrix product: map -> `polar` -> `@ kernel` -> `unpolar`.
- `q` is a dictionary, one moment: `cam` ((x,y,z),(look at),width of view), `lamps` [(dx,dy,colour)], `hist` the lamp's brightness as it travels outwards, `paint` functions that add darkness to the map, `strings` that throw shadow, `slits` that let light through (strings that sound), `light` lines you see, `beams` searchlights, `veils` sheets the shadows land on, `haze ex toe` for mood, `prism=True` when every lamp should shine through the strings in its own colour.
- Scenes: `alone slam grand peacock near press prism corona finale home out`. Each is `scene(T, start, end)` and can be put anywhere. `F.look=F.grand` forces one for tests.
- Lines that point straight away from the lamp look sharp in the haze; lines across it go soft. That is why rays, fans and tall strings work and blobs do not.
- He turned down figures: skirts and wings of thread looked like umbrellas, spinning blades in colour looked like a fan. Keep it strings, rays, rings, beams.
- Colour waits for the long voice. Before it: bone white, red C strings, blue F strings.
- `Heard.pulse` and `Film.after` hold the light through fast bass runs. Without that it blinks 4 times a second and fails `tests/flash.py`.

### A film by hand

Copy `films/midnight_on_the_ice`. `cues.py` is the fireworks and the clock, `film.py` the shots (must define `F` with `.SH`, a total, fps and `.picture(T)`), `music.py` writes the wav. Then `python3 lantern.py film <name>`.

### The deep-water studio (creatures, bones, strings of light)

A second way of making pictures, beside the packed places: real light followed through dark water, on two processors, no graphics card. Built for *Harp and Grime*. `sh build_deep.sh` once (fetches embree and oidn, about 140 MB, compiles two C++ files).

| File | What it does |
|---|---|
| `engine/sculpt.cpp`, `sculptor.py` | `Clay()`: a thing described with soft tubes, plates, lumps and cuts comes back as a weathered mesh. `c.tube(points,a,b,up=…)`, `c.lump`, `c.cut`, `c.scoop`, `c.mesh(h)`; `h` is the size of the smallest detail in metres. `sym=.01` mirrors left and right |
| `engine/deep.cpp`, `stuff.h`, `deep.py` | `Deep()`: `mesh`, `inst`, `bake` + `baked` (things that stand still: work out colours once, much faster), `lights` (glowing lines), `shot(look(eye,to,fov,lens,focus),W,H,spp,bounces,threads=…)`, `grade`. `stuff.h` is what bone, silt, stone, ice, wood, brass and eyes are made of |
| `deep.wrap(mesh,O,D)` | lays threads on any shape: this is how a creature is woven from light |
| `engine/lakebed.py` | silt that drifts against whatever lies in it, stones, the underside of the ice |
| `creatures/whale.py` | the skeleton: 178 bones, 123 different ones, `place(pose)` puts them together, `strings(J)` gives the 47 harp strings (C red, F blue, as on a real harp) |
| `creatures/whale_alive.py` | the woven body, flukes, eye, lids, heart. `heart_lines(…,beat=0..1)` |
| `creatures/portraits.py` | nine finished angles, `--test` for small ones |
| `creatures/whale_set.py` | `Rest()` asleep on the lake bed, `Awake()` alive under the ice, `motes`. Poses are plain lists of points: `REST`, `SWIM` |

| `creatures/whale_motion.py` | how she moves. `swim(path,d,ph,…)` gives a pose: a wave that grows from neck to tail, bones that never stretch, fluke and flipper tips that arrive late. `Moving(pose)` films it (`.move(pose)` each picture), `Stirring` is the sleeper that can breathe, `wake` the threads left in the water |
| `creatures/song_drive.py` | `Drive(song, heard)`: every harp note on its own string, bass weight, hi-hats, bars |
| `creatures/flow.py` | the song as movement. `Flow(drive)`: tail strokes that land on the bass, a surge and a glide (`D`, `push`), `mel` the melody as a height. `Riding(path,…)` lets the melody travel down the back. `ramp([(film time, scene time),…])` slow motion, `Shift` keeps the music right inside it |
| `engine/edit.py` | the editing table, on finished pictures, about 0.1 s each: `zoom shake turn split smear rings shards gain bloom sat bars lids hole echo`, and `burst` (picture A was a pane of ice, B is behind it) |
| `films/harp_and_grime/cut.py` | the edit list of the film: `BLOW` (big hits; keep `shake` small where thin bright lines fill the picture, it counts as flashing), `HOLES` (silences: colour drains, frame narrows), `FLASHBACK` (quick cuts to other seconds), `STUTTER`. Change it and run `cut.py go out.mp4`: nothing is drawn again |
| `creatures/previz.py` | sketches of a movement, a second each. Always look at twelve of these first |
| `films/harp_and_grime/shots.py` | the shots. `python3 shots.py swim sheet` (sketch) · `swim still 71 74` · `swim 0 999` (render) · `swim join out.mp4` |
| `films/harp_and_grime/film.py` | the whole film: 36 shots, every cut on a bar. `list` · `sketch` (line drawings, 16 s for all) · `still land:138.8` · `go` (draws; start it twice for two workers, a minute apart) · `borrow` (takes the finished clips) · `join out.mp4`. `ROUGH=1` in front draws it small: about 1 s a picture, the whole song in 50 minutes, shot number and time in the corner |

A new shot is a small class in `film.py`: `pose(t)`, `cam(t,A)` and, where needed, `lamps`, `extra` (silt, sparks), `grown(t)` (how far the threads have woven themselves, 0..1). `Lying` is the sleeper, `Deep_` anything swimming, `Still` a frozen moment, `Above` puts the whale into any packed place (`place`, `S` size, `O` where, `glow(t)` light coming up through the ice). `lie()` and `become()` in `whale_motion.py` go from asleep to swimming without stretching a bone. `shatter()` breaks the threads into hard facets. An eyeball only exists once the lids open. Before a long draw: `sketch`, then a `still` of every shot.

Drama, learned from Christopher: an even speed is dull. Let the body answer the song (`ride(...)` in `film.py`). Before a big moment take light away (0.3 s of dark is enough), then give everything at once: light, a push of the camera, a ring, colour split, and *slow time* right after. A whale's back must not fold: keep the tightest bend above about 5 m (the first version, which he liked, was 8.5). The frame is narrow in the verses and opens when the whale breaks the ice.

Whose eyes: Christopher wants the film to be a show we somehow get a secret view of. Never cut to the villagers. Give every shot a place we could be hiding (behind the boat, under the ice, lying on it, in a hole) and light the whale like a performer: `beams(t)` in a shot returns shafts of light, `rig()` is a row of lamps that swing on the bass.

Movement, learned the hard way: one tail stroke per bar when cruising; never faster than about one stroke in 1.7 s, or an animal this size looks like a toy. Put strokes on the bass. Measure the biggest change of speed between two pictures at the tips (`shed`): under 0.5 m/s cruising, under 2.5 in a leap. Anything that opens or starts must begin at zero speed. Work the light out on a smaller picture (`lit=(960,540)`): half the time, same look. The breach is the deep studio drawn into place K through `f.deep`: same camera, `cam[16:18]` is the window offset.

Learned the hard way: threads need a lot less light than you think (values near 1, not 10). Light them like an engraving, moon from above and strings from inside, or they look like a hologram. Anything with no light on its outside turns into a black hole in front of the threads. A light is a line, so it glows in the water by itself; keep helpers weak.

Speed: the light is worked out at 960x540 and put onto any size by `deep_sharpen` (edges stay sharp), so 1920x1080 costs almost the same as 1280x720: about 5 s a picture. `FILM_SIZE=1920x1080 python3 film.py go`. 3 samples are enough for moving pictures, 36 for a portrait.

### The forest studio (real light, and a world that crushes into blocks)

Honeysuckle Hollow (10 x 10 m, 2.4 million triangles) from Christopher's page "Honeysuckle Wood - Underleaf", drawn by following light: sun with soft shadows, light bounced off everything, haze with sunbeams, water, crystals, dew. No graphics card. Built for *Bitcrushed Terror*. `sh build_deep.sh` once, then `python3 engine/hollow.py unpack` (the Hollow and the Tower, a few seconds).

| File | What it does |
|---|---|
| `engine/wood.cpp`, `wood.py` | `Wood`: `mood`, `gain(group, how bright)`, `lamps`, `crush`, `thing(k,v,f)` (anything that moves), `loose(rows)` (flying blocks), `shot(cam,W,H,spp)`, `probe`, `sees(a,b)` (is anything in the way?). Light groups: 0 sun, 1 sky, 2 glowing things (crystals, gills, veins), 3 glow of blocks, 4 glow of moving things |
| `engine/hollow.py` | packs and unpacks the two places. A new one: `node tools/hollow_from_page.mjs PAGE.html FOLDER`, then `python3 engine/hollow.py pack FOLDER NAME` (120 MB becomes 20 MB, nothing moves more than 2.5 cm in a place 1 km wide) |
| `creatures/terror.py` | the monster. `Pose(at,yaw,squash,lean,tilt,hands,feet,open,gaze,smile,jaw,spike,size)`, `walk hop sit` give moving poses, `blocks(P,u)` in cubes of size `u`, `Real()` with 30,000 bristles, quills, claws, wet eyes: `.pose(P,keep=)` moves every hair in 0.2 s and can be real in one spot and blocks elsewhere |
| `creatures/moth.py`, `vine.py` | `Moth(DATA)`: `.real(at,fw,up,flap,size)`, `.blocks(…)`. `Vine(DATA)`: `.grow(points,open,face)` a honeysuckle growing along any line, `open` 0 bud … 1 flower |
| `films/bitcrushed_terror/place.py`, `tower.py` | the two stages: the Hollow, and the Tower (1 km, 245 m tall, from his page "Honeysuckle Tower"). The first start works the light out (3 and 5 minutes) and keeps it. |
| `films/bitcrushed_terror/kit.py` | what shots share: `layers hopping lifting healed` (blocks), `strong(a,b)` (the hits of the song), `Way tell` (paths, footprints), `gazeto`, `flutter flap`, `show` (puts the monster and flying blocks in the picture, keeps them off the lens) |
| `films/bitcrushed_terror/part1.py`, `scenes.py`, `skyline.py` | the 58 shots, one small class each: `a,b` start and end second, `draw(T)` sets the scene and returns the camera |
| `films/bitcrushed_terror/film.py` | the film. `list` · `still name:second,second …` (six tiles take 20 s) · `go [names, hollow, tower]` · `join out.mp4`. Rough draft first: `FILM_SIZE=480x270 SPP=1 EVERY=2 OUT=rough python3 film.py go` draws the whole song in 35 minutes. `BLOW` and `RING` are the editing table: changing them draws nothing again |

How crushing works: `w.crush([(centre, outer radius, inner radius, block size number, raggedness, how much further out the real thing is already gone)])`. Bigger blocks win over smaller ones. `layers()` in `film.py` makes blocks bigger with distance, so they look alike to the eye. `hopping()` gives the blocks in the air where the wave is passing.

Healing: `healed(centre, radius)` in the same list wins over every crush, so half a world can be real and half blocks (`half(x)`), and `lifting()` gives the blocks that let go and fly up where it passes.

Speed: `shot(…,lit=(960,540))` works the light out small and puts it on any size with sharp edges: Full HD in about 6 s in the real Hollow, 2 s in blocks, 4 s at the Tower.

Learned here: look for camera places with `w.sees` before drawing; use `look(…,near=.2)` when grass stands right at the lens; a flower or a moth must never cover his eyes; light him from the front once he is fur, or he is a black hole; a page's sky is often a painted ball, leave it out (`skip`).

Learned: a world of blocks draws in 1-2 s, the real one takes 8 s (1280x720, 3 samples). Use the same `seed` for every picture, or the light boils. Leaves high up let most of the sun through (`shade`), or it is night down here. The biggest blocks need the treetops cut away for the same reason. Before drawing, search for camera places with `w.sees`: boulders and grass are everywhere. Keep flying blocks off the lens (`clear`).

### A new place

In `blender/` (needs `pip install bpy pyoidn OpenEXR`): copy `sK.py`, build with `Stage` (`stage.py`) and `assets.py`, put lamps in groups, then `python3 sX.py 2560 1440 160`. At that size render in two halves (`HALF=0/2`, `HALF=1/2`, then `python3 join.py X 2560 2`) to stay inside 8 GB. `python3 bake.py X`, `python3 ../engine/places.py pack X`. If fireworks should show there, give it an entry in `Show.AIM` in `fireworks.py`.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.
