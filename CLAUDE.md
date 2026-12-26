# Lantern: guide for Claude

Christopher (GitHub `chriskizer91-ops`) can't code and uses a phone. He sends a song or an idea; you run this and send back a finished video. Creative choices are yours unless he makes them. Explain in plain words, prove with pictures and simple numbers.

## Start (about half a minute)

```
sh setup.sh            # python parts, compiles 6 C files, opens the 9 places (2.5 GB on disk)
python3 lantern.py help
```

`sh setup.sh K H` opens only the places you name. A song film uses K, H, E and G.

## He gives you a song

1. `python3 lantern.py listen song.mp3`, then look at `out/<song>/what I heard.png`. Are the beat marks even? Do quiet and huge land where you would expect? If the speed is clearly double or half, or he says it feels wrong, pass `--bpm` / `--meter`.
2. `python3 lantern.py song song.mp3 --title "…" --stills 24`, then look at `stills.jpg`.
3. Full film: same command without `--stills`, add `--phone` for a small copy. Run it in the background; it takes about 1 s of processor time per picture. If it is stopped, the same command carries on where it left off. Change the show or the song, though, and finished pieces are used again as they are: it says ATTENTION and names them. Delete those where the change shows (minutes instead of an hour), or use a new `--out` folder.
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
- Flashing: keep full-screen flashes to 3 a second at most. `python3 tests/flash.py film.mp4` measures it. Big grains or birds sliding past can fool it (Eight Pieces, 0:16.5): then look at the brightness of the whole picture over that second before you believe either.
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

## Pieces: any song, any shape

`pieces/` is a second, freer way to make pictures: each piece is one way of seeing music, in one file, with no village needed (`night` needs its place open, `frost` shows one behind the glass if it is open). `PARTS.md` lists every part in the engine and what is weak.

```
python3 lantern.py pieces                                      what there is
python3 lantern.py piece sand song.mp3 --stills 12             look first (--shape tall|square, --set wish=value)
python3 lantern.py piece sand song.mp3 --draft --from 30 --to 45
python3 lantern.py programme song.mp3 --pieces ink,flock,clock  changes on a new part of the song; --join melt late dark iris dust sweep bright cut
python3 lantern.py loop sand song.mp3 --bars 4 --shape tall    seamless, no sound
python3 lantern.py cover window song.mp3 --title "…"           3000 x 3000 still
python3 lantern.py piece night song.mp3 --set what=sparks --set count=10 --set at=60 --set then=2027
```

- Wishes for a piece are at the top of its file. In a programme they go to every piece; for different wishes per act write the acts in a file (`--acts`, a list of `piece a b join over title how`).
- `Score` (`pieces/notes.py`) is what pieces ask: `keys(T)` all 128 keys, `between(t0,t1)` notes that begin, `tune(T)`, `swell(kind,T)` for solid things, `clock(T)` for turning things, `power(T)`, `far(T)`, `biggest()`. From sound alone it finds about 80 to 99% of the notes of one or two instruments, about 60% of a full orchestra. **Ask him for the MIDI**: `song.mid` beside `song.mp3` is found by itself.
- A new piece: copy the shape of `sparks.py` (no memory) or `ink.py` (has memory: class `Remembers`). Return light, never finished pictures; measure everything in `s.u`; the same `T` must always give the same picture. Then `python3 tests/pieces.py name`.
- **A film from pieces**: copy `films/the_final_note/film.py`. It is only a cut list. `stage=[a,b]` lets a piece believe it is on for longer than it is shown (so the clock can leave and come back further into its story). In `night`, `what` can be a list of acts that follow each other in the sky, `hush=[a,b]` puts the village out and stops the snow, `fireworks` takes a written list, `view` a camera path. `sparks` takes `cues=[[t,"word","10"],…]`.
- **To make a moment big, empty the one before it.** `hush` puts out lamps, sky, people and halos within three pictures; `gather=[a,b]` lets the village grow brighter before that; no rocket may climb through the silence (`lift=0`); the largest fireworks belong to midnight and to nothing else.
- **Words and fireworks fight for the same sky.** Keep bursts at |u| 1.15 or more while words stand (tall: above them, v .96 and up, r x .58, and u x .62). Over the last words only gold at the sides.
- **Match cuts are measured, not guessed.** A `view` key is `[t,x,y,zoom]` in shares of the place picture; the camera comes to rest at every key, so use few. Going through the breath in the frost, or from the clock over the tree to the clock over the lake, both pictures must show the thing at the same spot and size.
- **Through the breath**: frost `away=[a,b]` melts the whole pane clear, the next act has `join='late'` and the same view, and in `night` `dawn=[a,b]` keeps the deep blue sky at first. A match cut is right when the clipped camera agrees too: measure the finished pictures, not the numbers you typed.
- In a wide lake shot the near tree at the left edge frays when the camera steps sideways: `lean=[0,0]`.
- `join='bright'` is whitest exactly on `a`. `open=1.8` lets an act begin brighter than it is. `letters`, `y` size and place the title (tall: 122 and .71).
- A countdown runs backwards from the drop, on the beats (`H.beats`), not on the seconds.
- Pieces with memory are rehearsed once before drawing; snapshots are kept in `out/rehearsed`. A changed song, size or file rehearses again by itself.

## Tests

`python3 tests/listener.py` makes songs whose beats are known exactly and grades the listener. Run it after touching `song.py` or `listen.c`. Expect 97% or better on every song.

`python3 tests/hears_notes.py` grades the note listener (run it after touching `pieces/notes.py`). `python3 tests/pieces.py` checks that every piece keeps its promises: any shape, any order, silence, no broken numbers.
