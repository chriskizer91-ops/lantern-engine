CAPTURED PEOPLE (30 steps a second; meta.json static.bin path.txt NNNN.bin *.png)
  kore_leap    her leap off the ship (S/check)
  kore_kneel   (MEETING) comes down on a toe, sinks to one knee by 1.9 s, holds out her right hand low, palm up 2.2-3.9 s, fingers open 4.2-5.3 s, head tilts 5.6-7 s, then alive until 12.5 s.
               zero point = the ground between her feet, she faces +z. place it with about='world'.

IN THE PAGE:     lib/witch.js
IN THE PAINTER:  lib/castpaint.py  - works (18:45): any place, several people, fraction steps, veil really looked through, gold thread shines, ship too.
    import sys; sys.path.insert(0,'/tmp/claude-0/s/342291951561/scratchpad/film/lib'); import castpaint as C      # FIRST, before tower / kit / aether / wood
    from tower import *                     # or kit (Hollow), or aether
    w=tworld(levels=())
    kore=C.Cast(w,'kore_leap')              # 0.6 s; adds her pictures and materials behind the place's own
    brig=C.ship(w)                          # the textured ship (use this instead of wear.Ship when people are in the picture). any order
    w.thing(0,*brig.at((x,y,z),yaw,pitch,roll,size))
    w.thing(1,*kore.at(f,(x,y,z),yaw))      # f = step, fractions blend. (x,y,z) = the middle of her body.   about='world' / (a,b,c): other fixed points, see the head of castpaint.py
    w.thing(1,*C.join(kore.at(..),io.at(..)))   # several in one slot (slots 0..3)
    w.commit(); x=w.shot(cam,W,H,n,lit=(W//2,H//2))
  - (18:50: fixed a wrong triangle count that could tear her into spikes. If you had started before that, start again.)
  - posing + commit costs about 0.25 s a picture.
  - kore_leap faces -z at yaw 0.
  - It uses its own build of the painter, lib/castbuild/wood.so = the painter's source + sheer cloth (patch.py, make.sh). If you have patched wood.cpp yourself:
      sh lib/castbuild/make.sh tower /your/folder/engine/wood.cpp    and before importing castpaint: os.environ['CAST_PAINTER']='/your/folder'   (folder name = first word; it needs engine/ creatures/ kit/)
  - A backlit veil glows: put the moon or sun behind her. From the front in the dark she is a black shape: give her a dim lamp from the camera side.
kore_step    88 steps (2.9 s): b13. Her right boot lands on the rail at .49 s, the left at 1.12, then she turns on the left foot and is round, back to the drop, at 2.37
kore_stand   166 steps (5.5 s): c1. Continues kore_step without a jump (kore_step at 2.525 s = step 0). Arms rise 1.2 to 3.4 s, she leans from 3.5 on, her feet leave at 5.225
kore_fall    121 steps, 120 A SECOND (1 s of real time): c2. Step 0 = her feet leave. Continues kore_stand
kore_dive    164 steps (5.4 s): c3 and c4. Step 0 = .80 s after her feet left. Head first, half a turn about herself, arms open from 3.3 to 4.3 s, level from 4.4 s. Path is in her own measure (falls about 95 m)
kore_kneel   (another group's)
kore_glide   (FLIGHT) 240 steps (8 s): Kore gliding, for ANY path. The middle of her body stays at 0,0,0 and she flies along +z (group yaw = PI - compass heading in radians), so the shot carries her.
             level 0-1 s | banks LEFT, arrives 2.2 s (-34 deg), holds to 2.8 | rolls through | banks RIGHT, arrives 4.1 s (+36 deg), holds to 4.7 | level at 5.8 | two fuller wing beats of the arms 5.2-7.6 | arms tuck in 6.9-7.8
             the bank is already in her body: do not add a big roll. On the right bank her right fingertips are at (-.83,-.33,.29). Cloth streams back for about 20-25 m a second.
             easy way: scripts:['lib/shade.js','lib/flypath.js'], P=FLYPATH({x,z,az:s=>compass,v:s=>speed,y:(s,x,z)=>height}); X.cast=s=>({kore:P.cast(s,(s+start)*30)}); X.cam=s=>P.cam(s,[right,up,forward],[right,up,forward],fov,roll)
kore_rail    158 steps (5.25 s), READY: b9, b12, and for the painter "Kore at the rail", good from behind too. Both hands rest on the handrail, she breathes and shifts her weight, turns her head to Io (who stands towards the bow) at 1.9-2.5 s, then leans and looks down into the drop from 2.5 to 3.7 s and stays
io_rail      158 steps (5.25 s), READY: b9 and the painter "Io at the rail", good from behind too. Hands on the handrail, looks out, turns her head to Kore 2.0-3.9 s, back
             together: Kore at ship z -1.0, Io at z +.12, both x 2.47, y -.035, yaw +90 degrees (see "rail group" above for the measure)
             light on them near the lens in the page: scripts lib/raillight-page.js, RAIL.dress(); in the painter use their own pictures
io_watch     194 steps (6.45 s), READY: c1, c2. Io on deck at ship z 1.75, turned aft, right hand on the rail, looks up at Kore; left hand goes to her heart from about 3 s
io_close     89 steps (2.95 s), READY: b10. As io_rail in a harder wind, turns her head aft with a smile 0.5-2.3 s
             ON THE SHIP: the page hangs people on the ship's outer frame, but her roll and dip move only the hull inside it, so the rail wanders up to 6 cm under hands and boots.
             lib/raillight-page.js cures that (RAIL.dress seats them on the hull); then use x 2.478, y -.042. Without it give the seat roll:0, pitch:0, bob:0.
