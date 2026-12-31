# One Drop (working title)

A film for Christopher's song *Breath of the Sands* (4:19): from one drop of dew on a honeysuckle, backwards without a cut, to the cosmic web, which becomes brain cells; out through the eye of a luna moth on the same flower; back to the drop.

**Where it stands (Dec 31, 2026): he said yes to the stills and to the rough film. Step 3, the final at 1920 x 804, is being made** (`FINAL.md`, `FILM=final`). His one change: the moth sits on the flower from the very first frame (`parts/NOTE_MOTH.md`); everything else exactly as in the rough film. The heavy Blender pictures are shared with helper sessions through the private repository one-drop-pieces (`helper.py`, `HELPER.md`).

The rough film: `film.py` is the clock (stops, song, joining: `python3 film.py join`), `ROUGH.md` the rules, `parts/P1` … `parts/P8` the moving parts (each from one approved still to another, so every handoff lies inside one part), `parts/reports.json` and the newer `parts/fixes.json` what every builder says about commands, handoffs, weak places, cheats, times and what the final needs. `seamcheck.py` looks for jumps in the joined film. The song is not in the repository: `SONG=path python3 film.py join`.

Read `BRIEF.md` (the one real moment, the look, the rules), then `kit.py`. `scenes/reports.json`, `judges.json` and `fixes.json` hold what every builder, judge and fixer reported: commands, times, what is real, made up or cheated, credits, how to enter and leave each scene. Where they disagree, `fixes.json` is newest.

| Folder | Stills | |
|---|---|---|
| `scenes/flower` | 01, 02 | Blender. Built mirrored, flipped at the end |
| `scenes/woods` | 03 | Blender passes, then `mist.py` (mist, beams, look: 20 s) |
| `scenes/land` | 04 | own painter over real heights, `land.c` |
| `scenes/earth` | 05, 06 | real GOES-19 clouds of that minute, own air |
| `scenes/planets` | 07, 08 | Saturn from behind; real stars from 978 light years away |
| `scenes/galaxies` | 09, 10 | Milky Way and Andromeda as true volumes |
| `scenes/web` | 11, 12 | real galaxies; own gravity calculation |
| `scenes/brain` | 13 | real fruit-fly nerve cells |
| `scenes/moth` | 14, 14b | built inside the flower's own scene |

`python3 facts.py` works out the moment again; `heavy.py` is the queue for big jobs; `fetch.py` gets scans. Maps, scans and caches (`data/`) and pictures (`out/`) are not in the repository: the scripts fetch and make them again. That has not been tried from an empty folder yet: do it before sharing the work between sessions.

## His song, as the plan reads it

0:00 drop, flower, woods, land · 1:10 it holds its breath: inside cloud · **1:18 opens: Earth** · Moon, Saturn, stars, Milky Way · 2:52 hush: Local Group, then superclusters · **3:18 biggest: web, then brain cells** · 3:44 hush: out through the eye · 3:54 returns: moth, flower, drop. It measures as four slow beats with a lilt (120 a minute), not six-eight.

## To settle before anything moves

- The sun is on the left in 04 and on the right in 05: one slow turn on the climb, made on purpose.
- The path bends from the straight line at the Moon (28 degrees) and at Saturn (38 from Andromeda's direction).
- 12 to 13: a plain dissolve looks like a double exposure. Let the arms grow light in place while the grains go out. Never push in: the film only goes backwards.
- The flower in 03 is yellower than in 02.
- Credits: a short card after the last picture. The star list is CC BY-SA: building the same list from ESA's own data avoids the question. Herschel and SkyMapper pictures in 10 need a clear yes or a replacement.
