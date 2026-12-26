# witches

Yes, both witches can be directed to do things they never do in the games. The newest and finest pair is in altars-of-thariea-/build/home-isle.html: the Coven full-detail models plus Io's 58 cm hat brim and Kore's face veil.

I wrote a small director in my scratch folder. One pose vocabulary drives both witches on a fixed 1/30 s clock. I posed them:
- standing at a rail, and standing on it
- falling backwards
- diving head first and levelling out
- landing on one toe
- crouching at a flower

Five of these poses also work inside the frozen game page. A 4.5 s rail-leap-dive-level move ran for both.

Kore should be the jumper. Her cloth is truly simulated and survived every pose. Io is best at the rail, gliding, crouching and in close-ups. In the leap her knee pokes through her skirt and her hair clumps.

Reading them back as plain posed triangles works: Kore 422,099 vertices and 724,722 triangles, Io 330,890 and 593,846. Skinned parts match a processor check to 0.001 mm, except three skirt parts that only the graphics shader moves. A numpy-only painter redrew both correctly.

Under real sun and shadows they look far better than in the game. Neither uses a broom. The ship, meadow and creature in my pictures are stand-ins.

## facts
- There are three generations of the witches. (a) Eleven Altars' own simple faceted ones; (b) Coven of the Moon Faire's code-built detailed Io ('the Herbal Witch') and Kore ('the Jester'); (c) newest and finest: the Altars of Thariea bridge, which is Coven's full models plus Io's wide brim, Kore's face veil, the glide pose and cheaper cloth.  [(a) /home/user/chriskizer91-ops/io-and-kore-lighting-the-alters-/game/src/chars.js:1-8, wkit.js, witchbake.js. (c) /home/user/chriskizer91-ops/altars-of-thariea-/game/shared/coven_chars.js, kore_face_veil.js, glide_patches.mjs, cloth_patches.mjs, built into /home/user/chriskizer91-ops/altars-of-thariea-/build/home-isle.html]
- Looks. Io: wide wine-red felt hat with two bone horns and a brass pin, round glasses, long wavy brown hair, wine robe with fern-green embroidered trim, black dress slit over rust-orange tights, black boots. Kore: black two-horned jester cap with big black pompoms, sheer wine-gold veil over her face, gold-olive cape, purple lace leggings, black tattered skirt, copper bells, green pendant, black nails.  [keep_io_close.jpg, keep_io_on_rail.jpg, keep_kore_close.jpg, keep_kore_land.jpg (all in /tmp/claude-0/s/342291951561/scratchpad/witches/)]
- Design rule from the owner: never redesign the outfits and never change the witch models. The director only poses them.  [/home/user/chriskizer91-ops/altars-of-thariea-/docs/HANDOFF.md:56]
- The rules about faces differ between games. Eleven Altars: no face is ever shown. Altars of Thariea (newer): Kore's face barely seen through the veil when walking, about 50% when talking, and faces are wanted in talk. The film needs a choice; hats and veil make both possible.  [/home/user/chriskizer91-ops/io-and-kore-lighting-the-alters-/docs/decisions.md:36,65; /home/user/chriskizer91-ops/altars-of-thariea-/docs/decisions.md:250-251,346,391]
- Size at full level: Io 688,014 triangles, Kore 341,106 with the game's 'new' cloth. Drawn and read back: Io 42 meshes, 330,890 vertices, 593,846 triangles (carried props such as book and sickle were not drawn); Kore with 'old' full cloth 51 meshes, 422,099 vertices, 724,722 triangles. Biggest parts: Io hair tresses 127,512, face 94,432, each hand 58,886; Kore hands 117,772, face 86,864.  [Runtime w.tris in the page and stage; /tmp/claude-0/s/342291951561/scratchpad/witches/cap.out]
- Textures are painted pictures inside the code files. Io (io_tex.js, 1.85 MB): body 2048x1408, lace/face/hands/handsR 1024, felt/hatband/faceSide 512, arms 512x1024, horn 256. Kore (jester_tex.js, 1.5 MB): face 1024, body 1024x768, hands 1024, veil 768x1152 plus alpha, fabrics 512. There are no model files such as GLB; the geometry is generated at start in about 1.6 s (Kore) and 2.1 s (Io).  [/tmp/claude-0/s/342291951561/scratchpad/witches/src/io_tex.js and jester_tex.js, sizes read with PIL; make() timings in the stage page]
- Rig: real three.js SkinnedMesh skeletons, one mesh per material. Names: hips, spine1-3, neck, head, clavR/L, uarm, farm, hand, thigh, shin, foot, toe, and fingers idx/mid/rng/pnk/thb 0-2 plus R/L. Kore adds horn and bell chains. Io adds forearm twist bones (ftw), sleeve rings and soft chains for hair, skirt and sleeves.  [/tmp/claude-0/s/342291951561/scratchpad/witches/src/jester_kit.js and io_plus.js]
- Kore's built-in moves: curtain_call, sealed_fate, against_all_odds, gilded_rebuke, hush, gravity, jump, talk, wave, bow, twirl, laugh, dance, look_around, settle, ill_omen, stop, royal_reversal, last_toll, doom, doom_end, taunt_attack, taunt_heal, hit_laugh, hit_dust, caper, prance, juggle, g_rebuke, g_seal, g_curtain. Stances: kneel, squat, sit_chair, sit_ground, air, hover. Plus walk and run.  [coven.ACTIONS and coven.STANCES read at runtime]
- Io's built-in moves: pose, idle, walk, jog, squat, kneel, hover, air, talk, read, glasses, hat, curtsey, twirl, herb (kneels, picks a sprig and smells it), wave, look, sickle, crescent, salve, guardian, garden, thorn, revive, cradle, hit, down, win, e_throw, e_raise, e_grasp, e_bless, e_sky, e_moon, e_guard. 'herb' is ready-made for a flower close-up.  [src/io_plus.js:2559 and the 'herb' block near kit/patched/io_plus.js:3113]
- New named moves need no patch for Kore: the public coven.defAction(name, dur, keys, opts) adds keyframed actions, and coven.debug.chains accepts a fake chain {update(dt),reset()} that runs right after the pose and before the cloth.  [src/jester_kit.js public API near line 4103]
- The game's flying pose: arms out like wings, whole body tipped forward about the waist by the w.tilt group (38 degrees standing still, 60 at full glide, bank up to 30, bob 3.5 cm). Measured after 70 steps at speed 9: Io 61.2 degrees, Kore 59.4. Call animateWitch(w, dt, 0, true, t, {glide:true, vy:-1, speed:9}).  [altars-of-thariea-/game/shared/coven_chars.js (GLIDE, flightPose), glide_patches.mjs; shots3.out; keep_io_fly_gamepose.jpg, keep_kore_fly_gamepose.jpg]
- There is no witch's broom to ride. In the readable source and docs 'broom' only means scenery (brooms by a door or in a barrel).  [grep: io-and-kore-lighting-the-alters-/game/src/landmarks.js:459; coven-of-the-moon-faire/game/places/misthollow.js:604; cottage.js:425,441]
- Hands: five fingers with three joints each, plus wrist aim. I pointed fingers and palm at will and rested hands on a rail, a knee and a flower. Faces have no jaw or eye bones: eyes and mouth are repainted pictures. Io: shut, half, 'oh', 'oo', smile, and six emotions (reading, casting, surprised, hit, stern, delighted). Kore: shut, half, 'oh', smile. The eyes cannot look around; only the head turns.  [paintFace at src/io_plus.js:1268-1276 and src/jester_kit.js:1117-1130; faceParts keys in io_tex.js and jester_tex.js]
- What is simulated. Kore: true cloth sheets (skirt tiers, great veil, falls, cape) that collide with her body, plus springs for horns and bells and a separate cloth face veil. Io: hair, skirt and sleeves are springy bone chains with leg avoidance, partly in the vertex shader. Io's hat is stiff and never flies off or bends.  [src/jester_kit.js (cloth, ground plane at lines 1500 and 1732), src/io_plus.js softTick near 2429-2463]
- The simulation steps on a fixed 1/30 s clock with no drawing. Cost per step: Kore 'old' cloth 39 to 54 ms, Io 1.2 ms (wall time, other jobs running). Settling 60 steps: Kore about 3 s, Io about 0.1 s.  [move_kore.out (38.9 ms), move_io.out (1.2 ms), shots3.out]
- Drawing one witch at 1920x816 with shadows took about 1.3 to 2.5 s per picture on the software renderer, wall time with another job running. The first picture took about 8 to 10 s because shaders compile.  [shots3.out, move_io.out (1545 ms), move_kore.out (1256 ms)]
- A continuous 135-step move (stands on rail, tips backwards, falls, rolls into a dive, opens arms, levels out) ran for both witches with wind computed from their own speed, without an explosion of cloth or a visible jump in the sampled pictures.  [move_kore.mp4 (45 pictures), move_io.mp4 (68 pictures), sheet_move_kore.jpg, sheet_move_io.jpg]
- The same poses work inside the real game page: page frozen with S.hold=true, director injected, five poses (Io dive, level, crouch; Kore leap, land) photographed at 960x408 in Home Isle.  [game2.out; sheet_game.jpg; g_dive.jpg, g_leap.jpg, g_level.jpg, g_crouch.jpg, g_land.jpg]
- Readback is right. WebGL2 transform feedback returned finished world positions and normals for every vertex with no bad numbers. Against three.js getVertexPosition, all skinned parts agree within 0.001 mm except Io's skirt, band and tulle (up to 165 mm). I attribute that to her vertex shader pushing cloth out of her legs, so reading her on the processor alone would be wrong there. Read time after the first: Io 76 to 86 ms, Kore 88 to 107 ms.  [cap.out; kit/capture.js]
- Rebuilt from data alone the picture matches: average difference 1.5 of 255 over the frame, 4.3% of pixels differ by more than 12, mostly the sheer veil, whose glow comes from a custom shader. A painter written only in numpy also drew both witches correctly from the saved files in 9.4 s (15.7 s processor time).  [sheet_capture.jpg, keep_replay_numpy.jpg, replay.out]
- Data size per posed frame at 24 bytes a vertex: Io 7.9 MB, Kore 10.1 MB. Fixed part once (uv and index): Io 9.8 MB, Kore 12.1 MB. Textures: 17 pictures for Io, 27 for Kore.  [/tmp/claude-0/s/342291951561/scratchpad/witches/export/ file sizes; cap.out]
- Nothing in any repository changed, and the browsers I started are closed.  [git status --porcelain gave 0 lines in all 7 repositories; process list empty for my folder]

