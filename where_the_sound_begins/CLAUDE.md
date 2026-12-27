# Where the Sound Begins: guide for Claude

Read `READING.md` first: every picture hangs on a line of the poem. Christopher can't code and uses a phone; explain in plain words and show pictures. The film is signed **NOIZY STUDIO PRODUCTIONS**. Never commit the film or the song.

## Start

```
cd where_the_sound_begins
sh build.sh                                   # fetches a free compiler (Intel ISPC), builds the painter
python3 lights.py & python3 flock.py rise & python3 flock.py write & python3 flock.py lid & wait      # the lights and the birds, about a minute, 1.5 GB in build/
python3 film.py still 24 52 119.5 206 233     # → out/stills.jpg   (--big: full size, one file each)
python3 film.py go                            # the whole film in pieces, 1920x1080, 30 a second; carries on where it stopped
python3 film.py join song.mp3 film.mp4        # --phone for a lighter one
python3 check.py film.mp4 ; python3 ../tests/flash.py film.mp4        # any jumps? safe to look at?
```

One to three seconds of processor time per full-size picture (the grass near the lens is the slow part), so about an hour on four processors. A rough version of everything: `go --size 640x360 --step 2 --out out/rough`, three minutes. Change something and you need a new `--out`, or the old pieces are reused. The machine may sleep when nobody waits on it: keep waiting on a long render.

No graphics card, no Blender, no rendered places. Everything is drawn from arithmetic on the spot.

## What is here

| File | What it does |
|---|---|
| `score.py` | **The film as curves over time.** `cam` where the watcher is (x y z yaw pitch roll field-of-view horizon), `_A`/`HOUR` the colours of the sky by hour, `K` everything else (fog, wind, lights, lids, stars…). Seconds are the song's own. This is where to change things |
| `film.py` | `picture(T)`. `dive` the drop of dew, `lids` the eyelids, `string` the line, `field_lights`, `drifters`, `echo`, `inner_lights`, the lettering, and drawing and joining |
| `lights.py` | The figures of light. `figure(chord, …)` is how the field swings; the lights slide to where it does not |
| `flock.py`, `stage.json` | The birds in three parts: `rise`, `write` (words from the poem, each formed when it is sung), `lid` (the eyelids) |
| `clock.py` | What several parts must agree on: the size of the pool, how fine the figures are |
| `hear.py`, `heard.npz`, `words.json` | What was heard: loudness in bands, every semitone, the chords, and when every word is sung. Made once; the song itself is not needed to draw |
| `tools/words.py` | **When is every word sung?** Takes the voice out of any English song and lines the lyrics up with it. Useful for every film with words in it, not only this one |
| `poem.txt`, `poem.srt` | The words as they are sung, and the same as captions for YouTube |
| `check.py` | Finds jumps, and small things that switch on or off in a single picture (`small pops`). Many entries of 2 to 15 blocks are only grass in the wind; look at anything above 25. With `sheet.jpg from to step width` it makes a sheet of small pictures |
| `engine/light.ispc` | One colour per pixel: sky, clouds, stars, Milky Way, moon, water, fog, the iris in the grass, and the final development of the picture |
| `engine/strokes.cpp` | `grass`: up to 400,000 blades, far to near, each one soft stroke, with blur from the lens. The blades of a coarse level are a subset of the finer one, so nothing pops when the camera climbs from 1 m to 230 m. `birds`, `sparks`, `ribbon`, `thread` |
| `engine/state.h` | Every number the painter knows about one moment. Python reads this file too: add a number here and it exists everywhere |

## How the timing was found

`tools/words.py`: the voice is separated from the music, and the known words are lined up with it by a speech model. The verses are right to a tenth of a second. In the loud choruses the starts of lines are right, single words less so.

## Learned the hard way

- **Have it looked at by eyes that did not make it.** Four agents, each with its own way of looking (movement in the first half, movement in the second, the picture, a first-time viewer with a phone), found in three minutes what the maker had missed in an hour.
- **Nothing may blink.** Things that popped, and why: lights left on inside the fog; a way kept free for the lens that switched on instead of growing (`clear`); tall plumes thrown away because their *foot* was out of view (`reach`, `R` in `grass`); a detailed and a soft way of drawing the same plume swapped at a threshold (now cross-faded, `ws`, `wh`); a plume swept past the lens by the wind (faded out within 1.5 m). Cross-fade everything that has two versions.
- Look at full size from every height. For a while the grass was not drawn at all from high above, and in small pictures nobody noticed.
- The camera jumps twice where nobody can see it: into the drop (0:46 to 1:00 it waits inside while `dive` handles the lens outside) and inside the fog at 2:18.8. `soften` must not smooth across those.
- The eyelids go over the *finished* picture, not over the light: bright lines shine straight through a lid made of light.
- The figure in the field must stay a place until late. `iris` in `score.py` keeps its colours down, and the camera low, until "Listen".
- Change the size of the pool in one place only: `clock.py`. It is almost closed in the morning, because its far edge looked like a seam in the grass.
- Anything drawn at half size (the blurred background behind the drop) needs half the `cs`, or the grass becomes other grass.
- Reflected stars break into scratches when the water moves even slightly. They are dimmed while the rings pass, and `S.spare[6]` calms the water at night.
- Handwriting made of birds: test the letter k. La Belle Aurore ("the beautiful dawn") passed.
- The sky colours are given as you see them on a screen; `lin` turns them into light. Bloom lifts everything a little.
- ISPC does not see a variable declared earlier in the same statement: one `float` per line if they depend on each other.
- Do not change `score.py`, `film.py` or `heard.npz` while a film is drawing.
