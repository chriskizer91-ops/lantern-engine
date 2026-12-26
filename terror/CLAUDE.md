# The Terror: guide for Claude

Christopher (artist name **noiz**) can't code and uses a phone. Talk story with him first, in plain words, and show pictures. Every film is signed **NOIZY STUDIO PRODUCTIONS** (`engine/sign.py`). Never commit films or songs. Read `STORY.md` before you write anything for this character: it says what is his to decide.

He wants to hear ideas first, then see a few seconds of each new scene with the song on it, before a whole film is drawn.

## Start

```
cd terror
sh build.sh                                                   # fetches two free libraries, compiles, opens the two places
cd films/bitcrushed_terror
python3 film.py list
python3 film.py still portrait:119 kaiju:57.8 war:82.6        # → ../../out/bitcrushed_terror/stills.jpg
```

The first picture in the Hollow works out its light and cuts it into blocks (about 3 minutes, kept). The first picture at the Tower does the same (about 5 minutes).

No graphics card. Two processors and 8 GB are enough for two workers. Light is followed for real: sun with soft shadows, light bounced off everything, haze with sunbeams, water, crystals.

## What is here

| File | What it does |
|---|---|
| `engine/wood.cpp`, `wood.py` | The painter. `Wood`: `mood`, `gain(group, how bright)`, `lamps`, `crush`, `thing(k,v,f)` (anything that moves, k 0–3), `loose(rows)` (flying blocks), `shot(cam,W,H,spp,lit=)`, `sees(a,b)` (is anything in the way?), `probe`. Light groups: 0 sun, 1 sky, 2 glowing things (crystals, veins), 3 glow of blocks, 4 glow of moving things |
| `engine/hollow.py` | Packs and unpacks places. New place from one of his 3D pages: `node tools/hollow_from_page.mjs PAGE.html FOLDER` (needs Playwright), then `python3 engine/hollow.py pack FOLDER NAME` |
| `engine/edit.py`, `sign.py` | The editing table (zoom, shake, colour split, rings, shards, blinks: on finished pictures, 0.1 s each) and the credit |
| `engine/song.py`, `ears.py` | The listener. `python3 tools/listen.py song.mp3`, then **look at "what I heard.png"** |
| `creatures/terror.py` | Him. `Pose(at,yaw,squash,lean,tilt,hands,feet,open,gaze,smile,jaw,spike,size)`. `walk hop sit` give moving poses. `blocks(P,u)` builds him from cubes of size `u`. `Real().pose(P,keep=)` moves 30,000 hairs in 0.2 s, and can be real in one spot and blocks elsewhere |
| `creatures/moth.py`, `vine.py` | `Moth(DATA)`: `.real(at,fw,up,flap,size)`, `.blocks(…)`. `Vine(DATA).grow(points,open,face)`: a honeysuckle growing along any line, `open` 0 bud … 1 flower |
| `films/bitcrushed_terror/kit.py` | What shots share: `layers hopping lifting healed` (blocks), `strong(a,b)` (the hits), `Way tell` (paths, footprints), `gazeto`, `flutter flap`, `show` (puts him and flying blocks in the picture, keeps them off the lens) |
| `films/bitcrushed_terror/place.py`, `tower.py` | The two stages: Hollow 10 x 10 m, Tower 1 km wide and 245 m tall |
| `films/bitcrushed_terror/part1.py`, `scenes.py`, `skyline.py` | The 58 shots, a small class each: `a,b` from when to when, `draw(T)` sets the scene and returns the camera |
| `films/bitcrushed_terror/film.py` | `list` · `still name:second,second …` · `go [names, hollow, tower]` · `join out.mp4`. `BLOW`, `RING` and `SIGN` are the editing table: changing them draws nothing again |
| `films/explorations/` | Four short scenes with their own music (see `STORY.md`). `times.py` is one clock for both, so they cannot drift apart. `music.py` · `film.py list · still name:second,second · go · join` · `scenes4.py`, `ice.py` the shots |
| `creatures/bit.py` | The living block: `bit(at,yaw,open,gaze,sad,squash,lean,tilt,feet,glow)`, `lamp(at)` the light it gives, `hop(u,a,b,high)` |
| `films/explorations/lake.py` | A frozen lake: clear ice at height 0 with cracks and frozen bubbles, blown snow, firs, stars, northern lights, and the harp whale on the bottom. `w.play(47 numbers)` lights her strings, `w.glow` gives the lamps that go with them, `w.eye(±1)` is where her eyes are. New material `ICE`; `S.spare[3]=1` says there is a lake, `S.spare[4]` how strong the lights in the sky are, `S.vc`/`S.vr` where the ice is swept clear |
| `engine/sound.py`, `chip.py` | Music from arithmetic, and his own instruments. `Parts(folder, harp=file)` reads the stems Suno gives and cuts single hits, notes and whole bars out of them (`hit bar get`), at any speed and pitch. `crush`, `blip`, `say(t,'oh')` his voice, `glitch` the tape itself hiccups. `tools/see_music.py` draws a picture of a piece: you cannot hear, so look |
| `tools/` | `strip.py` (movement at a glance), `open_view.py` (where a camera can stand), `flash.py`, `flash_part.py` (safe to look at?), `hits.py` (on the beat?), `draw.sh` |

