# SALT PAN: the build brief

For the Claude session that builds the game. Written by the session that made the films "PAN 2" and "SALT PAN" out of the same game, after six readers went through its code and four more checked this text against it. Line numbers are those of the version 11 page. Everything marked **guess** has not been measured.

The owner is noiz (GitHub `chriskizer91-ops`). They can't read code and play on a Pixel 7a and a laptop. Every film and game is signed **NOIZY STUDIO PRODUCTIONS** (with a Z and a Y).

## 1. What it is

Redline County: Hollow Creek 11, turned into a new game: a small tropical **island**, and round it a **flooded salt flat without an end**. By day white sand and turquoise water, at night purple sky, stars, and mud that **glows blue where a wheel cuts it, then fades**. Sun and moon really cross the sky.

- The driving, the trucks and the physics are Hollow Creek 11's and stay **exactly** as they are.
- The look is the film PAN 2 by night, and the film SALT PAN for the other hours. (`evening-1`, `evening-2` and `evening-3` are from the start of PAN 2, before the plum shade was found: take composition, mirror and silhouette from them. The COLOUR of the sunset is `evening-4`, and `evening-0` for gold.) `pictures/` holds the stills to match; put your own screenshots beside them every time.
- The money (rendering time) goes to **truck, ground, water, spray and where the tyre meets the ground**. Palms are few and simple. No other clutter.
- One HTML file that opens in Chrome on the phone, like version 11.

## 2. Where things are

| What | Where |
|---|---|
| The game to start from | repo `Hollow-Creek-`, `game/Redline-County-Hollow-Creek-11.html` (27,271 lines, 16.9 MB; about 20 lines are 40 KB to 2.9 MB long, the worst 23401, 1380, 15660, 23059, 31 and those between 12047 and 12072. Never print lines uncut: `grep -n ... \| cut -c1-300`, `sed -n A,Bp \| cut -c1-600`) |
| Build and checks | `Hollow-Creek-/build/build.py` (exact text replacements in numbered files), `checks/check.py`, `checks/same.py`, `checks/shot.py` |
| This brief, stills, ready skies | repo `lantern-engine`, folder `drive/salt-pan/`: `BRIEF.md`, `pictures/`, `skies/` (`skies/overview.jpg` shows them all) |
| The film's water, spray, glow, lens, palms | `lantern-engine/drive/parts/`: `salt.js`, `spray.js`, `light.js`, `lens.js`, `shore.js`, `sky.js`, `sky.patch.js`. Each begins with a list of what it does |
| How the films used all this: hour by hour light, day water, night looks | `lantern-engine/drive/films/saltpan.js` (`hour`, `violet`, `reef`, `pool`, `ev`, `shade`), `drive/films/pan2.js` (`st`, `mo`, `top`, `glass`). The driving-films section of `lantern-engine/CLAUDE.md` lists what went wrong |
| A shallow sea in a small browser game of the same owner (only for ideas) | repo `sand`, folder `sandcastle-cays` (shore curve, water colours, picture-free palm leaf) |

**Where to build:** a new folder `salt-pan/` in the `Hollow-Creek-` repo, on your own branch: `salt-pan/build/base/` (a copy of the finished version 11 page), `salt-pan/build/s1_*.py, s2_*.py …`, `salt-pan/checks/`, `salt-pan/game/Salt-Pan-1.html`. **Never put it in `Hollow-Creek-/game/`**: the film kit opens the highest number there. With no steps applied the output must be the same file byte for byte. Use a new save prefix `saltpan:` in place of both `hollow:` and `hc1:`.

The file sent to the owner carries the step in its name and in the corner of the title (`ML_BUILD`, line 24142): `Salt-Pan-step-2.html`. In the repo keep only the newest, as `salt-pan/game/Salt-Pan-1.html`. If the chat will not take the file, send the direct download link from GitHub (`.../raw/<branch>/salt-pan/game/Salt-Pan-1.html`).

Thirteen functions are **wrapped** later in the page: the later one does something and then calls the first (`resetCar` 18102 and 26273, `makeCar` 11430 and 12009, `s2For` 23083 and 24124, `mlvJump` 26039 and 26704 and others). Both run. Search for `name=function` as well as `function name(` and read both.

## 3. The light: one clock

Today there are three fixed lights (`TOD.day`, `TOD.golden`, `TOD.night`, copied into `SKY` by `applyTod`). But `envNow()` rebuilds everything from `SKY` every frame, so a clock only has to write new numbers into `SKY` at the very start of `render(dt)` (line 18524), before `worldUpdate` and `carLights` read them; `envNow()` is called further down, at 18546. Give `SKY` arrays of its own: `applyTod` shares the arrays of `TOD`, and writing into them ruins those for good. Rewrite `applyTod` so that it only sets the hour, or its callers hang the arrays of `TOD` back in. Take out the old pickers or give them the clock's hours: title `#hcClock` (24187), Drive tab `#mTod` (21597), photo mode `#hcPhotoClock` (26866, 26888), the start (26920) and `tod` in the save (17910). Photo mode stops the clock and gets a slider for the hour.

**Sun:** hour h, a = π(h−6)/12, direction = [cos a, .978 sin a, .208 sin a] (x east, z south). It rises in the east, stands 78° high at noon, sets in the west. Do not let it reach 82°: the shadow camera flips there.

