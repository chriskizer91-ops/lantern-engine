# The moonlit studio: guide for Claude

Films set in Christopher's game *Follow Me Down: Witch Way* (the 3D version), drawn far finer than the game can. Io walks through Wickhollow by moonlight. First film: **Follow Me Down** (71 s, December 2026): she walks in through the gate, passes two ghosts, picks a moonpetal, shares it with Hilde the smith.

**The game is private, this repo is public.** Nothing of the game is kept here: models, paintings, song, even the spoken lines are read from his game when a film is made. Everything made from them sits in `build/` and `out/`, which git ignores. Keep it that way.

## Start

```
git -C ../follow-me-down-witch-way fetch origin witch-way-3d
git -C ../follow-me-down-witch-way worktree add --detach ../ww3d origin/witch-way-3d     # or WITCH_WAY= a folder with the game in it
sh terror/build.sh                       # only for its two libraries, Embree and OpenImageDenoise
sh witchway/build.sh                     # the painter, the enlarger, the depth reader, the title letters
cd witchway/engine && python3 enlarge.py && python3 folk.py && python3 relief.py     # once, about 40 minutes: his paintings, four times finer
```

## The film

```
cd witchway
python3 film/film.py 3.2 10.5 57.6       # quick stills at those seconds -> out/stills (add --full for real size)
python3 film/check.py 6                  # is anything against the lens, does the light jump? (add shot numbers: 16,17)
python3 film/render.py out/look --fast   # the whole film small, four pictures a second, for looking at the movement: 5 minutes
python3 film/render.py out/film          # the real thing: about 3 to 3.5 hours on 4 processors. Stopped? The same command carries on
python3 film/finish.py out/film --phone  # sound, film.mp4, phone.mp4
python3 film/finish.py out/film --sound  # only new sound under the finished films, half a minute
```

To redo one shot, delete its pictures and run `render.py out/film --shots 11`.

## How it works

| File | What it does |
|---|---|
| `engine/moon.cpp`, `moon.py` | The painter: real light. Rays go from the eye to the scene, on to every lamp, the moon and once around the corner. Few rays per dot (`spp`, `lit`), a memory of the last pictures (`keep`), then a cleaner. Mist is carried and smoothed on its own. `Moon.shot(camera…)` |
| `engine/game.py`, `paths.py` | Opens his game file and takes out models, paintings, rules |
| `engine/enlarge.py`, `relief.py` | Paintings four times larger (Real-ESRGAN), then depth: which stones stand out, which windows shine (`LIT` lists the windows by hand) |
| `engine/town.py` | Wickhollow from the game's own map: walls pushed out by their depth, 34 lamps, wet cobbles, real leaves and flowers where he painted them, the wood, the castle |
| `engine/witch.py`, `rig.mjs` | Io. Her moves come from the game's own rig (`record(takes)`), so she moves exactly as in the game. Her eyes and mouth are drawn anew (`face`) |
| `engine/folk.py` | The villagers. Hilde has a finely drawn face that talks. `ghost=True` for the dead |
| `engine/plants.py`, `props.py`, `shapes.py` | Leaves, the moonpetal (opens 0…1), lanterns, railings, anvil |
| `engine/look.py` | The lens: focus, movement blur, glow, sparks, flames, colour, lettering |
| `film/film.py` | **The film**: `TAKES` (her moves), `CUT` (when the shots change, on the bars), `Film.shot` (one short block per shot) |
| `film/music.py`, `finish.py` | His song cut on its bars; forge, wind, crickets, chimes. Footsteps (placed where her boots land) and the hammer exist too, but Christopher wanted them out of this film: `SILENT` in `finish.py` |

## Learned the hard way

- Io looks back over her **left** shoulder. The camera has to be behind her on the left, or you film her hair.
- Bushes at the gate are wide: `film/check.py` found one right on the lens. Run it after moving any camera.
- Someone small in the distance is easily hidden behind someone near. `m.sees(from, to)` tells you before you render.
- Light from the picked flower must sit a little above the petals, or they burn out to white.
- Near the forge everything turns orange. Hilde needs a whiter lamp on her face and a calmer fire (`s.forge`).
- In his house paintings the bright edges of stones are not light. Only the places in `LIT` may shine.
- "Walk with fire" is also her pose for holding something up on her palm.
- A thing that opens or grows needs one step per picture (`NF`), or you see it click.
- A thing that changes shape must be put in with `solid(…, True)`. Otherwise the painter mixes in remembered light from its old shape, and it glitters like cellophane.
- Her hair, hat tip and cloak are springs. When her pace changes they crumple for single pictures. `witch.calm` smooths them; look at strips of every single picture, not only at stills.
- Someone who stands still needs `step=[[0,.12]]` in the take, or she marches on the spot. Path points in time evenly spaced, or she lurches.
- After enlarging a painting, shrink it back and compare it with the original, tile by tile. A smeared tile hides well until a stone stands close to the lens.
- Let fresh eyes look at every finished scene in motion. They found ten faults that good stills had hidden.
