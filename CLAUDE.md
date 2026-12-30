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

## The Terror (`terror/`)

The little scribbled monster who turns what he touches into blocks, in Honeysuckle Hollow and at the Honeysuckle Tower. A series. His folder stands on its own and has its own guide: read `terror/STORY.md` (who he is, what is Christopher's to decide), then `terror/CLAUDE.md`. First film: *Bitcrushed Terror*.

## Driving films (`drive/`)

Same listener, different painter: Christopher's driving game (the `Hollow-Creek-` repo, version 11) runs without a screen as a film set, and the trucks do exactly what the choreography says. First film: `films/apesanteur.js` ("Apesanteur", dark French rap, 95 bpm).

Needs the `Hollow-Creek-` repo beside this one (or `HOLLOW_CREEK=` its folder), Playwright with Chromium, and `apt-get install -y libegl-mesa0 libgl1-mesa-dri` (Mesa draws about five times faster than Chrome's own software renderer). The game itself is never changed: a patched copy goes to the temp folder.

```
python3 lantern.py listen song.mp3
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

Learned the hard way:

- `K.rehearse(shot)` drives a shot without painting and reports crashes, trucks through the ground, a hidden or tiny truck. All 75 shots take 11 seconds. Always do it first.
- The game's eye adapts to brightness. The picture maker starts it fresh at every cut. A lone still drawn on an open set carries over the brightness of the picture before, and lies.
- Put landings on real drums: compare them with `hits` in `song.json`, not only with the beat grid.
- Trucks coming at the lens need thin air (`fogDen` about .0004), or their own headlights turn the fog into a pale film over them.
- At night keep `LOOK.con` under 1.05, or the shadows go black.
- Trucks clear bushes and yuccas from their own path by themselves. `clear:[[x,z,r]]` also keeps plants out from in front of the lens.
- Lightning (`strobe` in the film) flickers twice. Two strikes within a second make four flashes: give the second one `again=0`.
- After big landings trucks hug the ground (`hug:0` turns that off).

## Creek films (`creek/`)

Same idea as the driving films, for the game *What the Water Brings* (the `what-the-water-brings` repo beside this one, or `WATER_BRINGS=` its folder). The Philosopher King's valley, filmed with a real lens: perspective, a sky with sun, stars and ridges, water that mirrors, real leaves, mist, focus. The game is never changed: a patched copy goes to the temp folder. First film: `films/breath/` ("Breath of the Sands", 2:03, with David's recorded voice).

Needs Playwright with Chromium and `apt-get install -y libegl1 libegl-mesa0 libgles2 libgl1-mesa-dri`. Without `libegl1` it silently falls back to a renderer several times slower: the set must say "llvmpipe", not "SwiftShader".

```
python3 creek/sound.py song.mp3 out/creek/breath                    # song cut to two minutes, David's lines, creek sounds, voice.json
node creek/render.js breath out/creek/breath --workers 4            # pictures; carries on where it stopped. About 1.6 s each with 4 processors
python3 creek/finish.py out/creek/breath --phone                    # title, credit, film and phone copy. --stills 5,121 shows only the words
```

A moving draft in about 9 minutes, always worth it before the real one: `--ss 1.0 --size 960x540 --every 3 --dir draft`.

| File | What it does |
|---|---|
| `kit.js` | Everything a shot needs inside the game, as `K`: `shot`, `walker`, `creek`, `grass`, `put`, light of the hour, the mirror |
| `painter.js` | The film's painter: paints, leaves, sky, water, outlines, air, bloom, focus |
| `films/breath/BRIEF.md` | How to write shots, the places of the valley, the taste. Read it first |
| `films/breath/1_…4_*.js` | The shots. 3 and 4 also add to the painter while it runs, by looking for exact pieces of its text: if `painter.js` changes there, they stop with an error |
| `set.js`, `try.js` | A set that stays open, and stills from it |

Learned the hard way:

- A shot is drawn in pieces by several workers, so it must come out the same however it is begun. Anything that remembers (drifting clouds, leaves, dice) is reset in `K.begin`; new things belong there too. three.js itself throws dice whenever it makes a mesh.
- In a shader, write `highp` before `sampler2D` for depth, or it is read at half precision and flat ground gets stripes. `pow()` of a negative number is undefined: it cut the Milky Way in half.
- `K.creek(x)` gives points half a metre apart. To glide along it, mix two of them.
- The game's own creatures, ripples and fireflies are blocks: hide them near the lens.
- David's voice is only ever his own recordings (`voice/` in the game's repo), cut at his pauses. Never a computer voice.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.