**Pace** (guess, one setting): a day in 20 minutes, uneven, because the beautiful part is short. About 3 minutes for each twilight with the low sun (−16° to 12°), 6 for the high day, 8 for the night. Settings: 20 minutes, 40 minutes, stand still. **One button**, the small sun or moon in the corner of the screen: a tap goes on to the next stop: night (stars, two minutes before the first violet), −6° in the morning, 0.7° in the morning, noon, 6° in the evening, −1° in the evening. After every jump call `viewCut()`, so that the exposure starts afresh; do the same before every still. Keep the hour in the saved game. The game starts **at night, under the Milky Way, two minutes before the first violet**, so that everyone sees a sunrise in the first drive.

**The skies are ready.** `skies/` holds the film's own skies at 2048×512, 1.6 MB in all, less than the two painted panoramas of `mlVistaInit` that they replace (2.5 MB). `light.json` has for each: `lo`/`hi` to read the picture (`c = exp2(lo + px/255*(hi-lo))`, red, green and blue apart), and the light that belongs to it: `sunCol ambUp ambDn skyZen skyHor fogCol fogAmb fogDen key night stars soft disc`, `trueEl` where the disc stands, `sunEl` where the lamp stands (both radians), `lampAt` how far the moon stands from the picture's middle column. `expoRange` stands only in `stars` and `moon`; all others use [.02,60]. Not in the file are `grade bloom fogFall lightsOn`: take them from `TOD.night` if `night` is over .6, else from `TOD.golden` (`says()` in `sky.js`). These are the numbers the film was lit with, in the game's own units. **Use them; that is what makes the colours the same as in the video. Two things the film sets over them: `uSunDisc` = `disc` times 5 at sunrise, 2 at golden hour, 9 at sunset (so that the disc stands clear and pale in the red), and `fogDen` .0001 at sunrise, .00006 at sunset. High day comes out about a tenth darker than the film with the `plain` skies; the exposure makes up for it.** One trap: `DYB.air` makes golden hour 28% too bright and cannot simply be set. It is a getter, and an assignment stops the script. Replace it (line 26112) as `drive/kit.js` line 114 does: `const AIR={fog:1,amb:1,key:1};Object.defineProperty(DYB,'air',{get(){return AIR;},configurable:true});`

| Sun's height | Morning | Evening |
|---|---|---|
| −16° and lower | `stars` (no moon) or `moon` | the same |
| −10° | `day-10` first violet | |
| −7° | `day-7` purple | `blue` (−7.6°) |
| −4.5° | `day-4.5` rose and violet | |
| −2° | `day-2` rose clouds | `ember` (−1.35°) |
| 0.7° / 1.7° | `day0.7` sunrise, pink and gold | `dusk` (1.7°) |
| 4° | `day4` gold | `day4` |
| 12°, 35°, 78° | `day12plain` `day35plain` `day78plain` | the same |

- Mix the two neighbours exactly as `hour()` in `films/saltpan.js` does: **one weight**, worked out from `level` by the logarithm (`l=exp(mix(log A,log B,u))`, `w=(A-l)/(A-B)`), then picture and numbers mixed plainly with that weight. Only `soft` and `expoRange` go by their own logarithm (night, stars and disc hold zeros). Mixed plainly by the sun's height, dawn stays bright and then falls off a cliff: between night and noon the light changes several thousand times.
- Hold three pictures on the chip (before, now, next), mix two of them into **one** "sky now" picture (`rgba16f`, 2048×512, with its smaller copies), in strips over about 8 frames, two or three times a second in twilight and less at noon. Then `sky.patch.js` hangs it in the game: take out its second picture (`uSkyTwo`, `uSkyMix`). It is a node module: call it once with the `r(old,new)` of `studio.js` line 13 and keep the result as a build step. Then set in `R.U` what `sky.js` sets after `K.look`: `uSkyOn` 1, `uSkyGain` 1 (0 is a black sky), `uSkyTurn`, `uSunSoft`, `uSunDisc`, `uDiscDir`, `uStarry`, `uStarMin`, `uMoon`, `uSkyFlash`. It was written for exactly version 11's text and stops if that text has changed, so apply it first. All shaders then read one sky; the ground shader is near the limit of 16 pictures.
- **The pictures do not follow the sun.** At noon it runs through 140 degrees of compass in a few minutes and the clouds would spin. They have two places: morning pictures with their middle column due east (turn .5), evening pictures due west (turn 0). General rule: turn = .5 + yaw/(2π), yaw 0 = east, + toward north. Give each of the two pictures its own turn in the mixing pass; "sky now" itself always lies the same way (`uSkyTurn` .5). At noon cross-fade `day78plain` turned east into the same picture turned west, 30 seconds. At night the same: `stars` turned west, then `moon`, then `stars` turned east. The drawn stars change over with the picture, because they are denser in its Milky Way.
- In the `plain` skies the glow round the sun is left out on purpose. Draw it where the sun really stands: `sunCol*[.82,1.,1.22]*k*(.92*exp(-A/5.5)+.10*exp(-A/16.))`, A the angle from the sun in degrees, k = 1.1 with the sun at 12 degrees, .23 at 35, .14 at 78 (between them by the logarithm). This is fitted to the film's skies. The game's own terms (line 4834) are about twice too bright at noon and half as bright as they should be at 12 degrees. Below 12 degrees fade it out as `day4` comes in, which has its glow in the picture.
- **The far land** (a volcano, low islands) is not in the skies. `land.webp` is the strip round the horizon that stands still: its middle column is always east, so the volcano stands 17 degrees left of the sunrise. Colour of a dot of land = own × green + horizon × (1 − green), own = [.055,.060,.052] ([.050,.072,.046] with the sun over 8 degrees) times `ambUp` times blue, horizon = the sky's colour just over the edge in that direction, times .86; red says how much of the dot is land (`pack.py`).
- `gap-<name>.webp` is the sky's fourth channel: put it in the alpha of "sky now"; `sky.patch.js` multiplies sun, moon and stars by its square. Where there is no gap picture write alpha 1, or the sun is missing.
- **Dither** when decoding (8 bits show bands in a dark sky), load the pictures without colour conversion, and load the next one long before it is needed.

