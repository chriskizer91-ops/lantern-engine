# lands

Do not film the walkable lands as landscapes. The big map, Aethermoor-Tidemark.html, already holds the same places: 146 structures at map metres, including all eleven great altars, each its own design, and it looks far better. Beside it, Home Isle, Eleven Altars and the region pages look like an older game.

Two exceptions beat the big map:
1. The Coven zone pages, for towns at night. Bogmire, Wickhollow and the dead Moonwell have real lamplight, fog, a moon and finer textures. "coven-bogmire-moon-clear" is my best frame, 9/10.
2. altars-of-thariea- mirrormere.html, for a witch in flight. Io gliding with Moonleap sparks is 8/10.

Best locations in order: Bogmire (Coven night, Tidemark day), Eldergrove owl altar, Mirrormere drowned altar, Stormwall lighthouse, Moonwell courtyard, Wickhollow, Sky Garden with the Drift islands, Misthollow.

22 clean 1920x816 frames are kept, with exact calls below. The map's water needs a one-line shader repair on this machine, or the sea is not drawn. Its daylight stays bright even with a low sun, and distant objects show dotted fade patterns; both need work before a film.

Repositories are unchanged and all my processes are closed.

## facts
- Aethermoor-Tidemark.html contains 146 authored structures (115 'Altars of Thariea' + 31 Coven) with map-metre positions and heights. I extracted the list as JSON.  [/tmp/claude-0/s/342291951561/scratchpad/lands/tidemark-structures.json (key aethermoor3_xz_m, tallest_m); source is `const entries=[` in the script block at char 41263783 of /home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html]
- All eleven great altars are in the big map and each has its own design. I drew every one. Map x,z: Home 4641,27241; Mirrormere 13980,24796; Bogmire 18000,23850; Heartwood 15269,14713; Eldergrove 12524,6072; Harvest 19297,2701; Stormwall sea stack 42883,16409; Frostcrown 34420,7380; Mesas sun temple 39340,14380; Glass oasis 34480,20900; Heartisle greatest altar 23400,12400.  [/tmp/claude-0/s/342291951561/scratchpad/lands/ref/t1.jpg and ref/t2.jpg; ready-made poses are in the page's own `highlights` list (name, yaw, distance, height, pitch)]
- The map has two ages. Structures 40, 41, 91, 109-113 show only in 'altars'; 120, 126, 134, 136 only in 'coven'; the rest in both. The same hill is Hearthstone ruin (altars) or a blue-spired castle (coven); the same cliff is a ruined ice town or lit Misthollow.  [`roles`/`other` sets in the Tidemark page; compare ref/w1.jpg, ref/w2.jpg (altars) with ref/c1.jpg (coven)]
- Coordinates convert exactly. altars-of-thariea- pages (1/3 scale, z south): map = centre + 3*page; Home centre 4200,27320, Mirrormere 13840,24800. Region pages (full size, z NORTH): map x = cx + x, map z = cz - z. Coven zone 1: map = Wickhollow (13480,18380) + 3*page.  [Checked by arithmetic: Moonstair page 39.3,139.3 -> 4318,27738; Mirrormere altar 46.7,-1.3 -> 13980,24796; Keep 40,-240 from 23360,12160 -> 23400,12400; Bogmire 1346.7,2246.7 -> 17520,25120. All match the Tidemark list]
- Eleven lands are built as walkable 3D (atlas centre px, x10 = metres; area inside border): Home Isle 420,2732 3.1 km2; Mirrormere 1384,2480 5.18; Bogmire 1896,2352 6.88; Heartwood 1532,1496 3.10; Northwood 1180,668 4.58; Harvest Downs 1908,252 3.12; Stormwall 4312,1752 7.57; Frostcrown 3532,796 7.03; Red Mesas 3900,1528 9.61; Glass Desert 3436,2028 9.74; Heartisle 2336,1216 4.41.  [regions.json and docs/regions.md in /home/user/chriskizer91-ops/io-and-kore-lighting-the-alters-]
- Only Home, Mirrormere, Bogmire and Heartwood are full chapters with towns and altars placed. The other region pages are mostly bare land; Heartisle also has the keep, ten towers, statue hall and greatest altar.  [docs/BOARD.md, docs/slips/lands*.md; seen in ref/r1.jpg (Mesas, Frostcrown, Glass) and ref/hi1.jpg (Heartisle)]
- Coven of the Moon Faire has 21 walking places on four zone pages, all with a fixed moonlit night. I built all four in scratch: 88.8, 80.8, 94.4 and 81.8 MB; the first build took 1.6 s. They load in 29-45 s with other jobs running.  [/tmp/claude-0/s/342291951561/scratchpad/lands/coven/builds/zone-1..4.html; cv1.log to cv4.log]
- Coven place centres in page metres. Zone 1: Wickhollow 0,0; Thornwood 607,1073; Bogmire 1347,2247; fen's dark heart 1507,1823; Io's cottage 13,367; jetty 327,-107. Zone 2: Warm Roads camp 0,0; Ember Line 600,-367; Dawnroost road 1217,-933; Dawnroost 1683,-1440; living node 1727,-1817. Zone 3: northern camp 0,0; Eldergrove's edge 809,143; cold moor 1767,410; crossroads 2700,693; shipyard 3157,241. Zone 4: frozen camp 0,0; Frostmere's shore 1400,67; frozen pass 1700,-417; Misthollow 2467,-1090; Moonwell 2467,-1243.  [Printed by __land.mapData().places in cv1-4.log]
- Coven fog starts at 24-30 m and is full by 100-120 m, so high shots go grey. Setting it to about [60,420] and hiding the mesh 'land-hills' (flat card hills) fixes most of it.  [fog0 values in keepD.log/keepE.log; coven-bogmire-water-level.jpg (before) vs coven-bogmire-moon-clear.jpg (after)]
- Tidemark's sea was missing in my first run and present after I switched to the repaired copy that declares `uniform highp sampler2D depthMap`. The shader error disappeared at the same time.  [pics/w-stack.jpg and pics/w-light.jpg (dry seabed, error in tide2.log) vs pics/k-stack.jpg and pics/k-light.jpg (sea, `[]` errors in tide3.log)]
- In Tidemark, quality 'laptop' is the finest setting, above 'high'. It gives a denser ground grid and more light steps.  [setQuality source: laptop sets quality='high' plus a laptop flag; the clipmap uses 116 for laptop vs 84 for high]
- Tidemark at 1920x816, laptop quality: 4.3-20.1 s per picture for a jump to a new place, including settling, at 0.46-1.95 million triangles. Load is 12-14 s. Another job was running, and these are wall times. I did not time a continuous camera move.  [keepA.log, keepB.log]
- Moonleap is usable on film. It sets upward speed 24 m/s, with a ring of 60 sparks and 50 falling sparks, then an arms-out glide pose. The sparks follow her into the glide.  [game/home-isle/isle_play.js:283; keep/walk-mirrormere-io-glides.jpg; pics/fx-leap.jpg]
- The updraft effect is a cylinder of crossing white lines rising from a rune well. It reads as a game marker, passable only far away. The gust barely shows in a still. The wind wall shows as pale slanting rays, acceptable as distant atmosphere. Stormwall's rain and fog between sea stacks is the best weather in the region pages.  [pics/fx-updraft.jpg, fx-well.jpg, fx-gust.jpg; ref/hw.jpg (hw-high, sw-cliffs2); landmarks.js:122-146; game/src/edges/wind.js]
- Ten great beasts exist as animated models with cursed (violet veins) and freed looks, among them Old Sounding the sand whale (19 m, 34,708 triangles, moves include Swim the sand and Breach), Old Shellback (6 m tall), the Chalk Mare, Nightwing, Horncliff, the Heron Queen, Old Gulp, the Hearth Swan and the Elder Hart. None is in the Tidemark map.  [docs/slips/creatures8.md:85,101; game/src/creatures2/index.js (make, preload, makeNow, play, setLook, update); /tmp/claude-0/s/342291951561/scratchpad/lands/ref/beasts.jpg; name search in the Tidemark file found none]
- No repository was changed.  [git status --porcelain gives 0 lines in Thariea-system-maps, altars-of-thariea-, io-and-kore..., coven-of-the-moon-faire and lantern-engine]

## how to
All paths under D=/tmp/claude-0/s/342291951561/scratchpad/lands. Prefix every drawing run with /tmp/claude-0/s/342291951561/scratchpad/bin/slot.sh.

=== 1. BIG MAP (Tidemark) - main film set ===
Runner: $D/tide2.js (uses $D/tfilm.js + $D/tide.html, a patched copy of the map taken from the world agent's aether-film.html).
  cd $D; SUN='[-0.80,0.30,-0.45]' ../bin/slot.sh timeout 400 node tide2.js 1920 816 keepA.json keep [name,name]
env: QUAL=laptop (default, best), DPR=1, SUN=[x,y,z] direction to the sun, FILMX='{...}' extra FILM options.
Shot = {"name","tx","tz" target map metres,"a" bearing from target to camera (radians; camera = tx+sin(a)*d, tz+cos(a)*d),"d" distance,"h" camera height above the target's ground,"lh" look height,"fov","age":"altars"|"coven"}
Shot lists: keepA.json (coven age), keepB.json (altars age).

Direct API:
  const {start}=require(D+'/tfilm.js'); const f=await start({W:1920,H:816,film:{age:'coven',sun:[-.8,.3,-.45]},quality:'laptop'});
  await f.shot({x,y,z,look:[x,y,z],fov,t:20},'out.jpg',{max:90}); await f.close();
t = world time in seconds; advance it for clouds and water. y = metres above sea, or use h = above ground. yaw/pitch/roll may replace look.
Inside the page: AETHER.changeEpoch('altars'|'coven'), AETHER.groundY(x,z), AETHER.waterY(x,z), AETHER.anchors.

Exact keeper poses [x,y,z,yaw,pitch,fov]:
coven age
  bogmire-stilt-town 17565.4,9.2,25156.1, .9,.034,45
  misthollow 35094.3,2354,7466.6, .68,-.093,36
  lighthouse 42968.2,9,19317, -.6,.083,42
  sea-stack-cove 43000.5,18,16502.2, .9,.053,42
  drift-islands 4264.5,301.8,27795.3, -.5,-.124,48
  sky-garden 4388.8,323.8,27426.7, 2.3,-.084,42
  mirrormere-altar 13957.4,25.7,24812.5, -.94,.142,44
altars age
  eldergrove-owl 12525.1,194,6084.4, .09,.159,56
  frost-observatory 34432.5,2360,7380, 1.57,.243,58
  sun-temple 39344.5,881.4,14388.4, .49,.315,62
  greatest-altar 23404.8,116.7,12384.5, 2.839,.434,62
  keep-ring 23470.5,155,12250.8, 2.7,-.18,42

=== 2. COVEN TOWNS AT NIGHT ===
Build (scratch copy only): cd $D/coven && python3 tools/build.py game/pages/zone-1.html   (zones 1-4 already built)
  cd $D; OUT=keep SHOTS=keepE.json ../bin/slot.sh timeout 300 node cv.js zone-1 1920 816
Shot = {"name","place":"bogmire" (part of the name; first match wins, so 'dawnroost' hits the road first - give tx/tz instead),"a","d","h","lh","fov","fog":[40,260],"nohills":true,"io":false}
Best: {"place":"bogmire","a":0.9,"d":40,"h":3,"lh":6,"fov":46,"fog":[40,260],"nohills":true}
Moonwell (zone-4): {"place":"moonwell","a":0.1,"d":30,"h":6,"lh":4,"fov":50,"fog":[60,420],"nohills":true}
Wickhollow: {"place":"wickhollow","a":0.62,"d":50,"h":17,"lh":3,"fov":42,"fog":[60,420],"nohills":true}
By hand: open file://.../zone-1.html?test, wait for window.__ready, then
  const w=__w3d; w.setIo(px,py,0) // px=x/.04+768, py=z/.05+512; the land only builds round her
  w.step(.3,30,false); while(__land.pending()) w.step(.1,30,false); // step(sec,fps,draw) is the clock
  w.A.root.visible=false; w.P.scene.getObjectByName('land-hills').visible=false;
  w.P.U.uFogNear.value=40; w.P.U.uFogFar.value=260;   // set after stepping, just before drawing
  w.cam.position.set(x,y,z); w.cam.lookAt(x,y,z); w.renderer.render(w.P.scene,w.cam);
  w.setWho(id) changes the witch.

=== 3. WITCH FLYING / HOME ISLE / MIRRORMERE ===
Pages: /home/user/chriskizer91-ops/altars-of-thariea-/build/{mirrormere,home-isle}.html?test&preset=ultra   (no title, no loop, wait for __ready)
  const m=__M(); m.frame(1/30); // one step, the only clock
  m.S.freeCam={pos:[x,y,z],look:[x,y,z]}; m.S.hideWitches=true; m.S.noDraw=true; m.S.hold=true;
fov is reset every frame: override the camera's fov property (see $D/lib2.js, L.cam(pos,look,fov)).
Moonleap: hold=false, hideWitches=false; input.jump true for 5 frames, false 2, true again -> leap; keep true to glide.
Ready function FLY(x,z,yaw,waitFrames,[side,up,front],fov) is in $D/mere-ultra.shots.json; my frame = FLY(166.7,-46.7,-1.35,75,[2.6,.9,3.4],45).
Wind: ISLE.gust(strength) on home-isle.
Served version: node $D/serve.js 7755; $D/do.sh mere-ultra ; curl -s http://127.0.0.1:7755/quit

=== 4. REGION / ELEVEN ALTARS PAGES (not recommended) ===
region-*.html#auto-laptop -> __R(); eleven-altars.html, click [data-q=laptop] -> __G(). Need requestAnimationFrame and performance.now stubbed (INIT in serve.js). Region camera: S.freeCam; Eleven Altars: S.shot={p:[..],l:[..]}. Hide witches: player.m.root.visible=false, same for ally.

=== 5. GREAT BEASTS (read in source, not run) ===
import {make,preload,makeNow,CLOCK} from io-and-kore.../game/src/creatures2/index.js; const c=await make('sounding'); scene.add(c.root); c.play(move); c.setLook(false) // freed look; c.update(dt); CLOCK.value+=dt

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/coven-bogmire-moon-clear.jpg | Bogmire stilt town at water level under a full moon, lit windows, thorn tree in front (Coven zone 1, card hills hidden) | 9. Best frame of the scouting: real mood, depth and warm-against-violet light. The water is a little flat and does not reflect the houses.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-eldergrove-owl-altar.jpg | Great altar with carved owl in the oldest pines, mist and mushrooms (Tidemark, altars age) | 8.5. Reads as a place with a story; the misty trunks are excellent. Slight dot patterns on far trunks.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/coven-moonwell-courtyard.jpg | The dead Moonwell in a snowy castle court, white fire bowls, a robed figure with a halo (Coven zone 4) | 8. Strong symmetrical composition and scale. The figure is stiff, and the sky is plain pale grey.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-bogmire-stilt-town.jpg | The same Bogmire in the big map by day, sun on the water, lit windows, willow framing | 8. Best water and sky, good for an airship arrival. Less detailed houses than the Coven version.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-mirrormere-drowned-altar.jpg | Drowned celadon altar with broken pillars and lilies, low over the lake (Tidemark) | 8. Clear, unusual, good reflections. Noon light is flat; far shore trees are dotted.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-lighthouse-stormwall.jpg | Lighthouse with causeway and wreck before red cliffs hundreds of metres high | 8. The best sense of size. A few pale boulders look stuck on the cliff, and green slopes fade in dots at right.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/walk-mirrormere-io-glides.jpg | Io gliding arms-out above Mirrormere with Moonleap sparks, Kore behind (mirrormere.html, ultra) | 8 for the witch, 5.5 for the land behind her. The proof that a witch can fly on film; keep the background dark or soft.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/coven-wickhollow-clear.jpg | Wickhollow from above at night: red roofs, rose window, well and bridge, thin fog | 8. A lovely town reveal. One lumpy placeholder-looking tree stands beside a roof.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/coven-wickhollow-square.jpg | Wickhollow square: chapel, rose window, glowing well, market stall | 7.5. Rich close detail; the flat grey card hills are still in this one, so redo it with nohills.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-drift-islands-moonstair.jpg | The Drift islands rising from the Moonstair over flowering forest, Sky Garden beyond | 7.5. Ideal airship route. Trees near the lens turn into smeared cards; stay 100 m or more away.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-red-mesas-sun-temple.jpg | Sun temple altar with gold sun disc and bells between giant columns | 7.5. Strong colour and framing. The nearest columns are blurry and dotted at the edges.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-frostcrown-observatory-altar.jpg | Ice altar under the broken observatory dome, orrery rings in front | 7.5. Impressive and readable. The orrery at right is crude this close; move the camera left.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-heartisle-greatest-altar.jpg | Greatest altar inside Hearthstone Keep, ten arches and hanging gold crown, looking up | 7.5. Monumental, a natural finale. Smooth columns look slightly inflated; wants evening light.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-misthollow-ice-castle-town.jpg | Misthollow castle town on its cliff among snow peaks, lit windows | 7. Great subject from the air. Snow boulders on the right-hand slope look scattered and float.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-sky-garden.jpg | Sky Garden floating island with waterfall, blossom and gold pavilion | 7. Magical idea, but the hanging crystals are plain two-colour spikes; better from farther off or above.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-hearthstone-keep-ring.jpg | Hearthstone ring wall and ten towers from the air | 6.5. Clean shape, but bright lawn and noon light make it look like a toy.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/walk-mirrormere-altar-dusk.jpg | Walkable Mirrormere: altar mirrored in the lake at dusk with fireflies | 6.5. Best landscape of the walkable lands because of the mood. Shadow stripes on the slopes and cone trees give it away.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/coven-misthollow-night.jpg | Misthollow from the Coven page at night, bridge and terraces | 6. The buildings are good, but the cliff under the town is large flat textured slabs. The Tidemark version is better from the air.
- /tmp/claude-0/s/342291951561/scratchpad/lands/keep/tide-sea-stack-altar-cove.jpg | Altar on its sea stack in a red canyon cove | 5.5. The cove is an 8, but the stack is a plain black drum with a black slab beside it. Film the altar close or the cove without the stack.
- /tmp/claude-0/s/342291951561/scratchpad/lands/ref/isle1.jpg | Contact sheet: walkable Home Isle, 8 views | 4. Tiled rock, no visible cast shadows, plastic cone islands. Would drag the film down.
- /tmp/claude-0/s/342291951561/scratchpad/lands/ref/e11.jpg | Contact sheet: Eleven Altars valley, 3 views with moon, aurora and glowing mushrooms | 5-6. Charming neon fairyland but a different style; only as a separate dream moment.
- /tmp/claude-0/s/342291951561/scratchpad/lands/ref/r1.jpg | Contact sheet: walkable Mesas, Frostcrown and Glass Desert | 2-3. Bare ground, striped shadows, repeated props. Do not use.
- /tmp/claude-0/s/342291951561/scratchpad/lands/ref/hw.jpg | Contact sheet: walkable Heartwood and Stormwall | 3, except Stormwall's sea stacks in rain (sw-cliffs2) at 5.5. Heartwood's near leaves are big flat shapes and its lake glare is burnt out.
- /tmp/claude-0/s/342291951561/scratchpad/lands/ref/hi1.jpg | Contact sheet: walkable Heartisle keep at night | 5. The stonework is good; the ground around it is blurred green. The Tidemark keep has the better surroundings.

## problems
- Tidemark: use the repaired copy. With the unrepaired water shader my first run drew the Stormwall sea as dry sand, with the lighthouse and sea stack standing on it.
- Tidemark: objects fade between detail levels with a dotted pattern. It shows on far trees, snow boulders and column edges at 1920x816 and may shimmer in motion. Drawing larger and shrinking may help; I did not test that.
- Tidemark: lowering the sun changed little. The sky stays bright midday and lit windows look weak. Evening or night in the big map needs its own light work.
- Style clash: Tidemark is bright painted day, the Coven pages are violet night. Cutting between them needs a story reason (nightfall, a flash, passing through cloud) or colour matching.
- Coven pages: the land only builds round the walker, so call setIo near the target first. The flat grey hills must be hidden and fog thinned for any shot above roughly 15 m.
- Coven pages: a camera low inside Misthollow ended up under the ground (fails/coven-misthollow-street.jpg), because the land height there is not the town's terrace height. Give absolute heights for towns on cliffs.
- Tidemark forest spots (oldest oak from 60 m, Heartwood town, Windneedle, logging town, Moonstair from tree height) were blocked by foliage. Go within about 12 m of the altars or well above the crowns.
- home-isle, mirrormere and region pages show striped shadow patterns on slopes and repeating rock texture, still there at the ultra setting on Mirrormere.
- eleven-altars.html: my first capture was black. It worked after stepping several drawn frames, and its world has no wlAt function.
- If two jobs use my page server at once they would replace each other's page; run them one after another.

## not checked
- Moving shots: I made stills only. I did not check shimmer, popping or cost per picture during a camera move.
- region-harvest, region-northwood, region-bogmire, region-mirrormere and the three chapter pages: not opened by me; judged only from the repositories' own screenshots.
- The great beasts: seen only in the repository's pictures and source, not loaded or animated by me, and not tried inside the Tidemark map.
- Putting a witch or the airship into the Tidemark map or the Coven pages.
- Dawnroost itself in the Coven page (my camera matched the road instead); seen only in Tidemark from the air.
- Lighting the great altars or the Rite of Ten Roots beams on Heartisle; known from source and repository pictures only.
- The Coven Flipbook look, larger-than-screen rendering, and any colour grading.
- Tidemark's remaining smaller structures (hamlets, barrows, buried caravan, statue hall, Hidden Library and others): listed with positions, not framed.
- Who the robed figure at the Moonwell is.
- Timings are wall-clock with other jobs running; I did not measure pure processor time.