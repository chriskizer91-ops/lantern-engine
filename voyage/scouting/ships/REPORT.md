# ships

Use the Brig "Tradewind" from Skies of Aethermoor: 25 m, about 100,000 triangles, built from Christopher's own pictures. She is big enough for two witches plus pilot Noi, and reads well both from afar and on deck. She already flies inside the Aethermoor page: placed, posed, filmed from her own measure, shading herself and dropping a (faint) shadow on the land.

Ten airship models exist: Skies' six plus two fitted-out versions in Coven, Noi's skiff (Io & Kore), and the Magpie. The Magpie is ink-and-toon, so it does not suit a realistic film.

Portable two ways, both tested on three.js r160:
- A script that builds the live ship with whatever three.js the page has.
- A plain GLB file, made in 1.4 s without a browser.

Three things need care:
- **Rails:** 0.62 m in the game, thigh-high on a person. I raise them to 1.0 m and drop the guns by setting, with no remodelling.
- **Wood:** the ship's own pictures are tiny (deck 144x39). I swapped in Christopher's 1254-pixel boardwalk planks.
- **Pilot:** Noi has eleven moves, none for steering, and his neck looks like a block from behind. Film him from the front or far back.

Sails, pennants, rudder, wheel, crystals and roll/pitch are set directly for any moment t. No repository was changed.

