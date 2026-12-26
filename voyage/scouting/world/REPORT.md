# world

Aethermoor works as a film set. A patched scratch copy (original untouched) gives full control of camera, roll, lens, clock, sun, haze, mist and clouds. Frame N comes out the same however you reach it: at most 2/255 difference after jumping away and back.

The stock page on this machine loses the whole sea (a shader link error, repaired), caps triangles, stipples its trees and greys out beyond 2-3 km.

My copy draws up to about 98k real trees, averages 5-9 shifted sub-pictures and relights by depth, with real terrain, cloud, tree and ship shadows.

Cost at 1920x816, 5 sub-pictures: about 4-6 s wall for high, town-at-distance and cloud views, 6-10 s for woods and fields, 18-20 s for a forest floor, falls or dense pines (software drawing, other jobs running). A 3-minute film at 30 fps is roughly 10-15 hours for one worker by arithmetic.

Detail keeps up in flight, even in an 8 s dive from 4,000 m: no pops.

A 30 m test ship with ordinary materials sits correctly in light, haze and shadow.

Best frames: red canyon, golden clouds, flowering wood, storybook forest floor, dawn fen, castle on the inner sea. Weakest: dense pines from above, bare snow, night.

## facts
- World units are metres. x 0-46080 west to east, z 0-30720 north to south, y up, sea = 0. Yaw 0 looks north (-z), +90 degrees looks west. Forward = (-sin yaw cos p, sin p, -cos yaw cos p). three.js r160.  [Read in extracted engine source /tmp/claude-0/s/342291951561/scratchpad/world/src/07.js (navigation from line 2281) and used for every picture.]
- The engine has a built-in camera take-over, AETHER.tape.pose={eye:Vector3,aim:null,yaw,pitch,range:Infinity,airborne:true}. Roll and field of view need two small patches (A.control.roll, A.control.fov), because its own lens is about 61 degrees vertical in that mode.  [src/07.js:2564; patches in world/patch.py; film.js 'put'.]
- Interface hides with AETHER.ui.hideToggle() plus display:none on every body child except #aether. All 20 keepers have no interface.  [world/film.js; the k-*.jpg pictures.]
- BROKEN IN STOCK PAGE ON THIS MACHINE: the sea and river shader does not link on Mesa (uniform depthMap has mismatching precision), so all water is invisible. Repair: declare 'uniform highp sampler2D depthMap;' separately.  [high0.jpg shows the sea missing; high1.jpg and later show it. Fix in patch.py. No link errors after it.]
- Determinism: rAF and performance.now are replaced by my own clock. Frame 11 reached by flying, versus after jumping far away and back: max difference 2 of 255, mean 0.0011, no pixel over 8. PASS.  [Job 04, golden, 960x408, 3 sub-pictures.]
- Finished loading = AETHER.pending is 0 and liveTiles/pending/budget.demand unchanged for 3 steps (FILM.settle). Takes 5-20 steps, 0.3-2.8 s. Streaming is normally rationed to about 4.5 ms per frame by performance.now; with a frozen clock everything loads in one go.  [src/07.js:2014 streamer; job outputs in world/out/.]
- Airship-speed flight (25 m/s, 0.83 m per frame, 12 frames, about 150 m above the leafy wood): neighbour difference constant (mean 9.02-9.05, worst 16 px tiles 28-34). No pops. One engine step per frame is enough.  [Job 04; move-first.jpg, move-last.jpg, move-cold.jpg.]
- Fast dive, 8 s from 4000 m to 95 m above ground, one step per frame: at four checked moments the flown picture and the fully settled one are identical (0.0) or nearly (worst 16 px tile 3.6 of 255, with 14 tiles still pending). Detail keeps up.  [out/20-dive.out; dv-0.45/0.6/0.75/0.9-fly.jpg and -set.jpg; sheet-dive.jpg.]
- The free camera has no ground collision. My dive path went through a hill at 0.75 and showed the underside of the wood. A path must keep y >= max(A.groundY,A.waterY)+clearance along its whole length.  [dv-0.75-fly.jpg.]
- Cost at 1920x816 with 9 sub-pictures: 10 km high 6.8 s wall / 11.5 s CPU (0.35 M triangles); airship 500 m over pines 35 s / 51 s (5.0 M, 97.8k trees); forest floor 50 s / 82 s (6.3 M); shore at 4 m 40 s / 68 s (4.1 M). Load average about 6, another agent's job always running.  [Job 05.]
- Cost per sub-picture at 1920x816 once warm: castle 0.75 s, peaks 0.5 s, coast 0.5-0.9 s, cloud views 0.6-1.3 s, golden fields 1.1-1.2 s, canyon 1.6 s, flowering wood 2.0 s, falls 3.4-3.9 s, forest floor 3.7-3.9 s, dense pines at treeMul 1.6 3.7-4.0 s. Multiply by the number of sub-pictures. The first sub-picture after a jump costs 2-9 s more (shader compile and upload).  [out/11-day.out, 12-goldA.out, 13-goldB.out, 15, 16, 17, 21, 22.]
- Whole-shot cost including settling and jpeg, 5 sub-pictures: castle 6.3 s wall / 12.9 s CPU; canyon 14.6 / 29.4; falls 23.7 / 44.7; forest floor 23.9 / 42.8; golden clouds (7 sub-pictures) 12.3 / 21.9; dense pines (4) 21.3 / 35.5.  [Same out files; another job running throughout.]
- Sub-pictures: rms error against the 9-sample result is 13.2 (n=1), 9.0 (2), 6.3 (3), 3.7 (5). Share of pixels off by more than 24 of 255: 9.8%, 4.3%, 1.5%, 0.1%. So 5 is the sensible film setting; 1 shows a visible dot pattern in clouds and tree fades. (The n=18 reference repeats the same 9 offsets, so its near-match with 9 proves nothing.)  [n-1.jpg to n-18.jpg, out/19-samples.out, 960x408.]
- Why shifted sub-pictures and not MSAA or dpr 2: the game fades trees and clouds with a screen-fixed dot pattern (interleaved gradient noise of gl_FragCoord). Whole-pixel shifts of the view, undone afterwards, turn the dots into true transparency and give edge smoothing and motion blur too. Hardware MSAA here is limited to 4 and does not remove the dots.  [leaf0.jpg (stock dots) versus k-leafgold.jpg; film.js F.film.]
- Stock limits lifted in the copy: triangle cap 1.975 M and 272 draw calls to 30 M / 4000; tree focus 829 px to 8000 (above about 460 m the stock pine forest shows no trees at all, only paint); tree capacity x12; fog density 1/(1190+height*(3.1+5*sky)), which is grey by 2-3 km, replaced by depth-based haze.  [src/07.js budget (3077) and frameStep (3258-3350); pine0.jpg; patch.py.]
- Sea edge found and fixed: beyond about 8.8 km the water shader took a shortcut (src/10.js:1344 'if(outer>.999)') that dropped the sky reflection and left a hard navy band with a curved edge. After the patch the sea melts into the horizon haze. k-cloudsea, k-goldclouds, k-continent, k-pineday, k-peaks, k-misthollow and k-fieldsgold were made before this fix and still show the band.  [k-coastday.jpg redrawn after the fix; patch.py.]
- Sun, colour, haze, mist, cloud cover, night and stars can all be set per shot (look.js moods: day, cumulus, golden, dawn, cloudsea, goldclouds, night). The game bakes its sun colour into about 30 shaders; only the direction (sunDir) is shared, so the colour change happens in the finishing pass using depth.  [look.js; k-*.jpg; m9-*.jpg.]
- Golden hour and dawn mist look right. Night is only day-for-night: readable and moody, but the grass stays green and there are no lit windows. The valley mist draws radial streaks on far open sea.  [m9-keepn.jpg, m9-wickn.jpg, k-pinedawn.jpg.]
- Stock shadows: no three.js shadow maps. Terrain self-shadow is sampled at 130/377/937 m, blurry tree dabs in maps of 128 m and 512 m, a finer 48 m map only below 41 m altitude, contact shadows within 34 m. My finishing pass adds: terrain shadows marched over the height map, drifting cloud shadows, tree/roof shadows traced in the picture up to about 4.2 km, and a ship shadow map.  [src/07.js:4208 castShade, 4307 photography, 4616 shade; k-mesa.jpg, k-peaks.jpg, k-shipshadow.jpg.]
- Outside 3D objects: ordinary MeshStandardMaterial meshes added straight to AETHER.scene match. The scene has a DirectionalLight 0xffdea1 x2.18 along sunDir and a HemisphereLight 0xfff5ea/0xb19688 x1.57. Depth writes normally, so haze, grade and shadows apply to them like the land. No tone mapping in the renderer. Do not set material.userData.water; objects without userData.aetherPart are ignored by the triangle budget.  [ship.js; k-shipclose.jpg, k-goldclouds.jpg, k-cloudsea.jpg (ship standing in cloud).]
- Ship shadow on land works: the shadow lies on the grass at the bottom of k-shipshadow.jpg. The shadow map covers +-32 m around the ship; a bigger airship needs a larger orthographic box in ship.js. Meshes must have layer 5 enabled to cast.  [k-shipshadow.jpg, dbg-ship.png, dbg-shadow.jpg.]
- Harmless one-frame fault when jumping next to the fen: mesh 'Fen pools - spill levels' is visible with empty geometry on the first frame. Gone on the next step, so always settle after a jump.  [out/18-fault.out.]
- Waterfalls by size (AETHER.use('water').drops): 41660,19760 33 m high 60 m wide; 10600,22676 27 m x 40; 10721,23309 24 x 49; 15072,23965 23.7 x 49; 36603,25243 21 x 58; 41701,19976 20 x 59; 15351,19767 18 x 102; 8476,833 18 x 86; 10520,400 18 x 101; 16485,19697 16 x 99.  [out/07-shipday.out.]
- Places: Wickhollow 13480,18380 (ground 102 m); Dawnroost 13250,10980; Hearthstone Keep 23400,12400 on the inner sea; Misthollow 35000,7350 (ground 2324 m); fen heart 18000,23850; Eldergrove's edge 13900,6550; Thornwood 15300,21600; Bogmire 17520,25120. Highest peak 28620,5180 (2720 m).  [src/14.js, src/18.js; groundY values in out/21-towns.out.]
- Page loads in 11-15 s. No repository file changed (git status empty in the three repos checked); all my processes are stopped.  [Job outputs; git status run at the end on Thariea-system-maps, lantern-engine, Hollow-Creek-.]

