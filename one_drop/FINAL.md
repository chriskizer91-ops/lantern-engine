# The final: 1920 x 804, 24 a second

Christopher has said yes to the stills and to the rough film. **The rough film is the approved film:** same path, same timing, same light, same handoffs, second by second. The final makes it beautiful at full size. Do not change when anything happens or how it moves, except to cure a fault that is named below or that full size reveals.

Read `BRIEF.md` (goal: photo-real; would a stranger take it for a photograph?), `ROUGH.md` (movement, queue, tricks), `film.py`, your part in `parts/reports.json` (above all `for_the_final`, `weak`, `files`) and the newer `parts/fixes.json`.

- `FILM=final` in the environment makes `film.py` full size: `film.W,film.H` = 1920, 804, frames go to `final/PX/`. `film.save` keeps them at full size, nearly without loss. `film.look(..., grain=0)`: **save without grain.** One grain is laid over the whole film when it is joined. `film.strip` and `film.seams` work there too.
- Take sizes from `film.W`, not from a number. Everything counted in pixels (softness of stars, glow, blur, thickness of lines, size of a splat) must be looked at again at full size: same look as the approved still at that moment, not twice as fine and not twice as soft.
- The approved stills in `out/` are full size and are the measure: at their moments your frame must be as good, to the eye, at 100 %.
- Detail that was thinned out for speed (every third point, half-size dust, few rays) comes back.
- What sparkles, crawls or shimmers when it moves is worse than a little softness. Test 12 neighbouring frames, cropped at 100 %, wherever there are fine points, leaves or hair.
- The disk is nearly full (about 14 GB free for everybody). Say what you need, delete what you no longer need in your own `data/parts/PX/` as you go, never leave copies. Frames of the whole film will take about 8 GB.
- The machine can restart at any time: everything must carry on where it stopped with the same command. Write that command into `parts/PX/FINAL.txt` the moment it works.
- Memory and queue as before (`heavy.py`, at most 9 GB, jobs under 10 minutes).
- Do not touch `out/`, `film.py`, `kit.py`, other parts, or git. Never delete anything in `rough/`.

Order: get the part to draw at full size · look at 8 to 12 single frames at 100 % beside the approved stills and the rough frames · cure what full size reveals · test movement on short stretches · then draw.

**Christopher's one change after the rough film (December 31): the moth sits on the flower from the first frame.** Read `parts/NOTE_MOTH.md`. It concerns P1, and in a small way P2.
