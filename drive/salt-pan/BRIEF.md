# SALT PAN: the build brief

For the Claude session that builds the game. Written by the session that made the films "PAN 2" and "SALT PAN" out of the same game, after five readers went through its code. Everything marked **guess** has not been measured.

The owner is noiz (GitHub `chriskizer91-ops`). They can't read code and play on a Pixel 7a and a laptop. Every film and game is signed **NOIZY STUDIO PRODUCTIONS** (with a Z and a Y).

## 1. What it is

Redline County: Hollow Creek 11, turned into a new game: a small tropical **island**, and round it a **flooded salt flat without an end**. By day white sand and turquoise water, at night purple sky, stars, and mud that **glows blue where a wheel cuts it, then fades**. Sun and moon really cross the sky.

- The driving, the trucks and the physics are Hollow Creek 11's and stay **exactly** as they are.
- The look is the film PAN 2 by night, and the film SALT PAN for the other hours. `pictures/` holds the stills to match; put your own screenshots beside them every time.
- The money (rendering time) goes to **truck, ground, water, spray and where the tyre meets the ground**. Palms are few and simple. No other clutter.
- One HTML file that opens in Chrome on the phone, like version 11.

## 2. Where things are

| What | Where |
|---|---|
| The game to start from | repo `Hollow-Creek-`, `game/Redline-County-Hollow-Creek-11.html` (27,271 lines, 16.9 MB; line 23059 alone is 1.1 MB, never print it) |
| Build and checks | `Hollow-Creek-/build/build.py` (exact text replacements in numbered files), `checks/check.py`, `checks/same.py`, `checks/shot.py` |
| This brief, stills, ready skies | repo `lantern-engine`, folder `drive/salt-pan/`: `BRIEF.md`, `pictures/`, `skies/` |
| The film's water, spray, glow, lens, palms | `lantern-engine/drive/parts/`: `salt.js`, `spray.js`, `light.js`, `lens.js`, `shore.js`, `sky.js`, `sky.patch.js`. Each begins with a list of what it does |
| A shallow sea in a small browser game of the same owner (only for ideas) | repo `sand`, folder `sandcastle-cays` (shore curve, water colours, picture-free palm leaf) |

**Where to build:** a new folder `salt-pan/` in the `Hollow-Creek-` repo, on your own branch: `salt-pan/build/base/` (a copy of the finished version 11 page), `salt-pan/build/s1_*.py, s2_*.py …`, `salt-pan/checks/`, `salt-pan/game/Salt-Pan-1.html`. **Never put it in `Hollow-Creek-/game/`**: the film kit opens the highest number there. With no steps applied the output must be the same file byte for byte. Use a new save prefix `saltpan:` in place of both `hollow:` and `hc1:`.

Many functions stand twice in the page and the **last one wins** (`resetCar`, `makeCar`, `s2For` and about twenty more). Always look for the last definition.

## 3. The light: one clock

Today there are three fixed lights (`TOD.day`, `TOD.golden`, `TOD.night`, copied into `SKY` by `applyTod`). But `envNow()` rebuilds everything from `SKY` every frame, so a clock only has to write new numbers into `SKY` each frame, before line 16710. Give `SKY` arrays of its own: `applyTod` shares the arrays of `TOD`, and writing into them ruins those for good.

**Sun:** hour h, a = π(h−6)/12, direction = [cos a, .978 sin a, .208 sin a] (x east, z south). It rises in the east, stands 78° high at noon, sets in the west. Do not let it reach 82°: the shadow camera flips there.

**Pace** (guess, one setting): a day in 20 minutes, uneven, because the beautiful part is short. About 3 minutes for each twilight with the low sun (−16° to 12°), 6 for the high day, 8 for the night. Settings: 20 minutes, 40 minutes, stand still. **One button**, the small sun or moon in the corner of the screen: a tap goes on to the next of night, before sunrise, sunrise, noon, golden hour, sunset. Keep the hour in the saved game. The game starts **at night, two minutes before the first violet**, so that everyone sees a sunrise in the first drive.

**The skies are ready.** `skies/` holds the film's own skies at 2048×512, 1.6 MB in all, less than the two painted panoramas of `mlVistaInit` that they replace (2.5 MB). `light.json` has for each: `lo`/`hi` to read the picture (`c = exp2(lo + px/255*(hi-lo))`, red, green and blue apart), and the light that belongs to it: `sunCol ambUp ambDn skyZen skyHor fogCol fogAmb fogDen key night stars expoRange soft disc`. These are the numbers the film was lit with, in the game's own units. **Use them; that is what makes the colours the same as in the video.** Set `DYB.air` to 1, or every sky at golden hour is 28% too bright.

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

