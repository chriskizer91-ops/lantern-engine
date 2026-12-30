# Breath of the Sands: the film, and how to shoot it

Two minutes. Richard Sale, the Philosopher King (paper crown, tweed, shorts, orange sneakers), explores Tom's creek from one first light to the next.
The game "What the Water Brings", filmed with a real lens. The song is ambient: long, unhurried, deep drums, pan flute. **Every shot should feel like a held breath.**
Christopher (noiz) wants it as detailed as possible, 1080p. Signed NOIZY STUDIO PRODUCTIONS.

## The clock (film seconds T; 30 pictures a second; total 123.1)
Song hits worth cutting on: 4.86 12.08 16.29 20.08 28.09 36.10 43.54 48.09 50.59 | dip 57–60.8 | **drop 60.8** | **64.1 huge** 68.1 70.5 76.0 78.5 | hush 88–96 | **96.6 deep hit** 102.1 | swell 104–116 | **118.6 last hit** | silence 123.1

| shots | T | what | David says (his recorded voice, already timed) |
|---|---|---|---|
| **1_dawn** firstlight | 0–8.0 | Before sunrise into first sun. The lens glides just over the water, mist, sun coming through trees. Title sits here 3.6–7.6 (leave the upper middle quiet). No king, or only far off | |
| walk | 8.0–13.3 | He comes down the path from Tom's studio, long shadows, light behind him | 8.4–12.5 "The creek was up all week. This morning it's down," |
| wrack | 13.3–20.1 | Low along the bank: what the flood left (drift, pebbles, leaves), his sneakers coming into the picture | 13.6–18.5 "and all along the bank it has left a sentence in a language made of nouns:" |
| glass key feather bone domino hand | 20.1, 21.1, 22.1, 23.1, 24.1, 25.2 –27.1 | Six macro pictures, one on each word, very shallow focus, each lens already moving. Finds: glassG, key, feather, vertebra (or skull), domino, doll | "glass / key / feather / bone / a domino / a doll's hand" each word right on the cut |
| **2_day** hold | 27.1–32.6 | Close on him: he holds the green glass up to the light and looks through it | 28.9–34.8 "So someone has to walk the wrack line in a paper crown, and pick the nouns up one by one," |
| wide | 32.6–37.6 | Very wide, he is tiny: the valley, the bluff, cloud shadows | |
| bridge | 37.6–43.5 | On the footbridge, seen from down at the water | 38.6–41.6 "You cannot step twice into the same rivers;" |
| under | 43.5–48.1 | The water itself: his reflection broken by the current, leaves carried through | 42.0–45.1 "for fresh waters are ever flowing in upon you." |
| heron | 48.1–52.6 | The Heron Pool: the great blue heron, then it lifts off | |
| wade | 52.6–57.0 | He wades the creek, sun on the water, slow | |
| **3_storm** clouds | 57.0–60.8 | The lookout over the valley. The light drains, wind rises, cloud comes in | 56.6–63 "Time is like a river made up of the events which happen, and a violent stream." |
| first | 60.8–64.1 | First flash, first rain | |
| storm shots (you choose 5–7, cut on the hits) | 64.1–88.0 | The flood: brown torrent at the crossing, the Dry Falls running white, lightning striking the lone oak, him holding his crown on in the gale, rain on water. Big, dark, beautiful, never a mess. The last one lets go: rain thinning by 88 | music only |
| **4_night** after | 88.0–96.6 | The hush. The stock pond like glass, last blue light into stars, fireflies; stars in the water; he sits or stands small beside it | 91.0–94.7 "Heaven is under our feet as well as over our heads." |
| trestle | 96.6–104.2 | Night, from below: he walks out on the old railroad trestle with a lantern, the Milky Way over it | 97.6–103.2 "The trains gave up this line a long time ago. The trestle carries stars instead." |
| lantern or cave | 104.2–108.6 | Close and warm: lantern light on his face and the ground, or the cave fire with his shadow | |
| teal | 108.6–118.6 | First light again. He stands small against the sunrise; the blue-winged teal come over low and quick; he waves, a little, because you do (about 114). The last picture of the film: make it the best one | 109.0–116.9 "Not the why. Nobody gets the why. But the what, kept well and kept in order, begins to sound like it." |
| (black, credit) | 118.6–123.1 | done by the finisher | |

## Taste
- Slow. The lens drifts, creeps, breathes. One clear move per shot, already moving at the cut and still moving at the end (`K.glide`). No whip, no zoom games.
- Compose: something near (grass, a branch, a reed, a rock), him, something far. Backlight. One subject. Let the sky have room. Vary the size: macro, close, wide, very wide.
- Nothing may jump, pop, snap, or poke through the lens. No leaf or blade blocking the picture unless soft and at the edge. He must stand ON things and not slide.
- Full-screen flashes: at most 3 a second, and rarely.
- He is an elderly gentleman, played with affection. Never silly.
- His head is his whole acting: `look:[yaw,pitch]` in the king's answer turns it (plus pitch looks down).

