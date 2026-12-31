# P1 (0:00 to 0:28), from nothing. every step carries on where it stopped; a key picture or frame that is there is never drawn again (delete it, or `again`)
cd /home/user/lantern-engine/one_drop; export PYTHONPATH=parts/P1 BLEND=woods_y.blend; Q="python3 heavy.py"
K=$(python3 -c "import keytimes as k;print(','.join(map(str,k.PLANT[1:])))"); A=$(python3 -c "import keytimes as k;print(','.join(str(t) for t in k.WOOD if t<18))"); B=$(python3 -c "import keytimes as k;print(','.join(str(t) for t in k.WOOD if t>=18))")
$Q 3 2 -- sh -c "python3 parts/P1/plantkeys.py moth; python3 parts/P1/plantkeys.py dirs; python3 parts/P1/plantkeys.py far w=960"      # the moth, what the drop bends where, the blurred things of still 02
$Q 2 1 -- python3 parts/P1/sparks.py; (cd scenes/flower; PYTHONPATH=. python3 ../../parts/P1/vine.py); python3 parts/P1/stillkey.py
$Q 5 2 -- python3 parts/P1/plantkeys.py keys 0 w=1152 spp=36; for i in 1 2 3;do $Q 5 2 -- python3 parts/P1/plantkeys.py keys $K w=1056 spp=16 minutes=9 mode=drop;done
$Q 5 2 -- python3 parts/P1/woodskeys.py $A w=576 spp=8; for i in 1 2 3 4;do $Q 5 2 -- python3 parts/P1/woodskeys.py $B w=960 spp=8 minutes=8.5;done
for i in 0 1 2 3;do $Q 1.6 1 -- python3 parts/P1/frame.py all $i/4 & done; wait; for i in 0 1 2 3;do $Q 1.6 1 -- python3 parts/P1/frame.py all $i/4 & done; wait
python3 film.py strip P1; python3 film.py seams P1