- Mix the two neighbours **by the logarithm** of the light, as an eye counts it. Mixed plainly, dawn stays bright and then falls off a cliff: between night and noon the light changes several thousand times.
- Hold three pictures on the chip (before, now, next), mix two of them into **one** "sky now" picture (`rgba16f`, 2048×512, with its smaller copies), in strips over about 8 frames, two or three times a second in twilight and less at noon. Then `sky.patch.js` hangs it in the game: take out its second picture (`uSkyTwo`, `uSkyMix`). It was written for exactly version 11's text and stops if that text has changed, so apply it first. All shaders then read one sky; the ground shader is near the limit of 16 pictures.
- The picture turns so that its middle column stands under the sun (`uSkyTurn`). In the `plain` skies the glow round the sun is left out on purpose: draw it where the sun really stands, with the game's own terms `pow(sd,19.)*.082+pow(sd,4.)*.020+pow(sd,160.)*.095` times the sun's colour.
- At noon the clouds have to change from morning side to evening side: a slow cross-fade of about 30 seconds.
- **The far land** (a volcano, low islands) is not in the skies, because the skies turn. `land.webp` is the strip round the horizon that stands still; `pack.py` says how to read it.
- **Dither** when decoding (8 bits show bands in a dark sky), load the pictures without colour conversion, and load the next one long before it is needed.