## how to
All in /tmp/claude-0/s/342291951561/scratchpad/world (scratch, copy it somewhere durable before building). Paths inside film.js are absolute to that folder. `python3 patch.py` rebuilds aether-film.html (48 MB) from the original.

Run:  ../bin/slot.sh timeout 150 node my.js

```js
const {start}=require('/tmp/claude-0/s/342291951561/scratchpad/world/film.js'), look=require('/tmp/claude-0/s/342291951561/scratchpad/world/look.js');
(async()=>{ let f; try{
 f=await start({W:1920,H:816,film:{treeMul:1.2},code:look(look.moods.golden).code});   // one mood per page load, 11-15 s
 await f.p.evaluate(require('/tmp/claude-0/s/342291951561/scratchpad/world/ship.js')); // optional stand-in ship -> FILM.ship
 await f.p.evaluate(()=>FILM.ship.place(39250,640,22420,.5,0,.08));                    // x,y,z,yaw,pitch,roll (y absolute)
 await f.shot({x:39465,z:22860,h:500,pitch:-.2,yaw:.5,fov:40},'canyon.jpg',{n:5});     // still
}finally{ if(f) await f.close() } })();
```

CAMERA pose s = {x, z, h (above ground or water) OR y (absolute), look:[x, y|null=ground, z] OR yaw+pitch in radians, roll, fov (vertical degrees), t (seconds, default 20)}.
SHOT options {n: sub-pictures 1-9, max: settle steps, q: jpeg quality 0-1 (1 = png)}. Returns {times, tris, pending, faults, q}.

