cd /home/user/lantern-engine/one_drop; export PYTHONPATH=parts/P1 BLEND=woods_y.blend
A=$(python3 -c "import keytimes as k;print(','.join(str(t) for t in k.WOOD if t<20))")
B=$(python3 -c "import keytimes as k;print(','.join(str(t) for t in k.WOOD[::-1] if t>=20))")
python3 heavy.py 5 2 -- python3 parts/P1/woodskeys.py $A w=576 spp=8 | grep "WOOD\|there\|up"
for i in 1 2 3 4 5;do python3 heavy.py 5 2 -- python3 parts/P1/woodskeys.py $B w=960 spp=8 minutes=8 | grep "WOOD\|there\|up";done
