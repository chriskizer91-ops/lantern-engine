cd /home/user/lantern-engine/one_drop; export PYTHONPATH=parts/P1 BLEND=woods_y.blend
P=$(python3 -c "import keytimes as k;print(','.join(map(str,k.PLANT[:0:-1])))"); Q=$(python3 -c "import keytimes as k;p=k.PLANT[1:];print(','.join(map(str,p[24:12:-1]+p[25:36])))")
B=$(python3 -c "import keytimes as k;b=[t for t in k.WOOD if t>=20];print(','.join(map(str,b)))"); C=$(python3 -c "import keytimes as k;b=[t for t in k.WOOD if t>=20];print(','.join(map(str,b[7:]+b[:7])))")
python3 heavy.py 4.2 2 -- python3 parts/P1/plantkeys.py keys $P w=1056 spp=16 minutes=9 mode=drop > data/parts/P1/plantB.log 2>&1 &
sleep 1;python3 heavy.py 5 2 -- python3 parts/P1/woodskeys.py $B w=960 spp=8 minutes=8.5 > data/parts/P1/woodB.log 2>&1 &
sleep 2;python3 heavy.py 4.2 2 -- python3 parts/P1/plantkeys.py keys $Q w=1056 spp=16 minutes=9 mode=drop > data/parts/P1/plantC.log 2>&1 &
sleep 3;python3 heavy.py 5 2 -- python3 parts/P1/woodskeys.py $C w=960 spp=8 minutes=8.5 > data/parts/P1/woodC.log 2>&1 &
wait
