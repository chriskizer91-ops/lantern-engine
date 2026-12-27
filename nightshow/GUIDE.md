# Night Show: guide for Claude

A painter (ISPC and C++) with Python in front of it. You describe one moment as a dict, it draws that moment. A film is a list of acts, each a function of the second `T`. Christopher can't code and uses a phone: explain in plain words, prove with pictures and simple numbers, send first pictures early.

## Start

```
sh setup.sh                                     # once: about 2 minutes, 1.6 GB on disk
python3 engine/listen.py song.mp3 song.json     # beats, notes, loudness, drops, silences. LOOK at out/look/what_I_heard.png
python3 examples/looks.py still 3 8 13          # eight small scenes, one per tool: copy from these
python3 my.py still 12.5 40                     # full-size pictures in out/look;  python3 engine/sheet.py lays them on one sheet
SIZE=480x270 OUT=out/rough python3 my.py go 0 2 & SIZE=480x270 OUT=out/rough python3 my.py go 1 2     # a rough film first, always
python3 my.py go 0 2 & python3 my.py go 1 2     # the film, one worker per processor. stopped? the same command carries on
python3 my.py join film.mp4 ; python3 my.py check ; python3 tests/flash.py film.mp4
```

Speed on 2 processors without a graphics card: 1080p 0.3 to 2.3 s a picture for one worker, so 10 minutes of film take about 3 hours with two. 4K takes 3 to 4 times as long, and about 2.3 GB of memory per worker: two workers are the most an 8 GB machine can hold. Pieces that exist are never redrawn: after a change use a new `OUT` or delete the pieces.

## What a moment may hold

Metres, x right, y up, z towards the viewer. Everything has a default in `BASE` (kit.py).

| Key | What it is |
|---|---|
| `cam` | `(eye, at, fov[, roll])`. `cam_(eye,at,fov,T,hand)` adds somebody's hands |
| `focus, K` | sharp distance; blur (K 20 to 60 for close things, 0 = all sharp) |
| `A, Ad, U, Ud` | lanterns above, their moons, below, moons: from `lanterns(pos,yaw,size,fire,T,k)` |
| `parts` | rows of 11: streaks of light `p1 p0 radius rgb alpha` (alpha 0 = pure light). Birds are rows too. Drawn above and mirrored. `partsU`: only in the mirror |
| `whales` | list of `whale(T,way,d,scale,stroke,amp=,roll=,glow=,wave=,lit=)`. Under the water she fades with depth (`deep`) |
| `truck` | `tr(road,yaw,T,spin=,lamps=,beam=)` |
| `aurora` | list of `curtain(T,z,x0,x1,foot,high,power,seed)`; `keys=` plays it like a piano |
| `wheel, trail, gstar, gsky` | turn of the stars, star trails `(angle,copies)`, light of stars and sky |
| `lights` | rows `x y z r g b`: what lights ground, truck and whale. Power falls with distance squared |
| `puffs` | smoke, rows of 12 (see `blow`) |
| `amp, rough` | wind on the water, and how far reflections are drawn out. Calm .0008/0, a busy show .02/.05 |
| `r0, floor, famb` | how much of a mirror, how much salt shows, its own dim light |
| `expo, glow, satu, vig, grain, fade` | the camera and the film |
| `after, afterU` | hooks `f(B,c)` to draw on the finished picture and on the mirror: `people` uses both |
| `tl, wl` | how strongly `lights` reach the truck and the whale (big far lights: .0012 and .003) |

Tools in `kit.py`: `Song` (hitk for light, soft for bodies), `Water`, `fallen`, `ring_glow`, `splash`, `blow`, `birds`, `Flock`, `shy`, `whale`, `nose`, `curtain`, `tyres`+`spray`+`wake`, `bursts`, `glyph`+`gather`+`dots`, `people`. The film machine is `runner.py`.

## Rules learned the hard way

- **Nothing with a body jumps on a beat.** Use `song.soft` for places and sizes, `song.hitk` for light. Splashes, sparks and cuts may be sudden.
- **An impact must arrive on its beat.** Measure when the nose touches the water and time the path backwards from there (see `UDS` in the countdown film).
- **Numbers form slowly.** Spray to figure: 6 to 8 seconds, the last points landing on the beat. Then two full seconds per number.
- **Slow motion:** slow time itself to about 4 %. At 30 % fast drops flicker and fail the flash test.
- **A power of a number that slips below 0 gives a black picture.** Clip before `**1.5`. `check` lists single dark pictures: there must be none.
- **Growing angles:** never write `T*speed(T)`; add the angle up, or things spin wildly late in the film.
- **Lights that go out leave black specks.** Shrink them to nothing as they fade.
- **Close birds hide the picture:** `shy()`.
- **Big number, small light on the ground:** lights near the water burn it out; lower them when `y` is small.
- **Reflections of tiny sparks** buzz unless the mirror is softened first (stage2 does it when `rough` is above 0).
- `r0`, `amp`, `rough` and `expo` must slide, never switch, inside an act.
- Two films never share an `OUT` folder.
- Flashes over a quarter of the picture: 3 a second at most (`tests/flash.py`).
- Films and songs are never committed. Films are signed **NOIZY STUDIO PRODUCTIONS** (`sign=(from,to,height)` in `Film`).
- He hears and sees motion, you do not. Ask him where it felt right.

## How it is built

| File | What it does |
|---|---|
| `engine/paint.ispc` | one colour per dot: sky, water over salt, lanterns, truck skin, whale skin, people (soft shapes grown together), film look. Goes through `pre.py`, because ISPC can't see a variable declared earlier in the same line |
| `engine/comp.cpp`, `birds.inc` | puts things into the picture with depth and lens blur; streaks, smoke, waves, northern lights; birds with a mesh of their own (10 hand feathers, 10 arm feathers, 5 more, a tail) |
| `engine/stage2.py` (on `stage.py`) | one moment: world above, the world below as the mirror sees it, water between |
| `engine/folk.py` | who the family are, what they wear, how they stand |
| `engine/levi.py`, `whale/` | the whale of *Harp and Grime* (lantern-engine, branch `whale`) as a skin of 107,000 triangles |
| `engine/sky/`, `sky4k.py` | the tropical night of the Salt Pan film (lantern-engine), and its Milky Way painted 8 times finer |
| `engine/truck/` | the crawler from Hollow Creek, packed |
| `engine/listen.py`, `runner.py`, `check.py` | listener, film machine, checker |

A new creature: give `C.whale` another mesh (position, normal, along, round, kind) or write a skin next to `whaleskin`. New soft figures: rows for `C.folk` (cones, eggs, cuts), see `folk.pose`.
