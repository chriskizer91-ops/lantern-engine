# The parts box

Everything the engine can do, taken out of the films and laid on the table. Seven examiners ran every part in December 2026, photographed it, timed it and tried it on something it was not made for. The picture is `docs/parts/what_we_have.jpg`.

**Alone** says whether a part works outside the film it was made for: ● as it is · ◐ needs a little help · ○ still tied to its film.
**Where** says which branch it lives in: *main* is everywhere. *forest* means only the branch `forest`, which also holds the whale and the shadows look.
Times are processor time for one small picture (960 × 540) unless something else is said. A full-size picture takes about four times as long.

## New: pieces (`pieces/`)

A piece is one way of seeing music. It works for any song and any shape (wide, square, tall), and pieces can be mixed. `python3 lantern.py pieces` lists them. They are explained in `README.md`.

## Listening

| Part | What it does | Alone | Where |
|---|---|---|---|
| Song listener `engine/song.py` | Beats, bar lines, parts, hits, silences, the end. 4.5 s for a seven-minute song | ● | main |
| Map of the song `M['sections']` | Cuts a song into parts, says how big each is, which are alike, which is the finale | ● | main |
| Four streams of hits `M['hits']` | Deep, sharp, bright, tune: when and how hard. 1.4 to 9 thousandths of a second off | ● | main |
| Holes and drops `M['holes']` | The moments the bass falls out, and the instant it slams back | ● | main |
| **Every note at once** `pieces/notes.py` (new) | Whole chords, note by note, from sound alone or from a MIDI file | ● | main |
| Plucks, slams, the long voice `engine/ears.py` | A harp's single notes, each bass slam with its ring, a violin or singer as one line | ● | forest |
| Drive and Flow `creatures/song_drive.py`, `flow.py` | A moving body that winds up before a hit and lands on it | ● | forest |
| Story `engine/storm.py` | Simple dials: stormy or silent, last big hit, how far the story has come | ● | main |
| Known-answer songs `tests/listener.py` | Makes songs whose every beat is known, to grade the listener | ● | main |

## Places and light

| Part | What it does | Alone | Where |
|---|---|---|---|
| Relightable place `engine/engine.py` | A finished scene where every lamp, the moon and the sunset have their own dimmer. 160 ms | ● | main |
| Camera inside a flat picture `paint.c` | Near things slide past far things although it is one picture. 26 ms | ● | main |
| Living sky `paint.c` | Dusk colours, northern lights, clouds, stars | ◐ | main |
| Walkers, footprints `engine.py` | Cloaked people who walk, turn, cast shadows, carry lanterns, leave prints | ● | main |
| Fire, sparks, smoke, snow `light.py` | Put at a real spot and hidden by what stands in front. 2 ms | ● | main |
| The socket `f.deep`, `f.near` in `fireworks.py` | Hangs **any** picture or pattern in the sky, on the ice, or among the houses. `pieces/night.py` now does this for you | ● | main |
| A place without Blender | A whole new world from arithmetic: the examiner made a red desert | ◐ | main |

## Fireworks

| Part | What it does | Alone | Where |
|---|---|---|---|
| Fireworks from a list `engine/fireworks.py` | 24 kinds. You write time, kind, place, colour, size. 9 ms | ● | main |
| Their light `Show.light` | Snow, haze and people take the colour of the sky | ● | main |
| Words and shapes in the sky `pattern()` | Letters, heart, sun, snowflake. Long words now shrink to fit | ● | main |
| Song to show `engine/choreo.py` | Reads a song, writes the whole firework list | ● | main |
| Body-of-light painter `engine/sky.c` | Any 3-D body as glowing glass and combed light. 20 ms | ● | main |
| Moving animal `engine/elk.py` | Walks, grazes, looks round, blends between. 2.6 ms | ● | main |

## Storm and duel

| Part | What it does | Alone | Where |
|---|---|---|---|
| Blades `engine/duel.py` | Almost anything spiky, petalled or feathered, out of rings of curved blades. 48 ms | ● | main |
| Wheel, Mouth, Frost `duel.py` | The angel in the sky; rings of teeth; snowflakes as big as trees | ● | main |
| Lightning `engine/storm.py` | A forked bolt between any two points, and the light it throws. 0.4 ms | ● | main |
| Glowing lines, solid triangles `storm.c` | The two basic brushes, hidden correctly behind things | ● | main |
| Cracks, pit, jaws, giant `storm.py` | The heavy look's pieces | ◐ | main |
| Swell and bite `duel.py` | Movement that builds before a hit and arrives on it. Now also `Score.swell` in `pieces/notes.py` | ● | main |

