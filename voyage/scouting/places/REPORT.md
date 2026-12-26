# places

Aethermoor has a distinct close-up for every ground kind (wood, pine, meadow, fields, fen, desert, mesa, crag, snow, river, lake, underwater). Most score only 4-6 as film frames at normal size, because dither stipple and simplified plants show. Drawing at 2560x1088 and shrinking fixes most of that: the honeysuckle wood went from about 5 to 8.

The best close-ups live in other files. The Orathen scene kits and the pine kit do run on Aethermoor ground: 21 of 22 planter patches applied, and the missed one is a menu label. Blossom arch, lone thorn, eagle ledge, fallen giant and heron stage drew correctly there.

Neither Honeysuckle Tower nor Honeysuckle Hollow is in Aethermoor, and I found no coordinates for them, so the position is Christopher's choice. My proposed site is x 16620, z 11420. The Tower stood there in a test (4.63M triangles, 271 m tall), but it looked weaker than its own page: no woods round it, flat crystals, uncleared trees. The Tower's own page is the best-looking set of all, about 9/10, and takes real cast shadows.

Recommendation: film Tower close-ups in its own page and cut to them. Use the placed Tower only from far off, by airship. Animals are the gap: only fish move in Aethermoor. The heron, eagle, fox and dipper are still models.