**Moon:** its own path, its own disc (radius .0135, `moonFace`, light [.258,.279,.336] when 13° up). Give the night three parts: `stars` with the glow in the west (2 minutes), then the moon (about 3.5), then `stars` with the glow in the east (2.5). The change from west to east happens under the `moon` sky, as two slow cross-fades, never by turning. The moon has set before the first violet. The clouds of the `moon` sky are lit round a hole 124 degrees left of the middle column (`lampAt`), 13 degrees high: with the moon at yaw m (0 east, + toward north) the turn is .5 + (m − 2.164)/(2π). Take the moon's place in the middle of its time and leave the picture still. Let the moon stay low, 35° at most: then its road lies on the water. Add its halo by arithmetic round the disc.

**Stars:** the film draws them with `starsNew` in `sky.patch.js`; draw them once at the start into a cube (512 a side on the phone) and read that, in the sky and in the water. Bake it with `uSkyTurn` 0, `uStars` 1, `uStarMin` 0 and `air` read from the `stars` picture; read it with the direction turned back by the turn of the picture. They come out one by one: use the threshold when reading, `c*=smoothstep(m,2.2*m,max(c.r,max(c.g,c.b)))`, m falling to 0 as night comes.

**One lamp with shadows** travels. Over 4° it is the sun and stands where the sun is, hard shadows. At 0.7° and below it stands at `sunEl` of `light.json` (15 to 26 degrees high) over the sun's compass direction, never under the horizon; `sunCol` was worked out for that place. (`dusk`, 1.7°, still has the true height.) Between 4° and 0.7° it climbs from one to the other and goes over to a broad glow (`soft` .003 to .45), while there are no shadows: fade them out between 5° and 3°. `trueEl` is where the disc (`uDiscDir`) belongs. See `K.sky.mix` in `sky.js` and `hour()` in `films/saltpan.js`. In the dark the lamp goes almost to nothing, changes place, and becomes the moon. Move it in steps of .1° to .2° and set `R.shadowAll=true` on that frame, or the shadows crawl. Shadow matrices are made every frame but the middle and far maps are drawn less often (`cascades`, line 3681): write a matrix only when its map is drawn.

**Take out the hard night switches**, or they pop every evening. First of all `SKY.draw`: always 0, as in the film. The game's night sets 520, and the ground then ends in fog at 510 m (15958, 16036, 16687, 6547). Then `SKY.night>.5` in `worldRings` (14485), `uNight` at 3029 (.92) in the mirror and at 6490 (.98) and 6523 (.6) in the ground shader. `lightsOn` 0 hides the lights button (call `syncTouch()` when it changes). The sun's `sunSize` is .0075.

**The film's last pass belongs to the light; put it in at step 2.** From `lens.js` (line 102 and about 126 to 141): `roll()` instead of plain `aces()`, `keep` .85, `fill` .07, `toe` .10, `vig` .22, `hal` .22. `uShade`: [1,1,1] at night and high day, [1.02,.80,1.55] from about −5 to 4 degrees and at sunset (this is what makes rose and purple out of brown), [1.04,.90,1.18] at golden hour. `LOOK.sat` 1.15 at sunrise and golden hour. `E.expoBias` (16723): night 1, down to .6 between −15 and −11 degrees (while the first violet comes, so that it stays dark), 1 again from −9 to −5, 1.3 at −3.7, 1.5 at −3, 1.9 at −2, sunrise 2.1, 9 to 24 degrees 1.45, high day 1.35, golden hour 1.75, sunset 1.4.

**Exposure:** nights keep `expoRange [2,14]` and their own low `key`, or the automatic exposure turns night into day.

**Headlights** switch on by themselves under about 2° (unless the player has pressed the button), and at night they are very weak on the ground: in the films .02 to .06 of today's, never over .13 (`LOOK.hl` .21 times `K.lampK` .1 to .3, seldom .6). Start at .06 and go up only as far as the player needs to see the way, while the lamp faces shine 3 to 6 times brighter than their beams (`face` in `lens.js`). At full strength they lie as beige puddles on the wet mud.

### Colours to hit (measured in the finished films; screen colours)

The sun's height in the pictures, in degrees. Set the clock to it before you compare: `dawn-1` −13, `dawn-2` −2.8, `day-1` 2.3, `day-2` 18, `day-3` 39, `day-4` 78, `day-5` 62, `day-6` 66, `evening-0` 3.6, `evening-4` about 1.3.