## facts
- Skies of Aethermoor fleet (Christopher's), length m / full triangles / beam / rail height / guns: skiff Zephyr 8 / 98,654 / 2.66 / .45 / 3; cutter Gale 15 / 100,756 / 3.80 / .55 / 8; brig Tradewind 25 (26.7 overall) / 102,242 / 5.86 / .62 (quarterdeck .42) / 15; frigate Tempest 40 / 104,414 / 9.2 / .68 / 24; galleon Doldrums 60 / 100,510 / 12.7 / .85 / 35; man-o'-war Thunderhead 90 (95.8) / 100,730 / 14.06 / .95 / 54. About 16-17 draw calls each. three.js r186. Middle and far versions exist (brig 22,900 / 3,500 per docs).  [Measured in ships/first.log and node ships/work/t.mjs; source /home/user/chriskizer91-ops/airship-game-in-aethermoor-/src/ship/{build,hull,parts,kit,materials}.js, src/ships/*.js, docs/ships.md]
- Coven holds the same ship code plus two fitted-out versions, skiff2 (102,688 triangles, bowsprit, 9.96 m overall) and cutter2 (109,196, 17.8 m overall), and frozen r128 copies for moored ships with no movement.  [/home/user/chriskizer91-ops/coven-of-the-moon-faire/game/flight/src/ships/{skiff2,cutter2}.js; game/flight/moored/*.js + moored-ship.js]
- Noi's ship (Io & Kore) is Coven's skiff reduced to 29,718 triangles, 8.54 m, patched hull paint, 4 lanterns, gangplank, spot(x,y,z), charge(0..10). Sails do not ripple; rudder and wheel are fixed. three ^0.187.  [/home/user/chriskizer91-ops/io-and-kore-lighting-the-alters-/game/src/airship/; ships/last.log (noi size 5.85 x 6.36 x 8.54, 29718); pics/hero-noi.jpg]
- The Magpie: 5.1 m hull drawn at x1.7 = 8.67 m, 47,109 triangles including ink copies, witch and raven, 385 meshes, toon material with black outlines, r186. The only original where the wheel turns and crystals rotate; also the only one carrying a crew (witch at helm, raven Inkblot, Nettie).  [ships/last.log; /home/user/chriskizer91-ops/airship-game-in-aethermoor-/reference/the-magpie-over-aethermoor.html function cp(); pics/magpie-hero.jpg]
- Aethermoor-Tidemark has no ship model. 'Magpie' there is only place names and landing spots: wickhollow [14460,18060], bogmire [18860,24620], warmCamp [8200,15300], dawnroost [13650,10850], northCamp [11500,5900], shipyard [20970,5800], frozenCamp [27600,10900] (metres, x,z).  [grep on /home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html (LANDINGS sky, atlas px x10); moored-ship symbols = 0 hits]
- Standing spots on the brig, ship's own metres (x port, y up, z towards the bow): helm [0,1.715,-11.35]; bow [0,.19,7.2 to 7.8] (half-width about 1.4); side rail [+-2.2 to 2.58,-.035,-1]; top of a 1 m rail [2.87,.965,-1]. Crystal lamps at z -4.78 and 3.31, radius about 1.04, leaving 1.8 m each side. Masts at z 6.9 and -9.75. Clear jump-off between z -5 and +2 (fins below at z 2.94..4.87 and -8.55..-6.53).  [hull.deckY/deckHalf and recipe values via ships/work/t.mjs; Noi stood at helm, rail and bow in pics/tm-helm.jpg, g-rail.jpg, tm-bow.jpg]
- Scale: Noi's top bone is 1.73 m above the quarterdeck, so he stands for a 1.7 m person. As built the brig's rail is .62 m (quarterdeck .42): too low. At 1.0 m it looks right on the brig. On the 8 m skiff a 1 m rail looks like a cage and the yard is at 1.85 m, head height.  [ships/second.log bone heights; pics/deck-brig-as-is.jpg vs deck-brig-film.jpg; pics/bare-r160-glb-skiff2.jpg]
- What moves in the Skies ships: bob and sway, rudder group (rotation.y), sails and pennants by a vertex-shader patch (attribute billow, uniform art.M.canvas.userData.time), glow and ember points, crystal and lamp flicker. The ship's wheel is merged into the hull and does not turn; crystals do not rotate; the original clock starts at a random time, so frames are not repeatable.  [airship-game src/ship/build.js and materials.js (read). In my kit the wheel is its own part and pose({t}) has no hidden clock; the same frame drawn twice was byte-identical (cmp on g-low and g-low2)]
- Baked paint: hull planks, deck boards, brass band, sail cloth, crystals, furnace windows, lanterns (crossed cards), rudder, fins, cabin windows, hatch grating. Real geometry: bands, rivets, rails, masts, yards, sails, ropes, wheel, stairs, capstan, barrels, crates.  [src/ship/materials.js, tools/ship-art.mjs, assets/ships/*.webp; seen in pics/deck-brig-as-is.jpg]
- The ship's own pictures are very small: deck 144x39, planks 254x44, plates 176x37, brass band 268x33. Coven's pack has 1254x1254 boardwalk and wall planks and tent canvas that replace them well.  [image sizes of airship-game assets/ships/*.webp; coven-of-the-moon-faire/game/texture-packs/made-web/shared_boardwalk_planks.webp, shared_planks_wall.webp; before/after pics/deck-brig-as-is.jpg and deck-brig-film.jpg]
- Pilot: Noi, the Grey Hat, 21,295 triangles, skinned, no visible face. Moves: idle, greet_bow, wave, beckon, nod, point, laugh, fidget_look, fidget_shift, talk, walk. makeNoi() is inside my kit. No steering move, no hands-on-wheel pose, no flying pose.  [io-and-kore game/src/airship/noi.js; ships/film5.log lists the moves returned by the page]
- Portability proven as plain data: brig-film.glb (5.2 MB, 90,740 triangles, 15 meshes, 11 materials) loads in a bare three r160 page with rudder and wheel as separate parts, 16 draw calls, no errors. Making it takes 1.4 s of processor time, no browser.  [ships/bare.log; pics/bare-r160-glb-brig.jpg; ships/work/export-ship.mjs]
- Portability proven as a live script: airship-kit.js (2.8 MB with Noi and fine wood inside) runs on Tidemark's own r160 three.js, both on the untouched page and on the world worker's film copy of it. No page faults reported.  [ships/tide.log (rev 160, faults []), film5.log, film6.log; pics/tide-brig-a.jpg, tm-high.jpg]
- What breaks when porting: (1) GLB loses sail ripple and pennant wave until the shader patch is re-applied to attribute _billow; (2) glow, embers and lamps are only marker points in the GLB; (3) brass goes black without something to reflect, so the ship needs her own small sky picture; (4) r160 has no scene.environmentIntensity, use envMapIntensity per material; (5) Tidemark stops with 'Cannot read properties of undefined (reading water)' on any mesh with a list of materials (Noi), fixed by giving the list a userData; (6) Tidemark's near plane is 1.8% of height, so a close ship is cut away unless near is set last.  [ships/film1.log first run (error text) and tm/aether-film.html:4447; ship-in-film.js; ship-in-tidemark.js]
- The ship's shadow on the land works with the world worker's finishing pass, but only with its newest look.js: the older one used cameraPosition, which is zero in a full-screen pass. It is faint in the 'day' look.  [pics/g-low.jpg, h-ground.jpg (no shadow, old look) vs pics/tm-shadow.jpg (curved shadow round the small tree, lower centre)]
- Cost at 1920x816 with 4 sub-pictures per frame: about 4-5 s per sub-picture over dense forest (6.5 million triangles), about 1 s over snow (0.6 million). The first sub-picture of a session takes 3-11 s more. Opening takes about 11 s, the ship under 1 s. Wall time, with one other drawing job usually running.  [ships/film5.log, film6.log 'times']
- No repository changed, and no program of mine is left running.  [git status --porcelain gives 0 lines in all seven repositories; no scratchpad/ships processes left]

## how to
All in S=/tmp/claude-0/s/342291951561/scratchpad/ships

1) SHIP IN AETHERMOOR, FILM QUALITY (what made the tm-*.jpg pictures)
cd $S; ../bin/slot.sh timeout 170 node filmrun.js 1920 816 4 golden gold.json     # W H sub-pictures look(day|golden|dawn) shots; writes pics/<name>.jpg
A shot in the json: {"name":"tm-high","x":13900,"z":18300,"alt":330,"yaw":1.2,"roll":0.05,"rudder":0.2,"wheel":0,"climb":0,"furnace":1,"cam":[-24,9,26],"aim":[0,1,0],"fov":40,"near":4,"noi":[x,y,z,turn],"move":"wave","into":12}
cam and aim are in the ship's own metres (x port, y up, z bow; 0 = deck amidships). alt = metres above ground or water. near: 4 outside, .3 on deck. "into" = tenths of a second into the move.
tm/ is my copy of the world worker's aether-film.html, film.js and look.js. Refresh it from ../world when they change (point film.js at ships/tm/).

By hand in that page:
await p.evaluate(()=>{window.__AIRSHIP_T=THREE});
await p.addScriptTag({path:S+'/work/airship-kit.js'}); await p.addScriptTag({path:S+'/work/ship-in-film.js'});
await p.evaluate(()=>SHIPF.load('brig',{rail:1,wood:true,pilot:true}));   // set window.SHIP_ENV=.7 first for golden light (1.3 default suits day)
SHIPF.seat = t => ({x,y,z,yaw,roll,pitch,rudder,wheel,furnace,bob});   // any function of film time: this is the flight path
const q = SHIPF.cam(t,[camx,camy,camz],[aimx,aimy,aimz],fov);  await f.shot(q,'out.jpg',{n:4});
SHIPF.noi.root.position.set(..); SHIPF.noi.root.rotation.y=..; SHIPF.noi.play('point'); SHIPF.noi.update(dt)
Add anyone else to the deck: SHIPF.s.body.add(object3D). They then ride her roll and bob. If a mesh has a list of materials: mesh.material.userData ??= {}

2) SHIP IN THE UNTOUCHED Aethermoor-Tidemark.html (node tide.js 1280 544)
addInitScript: (window.AETHER_PARTS=window.AETHER_PARTS||[]).push((T,A)=>{window.__AIRSHIP_T=T});  then load airship-kit.js and ship-in-tidemark.js, then:
const AIR=await SHIP_IN_TIDEMARK('brig',{guns:false});   // or recipe: a changed FLEET entry
AETHER.view(13650,18900,150,-.16,.12); AIR.at(x,z,alt,yaw); AIR.pose({t,roll,pitch,rudder,wheel,furnace,wind}); AIR.cam={p:[x,y,z],q:[x,y,z],fov,near:.3}

3) ANY OTHER three.js PAGE (r160 and r186 tested)
window.__AIRSHIP_T=THREE; load airship-kit.js;
const s=await AIRSHIP.make(renderer,'brig',{level:'full'|'middle'|'far',guns:false,recipe:null}); scene.add(s.root);
s.pose({t,bob:1,roll,pitch,rudder,wheel,furnace:1,wind:1,pxHeight:canvas.height,fov});
Parts: s.root .body .wheel .rudderTurn .lamps .glows .sparks .hull.deckY(z) .hull.deckHalf(z). await AIRSHIP.finerWood(s.art) for sharp planks. AIRSHIP.makeNoi() for the pilot.
Ids: skiff cutter brig frigate galleon manowar skiff2 cutter2.
Film rails: const R=AIRSHIP.FLEET.find(r=>r.id==='brig'); recipe:{...R,rail:{...R.rail,h:1,quarterH:.95},ports:null,bowGuns:[],sternGuns:[],swivels:[]}
Give materials an envMap or the brass goes black (sky builder in ship-in-film.js).

4) PLAIN FILE
cd $S/work; node export-ship.mjs brig ../out/brig-film.glb film full      # 'film' = 1 m rails, no guns; full|middle|far
Ready: $S/out/brig-film.glb, brig-film-middle.glb (18,234 triangles), skiff2-film.glb. Named parts: rudder, wheel, glow_N, stand_helm, stand_bow, stand_rail_port, stand_rail_starboard, stand_railtop_port. Ripple weight per corner: _BILLOW (GLTFLoader gives _billow).

Rebuild the kit: cd $S/work && node build-kit.mjs (sources in kitsrc/).

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tm-high.jpg | Brig 330 m above the Wickhollow country in golden light, table mountains behind, long tree shadows, 1920x816 | 8/10. A real film frame and the proof that the idea works. The ship is a little cleaner and more saturated than the land; the foreground pond edge is blurry.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tm-bow.jpg | Looking back over the brass ram at Noi standing in the bow, whole deck, sails, waterfall cliffs and snow mountains behind, day light, 1920x816 | 8/10. Best deck picture and the winner's close-up. Rails right for a person, wood sharp. Weak: stretched paint on the bow collar, grey checker marks showing through at the top sail edge, Noi's face is a black hole (intended, but reads flat).
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tm-peaks.jpg | Brig from below over the snow peaks, sunset clouds, 1920x816 | 8/10 for ship and sky. The snow ground is smooth and lumpy like clay, and far peaks are visibly faceted: keep the camera on the ship.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tm-helm.jpg | Over Noi's shoulder at the wheel, crystals, red mesas on the horizon, 1920x816 | 6.5/10. Lovely composition, but orange is overcooked (reflection too strong in golden light), Noi's hands are not on the wheel and his neck is a plain brown block.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/f-helm.jpg | Same view with the older look and softer reflections (.7) | 7/10. Better colour balance on the ship than tm-helm; use this reflection strength for golden light.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/g-rail.jpg | Noi at the port rail pointing out over forest and lakes: the jump-off spot, 1280x544 | 7.5/10 as staging. Scale and depth are convincing, and it shows the witch's jump shot is there.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tm-shadow.jpg | Brig 40 m over a flower meadow with her shadow on the grass, lower centre, 1920x816 | 5/10. A technical proof only: the shadow is there but faint, the light flat, the ship small.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/tide-brig-a.jpg | Brig in the untouched Aethermoor page, buttons still showing, 1280x544 | 4/10. Proof that no page changes are needed; plain light, speckled fading trees. The film copy of the page is clearly needed.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/deck-brig-as-is.jpg | Brig's quarterdeck as in the game, Noi at the wheel, 1920x816 | 5/10. Soft smeared deck boards, rail only thigh-high.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/deck-brig-film.jpg | Same view with 1 m rails and the finer planks | 6.5/10. Much crisper; the mast's wood grain is stretched and the game hangar's low-poly peaks spoil the background.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/deck-brig-film-forward.jpg | Main deck looking forward: crystal furnace, barrels, capstan, rails, 1920x816 | 6.5/10. Rich and readable; crystals are flat painted faces and the hatch has a white picture edge up close.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-brig.jpg | Brig as in the game, bow three-quarter, hangar sunset, 1920x816 | 7/10 as a model: best shape of the fleet for this film. Guns make her a warship; the film version drops them.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-cutter2.jpg | Fitted-out cutter, 15 m, 1920x816 | 7/10. Prettiest small ship and a good second choice; deck tight for three people.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-skiff2.jpg | Fitted-out skiff, 8 m, 1920x816 | 6/10. Charming, but sails at head height and no room for a deck scene.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-frigate.jpg | Frigate, 40 m, 1920x816 | 7/10. Grandest from afar; small deck people get lost, many guns.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-galleon.jpg | Galleon, 60 m, 1920x816 | 6/10. Boxy ends, good only as a distant ship in a fleet.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-manowar.jpg | Man-o'-war, 90 m, dark hull, 1920x816 | 6/10. Menacing silhouette, wrong mood for an exploration.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/hero-noi.jpg | Noi's own patched skiff, 1920x816 | 6/10. The one the story gives him, but simpler: crystal mostly hidden, flat black lanterns, still sails.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/magpie-hero.jpg | The Magpie with her witch and raven, plain background, 1920x816 | 5/10 for this film. Most character of all, but toon ink lines, hull paint stretched at the bow, clearly a different style.
- /tmp/claude-0/s/342291951561/scratchpad/ships/pics/bare-r160-glb-brig.jpg | Brig loaded as a plain GLB in a bare three.js r160 page, 1920x816 | 7/10 as a model, not a frame. Proof that she travels as plain data; mast top cropped, pennants too pink.

## problems
- Stretched paint on the bow collar and mast is visible within about 5 m of the lens. Either repaint those two parts or keep the camera off them.
- The sail picture's edge shows grey checker marks when lit from in front (upper sail edge in tm-bow.jpg). The sail picture needs a clean border or a swap to Coven's tent canvas.
- Noi has no steering pose: hands hang beside the wheel. From behind, his neck is a bare block. He needs a new move and a collar fix, or shots from the front and from afar.
- Noi is moved on by small steps (update(dt)), not set to a moment, so jumping to the middle of a shot does not give the same pose. The ship herself is exact. Repeatability needs him replayed from the start of each shot.
- Brass reflection strength suits one light at a time: .7 for golden, 1.3 for day (window.SHIP_ENV before load). At 1.3 in golden light the deck goes too orange.
- The reflection sky on the ship is made once at load from the sun's place; change the light and the ship must be loaded again.
- The ship's shadow on the land is faint in the 'day' look, and I set it to skip land closer than about 20 m along the light, so a landing or very low pass will lose it. Reduce the two offsets for low flight.
- The world does not shade the ship: she stays sunlit under clouds or behind a mountain.
- Lanterns and crystals glow but do not light the deck in Aethermoor, because I switched the ship's lamps off for daylight. A night scene needs them back on, and they would be paid for by the whole page.
- GLB pennants come out too pink, and the skiff's crystal arms show small gaps at their cups.
- The stand_helm marker in skiff2-film.glb is off the stern; ignore it on that ship.
- Drawing slots were shared by six workers and waits were often 5 to 15 minutes, so wall times are not clean measurements.

## not checked
- Moving footage: only stills were drawn. Sail ripple, pennants, bob, wheel and rudder were set per frame but not watched in motion.
- Io, Kore or any Coven witch on the brig's deck, and any jump or flight pose. Only Noi stood on her.
- The GLB in Blender: bpy is not installed here.
- Night, dusk or fog scenes with the ship, and her lamps lighting the deck inside Aethermoor.
- Landing the brig at the Magpie landing spots, or the ship close to towns, water and trees (collisions are not handled).
- Several ships at once, and how the middle and far versions look in Aethermoor.
- The ship beside Honeysuckle Tower, Honeysuckle Hollow or the dust-mote character.
- Coven's r128 page and Io & Kore's r187 page with the new kit.
- Processor time of the browser itself: only wall times of the pictures were recorded.
- Whether Christopher wants the film's ship to be Noi's skiff, the Magpie or a new name; that is his choice.