## Shooting
`creek/kit.js` is short: read it first. `creek/painter.js` is the painter (`FILM.look`). Do not edit either (others are using them); put helpers in your own part file, and report bugs or wishes in your answer.
Your part is `creek/films/breath/<part>.js`, plain code with `K.shot(id, from, to, {...})`. The game's insides (`world`, `P`, `life`, `SKY`, `FIRE`, `LOOK`, `THREE`, `PKWaterFinds`, `PKValley`, `scene`, `king`, `save`…) are in reach by name when the file is loaded. `K.W` is the world.

    K.shot('bridge', 37.6, 43.5, {
      hour: 9.5,                         // or (s,u)=>...   5.9 first light, 6.6 sunrise, 13 noon, 18.3 gold, 19.6 dusk, 22 night
      at: [12, 1], near: 40,             // full detail is built round here, this far out (m)
      wl: K.creek(12)[3], wlOf: 'main',  // the height of the water that mirrors; wlOf adds its flood level ('main','teal','pond','dry'). Leave out when no water shows (faster)
      grass: [[10,6,9,7000,.2]],         // extra blades: x, z, radius, tufts, height. Keep the total under about 18000
      king: K.walker([[x,z],...], .7, 3, s=>({look:[.3,.1]})),   // metres a second (.6–.9 suits him), start 3 m along. Or {x,z,yaw,act:'idle'}
      cam: (s,u,k)=>({eye:[..], at:[..], fov:40, dof:14, foc:[..], keep:.2, near:.05}),   // dof = blur strength (0 none); foc = the point that is sharp; near = closest thing drawn (macro only)
      look: {rays:1, mist:[.5,y,.4,.8], fog:[.008,6,.9,0], expo:1, bloom:.7, clouds:.45, waves:.7, shade:16},   // or (s,u)=>({...})
      storm:1, flow:{main:'flood',dry:'running'}, lantern:1, setup(){}, each(s,dt,u){}, after(s,dt,u){} });

- `K.creek(x, side)` → [x, z, direction of flow, water height, half width] on the main creek; `K.creek(z, side,'dry')` or `'teal'` for the others. The main creek flows west to east.
- King's moves (`act`): idle, walk, wade, sit, look (a find held to the light, one hand), hold-item (both palms), hold-up, look-up (5 s), crown (2.6 s, straightens it), rock (3.2 s), wave (3.2 s), storm (holds crown on), skip (1.9 s). `item:'glassG'` puts a find in his hand.
- `K.put('key', x, z, {ry, s, up})` lays a find (or any THREE object) on the ground. The finds are palm-sized models: check how they look in macro, and lay them so they read at once.
- Mirror and mist: `mist:[thickness, height of the water, how high it lies, most]`. `sun:[azimuth, elevation]` in `look` puts the sun (and its shadows) where you want it; azimuth 0 = south, PI/2 = east; use it for backlight. `moon:[az,el]` likewise. `clouds, stars, ridge, glitter, mirror, waves, wind, ao, ink, key, fill, vig, lowSun, clShadow, top, hor, fogC, sunC` are there too: see `light()` in kit.js.
- The start of a shot is run in for 3 s without being drawn (`warm`), so walkers are mid-stride at the cut: `s` is negative then.
- Plants of the game can stand in front of a macro lens. Look for meshes named `Inst_*` in the near tiles and hide instances near the lens in `setup` (scale to 0), and put them back or note it: shots share a set.

### Places (x east, z south)
start of path [-99.5,12.2], Tom's studio [-104.5,21.7] · Heron Pool [-62,-5] · stock pond centre [-62,42] radius 11×8, windmill [-48.5,33.2], turtle log [-56.5,39.5] · fallen log over the creek [-27.7,-3.3] · Dry Falls lip [-15.5,-45.7], plunge pool [-15.5,-43.6], flat rock [-18.4,-42.4] · footbridge [12,1] · cave [12,-26] (fire [12,-26.5]) · Blue Hole [50,6.6] · lookout on the bluff [44,-31.5], bench [41.8,-30.6] · spring grotto [31,58.7] · road crossing [72.4,6.1] · old oak and rope swing [88,8.4], stump [91,12.5] · trestle [96,9.3] deck height 4.0, rails run north–south · lone oak (lightning) [-79,27.5]. Trails: `K.W.trails` (X, Z arrays). Trees: `K.W.trees`.

### Trying things
Open your own set (each has its own port, one processor thread), then ask for stills:

    /tmp/claude-0/s/067571643676/scratchpad/up.sh 7031 1.0 1            # port, sharpness (1.0 to try, 1.5 is the film), threads. About 10 s
    node creek/try.js 7031 breath/1_dawn walk 1.5 out.jpg [s2 out2.jpg]  # loads your part afresh and draws the shot at 1.5 s (a few seconds each)

Look at every still with your own eyes (Read the jpg), at the start, the middle and the end of each shot. Look hard: is it beautiful, is it clear in one second, is anything broken? Then change it. Expect many rounds.
Four crews share four processors: keep each command under a minute, never run two sets, and stop your set when done (`kill $(cat /tmp/claude-0/s/067571643676/scratchpad/set7031.pid)`).
