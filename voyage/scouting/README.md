# Aethermoor voyage: what the scouts found

Christopher's idea (December 26, 2026): an exploratory music video. An airship explores Aethermoor from high up, comes down into its regions, a witch jumps off and flies, and the little scribbled monster, Honeysuckle Hollow and the Honeysuckle Tower are in it. He asked for a look around before anything is built.

**These are notes and test scripts, not a finished tool.** Nothing here is wired into `lantern.py`. Scripts hold absolute paths to the scratch folder they were made in (`/tmp/claude-0/.../scratchpad`): change those first.

| Folder | What it proves | Start with |
|---|---|---|
| `world` | The big Aethermoor map works as a film set: free camera, own clock, golden light, mist, clouds | `patch.py` makes the film copy of the map, `film.js` drives it, `look.js` is the light |
| `ships` | The brig flies inside that map in matching light, with a crew | `work/build-kit.mjs`, `work/ship-in-film.js`, `filmrun.js` |
| `witches` | Io and Kore can be posed freely: rail, backwards leap, dive, landing, crouch | `kit/director.js`, `poses.js`, `move1.js` |
| `check` | Kore's leap, recorded once and played back on the brig over the real map | `cap.js`, `witch-in-film.js`, `clip.js`, `shots.js` |
| `painter` | The Terror's light painter can draw pieces of Aethermoor with real followed light | `capture.js`, `aether_shots.py`, `wear.py`, `wood.cpp.patch` |
| `places` | Close-ups, the Tower page with real shadows, planted scenes on Aethermoor ground | `ae.js`, `tower2.js`, `mkkits.py` |
| `lands` | The eleven altars and the towns, with exact camera places | `keepA.json`, `keepB.json`, `cv.js` |

Each folder's `REPORT.md` has the facts, exact calls, picture verdicts, problems and what was not checked.

Other repos needed beside this one: `Thariea-system-maps`, `altars-of-thariea-`, `airship-game-in-aethermoor-`, `coven-of-the-moon-faire`, `io-and-kore-lighting-the-alters-`.

## Christopher's to decide

The song. Where the Tower stands (no map says). Which ship. Whether faces show. Whether the monster, the witches and the ship share one story.