| Picture | Top of the sky | Half way up | Low sky | Water near the lens | Blue glow |
|---|---|---|---|---|---|
| `dawn-1-first-violet` | `#1a1e55` | `#4d4288` | `#7e6f97` | `#1e1b44` |  |
| `dawn-2-rose` | `#573a76` | `#845994` | `#a36393` | `#562c4f` |  |
| `day-1-sunrise` | `#8b5c7b` | `#a66a86` | `#c37180` | `#704259` |  |
| `day-2-palm-road` | `#4e5f7b` | `#72849b` | `#9ea9af` | `#6e909e` |  |
| `day-3-blue-water-close` | `#2b547e` | `#4e729b` | `#8194b2` | `#35aed0` |  |
| `day-4-noon-from-above` | (water everywhere) |  |  | `#3db6c7` |  |
| `day-5-lagoon` | `#45638a` | `#497099` | `#738eac` | `#4cbbdd` |  |
| `day-6-trucks-from-the-air` | (water everywhere) |  |  | `#35b4ca` |  |
| `evening-0-golden-hour` | `#7c5e6f` | `#9e7681` | `#8b5e61` | `#402c33` |  |
| `evening-1-side-light` | `#554245` | `#5a4c52` | `#826362` | `#694e4b` |  |
| `evening-2-sun-goes-down` | `#854f41` | `#9e523d` | `#a4523a` | `#803828` |  |
| `evening-3-blue-hour` | `#0f2132` | `#162c3d` | `#182c3d` | `#1f2c32` |  |
| `evening-4-sunset-under-palms` | `#5f3c4d` | `#834d5e` | `#a65a61` | `#6f3b46` |  |
| `night-01-lights-and-palms` | `#232467` | `#2f2a75` | `#423484` | `#211b4b` |  |
| `night-02-milky-way` | `#21204b` | `#282355` | `#2e235d` | `#181334` |  |
| `night-03-moon` | `#292d4e` | `#373862` | `#363464` | `#1c1b2b` |  |
| `night-04-chase-view-blue-ruts` | `#1b1e3f` | `#222343` | `#24224e` | `#253352` | `#5ca8d3`, brightest `#88d5f7` |
| `night-05-blue-ruts-side` | `#242740` | `#302f4e` | `#23214a` | `#1e2c50` | `#4e9acb`, brightest `#80cbf3` |
| `night-06-wall-of-water` | `#12163d` | `#22224c` | `#363860` | `#1d2945` | `#5787c2`, brightest `#87cef6` |
| `night-07-from-above` | (water everywhere) |  |  | `#151a46` | `#235db0`, brightest `#6cc5fc` |
| `night-08-tracks-that-stay` | `#251e5c` | `#5e2d71` | `#38377f` | `#0e1338` | `#3472af`, brightest `#58afeb` |
| `night-09-the-blue-cut` | `#232468` |  |  | `#171332` | `#61a8dd`, brightest `#99d5fa` |
| `night-10-the-name` | (water everywhere) |  |  | `#141b4e` | `#2471b9`, brightest `#71c6ff` |

Night is **never grey or black**: blue-violet above, magenta at the horizon, and the same in the water. Blacks sit near #0e1338, not #000000.

## 4. The land

The ground is a pure function of place: `mlZone(u,v,o)` (line 13005) inside a square of 1638.4 m that has soil, ruts, water and spray; outside it (`rcOuter`) there is only dry, hard ground without ruts, and at 32 km an invisible wall. Today's Salt lies outside that square: it is **not** flooded and leaves no ruts. That is the main job.

**One sea.** One sea level: `wl=0` in `mlZone`'s own numbers, which are heights over `ML_A.h0` (that can stay −3.2). Depth is made only by the height of the bed. Heights are kept as half floats and are exact only near that level (at +3 m they step by 2 mm, which shows as terraces on flat water). Bring to it what is typed against it: `ML_CL` and the Lake's `l` (both −.35), the creek's current test (`wl+.35`, 25261), `HC_SALT` (3.14) and `rcOuter` (−.06 in world height). The creek becomes a channel through the island. Only the mud holes keep their own small water levels, so the one shader reads the level of each place from the layer (`s0`, second channel), not one number. No tide in the first version.

**The island** fits into the present square, with its coast at 700 to 760 m **as the game counts it** (`ML_E`: the larger of |u| and |v|, so a square with rounded, noisy edges, not a circle). On a circle Chocolate Soup (828 m out) would lie in the sea and Red Gumbo (725 m) on the waterline. Reuse the tested recipes where they are: the Lake (470,−265) becomes the lagoon, the Jump Dunes (500,420) the beach dunes, Red Gumbo, Chocolate Soup, the Black Bog and the Rut Field the mangrove mud, the grove circles the palm groves, the Trailhead (0,650) the beach camp. A sandbar track, 6 to 10 m wide and just awash, leads from the beach out over the flats and back, registered like the trails so that map, arrow and timed runs work. Append it to `ML_TRAILS`, never replace that list: `buildJobs` (20804) needs 'Lake Road' at the start, and other code uses the trails by number. Widen the look-up (`ML_BO`, `ML_BN`, 12892), which ends 969 m out. A trail is cut 14 cm into the ground (13082) plus 9 cm of wheel ruts (`mlTrailRut`): switch both off for the sandbar. White sand, low green ground behind the beach (a colour, not grass), no mountains.

**Water depths** on the flats, from two or three slow noises, changing gently:

| Band | Depth | What it is for |
|---|---|---|
| Dry bars | 0 to 8 cm above | rest, start, palms |
| A finger | 4 to 6 cm | most of the pan: mirror, speed, glowing ruts |
| Pans | 7 to 12 cm | skimming; the present Mirror is the tested one (7 to 13 cm; its comment says 9 to 17 and is out of date). From 13 cm up the water drags instead of carrying |
| Wheel deep | 30 to 45 cm | big spray, slow |
| Channels | .8 to 1.4 m | the Stock SUV chokes over 1.05 m; darker blue, and always a shelf before the drop |
| Holes | 1.5 to 1.9 m, rare | only the Rock & Mud with its snorkel gets through; over 2.05 m it drowns too |