## facts
- Aethermoor scale and ground kinds: 1 unit = 1 m, map 46,080 x 30,720 m. Kinds: 0 sea, 1 river, 2 lake, 3 pine, 4 leafy, 5 meadow, 6 farm, 7 fen, 8 beach, 9 desert, 10 mesa, 11 crag, 12 snow.  [/home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html (readable copy with the same line numbers: /tmp/claude-0/s/342291951561/scratchpad/places/aether.txt). My runs reported matching kinds, e.g. Crag at 37587,8494 and Snow at 30183,4630]
- Named close-ups are reached with AETHER.spots.find(s=>s.name===N).go(). Ones I drew: Flowering banks, Water lilies, Amethyst grove, Red rock garden, Ice garden, Meadow in bloom, Alpine campion, Tide stones, Lily pool, Prickly pear, Mossy riffles, Below the riffles, The kelp shore, Through the reeds, The red cap.  [spotsFor at aether.txt:21529-21700; pictures a2-*.jpg and fin-below.jpg]
- 'Honeysuckle in bloom', 'The forest floor', 'Among the roots' and 'Northwood from above' are not in A.spots. Use A.view with these poses: (14405.45051,9937.97895,2.384834,.34,0), (14422.67,9953.21,1.55,-.24,-.65), (14363.15,9871.4,1.55,.31,.1), (15020,7780,105,-.34,1.48).  [A.highlights, aether.txt about 26272-26282; the first three were drawn, Northwood from above was not]
- Honeysuckle Tower is not in the Aethermoor map. The 146-entry landmark list and the 21-entry MapPlaces list have no Honeysuckle entry.  [I parsed the const entries list in Aethermoor-Tidemark.html (146 rows; nearest names are Elderhollow, Wickhollow, Misthollow, 'Lone tower near the south-west coast'); MapPlaces at aether.txt:26-75]
- Honeysuckle Hollow is not in the map either. A.hollow is only a set of materials and textures, not a place. 'Honeysuckle Woods' appears only in code comments and texture names, and Honeysuckle is tree species 3.  [aether.txt:4198, 2295, 13827, 14012, 16473, 12502; searches of the md/js/py/json files in the repos found no coordinates]
- Best Tower site found: x 16620, z 11420. Ground 498 m, only 9 m of height change across 200 m, 82% leafy wood within 1 km, 218 m above its surroundings, 3.4 km from the nearest named place. Alternatives: x 11180 z 24460 (489 m, 100% leafy) and x 16540 z 17700 (328 m).  [/tmp/claude-0/s/342291951561/scratchpad/places/site.py run on the map's own height and kind data]
- Tower size: 271 m tall, about 75 m radius at the foot. The extracted set, including its woods to +/-925 m, is 329 meshes, 8,960,529 triangles drawn and 1,867,365 unique. The Tower alone is about 3.8M drawn.  [ext.py over /home/user/lantern-engine/terror/places/ready/tower (scene.json plus m*.3p files)]
- The Tower's meshes can be read out, and already have been: lantern-engine/terror/places/packed/tower (20 MB) unpacks to ready/tower (122 MB, 329 objects, 73 materials).  [lantern-engine/terror/CLAUDE.md table (tools/hollow_from_page.mjs, engine/hollow.py pack); I loaded those files in the browser]
- The Tower was stood on Aethermoor at 16620,11420: 249 meshes, 4,626,798 triangles, base height 496.2 m, no engine faults. Whole frame 4.94-5.19M triangles, 272-354 draw calls.  [w1.log; tower-far.jpg, tower-air.jpg, tower-foot.jpg; loader towerin.js]
- The Microcosm builds the Tower with makeThrone(T,read,progress,low), which takes THREE as a parameter, followed by finishTower, makeCanopy, landscape and others. Rebuilding it live inside Aethermoor with its own shaders looks possible but was not tried.  [tower.txt:8090]
- The Tower page sets up a sun shadow camera and a 3072 map but never switches shadow maps on. Switching them on works and visibly improves the approach and grove views: 7.9M triangles becomes 15.5M, and the frame goes from 12.5 s to 18.6 s wall time with other jobs running.  [tower.txt:8105; tq1.log; tw2-approach-flat.jpg against tw2-approach-shadow.jpg]
- Honeysuckle Hollow is a small scene of about 10 x 10 m with a backdrop spanning +/-31 m: 109 objects, 2,457,731 triangles, including a moon moth (body, forewings, tails), Hollow shiner fish, duckweed and condensation.  [parsed /home/user/lantern-engine/terror/places/ready/hollow/scene.json; the 10 x 10 m figure is from terror/CLAUDE.md line 32]
- The Orathen planter and kits run on Aethermoor. 21 engine patches applied unchanged; one missed, add('Waterfalls',name, which is only a menu label. The result is a 49.8 MB file.  [mkkits.py output; aether-kits.html; k1.log, f1.log, f2.log, f5.log, f6.log with empty faults]
- Kit scenes confirmed on Aethermoor ground: blossom arch at 14426,9931 (leafy), lone thorn at 15492,19314 (meadow), eagle ledge at 37779,8675 (crag), fallen giant near 15020,7780 (pine), heron stage at 17966,23855 (fen, beside Bogmire's stilt houses), rib arches at 34265,22563 (desert).  [sites returned by AETHER.gardens.find in the logs; fin-*.jpg and kit-*.jpg]
- What a kit needs: {id, job: ground kind(s), scene, make:THREE=>{roles, pieces{build(seed,detail)}, scenes:[{name,placements,ground}]}} pushed to window.ORATHEN_KITS. The planter chooses sites from ground kind and slope, about every 19 m. 27 scenes exist: leafy 3, meadow 6, crag 6, desert 6, fen 6. Snow, shore, mesa and fields have none yet.  [/home/user/Thariea-system-maps/not-on-the-thariea-globe/orathen/living-lands/gardens.js, make.py, README.md]
- The README says plainly that Orathen is not a land of Thariea. Using its kits in Aethermoor borrows the plants and creatures, not the place, and Christopher should say yes first.  [living-lands/README.md, first lines]
- Living things in Aethermoor: only fish swim (Silver shiner, Reed perch, Fen killifish, Golden-tail bream; instanced schools moved in the shader). Snails and beetles are still models in the litter. I found no birds, butterflies or moths in flight.  [aether.txt:5515-6012, 17730, 17810; A.use('fish').lanes rows are [x,z,depth,length,broad,count]]
- Creatures elsewhere: Orathen kits have heron, eagle, cactus wren, tortoise, tree frog, darter, beetles and butterflies. Shader motion is limited to move:'flutter','drift','hang','crawl'. The pine kit has fox, dipper, ants, snail and damselfly, all still. A flapping moon moth is in lantern-engine/terror/creatures/moth.py.  [kits/*.js; pine pages; pictures]
- Frame size changes real detail, because the map picks plant detail from the page height. The honeysuckle view was 1.12M triangles at 1280x544 and 2.34M at 2560x1088; shrinking the larger one removes the stipple.  [A.worldPixels()=.5*innerHeight*proj[5]; a2.log and f3.log; a2-honeysuckle.jpg against fin-honeysuckle-supersampled.jpg (camera pitch and lens differ slightly: .34/61 against .30/58)]
- The page caps itself at 1,975,000 triangles and 272 draw calls. I lifted this to 14M and 4000 in scratch copies. Kit scenes then use 2.0-6.5M with nothing dropped.  [budget() in aether.txt; budget fields in all logs show dropped 0, trimmed 0]
- Time to draw, wall clock, 4 shared processors with load 6-8: loading a new view 1.6-16 s; one frame 3-9 s at 1280x544, mostly 10-22 s at 1920x816, 19 s at 2560x1088. The Tower page takes 5-27 s a frame.  [dr and load fields in a2/a2c/a3b/f1-f6 logs, frame field in tq1/tqk/tqr logs; not CPU time]
- Ordinary standard materials added with AETHER.scene.add are lit and fogged by the map (warm directional light 2.18 plus hemisphere light 1.57), so an airship or witch model can be added the same way as the Tower.  [aether.txt:2371; the Tower test used MeshStandard and MeshLambert materials]
- No repository file was changed, and none of my browser processes are left running.  [git status --short printed nothing in Thariea-system-maps and lantern-engine; process list for my scripts was empty]

## how to
All scripts are in P=/tmp/claude-0/s/342291951561/scratchpad/places (temporary folder: copy anything worth keeping). Prefix drawing with /tmp/claude-0/s/342291951561/scratchpad/bin/slot.sh.

1) AETHERMOOR, clean picture
cd $P; ../bin/slot.sh timeout 200 node ae.js 1920 816 PREFIX shots.json [$P/aether-cap.html | aether-kits.html | aether-tower.html]
shots.json: [{"n":"ice","spot":"Ice garden"},{"n":"wood","draws":1,"js":"AETHER.view(14405.45,9937.98,2.385,.30,0);AETHER.fieldOfView(58)"}]
Writes PREFIX-ice.jpg and so on. For film quality draw 2560x1088, then: Image.open(f).resize((1920,816),Image.LANCZOS)

What ae.js does, if done by hand:
 await page.waitForFunction(()=>window.AETHER&&AETHER.ready)
 hide the interface: body>*:not(canvas){display:none!important}
 replace AETHER.draw with a function that does nothing while loading; wait until AETHER.pending is 0 for 12 frames; put the real draw back; draw once; gl.readPixels to force it to finish; screenshot.
 Without the no-op draw, a 31 s wait gave only 8 frames and unloaded placeholder plants.

Camera: AETHER.view(x,z,heightAboveGround,pitch,yaw) puts the camera AT the point. Forward = (-sin yaw, -cos yaw); positive pitch looks up. AETHER.fieldOfView(deg). Ground height: AETHER.groundY(x,z). Also waterY, kindAt.
Clear trees before placing something: AETHER.use('settlements').reserve(x,z,radius).
Add a model: AETHER.scene.add(mesh).

2) KIT SCENE on Aethermoor ground (use aether-kits.html, made by mkkits.py)
const s=AETHER.gardens.find('leafy',14420,9940,'The blossom arch');
const c=Math.cos(s.turn),d=Math.sin(s.turn);
AETHER.view(s.x+5.35*d,s.z+5.35*c,1.6,-.03,s.turn);AETHER.fieldOfView(56);
Others drawn, with distance back and pitch:
 find('fen',18000,23850,"The heron's stage") 4.9, -.015
 find('pine-giant',15020,7780) 5.2, -.12, height 1.5, shifted sideways -.9
 find('crag',...) 5.3, -.1; my shot tried a list of points and landed at 37779,8675
 find('desert',34260,22580) 5.6, -.01

3) TOWER on Aethermoor (use aether-tower.html)
await placeTower(16620,11420);   // from towerin.js; options {clear:95,groups:/.../,near:120}
const A=AETHER,g=A.groundY(16620,11420);
A.view(16430,11750,Math.max(40,g+150-A.groundY(16430,11750)),-.05,-.52);A.fieldOfView(55)
Set clear to 200 or more: at 95, trees still block the view from 125 m.

4) TOWER in its own page (best looking)
node tower2.js 1920 816 shots.json
[{"n":"approach","light":0,"eye":[-330,175,430],"at":[0,120,0],"fov":42,"fog":0.6,"shadow":4096,"half":190},
 {"n":"gate","light":1,"view":"gate","fog":0.7},
 {"n":"night","light":2,"eye":[-60,40,190],"at":[0,95,0],"fov":60,"fog":0.6},
 {"n":"hall","light":1,"view":"r0"}]
By hand: open playable/Honeysuckle-Tower-Microcosm.html#check, wait for window.demo, then
 demo.setLight(0|1|2)  // day, sunset, moonlight
 await demo.show('gate')  // main gate path crown high bloom grove tassel, r0..r7 for the halls
 const V=demo.point.constructor; demo.aimAt(new V(...at),new V(...eye),fov); demo.paint(); await demo.field.settle(); demo.paint()
Real shadows: gfx.shadowMap.enabled=true, sun.castShadow=true, 4096 map, camera half-width 190, bias -.0006, normalBias .08, every material needsUpdate, meshes set to cast and receive (see the SHADOW function in tower2.js).

5) PINE WOOD pages: node pine.js 1920 816 0,1,2
Files: Thariea-system-maps/not-on-the-thariea-globe/engine-pieces-pine-wood/Thariea-The-Fallen-Giant.html, Thariea-The-Spring-Among-the-Boulders.html, Thariea-The-Sunlit-Gap.html
Wait for window.done===1, then WOOD.reset(station);WOOD.paint(). WOOD.pose has p, t, fov.

6) ORATHEN itself: ae.js with orathen-cap.html and the same gardens.find call (shot lists o1.json, o2.json).

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/places/tw2-approach-shadow-1920.jpg | Tower page, 1920x816, day, from the air, real shadows and thinner haze. Call: tower2.js shot 'approach' | 9. Horned skull and star wheel above a violet wisteria wood; the airship arrival shot. Gives it away: identical firs, one fir covers the tower's foot, floating blossom clumps.
- /tmp/claude-0/s/342291951561/scratchpad/places/tw2-gate-dusk-shadow-1920.jpg | Tower page, 1920x816, sunset, front gate with lanterns, rose window, giant crystals. demo.show('gate') | 9 (judged on the 1280 version). Warm door, rich gold, strong framing. Gives it away: flat crystal faces and thin white lines along crystal edges on the left.
- /tmp/claude-0/s/342291951561/scratchpad/places/tw-path@1-1920.jpg | Tower page, 1920x816, lantern road at sunset leading to the gate. demo.show('path') | 9. A natural walk-in shot. Gives it away: simple leaves at front left and one blown-out crystal face.
- /tmp/claude-0/s/342291951561/scratchpad/places/tw2-night.jpg | Tower page, 1280x544, moonlight, stars, lit windows | 8.5-9. Very strong night picture and a good home for the dust mote character. The top of the wheel is cropped; needs a 1920 redraw framed a little higher.
- /tmp/claude-0/s/342291951561/scratchpad/places/tw2-hall0.jpg | Tower page, 1280x544, first hall inside: candles, scales, flying letters. demo.show('r0') | 8. Rich and moody. Gives it away: low-sided candles and columns, plain walls.
- /tmp/claude-0/s/342291951561/scratchpad/places/tw-main@0-1920.jpg | Tower page, 1920x816, default day view. demo.show('main') | 8-8.5. Lovely, but no cast shadows. The approach version is better.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-pinegiant.jpg | Aethermoor plus kit, 1920x816: fallen giant tree with a sleeping fox in the real pine forest near 15020,7780 | 8. The forest runs deep and misty behind the log, better than the pine page's own backdrop. Gives it away: chunky root ball, flat-sided front leaves, fox half hidden and still.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-fenheron.jpg | Aethermoor plus kit, 1920x816: heron on a moss hummock beside Bogmire's stilt houses, 17966,23855 | 8. Real sense of place, houses and creature together. Gives it away: the heron never moves, its legs are lost in the grass, the water is flat dark blue with no reflection.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-blossomarch.jpg | Aethermoor plus kit, 1920x816: arch of living trees with hanging blossom, 14426,9931 | 8. The nearest thing to a Honeysuckle Hollow gateway inside the map; a witch could fly through it. Gives it away: large smooth leaves, stipple at the left edge; needs the bigger-draw trick.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-honeysuckle-supersampled.jpg | Aethermoor itself, drawn 2560x1088 and shrunk to 1920x816: honeysuckle wood at 14405,9938 | 8. Best close-up that is already in the map: mist, hanging flowers, detailed bark. Gives it away: far crowns are smeared blobs, far foxgloves are plain pink spikes.
- /tmp/claude-0/s/342291951561/scratchpad/places/pine-Fallen-Giant-0.jpg | Pine page, 1920x816: the same fallen tree with clear fox and golden fog | 8. Best light of the pine set. Gives it away: cut-out branches in the background; only 10 x 10 m, so little camera travel.
- /tmp/claude-0/s/342291951561/scratchpad/places/pine-Spring-Among-the-B-0.jpg | Pine page, 1920x816: small spring falling through mossy boulders, a dipper on a stone | 7.5. Calm and pretty. Gives it away: milky water, stretched grain on the rocks.
- /tmp/claude-0/s/342291951561/scratchpad/places/pine-Sunlit-Gap-0.jpg | Pine page, 1920x816: ant hill, foxgloves, resin on bark, sun gap behind | 7.5. Good depth and light. Gives it away: cut-out branch cards at the top.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-below.jpg | Aethermoor itself, 1920x816: silver fish under the river, light shafts. Spot 'Below the riffles' | 7.5. The only close-up in the map with living movement. Gives it away: jagged fish edges, sparse river bed.
- /tmp/claude-0/s/342291951561/scratchpad/places/fin-cragledge.jpg | Aethermoor plus kit, 1920x816: eagle on a flowering ledge at 1,840 m, 37779,8675 | 7. Good eagle and flowers. Gives it away: candy colours, star-shaped creases on flat stones, leaning trinket rocks on the far wall, stiff eagle.
- /tmp/claude-0/s/342291951561/scratchpad/places/kit-larksbowl.jpg | Aethermoor plus kit, 1280x544: blossoming thorn in a wild meadow with a valley behind, 15492,19314 | 7.5. Joyful, bright, deep view. Gives it away: poppies and cornflowers too large and even.
- /tmp/claude-0/s/342291951561/scratchpad/places/or-drownedalder.jpg | Orathen, 1280x544: arched alder roots over water with irises | 8. Beautiful shape. Drawn in Orathen, not yet on Aethermoor's fen.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-redcap.jpg | Aethermoor itself, 1280x544: mushroom close-up. Spot 'The red cap' | 6.5. Works as a short insert; stipple visible at this size.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-icegarden.jpg | Aethermoor itself, 1280x544: ice crystals in snow. Spot 'Ice garden' | 6. Clean and cold. Gives it away: plain prism crystals and stipple.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-goldfields.jpg | Aethermoor itself, 1280x544: ripe wheat with trees behind, 12420,20140 | 6.5. Good golden depth. Gives it away: bare soil and stiff front stalks.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-floweringbanks.jpg | Aethermoor itself, 1280x544: lake shore with blossom trees reflected. Spot 'Flowering banks' | 6.5. Good for a low airship pass. Gives it away: an odd raised hump of water in the distance, plain brown bank.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-redrock.jpg | Aethermoor itself, 1280x544: mesa with balancing rocks and cactus. Spot 'Red rock garden' | 5. Good colour. Gives it away: flat stone discs on the ground, pillar rocks without detail, heavy stipple.
- /tmp/claude-0/s/342291951561/scratchpad/places/a2-surf.jpg | Aethermoor itself, 1280x544: beach. Spot 'Tide stones' | 3. Empty sand with no sea in frame. Not usable from this pose.
- /tmp/claude-0/s/342291951561/scratchpad/places/tower-air.jpg | Aethermoor with the Tower stood on its hill at 16620,11420, seen from the air, 1280x544 | 6. Proof that it works. Crystals are flat violet, hill is bare around it, no wisteria wood, no shadow under it.
- /tmp/claude-0/s/342291951561/scratchpad/places/tower-far.jpg | The same Tower from about 1.1 km | 6.5. Reads clearly as a landmark for an airship approach; needs woods round it.

## problems
- Tower and Hollow have no given position in Aethermoor. Christopher has to choose; 16620,11420 is my proposal, not something he wrote.
- The placed Tower loses its own shaders: crystals go flat violet, its wisteria forest is missing, and there is no shadow on the ground. From the foot, Aethermoor's trees and bushes stood in front of it because the cleared radius (95 m) was too small.
- At 1280 and 1920 wide the map's detail blending shows as a dot pattern on leaves, cacti and far hills. Drawing larger and shrinking removed most of it on the one view tested, at about 19 s a frame on the busy machine.
- Far tree crowns in Aethermoor are smeared blobs, and far foxgloves are plain pink spikes. This is the most common giveaway in its woods.
- Water shows a raised hump in the distance at Flowering banks and Lily pool, and a hard flat corner at Mossy riffles. Choose angles that avoid it.
- The desert kit scene search landed on steep ground: arches in the front, empty dune behind, one tile still loading (pending 1). Pick another site.
- Creatures in the kits are still models. A moving heron, eagle or fox needs new work.
- Kit scenes repeat about every 19 m wherever the ground suits, so rib arches or thorn trees can be seen more than once in a wide view.
- A shader warning ('_udepthMap mismatching precision') appears in the capped Aethermoor copies. The map reported no faults and I saw no visible damage, but I did not trace the cause.
- The full Tower page is heavy: 8-15.5M triangles, 5-27 s a frame here with other jobs running.

## not checked
- Any moving clip: every judgement is from single stills. Flicker of the dot pattern and popping of detail during a camera move are unknown and matter a lot.
- Rebuilding the Tower inside Aethermoor with its own shaders (makeThrone with Aethermoor's THREE).
- Placing Honeysuckle Hollow on Aethermoor ground: not tried.
- Bringing the Tower's wisteria forest along with it, and clearing a wider circle.
- Placing single honeysuckle trees with A.use('treeSlots').addPlaced({x,z,height,radius,seed,type:3}): read in the code, not run.
- Cast shadows inside Aethermoor.
- Other times of day on the Aethermoor close-ups; all of mine are the default daylight.
- Drawing larger and shrinking on any view except the honeysuckle wood.
- The river bend and Dawnroost (run timed out), High falls, the hanging garden, 'Among the roots' fully loaded, Northwood from above, and the eleven altars.
- 15 or so of the 27 kit scenes, and all kits in the lake, snow, shore and mesa.
- Tower halls r1 to r7.
- Frame cost on a quiet machine, and CPU time as opposed to wall time.
- Whether the kit creatures' shader motion looks right when time is stepped frame by frame.