**Moon:** its own path, its own disc (radius .0135, `moonFace`, light [.258,.279,.336] when 13° up). Give the night two halves, both from PAN 2: first stars and Milky Way alone, then about the middle of the night the moon rises and lights broken clouds (`moon` sky, turned so that the clouds' bright side faces the moon). Let it stay low, 35° at most: then its road lies on the water. Add its halo by arithmetic round the disc.

**Stars:** the film draws them with `starsNew` in `sky.patch.js`; draw them once at the start into a cube (512 a side on the phone) and read that, in the sky and in the water. `gap-stars.webp` and `gap-moon.webp` say where clouds hide them. They come out one by one (`uStarMin`).

**One lamp with shadows** travels: over 4° it is the sun, hard shadows; from 4° to 0.7° it goes over to a broad glow (`soft` .003 to .45, no shadows; fade them out between 5° and 3°); in the dark it goes almost to nothing, changes place, and becomes the moon. Move it in steps of .1° to .2° and set `R.shadowAll=true` on that frame, or the shadows crawl. Shadow matrices are made every frame but the middle and far maps are drawn less often (`cascades`, line 3681): write a matrix only when its map is drawn.

**Take out the hard night switches**: `SKY.night>.5` in `worldRings` (14481), `uNight` steps at .6, .92 and .98 in the old sky and mirror. With a clock they would pop every evening.

**Exposure:** nights keep `expoRange [2,14]` and their own low `key`, or the automatic exposure turns night into day.

**Headlights** switch on by themselves under about 2° (unless the player has pressed the button), and at night they are weak on the ground, .15 to .25 of today's, while the lamp faces shine 3 to 6 times brighter than their beams (`face` in `lens.js`). At full strength they lie as beige puddles on the wet mud.

### Colours to hit (measured in the finished films; screen colours)

| Picture | Top of the sky | Half way up | Low sky | Water near the lens | Blue glow |
|---|---|---|---|---|---|
| `evening-1-side-light` | `#554245` | `#5a4c52` | `#826362` | `#694e4b` |  |
| `evening-2-sun-goes-down` | `#854f41` | `#9e523d` | `#a4523a` | `#803828` |  |
| `evening-3-blue-hour` | `#0f2132` | `#162c3d` | `#182c3d` | `#1f2c32` |  |
| `night-01-lights-and-palms` | `#232467` | `#2f2a75` | `#423484` | `#211b4b` |  |
| `night-02-milky-way` | `#21204b` | `#282355` | `#2e235d` | `#181334` |  |
| `night-03-moon` | `#292d4e` | `#373862` | `#363464` | `#1c1b2b` |  |
| `night-04-chase-view-blue-ruts` | `#1b1e3f` | `#222343` | `#24224e` | `#253352` | `#5ca8d3`, brightest `#88d5f7` |
| `night-05-blue-ruts-side` | `#242740` | `#302f4e` | `#23214a` | `#1e2c50` | `#4e9acb`, brightest `#80cbf3` |
| `night-06-wall-of-water` | `#12163d` | `#22224c` | `#363860` | `#1d2945` | `#5787c2`, brightest `#87cef6` |
| `night-07-from-above` | (water everywhere) |  |  | `#151a46` | `#235db0`, brightest `#6cc5fc` |
| `night-08-tracks-that-stay` | `#251e5c` | `#5e2d71` | `#38377f` | `#0e1338` | `#3472af`, brightest `#58afeb` |

Night is **never grey or black**: blue-violet above, magenta at the horizon, and the same in the water. Blacks sit near #0e1338, not #000000.

## 4. The land

The ground is a pure function of place: `mlZone(u,v,o)` (line 13010) inside a square of 1638.4 m that has soil, ruts, water and spray; outside it (`rcOuter`) there is only dry, hard ground without ruts, and at 32 km an invisible wall. Today's Salt lies outside that square: it is **not** flooded and leaves no ruts. That is the main job.

**One sea.** One water level everywhere (`wl`), depth made only by the height of the bed. Set `ML_A.h0` to that level: heights are kept as half floats and are exact only near it (at +3 m they step by 2 mm, which shows as terraces on flat water). No tide in the first version.

**The island** fits into the present square, with its coast about 700 to 760 m from the middle and a noisy edge. Reuse the tested recipes where they are: the Lake (470,−265) becomes the lagoon, the Jump Dunes (500,420) the beach dunes, Red Gumbo, Chocolate Soup, the Black Bog and the Rut Field the mangrove mud, the grove circles the palm groves, the Trailhead (0,650) the beach camp. A sandbar track, 6 to 10 m wide and just awash, leads from the beach out over the flats and back, registered like the trails so that map, arrow and timed runs work. White sand, low green ground behind the beach (a colour, not grass), no mountains.

**Water depths** on the flats, from two or three slow noises, changing gently:

| Band | Depth | What it is for |
|---|---|---|
| Dry bars | 0 to 8 cm above | rest, start, palms |
| A finger | 4 to 6 cm | most of the pan: mirror, speed, glowing ruts |
| Pans | 10 to 17 cm | skimming; the present Mirror is the tested one |
| Wheel deep | 30 to 45 cm | big spray, slow |
| Channels | .8 to 1.4 m | the Stock SUV chokes over 1.05 m; darker blue, and always a shelf before the drop |
| Holes | over 2 m, rare | snorkel only |

Under 3 cm there are no wakes, so do not copy the film's 2 cm.

**Different grounds:** firm sand (as the Mirror), salt crust (ruts 3 cm at most, today's salt grip), pan mud, **glow mud** (pan mud with a mark), the island's muds as they are, lagoon sand. Add new rows to `ML_SOIL`; never change the old ones.

**No end.** Move the soil square with the truck instead of rewriting it: when the truck is more than about 200 m from its middle, shift `MLS.x0/z0` by 122.88 m, between two physics steps, never inside one. That step is a whole number of everything (24 rut tiles, 3 blocks, 48 layer cells, exactly one window), so no protected function has to be touched. Re-key `MLS.tiles`, `MLS.blocks`, `MLBC`, `MLS.up`, `MLS.fill`, `hcSlots`, `MLS.wc`. The new strip comes from a worker, asked for one step ahead (30,720 points, about 60 ms at the flats' cost on a computer; at 100 mph a step comes every 2.7 s). Send the corner with each request and throw away answers for an old corner. Give the shaders three separate places instead of `uMLo`: the layer's corner, the moving edge, and the island's own place; or every pattern jumps at each step. Then remove the wall (`rimAt` returns 0), widen `gridKey`, and let one flat sheet of water at sea level go to the horizon. Land and planting run in workers built from `WORLDGEN.toString()`: what stands outside `WORLDGEN` is missing there.

**Ruts must not become dashes.** Over about 42 mph today's tyre stamps no longer touch. Split a stamp when the wheel moves more than 1.5 of its half length, with the time divided by the same number, so that the physics stays the same.

**Places and Things to Do:** replace the lists `ML_PLACES`, `RC_STARTS`, `mlmDo`, `rcPlaces`, `mlPlace`, `placeName`, `rcMapMarks`, `rcChartMarks`, and give every wet place `exact:true` or an entry in `MLV_IN`, or JUMP puts the truck back on the beach. Good ones: beach camp, lagoon, palm road, sandbar run, mangrove mud, channel crossing, skim the pan, top speed on the pan, the glowing mud. On the map: the island, and far out the truck, the distance home and an arrow. Test JUMP, RESET, the winch and the tow 5 km out; there is no tree there, so put a few lone palms or old salt posts along the bars, or let the ground anchor work everywhere.

## 5. Ground and water: one shader

On the flats **one** sheet replaces the ground material, the patch material and the water material. That also removes the copy of the half-drawn picture that `hcBindWater` makes (line 24784), which is expensive on a phone. Take the **look** of `salt.js` (its fragment shader `SF`), not its machinery: the film works out every rut anew from paths it knows in advance, bakes 230 MB of textures and marches rays. The game's `MLS` already is a rut map, written by the wheels, read by the physics.

- Mesh: the fine patch under the truck (`mlPatchBuild`) as now, and a coarse ring to the horizon.
- Rut height from `w0.r`, stirred ground from `w0.g`/`w0.b`, water that is still running back from `w0.a` between −1 and −2.
- **Colour by depth** (from the film's daytime water; the path of light is `road = depth*(1+1/max(V.y,.25))`, and what comes through is `exp(-tint*road*2.2)`): bed `[.90,.87,.79]`, `tint [2.3,.42,.12]`, and the water's own blue `scat [.02,.28,.33]*(1-thru.r)` in daylight. Gives white sand, then pale turquoise, then blue. At night there is no light for it, only the mirror is left, and it turns black-violet by itself.
- Bright threads of sunlight on the floor: `cau` in `salt.js`.
- Baked once at the start, small: salt crust and mud 1024×1024, grain 512. 15 to 25 MB.
- Wind ripples from `RIP`, cut to 128×128 with 16 waves, and mostly calm (`paw`), so that the water stays a **mirror**.
- Wet soil stays **dark, not shiny** (the owner's rule). The shine comes only from standing water.

**The mirror** (it makes half of the film's look): draw the truck, the near palms and the largest spray once more upside down into one small picture (436×196 on the phone, 0.6 of the size on the laptop), before the main pass, cut off at the horizon. Use the truck's shadow list `S.sh` with full attributes (`hcAlt(mesh, idx, true)`); as it is it has positions only and comes out black. Where that picture is empty the shader takes the sky itself along the mirrored ray: stars, moon, clouds. Looking down keep some mirror (`max(dot(N,V),V.y*.5)`): at night the truck then drives among the stars.

Then switch the screen reflections off (`ssr` and `pyr` passes) and force `ssr=0.` in the shader before lines 6506 and 2960, so that glass and paint read the probe instead; deleting the pass alone leaves them dark.

**Wakes:** a ring buffer per truck, one row per wheel every 1/30 s (place, sideways, metres run, birth time, strength, slip, in glow mud or not), 10 s long, 2,400 triangles. Draw it into **one** half-size picture: slope of the ripples in red and green, churned water in blue, **glow in alpha**. Shapes from `WKF` and `W.line` in `salt.js`. Ripples come from the wheels' real movement and stop when the truck stops; nothing is painted on.

## 6. The blue in the mud

This is the thing people will remember.

- It starts only where a loaded, turning wheel cuts **glow mud** or the water on it, more with wheelspin and sliding. Colour `[.05,.55,1]`, second truck `[.08,.78,.95]`.
- Over time: a white-blue flash (`exp(-age*5.)`), a bright body with a life of about 3.4 s, then a deep blue rest along the rut's edges, gone after 8 to 10 s. **One number** for that length, easy to change.
- It is drawn by the ground shader from the picture above, so the rut's own shape hides and bends it. Fine structure from the end of `TFS` in `light.js` (line, hot core, sparks).
- Its strength follows the darkness: 0 with the sun over −4°, full under −10°. At a fixed strength it is burnt white at midnight and invisible at dusk.
- **It lights the truck from below**: two small lamps under the axles in `S.dyn` (radius 3 m, up in .1 s, down in .5 s), or one line in the car shader if they are too dear. Do not leave this out.
- It is in the spray: `glowC(glowAt(t))` in `spray.js`.
- Ages, never clocks, in textures: the game's clock in a half float steps by .5 s after eight minutes of play, and by 1 s after seventeen.
- Lines at least 2 to 3 picture dots wide, or they flicker on the phone (490 lines high).
- The glow mud lies in the channels' banks and in one wide field about 1 km from the beach, so that a drive at night finds it. Seen from the drone the player's own figures shine on the black water, as in PAN 2.

## 7. The spray

Port the film's way of making water, not its amounts. In `spray.js` every drop is only a number: number and clock give wheel, birth and flight. All it needs is the truck's past: a table of 192 columns (1/60 s each) × 5 rows (place and speed; yaw, water level, metres, mud; wetness of the wheels; their spin; glow).

In this order, each step visible: (1) that table, and the **light** on the water (`light()`, `glowC`, `uCap`: most of the look, no extra dots); (2) **curtains and tails** (`SHV`/`SHF`, only the plain branch): 4 sheets of 48×7 on the phone, 8 of 120×13 on the laptop; (3) thin **drops** as small quads, never points: about 10,800 on the phone, 60,000 on the laptop, streaks from a fixed shutter of 6 ms; (4) **haze**: 90 puffs at half size; (5) crowns at landings.

Paint all of it into **one** half-size target and lay that over once (`HCSL` exists already, today only for heavy moments). Keep the game's own sand and mud grains. The wall of water stands about as high as the bonnet at speed; in the chase view 1.2, not the film's 1.6, or the player cannot see the truck. The camera sits in the spray: keep the near fade. Keep world places in JS and subtract the moving origin when filling the table, or the spray jumps 512 m every now and then. Report the covered area in `HCS.area`; the automatic quality reads it.

## 8. The truck

Its own shader program without the ground's branches (as `landTuft` was made for grass in version 11). From `lens.js`: sky and horizon line in the paint, clear varnish, lamp faces brighter than their beams, brake lights, wet tyres. Mud on the body: the game's own `mlCoat`, in the pan's colours, freshest part a little blue in glow mud. On the laptop the chase view should draw the 218,000-triangle copy, not the 790,000 one (`hcLodOf`, line 23416).

## 9. Palms, and what goes

Take out: the five leafy trees, bushes, grass, the leaf picture (`HC_ATLAS`), roadside plants, life plots, twigs, the old town's leftovers, painted mountains (`R.seenRanges`), grass, bark, bog and litter photos. The file falls from 17 to about 11.5 MB (calculated). Watch: `TREES.atlas` shares its place with the truck's pictures, so bind a 1×1 picture there; shapes keep their numbers (5 and 6 are palms, 7 and up bushes).

**New palms** in shapes 5 and 6 (line 15814), planted through `mlTrees` (so that the winch and the bumper know them): 300 to 400 triangles near, about 80 in the middle, one flat picture far away. A trunk with a slow bend, 14 to 16 folded leaves, the lowest ones hanging and brown. Proportions from `grow(k)` in `shore.js`; its meshes (38,000 triangles) are far too heavy. Groups of 3 to 12 on low sandy mounds at the water, 60 to 150 on the whole island, a few alone far out. They sway a little. At night they are black outlines against the violet: keep the outline crisp.

## 10. Speed

The phone draws 1089×490 dots for the 3D picture and 1601×721 for the screen. **No graphics time has ever been measured on the owner's phone.** So first ask them for one picture of *Settings > Speed test* in version 11, and whether the phone runs at 60 or 90 Hz. All numbers below are estimates for the Pixel 7a:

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

Limits a frame on the phone: 300,000 triangles, 60 draws. 45 a second exists only on a 90 Hz screen. If it is too slow, cut in this order: screen sharpness 1.75 to 1.5, mirror every second frame, far shadow map off, corner shadows off, fog off. **Truck, ground and glow go last.** `HCSELF` thins woods that no longer exist, but `HCBEAT` goes down to 30 only after its third step, so give those steps new work (less spray, smaller mirror) instead of removing them. Add "without mirror", "without spray" and "without glow" to the speed test, so that the real phone tells what each costs.

## 11. Order of work

After every step: `check.py` (rewritten where the old map is meant), `same.py` old against new ("same to the last digit" for the driving), pictures at six hours of the day in phone and laptop size beside `pictures/`, and a playable file for the owner. One heavy browser at a time.

1. **Copy, name, prefix, title.** Output equal to version 11 first, then SALT PAN and NOIZY STUDIO PRODUCTIONS.
2. **Clutter out, skies and clock in.** Driving round the old map under the new sun already feels like a new game. Show it.
3. **One sea and the island** in the present square; places, map, JUMP.
4. **The one shader** for ground and water, colours by depth, mirror.
5. **Endless flats.**
6. **Wakes, ruts, blue glow, light under the truck.**
7. **Spray.**
8. **Palms, truck finish.**
9. **Speed on the real phone**, then the small extras: road flares, reeds at two shores, water on the bonnet camera.

## 12. The owner's rules

From the README of Hollow Creek, still true: traction starts at 200%. The sky-yank stays. JUMP to the lake (here the lagoon) lands in the middle of it. Wet soil is dark, not shiny. Ruts fill with water when dug down to it. Ripples come from the water moving. An engine chokes before it drowns, by the height of its air intake. Getting stuck is the game. Every button has to earn its place. No little rocks. How each truck drives is protected (`checks/protected.json`; never run `check.py --write` to silence a difference).

No longer true, and the owner knows it is an island now: the Great Dune with its 10,000 ft climb is gone. Say so once.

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