## how to
All files are in W=/tmp/claude-0/s/342291951561/scratchpad/witches (scratch only; copy what you want to keep).

FILES
- kit/patches.cjs: 8 small text patches. Kore exposes defStance and FLOORK{y}. Io gets a direct{fn,hang,floor} hook in body().
- patch.js: `node patch.js` in W writes home-isle-director.html and kit/patched/*.js. It throws if a patch no longer fits.
- kit/director.js: the pose driver. kit/capture.js: triangle readback. kit/stage.js: my own test scene.
- `cd kit && node build.mjs` writes stage.html. ingame.bundle.js is the director for the game page.
- poses.js, poses2.js: the poses and helpers. move1.js: the timed leap.

OPEN THE STAGE
  cd W; ./re.sh 7712 1920 816                       # page stays open on a port, closes itself after 3 h
  ./batch.sh 7712 lib.js poses.js poses2.js shots3.js > out.txt   # one slot, many scripts; run in background
  curl -s http://127.0.0.1:7712/quit                # always close
A script is the body of an async function with (p, b, fs, shot): p is the Playwright page, shot(file, quality) saves a jpg.
Never send two scripts to the same port at once.

MAKE A WITCH IN ANY three.js r187 SCENE
  import {makeWitch,setVeil,animateWitch,setCamera} from './kit/coven_chars.js'; import {makeDirector} from './kit/director.js';
  setCamera(camera); const w = makeWitch('kore','full','old'); scene.add(w.root);   // or makeWitch('io','full')
  Kore's cloth lives in w.fx in world space. Use 'old' cloth for film: it can cast shadows with castShadow=true.
  setVeil(w, 0.4);                                  // 0..1, how much of her face shows
  const D = makeDirector(THREE, w);

POSE HER (metres and radians, her own space: +x her left, +y up, +z in front, feet at y=0)
  D.wind = new THREE.Vector3(0,13,-1);              // air as acceleration, world space, m/s2
  D.floorY = -99;                                   // Kore: ground height for cloth in the world (0 on ground, -99 in the air)
  D.floor = null;                                   // Io: ground height in her own space (0.018 on ground, null in the air)
  if (w.kind==='kore') w.coven.reset();             // after a teleport
  D.set({hip:[dx,dy,dz], hipR:[yaw,pitch,roll], sp:[..], hd:[..], sh:[r,l], hR:[x,y,z], hL:[..], eR:[..], eL:[..],
         aR:{f:[finger direction], n:[palm direction]}, aL:{..}, fR:[thumb,index,middle,ring,little,spread], fL:[..],
         ftR:[dx,dy,dz,yaw,pitch,roll,follow], ftL:[..], knR:[..], knL:[..], eyes:0..1, mouth:0|1|2 (Kore), mouthName:'smile' (Io), emo:'delighted' (Io)});
  D.settle(60);                                     // 60 steps of 1/30 s until cloth hangs
  D.step(1/30);                                     // one film frame
  D.reach                                           // Io only: a value over 1 means the hand or foot target is too far

WORKING EXAMPLE, falling backwards off the ship (P.leapBack in poses.js)
  {hipR:[0,-0.10,0],sp:[0.06,-0.34,0.05],hd:[0.10,-0.42,0.06],sh:[0.10,0.12],hR:[-0.56,1.36,-0.10],hL:[0.55,1.44,-0.06],
   aR:{f:[-0.9,0.25,-0.15],n:[0,0.35,0.95]},aL:{f:[0.9,0.35,-0.1],n:[0,0.35,0.95]},
   ftR:[-0.02,0.30,0.22,-0.10,0.55,0,0.9],ftL:[0.02,0.06,-0.10,0.12,0.75,0,0.9]}
  with the whole body tipped by its root: STAGE.put(w, x, y, z, yaw=Math.PI, pitch=-0.95, roll=0.12), which turns about her waist (y=1.0).

STAGE HELPERS
  STAGE.only('io'|'kore'|undefined); STAGE.put(w,x,y,z,yaw,pitch,roll);
  STAGE.hold(kind, pose, [wind], steps, {floorY, floor}); STAGE.fly(kind, steps) = the game's own flying pose; STAGE.unfly(kind);
  STAGE.look(px,py,pz, lx,ly,lz, fov); STAGE.sun(x,y,z,strength); STAGE.light(x,y,z) = centre of light and shadow;
  STAGE.film(true) = cuts the baked-in glow to 30% so real light shapes them; STAGE.draw().

TIMED MOVES
  Blend two pose objects channel by channel with a smooth step, move w.root along a path,
  set D.wind = velocity * -2 (clamped to 20) plus a little breeze, then D.step(1/30) once per frame. See move1.js.

IN THE GAME PAGE
  open file://W/home-isle-director.html?test&preset=laptop&cap=off and wait for window.__ready
  evaluate ingame.bundle.js, then: M=__M(); M.S.hold=true; M.S.allWitches=true; w=M.player (Io) or M.ally (Kore);
  w.D = makeDirector(THREE_FOR_TESTS, w.m); M.S.freeCam={pos:[..],look:[..]}; M.S.noDraw=true; M.frame(1/30) a few times to load the place;
  then noDraw=false, turn w.m.root freely, D.set, D.settle, M.composer.render(). Full code: game1.js, game2.js.

GET HER OUT AS TRIANGLES
  installCapture(renderer) once BEFORE the first shader compiles; teach(w.root); teach(w.fx);
  const c = captureWitch(renderer, scene, camera, w);
  // c.parts[i] = {mesh, name, data: Float32Array (x,y,z,nx,ny,nz per vertex, world space), index, uv}; c.verts, c.tris, c.ms
  Vertex order, index and uv stay fixed for one built witch, so save them once and only 'data' per frame.
  For another painter also take map, alphaMap, alphaTest, emissiveMap (baked light) and colour from mesh.material.
  cap2.js writes files; replay.py (numpy only) reads and paints them: `python3 replay.py`.

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_leap_above.jpg | Kore falling backwards off a stand-in rail, seen from above; arms wide, one knee up, veil and cape streaming. A pose she never does in the games. | 7.5/10. The best action pose: cloth, boots and leggings hold up and it tells the story in one frame. Her head and horns are nearly out of frame, and the ship is a placeholder.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_close.jpg | Flattering close-up of Kore, face behind the sheer veil, hand raised. | 8/10. Veil with gold edge, pendant, rings and nails read as real craft. The cap is a bit plain and the sleeve cloth has some sharp crumpled corners.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_close.jpg | Flattering close-up of Io, smiling under the brim, glasses, wavy hair, necklaces. | 7/10. Face, hat felt and hand are very good. The hair is thick shiny ribbons and looks like a game this near; there is a faint seam at the jaw and neck.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_crouch.jpg | Kore down on one knee touching a flower, other hand on her knee. | 7.5/10. Body language and draped veil are lovely and nothing tears. The grass, flowers and dark ground are my stand-ins and look like a game.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_crouch.jpg | Io down on one knee touching a flower, face hidden under the hat. | 7/10. Tender and in character, hat close to the concept art. The bare rust-orange leg is plain plastic and her hand target was a little out of reach.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_rail_both.jpg | Both witches at a ship's rail, hands resting on it, looking down. | 7/10. Works as a story shot and hands sit on the wood. The test rope crosses Io; the rail and deck are placeholders.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_on_rail.jpg | Io standing on top of the rail holding a rope, seen from below. | 6.5/10. Strong heroic shape with boots planted. Slightly stiff, skirt reads as a solid bell, and the rope only roughly sits in her hand.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_level.jpg | Kore levelling out of the dive, arms open, my own pose. | 7/10. Clear silhouette and flowing sleeves. The skirt hangs in rather than streaming, so it wants more wind.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_fly_gamepose.jpg | Kore in the game's own flying pose, stepped on the fixed clock. | 7/10. Graceful, best flying silhouette of the two; one hand is partly swallowed by the sleeve.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_fly_gamepose.jpg | Io in the game's own flying pose. | 6/10. Pretty upper body, but the skirt is a stiff bulb and the fern trim breaks into dots.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_level.jpg | Io levelling out with a bank, my own pose. | 6.5/10. Good hat and arms; same balloon skirt and dotted ferns, and lit a little dark.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_dive.jpg | Io diving head first, arms swept back. | 6/10. The dive reads well and the hair streams. Feet are cut off and the robe is a smooth tube; needs motion blur and wrinkles.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_land.jpg | Kore touching down on one toe, cloth settling. | 6.5/10. Dancer-like and clean, but a sleeve covers her right hand completely.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_kore_leap.jpg | The same Kore leap seen from below and behind. | 5/10. Good streaming cloth, but you see only her back and my test pole crosses her.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_io_leap_above.jpg | Io in the same backwards leap, from above. Kept to show what breaks. | 3/10. Knee pokes through the black skirt as an orange disc, a flat grey panel shows beside it, and the hair flies up in stiff clumps.
- /tmp/claude-0/s/342291951561/scratchpad/witches/sheet_game.jpg | Five of my poses inside the frozen Home Isle game page: Io dive, Kore leap, Io level, Io crouch, Kore land. | 4/10 as film. Proves the control works in his world, but light is flat, there are no cast shadows, grass is big flat blades, and a button label is still on screen.
- /tmp/claude-0/s/342291951561/scratchpad/witches/sheet_move_kore.jpg | 15 moments of Kore's 4.5 s leap, dive and level-out; video at /tmp/claude-0/s/342291951561/scratchpad/witches/move_kore.mp4 | 6.5/10 as a motion test. Cloth trails believably all the way. The camera only shows her back, because she faces the ship.
- /tmp/claude-0/s/342291951561/scratchpad/witches/sheet_move_io.jpg | The same move by Io; video at /tmp/claude-0/s/342291951561/scratchpad/witches/move_io.mp4 | 5/10. The body moves fine; hair whips into odd tufts and the knee breaks the skirt during the leap.
- /tmp/claude-0/s/342291951561/scratchpad/witches/sheet_capture.jpg | Left: Kore drawn normally. Right: rebuilt only from the triangles read back. | Proof picture, not a film frame. The shape looks identical; only the orange glow of the sheer veil is missing.
- /tmp/claude-0/s/342291951561/scratchpad/witches/keep_replay_numpy.jpg | Both witches painted by a separate numpy-only program from the saved files. | Proof picture. All parts, textures and cut-outs land in the right place; grainy simple lighting.

## problems
- Io's skirt is a set of springy bones, not real cloth. With a lifted knee it breaks: the knee pokes through as an orange disc and a flat grey panel shows. Keep her knees low or together, or hide it with the camera.
- In flight Io's robe swells into a smooth bulb with few folds. Her hair clumps into tufts in fast turns. Her hat never bends or lifts in wind.
- Io's fern trim breaks into dots at medium distance, because it is cut out without soft edges. It needs drawing larger and shrinking down.
- Io's hair is wide shiny ribbons and looks like a game in tight close-ups.
- Kore's loose sleeves and falls can swallow a hand (landing pose) and crumple into sharp corners at the wrist.
- I saw no skin tearing at the shoulders in any pose, but both have bare or draped shoulders that hide much of it, and I did not look at them in extreme close-up.
- Neither witch can move her eyes or jaw. Looking at a creature has to be done with the head, and speech is a swap of painted mouths.
- In the game page light is flat and nothing casts a shadow. The film should light them itself. With STAGE.film(true) reducing the baked glow, they gain a lot.
- Kore's cheaper 'new' cloth is bent in the graphics shader and does not cast a correct shadow; use 'old' cloth, at about 40 ms a step.
- The sheer veil's orange glow is a custom shader effect. Another painter must imitate it, or draw the veil in three.js.
- Io's built-in move keeps pulling her hands after she has flown. The director now clears those pulls every frame; poses made without that fix come out with the wrong arms.
- Two targets were out of reach: Io's flower hand (1.28 of arm length) and Io's trailing foot in the step up onto the rail (1.19). She stops short, so lean her body more.
- Reading back every frame is heavy: 8 to 10 MB per witch per frame. For a long shot, draw them in three.js or store half-size numbers.
- One game button label ('F cast, Starbolt, V next') came back on screen even after I hid it; hide it again just before each picture.

## not checked
- The real airship: rail height, deck and where a witch would stand. I used a plain stand-in rail 0.98 m high.
- The real scribble monster and real Aethermoor flowers in the same frame as a witch; I used simple stand-ins.
- The timed move was only done as leap, dive and level. Climbing onto the rail, landing and crouching were tested as settled still poses, not as continuous motion.
- Coven's other two witches, Europa and Callisto, which exist as models.
- The high-detail sculpts, if any survive, that the painted textures were made from.
- Clean processor-time measurements: all timings are wall time with other jobs running, except the numpy replay.
- Whether both witches plus a full landscape page fit in memory and time together.
- Reading back Kore with the 'new' cloth, and reading the mixed front and side face picture exactly (the numpy painter used only the front face picture).
- Motion blur, depth of field or supersampling on these models.
- Every frame of the two motion tests one by one; I looked at 15 pictures of each.