## The way a film gets made

1. **Listen.** `tools/listen.py`. Read the song as a story: where does it hold its breath, where does it fall in?
2. **Talk** the story through with Christopher.
3. New folder `films/<name>/`, own `heard.json`, own `film.py` and scenes. Import `kit.py` from the first film, or copy it.
4. **A still of every shot** (`still`, 2 s each). Look at them all. Fix cameras, light, anything over his eyes.
5. **Rough draft of the whole thing:** `FILM_SIZE=480x270 SPP=1 EVERY=2 OUT=rough python3 film.py go` (35 minutes for two minutes of film), then `strip.py`. This is where bad movement shows.
6. **Draw:** `OUT=<new folder> sh ../../tools/draw.sh log shot shot … &`, two workers. About 6 s a picture, 6 hours for the first film. It carries on where it stopped. The machine may sleep when nobody is waiting on it, so keep waiting on it. Old pictures in `OUT` are reused: use a new folder after changing a shot.
7. **Join** (`SONG=song.wav`), then `flash.py` (3 is the limit) and `hits.py` (first film: 90 of 93 hits within 80 ms).
8. Send Full HD and a 720p copy for the phone.

## Music made here

`PARTS=folder-with-stems HARP=harp_and_grime.mp3 python3 films/explorations/music.py` writes four pieces. The stems and songs are Christopher's and are never kept in this repo: ask him for them. *Bitcrushed Terror* is exactly 110 beats a minute, bars start at 0, C minor. *Harp and Grime* is 71, G minor. After writing, look at the picture **and** measure how loud each instrument is against the others at phone range (300 to 6000 Hz): soft pads bury the tune easily.

## Finding a stage

The best thing that happened to these scenes was a search. Try every spot on the ground and every direction, let `w.sees` count how much of him and of the thing in his hands is free of leaves, draw the best fifteen as small stills, and choose by eye. `Place(x,z,k)` in `scenes4.py` is such a spot with its own left, right and ahead. The nest under the violet crystals is `Place(3.36,1.68,1)`, the edge of the stream with room for a giant is `Place(2.2,3.4,9)`. The smallest blocks only exist near the middle of the Hollow: cut more for a new spot (`nest_blocks` in `film.py`), or the ground turns into a hole.

## Blocks

`w.crush([(centre, outer radius, inner radius, block size number, raggedness, how much further out the real thing is already gone)])`. Size number L is `unit*2^L` (Hollow 0.75 cm … 96 cm, Tower 1 m … 32 m). Bigger blocks win. `layers()` makes blocks bigger with distance so they look alike to the eye. `hopping()` are the blocks thrown up where the wave passes. `healed(centre,radius)` wins over every crush: half a world can be real and half blocks (`half(x)`). `lifting()` are the blocks that let go where it heals.

## Learned the hard way

- **Never cover his eyes.** Not with a moth, a flower, a leaf or his own hands.
- He must move all the time, a little: breath, sway, a blink. Stiff looks dead. Let him swell before a hit and arrive on it.
- Once he is fur, light him from the front or he is a black hole. As blocks his own eyes light him.
- Search for camera places with `open_view.py`. Boulders and grass are everywhere. `look(…,near=.2)` cuts away grass at the lens.
- Keep the same `seed` for every picture, or the light boils.
- High leaves let most of the sun through (`shade`), and the biggest blocks need the treetops cut away, or it is night down there.
- A page's sky is often a painted ball. Leave it out (`skip`), the painter has its own sky and clouds.
- Fast pans over sunlit leaves count as flashing. Dim them in the editing table.
- `kit.py` and `film.py` are imported with `*`: names that start with `_` do not come along.
- After changing `wood.cpp`, run `build.sh` again. A new number in Python does nothing until then.