IN PAGE (window.FILM = F, window.AETHER = A, window.THREE):
- F.seat(s) -> {x,y,z,yaw,pitch,roll,fov}
- F.settle(q,t,max=60): after every cut
- F.step(q,t,dt): one engine step
- F.film(q,q2,t,shutterSeconds,n): draws n sub-pictures from q at t to q2 at t+shutter; F.url(quality) gives the picture as a data URL

FLIGHT loop (settle once, then one step per frame):
```js
F.settle(F.seat(P(0)),t0);
for(let i=1;i<=N;i++){ const t=t0+i/30, q=F.seat(P(i)), q2=F.seat(P(i+.5));   // half-frame shutter
  F.step(q,t,1/30); F.film(q,q2,t,1/60,5); save(F.url(.95)) }
```
Keep y >= Math.max(A.groundY(x,z),A.waterY(x,z))+clearance; nothing stops the camera entering a hill.

TIME: water, wind and clouds follow t only. Same t and pose = same picture.
MOVING THE SHIP: set FILM.ship.move=t=>FILM.ship.place(...); it is called before every sub-picture (read, not exercised in motion). For other models: meshes with MeshStandardMaterial, A.scene.add(group), group.traverse(o=>o.isMesh&&o.layers.enable(5)) to cast a shadow; the shadow box is +-32 m around FILM.ship.g.position (enlarge the OrthographicCamera in ship.js for a bigger ship).
LOOK: look({az,el,mood}).code. az/el are sun degrees (game's own = 300/48, golden 285/13, dawn 80/7). mood keys: sunC, shadeC, gain, contrast, sat, calm (tames acid greens), hazeB (1/metres), hazeCool, hazeWarm, mistB, mistH, mistY, clouds (shadow amount), slab:{y0,y1,size,c0,c1,edge,dens,sun,amb} for a real cloud layer, stars. Ready moods: day, cumulus, golden, dawn, cloudsea, goldclouds, night.
QUALITY/COST KNOBS (film:{}): treeMul (1 = game distance, 1.2-1.6 more trees), treeTris (cap on tree triangles), treeCap, treeRoom, cap, slots, msaa, far.
GOOD POSES: castle {x:23760,z:12900,h:95,look:[23360,190,12380],fov:36}; flowering wood {x:14480,z:10020,h:95,look:[14180,300,9300],fov:40}; fen dawn {x:19700,z:26500,h:150,look:[18200,5,24300],fov:44}; golden clouds {x:20500,z:33500,y:4200,look:[22500,600,17000],fov:42}; cloud sea {x:26000,z:15500,y:1750,look:[31500,1600,6500],fov:42}; continent {x:21500,z:40500,y:11500,look:[23300,0,17500],fov:38}; falls {x:10630,z:22811,h:62,pitch:-.12,yaw:.20,fov:46}; forest floor {x:14420,z:9940,h:1.7,pitch:-.02,yaw:.18,fov:46}; coast {x:3500,z:22600,h:300,look:[5200,60,19000],fov:40}; fields {x:11600,z:20700,h:240,look:[9700,150,19700],fov:40}.

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/world/k-mesa.jpg | Striped red canyon at golden light, ship in the gorge, snow peaks behind. 1920x816. | 9. The most cinematic frame: scale, long shadows, dust haze in the gap. The valley floor is a little flat and smeared.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-goldclouds.jpg | Above golden clouds over the fens and inner sea, ship below. 1920x816. | 8.5. Reads as real flight. Clouds are slightly woolly with faint vertical streaks close up; the horizon has a hard line and the picture predates the far-sea fix.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-leafgold.jpg | Flowering leafy wood, fields and a mesa-shaped mountain at golden light. 1920x816. | 8.5. Lush painted-storybook look, real trees far out. A few half-faded pines float along the ridge line.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-forestfloor.jpg | Eye level in the leafy forest: mushrooms, foxgloves, climbing berries, light shafts. 1920x816. | 8.5. Richest close-up in the world. Clearly stylised, not realistic; foxgloves are flat cut-outs up close.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-fendawn.jpg | Fen channels at dawn with ground mist and pink clouds. 1920x816. | 8.5. Soft and believable; the best answer to 'as realistic as possible'. Some rocks are plain blocks.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-keep.jpg | Hearthstone Keep on the inner sea at golden light, ship over the far hill. 1920x816. | 8. Postcard composition with glowing water. The castle is simple geometry with flat blue roofs and will not survive a close-up.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-cloudsea.jpg | Snow range standing in a sea of dawn cloud, ship half inside it. 1920x816. | 8. Strong reveal shot. Faint dot texture on distant cloud; upper right sky close to white.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-coastgold.jpg | Turquoise bay, green hills, snow range behind. 1920x816, redrawn after the sea fix. | 8. (Judged on the version before the redraw; the redraw itself was not opened.) Clean and inviting. Hills are smooth with no visible trees at that distance.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-coastday.jpg | Sandy islets on turquoise shoals, day, after the sea fix. 1920x816. | 7.5. The sea now melts into the horizon. A thin diagonal line shows on the far sea at upper left, and close water shows a woven wave pattern.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-fieldsgold.jpg | Patchwork of golden fields with long tree shadows. 1920x816. | 7.5. Good low-sun light; many trees are half faded in the middle distance and the field grid looks drawn.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-shipclose.jpg | The 30 m stand-in ship close, over pines and fields, golden light. 1920x816. | 7.5 for how it sits in the world: light, haze and sky all match. The hull's shaded side goes nearly black; the real airship will need a little fill light.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-falls.jpg | 27 m waterfall in a pine gorge, day. 1920x816. | 7. The falling water is lovely; the pool in front is a tiled white net pattern that looks like a game. Frame tighter on the falls.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-wickhollow.jpg | Wickhollow's red roofs in flowering trees by the river, golden light. 1920x816. | 7. Warm and charming. The town is only about five houses, trees hide it, and see-through pines line the ridges.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-continent.jpg | The whole continent from 11.5 km under white clouds. 1920x816. | 7. Clear and pretty opening map shot. Clouds are too evenly white, the sea is flat navy and it predates the sea fix.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-shipshadow.jpg | Ship over the Dawnroost meadow with its shadow on the grass at the bottom edge. 1920x816. | 6.5. Proof of the shadow. Flat midday light, looks like a game.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-misthollow.jpg | Misthollow castle and frozen pool on the high snow, ship above. 1920x816. | 6.5. Good colours and sea far below, but the snow shows jagged polygon shadows and scattered brown blocks.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-peaks.jpg | Snow peaks at golden light from 3000 m. 1920x816. | 6. Light is right, shapes are low-detail cones. Better seen from far away, as in the cloud-sea frame.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-pinedawn.jpg | Pine country and coast at dawn. 1920x816. | 5.5. Dark forest, and the mist makes radial streaks on the far sea. Broken there.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-pineday.jpg | Dense pine forest from 300 m, day. 1920x816. | 5. Real trees, but a uniform dark blue-green carpet. Pines work better low, or as a dark edge beside fields.
- /tmp/claude-0/s/342291951561/scratchpad/world/k-seagold.jpg | Misnamed: a second canyon view facing the sun, not a sea view. 1920x816. | 7.5. Dramatic wall and sun, canyon floor blurry.
- /tmp/claude-0/s/342291951561/scratchpad/world/sheet-m9.jpg | Contact sheet of moods at 960x408, including two night views (m9-keepn, m9-wickn); its cloud frames use older settings. | Night 5: day-for-night only, no lit windows. Use as a mood test, not as keepers.

## problems
- Drawing is all in software (no graphics card here), so cost follows triangles more than pixels. Forest-floor, waterfall and dense-pine shots are 3-5 times dearer than high or town shots; plan their length accordingly.
- The look is one choice per page load. Changing the mood within a shot (day turning to dusk) needs the mood values turned into live uniforms; not built.
- Several keepers predate the far-sea fix (k-cloudsea, k-goldclouds, k-continent, k-pineday, k-peaks, k-misthollow, k-fieldsgold) and should be redrawn with the current copy.
- Half-transparent pines along ridge lines (k-wickhollow, k-leafgold, k-shipclose): trees fading by distance show against the sky. Not fixed.
- Shallow water close to the camera shows a tiled net pattern (k-falls, k-coastday). Avoid framing it large, or tone it down in the water shader.
- Snow country is low detail: cone-shaped peaks, jagged shadow edges, brown stray blocks. Keep it distant or in cloud.
- Valley mist streaks on far open sea; use the dawn mood inland or set mistB:0 near the coast.
- Buildings are simple geometry (Hearthstone Keep, Wickhollow). Fine from 100 m and up, weak in close-up.
- Day shade on pines is dark blue; raise shadeC or use golden light there.
- Shadows traced in the picture disappear when the caster leaves the frame. A 32-pixel margin at top and bottom of the drawing hides most of it, not all.
- The stand-in ship's shaded side goes almost black at golden light; a real ship needs a soft fill light or lighter shade colours.
- The patched copy and tools live in temporary scratch storage and will vanish unless the coordinator copies them.

## not checked
- The second age: AETHER.changeEpoch / localStorage aethermoor.epoch = 'altars' was read, never opened.
- AETHER_PARTS.push(fn): read that it calls fn(THREE,A) at once after start; my ship was added directly to AETHER.scene instead.
- A moving ship: FILM.ship.move exists and is called per sub-picture, but every ship picture is a still.
- Christopher's real airship, witches or scribble guy in this scene; only a stand-in ship was placed.
- A moving sequence with the cloud layer and 5 sub-pictures; cloud flicker in motion is untested. The dive test used 1 sub-picture, compared at four moments.
- Whether two pages side by side at 1920x816 fit in memory, and their combined speed; the film-length estimate is arithmetic from single pictures taken while other jobs ran.
- The redrawn k-coastgold.jpg was written but not opened after the sea fix.
- Whether the same water shader fault exists in the other Thariea lands.
- How the original page looks on a phone or a real graphics card.
- The status of /home/user/chriskizer91-ops at the end (I wrote nothing there).