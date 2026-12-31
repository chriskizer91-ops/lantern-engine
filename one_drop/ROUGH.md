# The rough film: rules for the eight parts

Christopher has said yes to the stills. Now a small, rough version of the whole film with his song. **In his words: the handoffs matter most.** He wants to back away from a drop of dew to the edge of everything with **no visible cut**, and feel wonder. He watches on a phone.

Rough means: 960 x 402, a little noise, a little softness, simple stand-ins. Rough does **not** mean: jumps, pops, flicker, a dissolve you can see, a camera that starts and stops like a machine, or a change of light nobody caused.

Read `BRIEF.md`, `film.py` (the clock; short), `kit.py`, `heavy.py`, then the `handoff`, `files`, `machine`, `numbers` and `kit_problems` of your scenes in `scenes/reports.json`, and the newer `report_changes` in `scenes/fixes.json` (newest wins), then the scenes' code. The director's notes are in `scenes/judges.json`.

## How the film is cut up

Each part begins at one approved still and ends at another, so every change of scene is inside one part and belongs to one person. `python3 film.py` prints times and names.

- **At the first and last second of your part you must match your neighbour exactly:** the still's own camera, lens, direction and light, moved only straight back along the line of sight, so that the distance L in `film.STOPS` becomes `L * film.pull(still, T)`. The neighbour does the same. `film.py` melts the parts into each other over that second. Compare your frame at that moment with `out/NN_*.png` at the same size: same place to 2 pixels, same brightness and colour to the eye.
- Draw `film.span(part)` (half a second extra at each end), save with `film.save(part, n, rgb)`. `film.look()` is `develop` for any size: take exposure, contrast, colour and bloom from the still's own command.
- In between you are free: path, speed, light, what passes the lens, as long as the approved stills in the middle of your part (P1: 02, P4: 06, P5: 08, P6: 10, P7: 12, P8: 14, 14b) are reached at their times, looking as approved.

## Movement

- The film only goes backwards. The one exception is the very last move of P8, which comes home to the drop.
- Think in powers: the camera's speed is a share of its distance to whatever sets the scale at that moment (a drop, a trunk, Saturn, Andromeda). Speed that share up and down smoothly; it never stops dead, never jerks, never reverses. When something large passes close by, the share must refer to *that* thing, or it is gone in one frame: arrive slowly near the Moon, Saturn and Andromeda, let them slide in from behind the lens, linger, leave.
- Turns and rolls: slow, one at a time, eased over many seconds. The place we came from stays near the middle.
- Slow down for the Earth, the Milky Way and the web.
- Big arrivals land on the song (`film.SONGMAP`): swell before, arrive on it.

## Handoffs

A change of scene may hide in cloud, mist, darkness, starlight, blur, a thing passing the lens, or a likeness of shape. In every handoff: both scenes move at the **same apparent speed** (measure it: how fast do things leave the centre?), the same direction, the same light side, the same brightness and colour, and the thing in the middle keeps its place and size. Melt over 1 to 3 seconds, near things and far things at different times where you can (use distance maps). Then look at 8 frames across it, one by one, and at the film itself. If you can point at the moment, it is not finished.

## Making it fast

Whole part: at most about 100 minutes of processor time altogether (25 minutes with all 4), because eight parts share one machine. Tricks:
- Draw at 640 x 268 where softness does not matter, enlarge. Fewer rays. Load once, draw many pictures in one run.
- Slow things (Blender): draw key pictures with a distance map along the path, 6 to 15 frames apart, and make the frames between by moving the pixels of the two nearest keys through their distances (blend, fill holes from the other). Drops, sparkles, mist, stars and water are cheap: draw them fresh for each frame on top.
- Keep patterns of noise fixed to things or changing every frame, never crawling.
- Run long work in pieces that carry on where they stopped (`film.have`). Everything over 1.5 GB or 20 seconds goes through `heavy.py`, at most 9 GB, jobs under 10 minutes.

## Order of work

1. Get your scenes to answer "picture at time T" at rough size. Prove the first and last frames equal the stills.
2. **Whole part very small first** (240 x 100, 6 a second): `film.strip`, watch the movement, fix the path. Movement is decided here, not later.
3. The handoffs, frame by frame.
4. The whole part. `python3 film.py strip PX`, `python3 film.py seams PX`. Look at the strip and at full frames in 10 places, and at every moment `seams` names. Fix, draw again only what changed.
5. Save early: a complete, plain version of your part should exist in `rough/PX/` as soon as possible, then get better. Never leave gaps.

New code goes into `parts/PX/`, caches into `data/parts/PX/` (at most 1.5 GB; the disk is nearly full, clean up after yourself). You may import the scenes' code, but do not change it (others use the same scene in the neighbouring part), nor `film.py`, `kit.py`, other parts, `out/`, or git. If you must patch a scene, copy the file into your folder. If your neighbour shares a scene with you, look into their `parts/` folder: use the same function rather than writing a second one, and leave yours readable for them.
No full-screen flashes; nothing brighter than the stills for no reason. No words on the picture.