Under 3 cm there are no wakes, so do not copy the film's 2 cm.

**Different grounds:** firm sand (as the Mirror), salt crust (ruts 3 cm at most, today's salt grip), pan mud, **glow mud** (pan mud with a mark), the island's muds as they are, lagoon sand. Add new rows to `ML_SOIL` and their names to `ML_TYPES`; never change the old ones. A row alone does nothing: a spot's soil is four weights (clay, silt, peat, sand), and all four channels are full. Use the grass and woods layers, which become free (`cG`, `cWd`, the last channel of `s0`), for salt crust and glow mud, and read them in `mlWeights`. For today's salt grip `mlGround` (24833) must return the surface 'strip' on the crust; now it never does.

**No end.** Move the soil square with the truck instead of rewriting it: when the truck is more than about 200 m from its middle, shift `MLS.x0/z0` by 122.88 m, between two physics steps, never inside one. That step is a whole number of everything (24 rut tiles, 3 blocks, 48 layer cells, exactly one window), so no protected function has to be touched. Re-key `MLS.tiles` (and the `ti`,`tj` inside each tile), `MLS.blocks`, `MLBC`, `MLS.up`, `MLS.fill`, `hcSlots`, `MLS.wc`, and empty `MLS.bq`. Slide the 2.56 m layer too: `cB cW cMo cM cG cWd cTr` and its two textures `s0`,`s1`. Keep the island's own copy of `MLS.map` for both maps, or the island slides off them. The new strip comes from a worker, asked for one step ahead (30,720 points, about 60 ms at the flats' cost on a computer; at 100 mph a step comes every 2.7 s). Send the corner with each request and throw away answers for an old corner. Give the shaders three separate places instead of `uMLo`: the layer's corner, the moving edge, and the island's own place; or every pattern jumps at each step. Then remove the wall. It is two things: the 150 m rise (`rimAt` returns 0) and the real stop, `WG.HALF-30` in `new GroundWorld(...)` (line 14662; leave the argument out). Let `mlCore` (13267) use `mlZone` everywhere instead of going over to `rcOuter`. Widen `gridKey` (14641), and let one flat sheet of water at sea level go to the horizon. Land and planting run in workers built from `WORLDGEN.toString()`: what stands outside `WORLDGEN` is missing there.

These still measure from the world's middle and must use the **moving square's** middle, or lose the test: `MLP.on` in `mlUniforms` (25611, else the fine ground under the truck vanishes 849 m out), `A.old-30` in `mlvDry` (25956), `mlrFirm` (26224) and `mlrShore` (26258), `A.old-20` in `mlTrees` (13312).

A JUMP or a tow moves the truck kilometres at once. Keep the island's own finished layer in memory (about 12 MB with its two pictures) and put it back in one go. For a place far out, make the whole new square before `placeCar` runs (it drives 120 physics steps at once), behind a short fade.

**Ruts must not become dashes.** Over about 42 mph today's tyre stamps no longer touch. Split a stamp when the wheel moves more than 1.5 of its half length, with the time divided by the same number, so that the physics stays the same. Do it inside `mlStamp` (24847), not where it is called: `mlStepCar` is protected.

