# painter

Yes: the light painter can draw Aethermoor itself. I lifted three places out of the live page (forest floor, Wickhollow, the high falls) and painted them with followed light. The airship then flew over the town and falls in its own textures, and the fur creature sat in the forest. Best frames are about 8.5/10; the page's own frames are 5-6.

Speed is no reason to avoid it. At 1920x816 the painter needs 8.7-15.2 CPU s a picture, and the page needs 9.6-16.9. With 4 free processors, a 2.5-minute film takes about 2.2-3.8 h (24/s) or 2.7-4.8 h (30/s). Each new spot adds 1-3 minutes of capture and light. Full-size light would take about 13 h.

Main limits:
- A capture is one frozen moment seen from one spot, so water, leaves and smoke do not move, and moving in close shows stepped edges.
- The open sea, fallen logs ("Deadfall"), chimney smoke and lamp glow are missing.

Recommendation: use the painter for the Hollow, the Tower, all creature shots, and slow airship shots over towns and valleys. Use the page for long fast flights, open sea and moving water. After colour matching, page and painter pictures sit acceptably side by side.

No moving clip was made and no witch was painted.

## facts
- The key test worked at three places. Wood: 1,259,527 triangles, 17 atlas pages. Town: 494,053 triangles, 5 pages. Falls: 982,050 triangles, 8 pages.  [S/log/aether_wood.txt, aether_town3.txt, aether_falls2.txt; pictures S/pics/aether_wood.jpg, aether_town_ship.jpg, aether_falls_ship.jpg. S = /tmp/claude-0/s/342291951561/scratchpad/painter]
- The repo's own reader (hollow_from_page.mjs) would not do this. It reads only plain position/normal/colour/uv, material.map and instanceMatrix, while nearly every Aethermoor mesh is a custom ShaderMaterial. It would bring grey, unmoved shapes.  [Read hollow_from_page.mjs and the page scripts extracted to S/src/*.js (only one MeshStandardMaterial and one onBeforeCompile). Not run on Aethermoor; this follows from reading.]
- My capture does: hook WebGL2, record every vertex after the page's own vertex shader (transform feedback, drawn as points because ES 3.0 forbids drawElements during it), then replay each triangle through the page's own fragment shader into its own cell of 4096x4096 atlas pages, with fog, sun and shadow removed.  [S/cap_page.js, S/capture.js; self-made test S/tiny matched hand-calculated positions to about 1e-6]
- Came through RIGHT: ground (moss, paths, cobbles), trunks and boughs, groves, mushrooms, bracket fungi, ferns, berry vines, undergrowth cards with their holes, scree and moss logs, river stones, rock shelves, houses with carved frames, doors, lamp posts, fountain, flower beds.  [Compared by eye: S/cap/{wood,town,falls}/page.png against S/pics/aether_wood.jpg, aether_town_ship.jpg, aether_falls_ship.jpg]
- Came through but WEAK: hanging orchids and pink racemes go too dark; foxglove cards stay flat pink shapes (also flat in the page); water loses its foam pattern and sparkle; falling water is speckled at the edges; house windows are flat cream and do not glow; large leaf cards look like cut paper up close.  [Same pictures, plus S/pics/town_move_ground.jpg]
- MISSING: open sea (all 61,952 triangles rejected), Deadfall logs (transform feedback link error on vClearcoatNormalMapUv; probably the page's one standard material), hearthstone and hill lights (points), and things left out on purpose: lamp-glow cards, chimney smoke, light-shaft cards, sky dome. Everything beyond the chosen 'far' distance is also absent.  [LOG lines in S/log/cap_wood.txt and S/log/cap_town.txt; SKIP regex in S/aether_shots.py]
- What baking costs per spot. From settled to captured: about 22 s town, 20 s falls, 37 s wood. Before that, 15-22 s streaming with drawing switched off. Bounced light once per spot: town 17 s wall/45.5 CPU, falls 50/141, wood 88/206. Raw size on disk: 504 MB, 778 MB, 1.3 GB.  [S/log/cap_*.txt, aether_*.txt, du of S/cap/*]
- Painter time at 1920x816 with light at 960x408, 4 spp. Wood 5.7 s wall/15.2 CPU, wood with creature 5.3-6.0/14.4-15.4, town 3.6/10.1, town with ship 3.8/9.5, falls 4.1/11.7, falls with ship 4.7/12.1. Memory 0.95-2.4 GB. Other agents were running (load 5.5-6.7).  [S/log/aether_wood.txt, aether_town3.txt, aether_falls2.txt]
- Page time per picture at 1920x816, quality high, no supersampling (draw plus readback, mean of 5): wood 4.49 s wall/16.92 CPU, town 2.54/9.61, falls 3.16/11.49. The page costs about the same as the painter.  [S/pagetime.js, S/log/pagetime.txt (load 3.3-3.9)]
- Hours by arithmetic (CPU seconds / 4 processors, machine to itself). 150 s film at 24/s = 3600 pictures: painter 2.2-3.8 h, page 2.4-4.2 h. At 30/s = 4500 pictures: painter 2.7-4.8 h, page 3.0-5.3 h. Painter with full-size light, 4 spp: about 13 h at 24/s.  [Calculated from the timings above; no film was rendered to confirm it]
- Hollow (2,490,847 triangles): bounced light 123 s once, later load 3.4 s. Fur close-up, 1920x816 lit 3 spp 6.5 s wall/13.4 CPU/1.33 GB; 6 spp 10.0/20.8; full-size light 4 spp 26.0/53.1/2.06 GB. 1920x1080 lit 3 spp 8.7/18.3; full-size 4 spp 33.3/69.5/2.39 GB.  [S/log/hollow.txt, S/log/hollow2.txt (load about 7.5)]
- Tower (8,957,937 triangles expanded): load plus light 187 s wall/435 CPU once, 3.39 GB, later load 11 s. Pictures 1920x816 lit 3 spp 3.7-5.2 s wall/10.1-11.1 CPU. With the textured airship 3.3 s/8.7 CPU.  [S/log/tower.txt, S/log/tower_ship.txt]
- Moving things CAN wear textures: thing(k,v,f) with v (n,12) and column 11 = 100 + material number, columns 9,10 = u,v. The airship (61,275 points, 90,740 triangles, 11 pictures) was drawn this way. There are 4 slots, k=0..3. Moving things cannot have alpha holes in the original; I patched that only in my copy.  [/home/user/lantern-engine/terror/engine/wood.cpp:129 and wood.py:38; S/wear.py; S/pics/ship_tower_near.jpg]
- A place is scene.json plus uint16/int8 packed npz per number kind plus webp textures. Instances are expanded to real triangles, indices are uint32, materials uint16. I found no triangle or texture cap in the code except memory. Limits found: 16 lamps, 32 crush events, 8 gain slots.  [wood.py:112 load(), wood.cpp:52-56 (kinds and Set)]
- Leaves: holes by alpha cut plus light passing through (trans). Water: mirror and bent view with ripples, with some tricks tied to height near y=0, so inland water at any height has no colour of its own. I added a patch for wide water (own colour and foam over the bed).  [wood.cpp WATER branch; before S/pics/aether_town_first.jpg, after S/pics/aether_town_ship.jpg]
- The camera can travel inside one capture. 35 m sideways in the town still looks good. Down at street level textures are soft and leaf cards large. The creature close-ups in the wood show stepped edges on nearby caps and leaves because those cells were sized for the first camera.  [S/pics/town_move_side.jpg, town_move_near.jpg, town_move_ground.jpg, aether_wood_creature0.jpg]
- The light noise is very steady. Same camera, different random seed: mean difference 0.77 of 255 at 3 spp, 0.62 at 6, 0.50 at 12, 95th percentile 2.0. With the camera moved 4 cm a picture, pictures differ by 4.6 on average; I could not separate real movement from edge flicker in that number.  [S/dice.py output (terminal only), S/log/move.txt]
- Side by side: the page is brighter and flatter (mean RGB 120,109,103; luminance 5th/50th/95th 54/109/180; pixel speckle 7.5 from its dotted fades) than the painter (82,70,69; 33/63/146; speckle 2.2). After a 3x3 median and Lab histogram match, a page picture is close in mood, but its shadows stay painted-in and bark stays bluish.  [S/pics/match_page_painter.jpg (top page, middle matched page, bottom painter)]
- No repository file was changed. All patches are in S/terror, my copy.  [git status --short printed nothing for Thariea-system-maps, lantern-engine, Hollow-Creek- and the chriskizer91-ops folders]

## how to
S=/tmp/claude-0/s/342291951561/scratchpad/painter ; cd $S   (put timeout AFTER slot.sh, or queue waiting uses it up)

# 1. LIFT A PLACE OUT OF AETHERMOOR (named spot, or x,z,height,pitch,yaw)
../bin/slot.sh timeout 330 node capture.js $S/cap "town=Wickhollow rooftops|falls=10630,22821,82,-.14,.20" '{"far":2500,"back":60,"fine":0.6}'
../bin/slot.sh timeout 330 node capture.js $S/cap "wood=Beneath the canopy" '{"far":900,"back":40,"fine":0.55}'
# writes cap/NAME/{page.png,scene.json,oN.p,oN.u,oN.g,pageK.rgba}. far = metres kept ahead, back = metres kept behind, fine = texture detail (1 ran out to 33 pages for the wood)

# 2. PAINT IT (V = new name for the kept light; EX = exposure)
V=4 EX=.8 ../bin/slot.sh timeout 230 python3 aether_shots.py $S/cap/falls falls
# writes pics/aether_falls.jpg and pics/aether_falls_ship.jpg. tag 'wood' also paints the creature twice; tags 'town'/'falls' also paint the ship

# 3. FREE CAMERA AND SHIP IN A LIFTED PLACE (see move.py, which runs)
import sys; sys.argv=['x',S+'/cap/town','town']
from aether_shots import *; from aether import *; import wear
w=load(S+'/cap/town',kind)
w.mood(dict(sun=SUN['low'],sunc=(26.,16.5,8.5),sunr=.012,sky=(.85,1.0,1.55),gnd=(.5,.48,.46),fogc=(.80,.72,.86),sig=.0011,fogh=.010,g=.65,skyglow=.12))
w.S.spare[0]=.5; w.S.spare[1]=.5          # clouds: amount, width
light(w,'town_4',16,2)                     # bounced light, kept under that name
c0=pagecam(w); e=np.array(c0[:3]); f=np.array(c0[9:12])   # the page's own eye and direction
sh=wear.Ship(w,w.K,S+'/ship/brig-film.glb',11+w.J['pages'])
w.thing(0,*sh.at((x,y,z),yaw,pitch=0.,roll=.05,size=1.)); w.commit()     # once per picture to move it
x=w.shot(look(eye,target,fov),1920,816,4,lit=(960,408)); save('a.jpg',grade(x,.8,grain=0.))
g,_=w.ground(X,Z,from_height)              # find the ground

# 4. HOLLOW / TOWER WITHOUT BLOCKS
import sys; sys.path.insert(0,S+'/terror/films/bitcrushed_terror')
from kit import *; from tower import *; import terror as Tr
w=world(levels=[]); cast(w)                # Hollow;   w=tworld(levels=()) for the Tower
P=Tr.sit(M0,.10,squash=.93,spike=.6,open=1.05,smile=1.); P.gaze=(.1,.15)
w.thing(0,*w.real.pose(P,dew=46)); w.lamps([(tuple(M0+[.10,.55,1.0]),.10,(.55,.50,.46),0.)]); w.commit()
x=w.shot(look(M0+[-.22,.30,1.30],M0+[.02,.17,0],44,lens=.0035,focus=1.28,near=.2),1920,816,3,lit=(960,408)); save('a.jpg',grade(x,1.15,grain=0.))
w.thing(0); show(w,P)                      # the same creature as blocks

# 5. TEXTURED SHIP IN THE TOWER
../bin/slot.sh timeout 200 python3 tower_ship.py
# Ship(w,tkinds(json.load(open(TDATA+'/scene.json'))),file,ntex) ; w.thing(0,*sh.at((-64,150,160),2.2))

# 6. REBUILD THE PATCHED PAINTER (my copy only)
cd $S/terror && g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Ibuild/embree/include -Ibuild/oidn/include -o build/wood.so.new engine/wood.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f build/wood.so.new build/wood.so
# patches: wood_tex_cells() atlas pictures; alpha holes on moving things; cut=2 lets part of the light through spray; WATER with trans>0 = own colour over the bed (give it cut=.02 too, or his coarse water sheet paints black patches)

# 7. PAGE TIMING:  ../bin/slot.sh timeout 280 node pagetime.js

## pictures
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/aether_town_ship.jpg | Wickhollow from the air in low golden light, the airship crossing above the roofs, followed light | 8.5. Reads like a hand-built miniature: real long shadows, warm haze, ship sits in the light. Masts cropped by the framing, windows do not glow, ship gold slightly too yellow.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/aether_falls_ship.jpg | The high falls between pine hillsides with the airship passing over the lip | 8. Strong composition and sun haze. River is flat blue without foam, falling water speckled at the edges, ship a little pasted-on in brightness.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/aether_wood.jpg | Beneath the canopy, same camera as the page, followed light with sun through the trees and lilac mist | 8. Huge step from the page: real shade, depth and glow. Right-hand blossoms and orchids too dark; foxgloves are flat cards.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/aether_wood_creature1.jpg | The fur creature sitting in Aethermoor's forest among mushrooms and flowers | 8.5 for the idea and mood, 7.5 technically: stepped edges on nearby leaves and one mushroom cap; needs a capture taken from this camera.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/aether_wood_creature0.jpg | The creature peering through foxgloves | 7. Charming peeking shot, but stepped edges on the big cap and leaves are plainly visible.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/town_move_side.jpg | Same town capture seen from 35 m to the side | 8. Proves the camera can travel; roofs, stone and timber hold up. Tree tops are crude cards.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/town_move_ground.jpg | Same capture from street level | 5. Soft wall textures, blank window, ship mostly out of frame. Street shots need their own capture.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/town_move_near.jpg | Same capture, camera moved in on the fountain | 5. Badly aimed by me; useful only to show cobbles stay readable but soft.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/match_page_painter.jpg | Top: page. Middle: page colour-matched to the painter. Bottom: painter | Comparison, not a frame. The matched page would cut acceptably next to painter shots; its light still looks painted-on.
- /tmp/claude-0/s/342291951561/scratchpad/painter/cap/wood/page.png | The page's own forest picture at 1920x816 | 6. Rich and colourful but clearly a game: dotted fades, painted shadows.
- /tmp/claude-0/s/342291951561/scratchpad/painter/cap/falls/page.png | The page's own waterfall picture | 5.5. Water pattern looks like tiles, light is flat; its clouds and falling water are better than the painter's.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_fur_1920x816_full_4.jpg | Hollow, creature in fur, face close-up, full-size light | 9. Crisp hair and wet eyes; slightly underlit.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_fur_1920x816_lit_3.jpg | Same shot, half-size light, 3 spp | 8.5. A quarter of the cost for almost the same picture; this is the setting to use.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_empty_wide.jpg | The Hollow, no creature, wide | 9. The best place picture of all.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_blocks_medium.jpg | The creature in blocks, red eye-light on rock and leaves | 8.5. A blurred grass blade crosses the bottom; near=.2 should remove it (not tried).
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_fur_medium.jpg | The creature in fur among mushrooms and honeysuckle | 8. Same blurred grass blade.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/hollow_fur_walk.jpg | The creature walking past, lit red from the side | 7. Lovely setting, but the red light burns out on the fur and a blade covers its face.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/tower_wide.jpg | Honeysuckle Tower in golden light, blue sky, no blocks | 8.5. Grand and rich; the top is cut off by my framing.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/ship_tower_far.jpg | The textured airship in front of the Honeysuckle Tower | 8.5. A real film frame; ship gold a touch hot, bare hills behind are plain.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/ship_tower_near.jpg | The ship's stern close, Tower behind | 7.5. Warm and convincing deck and crystals; stern window picture is a low-detail pasted rectangle.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/tower_low.jpg | Tower from below | 7.5. Purple crystals look like flat plastic.
- /tmp/claude-0/s/342291951561/scratchpad/painter/pics/tower_air.jpg | Tower from the air | 7. Bare ground is flat grey-green.

## problems
- A capture is frozen: falling water, waves, swaying leaves, smoke and drifting mist stand still. A moving waterfall would need its water pieces re-captured for each picture (not built), or be shot in the page.
- A capture belongs to one camera spot. Detail level, leaf cards and texture size are chosen for that spot, so shots that dive or go close need several captures and a hidden cut or blend between them.
- The open sea does not come through (gl error 1282 before the draw, then every triangle rejected). Coast shots must stay in the page until that is fixed.
- Deadfall logs, hearthstones and hill lights are missing. Lamp glow and lit windows must be rebuilt with painter lamps (16 at most) and glowing materials.
- The painter's clouds are soft and plain; the page's clouds are bolder.
- Blossoms and orchids turn too dark in shade; their light-through setting needs raising.
- Removing painted-in light depends on a list of text patterns matched to this version of Aethermoor (FIX in cap_page.js). If the page changes, the list must be checked again.
- Raw captures are 0.5-1.3 GB each, too big for a repository without packing.
- The original painter lets no holes through on moving things and shows no body colour in high-lying water. Both work only in my patched copy.
- Every timing was taken with other agents running; CPU seconds are the figures to trust, and the hour estimates assume the 4 processors are free.

## not checked
- No moving clip was rendered from any place, so flicker on leaf edges during a camera move is unproven. The light noise was measured as very low, but the 4 cm camera-step test was inconclusive.
- No witch was put in the painter. The same .glb route should work, but posing or flying one there is untested.
- The skiff and the middle-detail brig were copied but not drawn.
- Alpha holes on a moving thing: my patch compiled, but no picture was made specifically to prove it.
- Blending or cutting between two captures of the same journey was not tried.
- Whether re-capturing only the water for each picture would work, and what it would cost, was not tried.
- Other regions (desert, snow, fen, mesa, underwater, Dawnroost, the Thornwood, night) were not captured. A meadow capture was planned but not run.
- Memory with two painter processes side by side was not measured; single runs used 0.95-3.4 GB.
- The page was timed without supersampling; smoother edges would cost more.
- Packing Aethermoor captures down to repository size was not tried.
- I did not test whether the page pictures look better with another agent's improved lighting for the page.