Two things were written and never used in any film: realistic eyes and a serpent under the ice, both in `duel.c`.

## Shadows

| Part | What it does | Alone | Where |
|---|---|---|---|
| Exact haze `engine/shadow.py` | A lamp through any picture throws true beams and shadows into smoke, without grain. 125 ms | ◐ | forest |
| Any subject as a slide | A tree, a clock, a word between lamp and haze becomes a shadow in the room | ● | forest |
| Lamp pulled apart in colours | Every shadow edge splits into colour | ● | forest |
| Searchlight fan, wheel of rays, turning blades | Stage light, one beam per note | ● | forest |
| Harp and its walls | Every plucked note bends and lights its own string. 2 ms | ● | forest |

## Deep water, forest

| Part | What it does | Alone | Where |
|---|---|---|---|
| Clay `engine/sculptor.py` | Describe a thing with tubes, lumps and cuts, get a weathered solid | ● | forest |
| Deep camera `engine/deep.py` | A true photograph of any solid, lit by glowing lines, in water or air. 3 s | ● | forest |
| Weaving with light `deep.wrap()` | Any object as hundreds of glowing threads. The examiner wove a bell. 60 ms | ● | forest |
| The living whale `creatures/` | 178 bones, 47 harp strings, a skin of light. 3.5 s | ● | forest |
| Forest camera `engine/wood.py` | Follows real light through a 3-D world; one bake, many times of day. 3 to 20 s | ● | forest |
| Crushing into blocks | Any part of the world turns into lit cubes and heals again. 2.5 s | ◐ | forest |

## Sound and finish

| Part | What it does | Alone | Where |
|---|---|---|---|
| The orchestra `engine/sound.py` | Eleven instruments from arithmetic, and a hall | ● | main |
| Firework drums, crowd, wind `engine/drums.py` | Drums tuned to the chord, with an echo from the valley | ● | main |
| Editing table `engine/edit.py` | Zoom punch, shake, colour split, shock ring, broken ice. 24 to 65 ms | ● | forest |
| Renderer `engine/render.py` | Draws in small pieces on every processor, carries on if stopped | ● | main |
| Flash check `tests/flash.py` | Counts full-screen flashes per second in a finished film | ● | main |

## Mended while looking

- A film with no fireworks in it crashed. So did a duel on a song without long silences, and a song that is silence or one steady tone.
- One broken point of light turned the whole picture black.
- The first picture of a storm film was brighter than the next.
- Opening two films in one go gave you the first one twice.
- Phone copies of tall films came out larger than the film. Contact sheets squashed tall and square pictures.
- The flash check missed flashes in films with 60 pictures a second.
- Far out on the lake, people stood 1.2 m down in the ice.
- On the ice the light of the northern lights was switched on in a single picture. It now comes up with them.
- A new mix saved under the old file name got the pictures of the old song, and a changed film quietly reused its old pieces. Pieces now notice; films say which finished pieces are older than the change.
- The rose window could not be one of several guests in the night sky.
- "CHRISTOPHER" in sky letters ran off both sides. Sky letters are also ready six times sooner.

## Known weak spots, left alone because they are a matter of taste or belong to another branch

- The song chooses its own look, and gentle orchestra music can get the red storm. Say `--style fireworks`.
- In the storm look the giant and the jaws still snap in a single picture.
- Fast songs (above about 165) can be counted at half speed. Say `--bpm`.
- Bar lines can slip by a beat after a stumble in a loose recording. Say `--meter`, or give a MIDI file.
- The elk film can end before its goodbye if the elk comes late: leave about 42 seconds after it.
- Reflections in the ice change a little four seconds before the elk arrives.
- Storm and duel cannot be open in the same program.
- In the shadows look `--seed` changes nothing, and long titles are cut in tall films (branch `forest`).
- `harp_and_grime` and `bitcrushed_terror` are run by their own files, not by `lantern.py film` (branch `forest`).
- Pieces. *sand*: in a wide film the plate fills only the middle at the biggest moment; tall and square suit it better. *ink*: the dark blue of the deep notes rules the second half of a song with much bass (`--set much=.6`, or other `inks`). *window*: after the biggest moment of a long song the camera goes back and forth between glass and floor. *water*: if the biggest moment is almost at the end, the water is already calming when it comes. *land*: in full daylight the lights of the notes are hard to see on a phone. *flock*: a biggest moment in the first third of a song is passed over for a later one.
- Pieces hear a full orchestra only in part, about six notes of ten. A MIDI file cures that.
- Clay: an upright post needs `up=(1,0,0)`, or it becomes a square block. Lamps after number 128 are ignored without a word (branch `forest`).
