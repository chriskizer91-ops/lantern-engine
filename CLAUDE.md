# Lantern: guide for Claude

Christopher (GitHub `chriskizer91-ops`) can't code and uses a phone. He sends a song or an idea; you run this and send back a finished video. Creative choices are yours unless he makes them. Explain in plain words, prove with pictures and simple numbers.

## Start (about half a minute)

```
sh setup.sh            # python parts, compiles 5 C files, opens the 9 places (2.5 GB on disk)
python3 lantern.py help
```

`sh setup.sh K H` opens only the places you name. A song film uses K, H, E and G. The shadows look uses none; open just K to satisfy the check.

## He gives you a song

1. `python3 lantern.py listen song.mp3`, then look at `out/<song>/what I heard.png`. Are the beat marks even? Do quiet and huge land where you would expect? If the speed is clearly double or half, or he says it feels wrong, pass `--bpm` / `--meter`.
2. `python3 lantern.py song song.mp3 --title "…" --stills 24`, then look at `stills.jpg`.
3. Full film: same command without `--stills`, add `--phone` for a small copy. Run it in the background; it takes about 1 s of processor time per picture. If it is stopped, the same command carries on where it left off. Change the show, though, and you must use a new `--out` folder, or the old pieces are reused.
4. Send him the film and the phone copy. Never commit films or songs to this repo.

The look is chosen in `render.open_film`: `storm` if the song is heavy and has three or more long holes in the bass, else `fireworks`. Force it with `--style`. `--style shadows` is never chosen by itself: it is for songs with something plucked and a deep bass, or when he asks for light and shadow.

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

### A new place

In `blender/` (needs `pip install bpy pyoidn OpenEXR`): copy `sK.py`, build with `Stage` (`stage.py`) and `assets.py`, put lamps in groups, then `python3 sX.py 2560 1440 160`. At that size render in two halves (`HALF=0/2`, `HALF=1/2`, then `python3 join.py X 2560 2`) to stay inside 8 GB. `python3 bake.py X`, `python3 ../engine/places.py pack X`. If fireworks should show there, give it an entry in `Show.AIM` in `fireworks.py`.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.