**Places and Things to Do:** replace the lists `ML_PLACES`, `RC_STARTS`, `mlmDo`, `rcPlaces`, `HCF.L` (the ten places to find, 20715), `mlPlace`, `placeName`, `rcMapMarks`, `rcChartMarks`; stop `rcMtnTick` (18004: it starts the climb's clock south of z = 1700); let `onSalt` (14380) mean the flats on every side, for the top speed record. Keep THE PULL TEST: without its line there is no sky-yank.

For JUMP to land **in** the water: a name on the map (`ML_PLACES`) needs an entry in `MLV_IN` with the same capital letters; an entry of Things to Do (`mlmDo`, `rcPlaces`) needs `exact:true`. Each works only for its own list. The Lake's landing for the guide arrow is in `MLV_LAND` (25970); rename it with the lagoon.

Good places: beach camp, lagoon, palm road, sandbar run, mangrove mud, channel crossing, skim the pan, top speed on the pan, the glowing mud. On the map: the island, and far out the truck, the distance home and an arrow. Test JUMP, RESET, the winch and the tow 5 km out. There is no tree there, so put a few lone palms along the bars, or let the ground anchor work everywhere: today it is only for a drowned truck (26343) and only on ground 12 cm above the water (26258), higher than any bar. RESET wants moisture under .72 (`mlrFirm`, 26224): keep the bars' tops drier than that.

## 5. Ground and water: one shader

**Everywhere, the island included,** one sheet replaces the ground material, the patch material and the water material: dry sand, dunes and mangrove mud are the same shader with a depth under zero. Only then does the copy of the half-drawn picture go that `hcBindWater` makes (line 24784), which is expensive on a phone. Write it with the three separate places of section 4 (layer corner, moving edge, island) from the start, or step 5 means doing it again. Take the **look** of `salt.js` (its fragment shader `SF`), not its machinery: the film works out every rut anew from paths it knows in advance, bakes 230 MB of textures and marches rays. The game's `MLS` already is a rut map, written by the wheels, read by the physics.

- Mesh: the fine patch under the truck (`mlPatchBuild`) as now, and a coarse ring to the horizon.
- Rut height from `w0.r`, churned ground from `w0.g`, ground pressed flat by the tyre from `w0.b` (tread direction in `w1.g/.b`), the ground's own height from `w1.r`, water still running back from `w0.a` between −1 and −2 (any other value there is the clock time it was last wet).
- **Colour by depth** (from the film's daytime water; the path of light is `road = depth*(1+1/max(V.y,.25))`, and what comes through is `exp(-tint*road*2.2)`): bed `[.90,.87,.79]`, `tint [2.3,.42,.12]`, and the water's own blue `scat [.02,.28,.33]*(1-thru.r)` in daylight. Gives white sand, then pale turquoise, then blue. **The film cheats here, the game must not:** in `day-3-blue-water-close` the truck stands on 7 cm of water tinted like 32 cm, and in `day-2`, `day-4` and `day-6` on 2 to 3 cm tinted like 28 cm. Take the COLOUR from those pictures and give it to water that really is about 30 cm deep. How far a wheel sinks and how the water closes round it: only `day-5-lagoon` is truly 30 cm. A finger of water is paler than these pictures. In the shadow under the truck the water keeps about a tenth of that blue (the line after `directAll` in `salt.js`), or a grey-brown plate lies under every truck by day. At night there is no light for it, only the mirror is left, and it turns black-violet by itself.
- Bright threads of sunlight on the floor: `cau` in `salt.js`.
- Baked once at the start, small: salt crust and mud 1024×1024, grain 512, and at 512 the two that tear every edge: `TEAR` (`salt.js`: wake, glow) and `NOI` (`spray.js`: curtains, haze). 15 to 25 MB, if the mud's height is packed in 8 bits with its slope beside it (as half floats it takes 22 MB alone).
- Wind ripples from `RIP`, cut to 128×128 with 16 waves, and mostly calm (`paw`), so that the water stays a **mirror**.
- Wet soil stays **dark, not shiny** (the owner's rule). The shine comes only from standing water.

**Where the tyre meets the ground** (the owner's first wish; give it its own close-up stills on dry sand, wet sand, crust, mud and in a finger of water): the tread's print, turned by its heading in `w1`; two lips of crumbs beside the rut; a scraped band where the truck slides; broken crust at the edge; ground darker where it was pressed wet; water that closes behind the wheel, with a thin line of foam. The shapes are in `salt.js` (its list, line 17).

**The mirror** (it makes half of the film's look): draw the truck, the near palms and the largest spray once more upside down into one small picture (436×196 on the phone, 0.6 of the size on the laptop), before the main pass, cut off at the horizon. For the truck use its shadow list `S.sh`, but as it is it has positions only and comes out black. In `hcLodMake` (line 23413) change the last `false` to `true`; take the glass from `S.far`; go round `hcLodOf`, which would swap the list again; save `t.drawPrev` before the mirror and put it back after, or the smoothing smears the truck. `mirror()` in `salt.js` (line 395) is the recipe: flipped matrix, near plane on the water, front faces turned round. Where that picture is empty the shader takes the sky itself along the mirrored ray: stars, moon, clouds. Looking straight down, water gives back only 4%. Multiply it: `F=clamp(fres(max(dot(N,V),V.y*.5))*mirror,0.,1.)`, `mirror` 1 for a low camera, rising to about 10 when the camera looks steeply down at night: the truck then drives among the stars. By day keep it at 1 for a low camera and take it down to .12 when the camera looks straight down (`noon`), or a grey veil lies on the turquoise. (`fan`, picture `day-6`, stands 2.)

Then switch the screen reflections off (`ssr` and `pyr` passes) and force `ssr=0.` in the shader before lines 6506 and 2960, so that glass and paint read the probe instead; deleting the pass alone leaves them dark.

**Wakes:** keep the game's own ripple sheet `MLRP` (line 24408: 28 m round the truck, solved, not drawn; the owner asked for exactly that) and give its slopes to the one shader. It is switched on inside `hcBindWater` (`HCstream.active`, `uSheet`, lines 24801-24802): move those lines before you remove the rest. Added to it, a ring buffer per truck, one row per wheel every 1/30 s (place, sideways, metres run, birth time, strength, slip, in glow mud or not), 10 s long, 2,400 triangles, drawn into **one** half-size picture: slope of the ripples in red and green, churned water in blue, **glow in alpha**. These ribbons add only fine crests at the wheels, churned water and the glow, and carry the wake on beyond the 28 m. They must never look like lines drawn behind the tyres, and they stop when the truck stops. Shapes from `WKF` and `W.line` in `salt.js`. `W.line` is made for water 2 cm deep: work out `waves(false,H)` for three depths (.05, .15, .40 m) at 512×128 and mix by the depth under the wheel. It reaches 3 m and 7 s: let the ripples fade out there; only the glow lives longer.

## 6. The blue in the mud

This is the thing people will remember.

- It starts only where a loaded, turning wheel cuts **glow mud** or the water on it, more with wheelspin and sliding. Colour `[.05,.55,1]`, second truck `[.08,.78,.95]`.
- Over time: a white-blue flash (`exp(-age*5.)`), a bright body with a life of about 3.4 s, then a deep blue rest along the rut's edges, gone after 8 to 10 s. **One number** for that length, easy to change.
- It is drawn by the ground shader from the picture above, so the rut's own shape hides and bends it. Fine structure from the end of `TFS` in `light.js` (line, hot core, sparks).
- Its strength is two numbers multiplied: a gate (0 with the sun over −4 degrees, 1 under −10) and `shine()` from `salt.js` (line 368: `clamp(2.8*pow(q/.23,.68),.12,6)`, q the mean brightness of `skyHor` and `ambUp`), which gives less light the darker the night, because the eye opens. Without the second it is burnt white at midnight.
- **It lights the truck from below**: two small lamps under the axles in `S.dyn` (radius 3 m, up in .1 s, down in .5 s), or one line in the car shader if they are too dear. Do not leave this out.
- It is in the spray: `glowC(glowAt(t))` in `spray.js`.
- Ages, never clocks, in textures: the game's clock in a half float steps by .5 s after eight minutes of play, and by 1 s after seventeen.
- Lines at least 2 to 3 picture dots wide, or they flicker on the phone (490 lines high).
- The glow mud lies in the channels' banks and in one wide field about 1 km from the beach, so that a drive at night finds it. Seen from the drone the player's own figures shine on the black water, as in PAN 2.

## 7. The spray

Port the film's way of making water, not its amounts. In `spray.js` every drop is only a number: number and clock give wheel, birth and flight. All it needs is the truck's past: a table of 192 columns (1/60 s each) × 5 rows (place and speed; yaw, water level, metres, mud; wetness of the wheels; their spin; glow).

In this order, each step visible: (1) that table, and the **light** on the water (`light()`, `glowC`, `uCap`: most of the look, no extra dots; `light()` reads `uTau`, a small picture of how thick the spray is, painted first: until the curtains exist, and on the phone, let `tau()` return 0); (2) **curtains and tails** (`SHV`/`SHF`, only the plain branch): 4 sheets of 48×7 on the phone, 8 on the laptop, 120×33 close to the camera and 64×9 farther off (as in `spray.js`); (3) thin **drops** as small quads, never points: about 10,800 on the phone, 60,000 on the laptop, streaks from a fixed shutter of 6 ms; (4) **haze**: 90 puffs at half size; (5) crowns at landings.

Paint all of it into **one** target half the size of the 3D picture (544×245 on the phone) and lay that over once. `HCSL` (line 16365) shows how, but today it is full size, for the phone only, and only in heavy moments: make it half, on every level, always. Keep the game's own sand and mud grains. The height is the number `big` in `spray.js` (1 = wheel hub, .5 m; 1.6 = bonnet, 1.3 m, at 27 m/s): 1.6 in the film cameras, 1.2 (about .75 m) in the chase view, or the player cannot see the truck. The camera sits in the spray: keep the near fade. Keep world places in JS and subtract the moving origin when filling the table, or the spray jumps 512 m every now and then. Add the covered area to `HCS.area` after `hcsDraw` has run (it sets it to 0 every frame), counted in whole pictures. Over 2 the automatic quality stands still, so that one splash does not lower it.

## 8. The truck

Its own shader program without the ground's branches (as `landTuft` was made for grass in version 11). From `lens.js`: sky and horizon line in the paint, clear varnish, lamp faces brighter than their beams, brake lights, wet tyres. Mud on the body: the game's own `mlCoat`, in the pan's colours, freshest part a little blue in glow mud. On the laptop the chase view should draw the 218,000-triangle copy, not the 790,000 one (`hcLodOf`, line 23416).

## 9. Palms, and what goes

Take out: the five leafy trees, bushes, grass, the leaf picture (`HC_ATLAS`), roadside plants, life plots, twigs, the old town's leftovers. Of the painted mountains and clouds take out only the two pictures inside `R.seenRanges` (`uRidge`, `uCumulus`; put 1×1 pictures there): keep the object itself, `sky.patch.js` hangs the new sky in it. Order in step 2: first `sky.patch.js`, then the clutter. Take out grass, bark, bog and litter photos, but first send their names to photos that stay, in `TEX_FALLBACK` (line 5079): `GRASS:'DIRT', BOG:'MUD', HAY:'MUD', BRICK:'ROCK'`. A name without a photo becomes −1 and the ground shader no longer compiles. The file falls from 17 to about 11.5 MB (calculated). Watch: `TREES.atlas` shares its place with the truck's pictures, so bind a 1×1 picture there; shapes keep their numbers (5 and 6 are palms, 7 and 8 bushes, 9 and 10 grass tufts with their own code).

**New palms** in shapes 5 and 6 (line 15814), planted through `mlTrees` (so that the winch and the bumper know them): 300 to 400 triangles near, about 80 in the middle, one flat picture far away. A trunk with a slow bend, 14 to 16 folded leaves, the lowest ones hanging and brown. Proportions from `grow(k)` in `shore.js`; its meshes (38,000 triangles) are far too heavy. Groups of 3 to 12 on low sandy mounds at the water, 60 to 150 on the whole island, a few alone far out. They sway a little. At night they are black outlines against the violet: keep the outline crisp.

## 10. Speed

The phone draws 1089×490 dots for the 3D picture and 1601×721 for the screen. **No graphics time has ever been measured on the owner's phone.** So first ask for one picture of the speed test card in version 11 (start driving, Settings, Speed test, leave it alone for 30 seconds); it also shows the screen's Hz. All numbers below are estimates for the Pixel 7a:

| | At 45 a second | At 30 a second |
|---|---|---|
| Shadows, probe | 1.4 ms | 2.0 |
| Mirror | 1.2 | 2.0 |
| Wake and glow picture | .2 | .3 |
| Truck, ground, water, palms, sky | 6.6 | 9.2 |
| Fog, corner shadows, smoothing | 3.1 | 3.7 |
| Spray | 1.0 (2.5 in a big splash) | 2.0 (4) |
| Glow, exposure, last pass | 1.8 | 1.9 |
| **Sum, and what there is** | **15.3 of 15.5** | **21.1 of 23.3** |

Limits a frame on the phone: 300,000 triangles, 60 draws. 45 a second exists only on a 90 Hz screen. If it is too slow, cut in this order: screen sharpness 1.75 to 1.5, mirror every second frame, far shadow map off, corner shadows off, fog off. `HCSELF` thins woods that no longer exist, but `HCBEAT` goes down to 30 only after its third step, so give those steps new work, in this order: smaller mirror, far shadows off, less haze and fewer palms. Curtains and drops only in the last step, and then a third less. **Truck, ground, spray and glow go last.** Add "without mirror", "without spray" and "without glow" to the speed test (`hcSpeedTest`, 16731). It drives to the ids `grass`, `mirror`, `jumps` of `RC_STARTS` and breaks off if they are gone: when you replace that list give it open flat, lagoon and palm road, and the new name on its card.

## 11. Order of work

**Before the first check:** `pip install playwright` (Chrome is there: `/usr/bin/google-chrome`, or `/opt/pw-browsers/chromium`) and `apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri`; give `shot.py` the start flags and variables of `lantern-engine/drive/studio.js` (`exports.open`), about five times faster. The checks open `test.html` (the game with hooks, written by the last lines of `build.py`), never the game file. Build once with no steps and keep that page as `test-11.html`: it is the old page for `same.py <old> <new>`. Then `PAGE=<your test.html> python3 check.py`; in `check.py` also change the save prefix (lines 83 and 100) and the `MLV_IN` text (line 31). Add `salt-pan/build/*.html` to `.gitignore`, except the base, or 17 MB is committed at every step.

After every step: `check.py` (rewritten where the old map is meant), `same.py` old against new ("same to the last digit" for the driving), pictures at six hours of the day in phone and laptop size beside `pictures/`, and a playable file for the owner. One heavy browser at a time.

After steps 2, 4, 5 and 7 ask the owner for one picture of the speed test in the new file, and write the numbers into the table in section 10. The "without mirror" line goes into the test in step 4, "without glow" in step 6, "without spray" in step 7. If the phone is over budget, cut before the next step.

1. **Copy, name, prefix, title.** Output equal to version 11 first, then SALT PAN and NOIZY STUDIO PRODUCTIONS. The old face goes too: title picture `--hc-cover` (line 31; take `pictures/night-02-milky-way.jpg`), logo and name (24142, 24154 to 24159), sentence on the title (24185), map names (25700, 25710), photo names (26841). Menu and HUD in the film's colours: night violet as ground, magenta and turquoise instead of gold.
2. **Clutter out, skies and clock in.** Driving round the old map under the new sun already feels like a new game. Show it.
3. **One sea and the island** in the present square; map, JUMP, and only the places on the island (beach camp, lagoon, palm road, dunes, mangrove mud). Tell the owner that the sea still ends just off the beach. The places out on the flats come with step 5, the glowing mud with step 6.
4. **The one shader** for ground and water, colours by depth, mirror.
5. **Endless flats.**
6. **Wakes, ruts, blue glow, light under the truck.**
7. **Spray.**
8. **Palms, truck finish.**
9. **Speed on the real phone**, then the small extras: road flares, reeds at two shores, water on the bonnet camera.

## 12. The owner's rules

From the README of Hollow Creek, still true: traction starts at 200%. The sky-yank stays. JUMP to the lake (here the lagoon) lands in the middle of it. Wet soil is dark, not shiny. Ruts fill with water when dug down to it. Ripples come from the water moving. An engine chokes before it drowns, by the height of its air intake. Getting stuck is the game. Every button has to earn its place. No little rocks. How each truck drives is protected (`checks/protected.json`; never run `check.py --write` to silence a difference).

No longer true, and the owner knows it is an island now: the Great Dune with its 10,000 ft climb (rule 10) and the grass (second half of rule 11). Say so once. The README's "Noise Productions" is an old spelling: it is always NOIZY STUDIO PRODUCTIONS.

They also dislike: anything solid that snaps, hops or glitches; anything that pops into view. They like: patterns, scale, water, long views. Explain in plain words, show pictures, ask only what a player can answer.

## 13. Traps, collected

- `ssr` off without `ssr=0.` in the shader: dark glass.
- `T.wt` is not the time a rut was cut.
- `setGfx` reloads the page.
- Two suns or two glows: only `skySun` draws the disc, only `plain` skies stand behind a high sun.
- `R.probeFilled=0` on every tick of the clock makes reflections flicker.
- Water sprayed white at noon pulls the exposure down: cap its brightness.
- Smoothing (TAA) smears mirrored things unless the water writes the velocity of a flat surface.
- Leaves with holes in the ground's shader program slow down everything drawn with it: give palms solid leaves.
- Names already taken in the land shader: `uGlow`, `uGlowK`.
- `phys.py` drives at [300,−1700] and [−420,−120]: keep one hidden dry, flat test strip there, or its numbers mean nothing.
- The film kit's `salt.js`, `spray.js` and palms look ready to copy and cost 10 to 100 times too much.
