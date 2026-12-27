# Aethermoor, the music video ("Bodily Presence", noiz)

2 minutes 43, 43 shots, 24 pictures a second, 2560 x 1088. Films, songs, captured people and anything taken out of Christopher's other repositories never go in here. This is only the workshop.

## Two painters

1. **The page.** Christopher's own Aethermoor world (`Aethermoor-Tidemark.html`, three.js) runs without a screen. `world/patch.py` makes a patched copy with its own clock and a free camera; `page.js` draws a shot in it: `node page.js b1 --W 1920 --H 816 --n 5 --out out/final`. `n` is how many shifted pictures make one: 4 for sea, rock and sky, up to 9 for woods and for things sweeping close past the lens.
2. **The light painter** (`terror/engine`, Embree and OIDN): the creature, Honeysuckle Hollow, the Tower, and the witches as "captured people". `python3 shots/e3.py --W 1920 --H 816 --n 4 --every 1 --out out/final`.

## Files

| File | What it does |
|---|---|
| `clock.py`, `clock.json` | the song's great moments and every shot's first and last picture |
| `shots/ID.js`, `shots/ID.py` | one shot each: light, camera, who stands where |
| `lib/look.js`, `lib/cloud.js` | evenings and nights; the sea of cloud |
| `lib/ship-in-film.js`, `lib/witch.js`, `lib/castpaint.py` | the airship and the captured people, in the page and in the light painter (`cast-README.txt`) |
| `lib/tower/` | the Honeysuckle Tower as a film set |
| `lib/divelight.js`, `lib/deck-page.js`, `lib/isle-page.js` | page sets built close to the lens: blue evening cliffs and a lagoon, the ship's deck with burning crystal lamps, carved floating rock |
| `lib/fallset.py`, `lib/fallwater.cpp` | a waterfall made of single drops, for the light painter (`shots/d3.py`) |
| `lib/foxwood/` | the light painter with a real fur coat, for the sleeping fox (`build.sh` makes `wood.cpp` out of the painter's own) |
| `finish.py`, `grade.json` | colour, glow, grain, title, credit, the quarter-second low-bit blink on the five biggest booms, sound |
| `final.py`, `final.json` | draws every shot in full size one after another, carries on where it stopped |
| `cuts.py`, `sheet.py`, `steady.py`, `strip.py` | both sides of every cut, contact sheets, a finder of jumps, a run of neighbouring pictures |
| `bin/slot.sh`, `bin/fair.py` | two drawing slots, first come first served |

Not here, because it belongs to other repositories: the page itself, the airship kit, the height map (`data/`), the captured people (`cast/`).

## Learned the hard way

- One worker already uses more than three of four processors. A second one saves almost nothing.
- Drawing shadows once per picture saves almost nothing either, and the sails lose their shadow on each other.
- Kore wears wine red with gold thread, plum veils, a black two-horned cap. Never put her against red rock: sky, shade or sea behind her.
- A title goes where nothing solid passes. Over cloud it needs shade underneath.
- Every region gets its own colour, or everything turns orange and violet.
- Stills hide jumps. Run `steady.py` on every finished shot.
- Close to the lens the game's own models look like toys. What fills the picture has to be built anew for that one shot.
- Look at every shot at full size before drawing it all. The half-size sheets hid about 50 small flaws: leaves over his eyes, holes in the ground, dots in far trees.
- Things that fade in by a net of dots (trees, cacti, leaves near the lens) show the net on a big picture. Decide once for the shot: whole or absent (`lib/treewhole.js`). Where a fade is needed, share its steps evenly between the sub-pictures, so they add up to a smooth one.
- Sheer cloth needs a layer of its own (`lib/veil.js`, `veil:true` in `lib/railset.js`), or the haze and the sea behind it cut through it in a straight line.
- Water that climbs up steep rock: `lib/dryrock.js`.
- Fast shots: a shorter shutter with more sub-pictures (`more` in `final.json`) looks better than many ghost copies.
- `steady.py` also reports every blink of his eyes and every very fast camera swing. Look at the two pictures before calling it a fault.
