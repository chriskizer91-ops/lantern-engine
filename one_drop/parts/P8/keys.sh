# sh keys.sh : all key pictures, in turns through the queue. carries on where it stopped (run again until it says "all there")
cd /home/user/lantern-engine/one_drop/parts/P8; W=${W:-880}; S=${S:-6}; L=/tmp/claude-0/s/325160146313/scratchpad/p8/keys.log; P="python3 -u"
[ -z "$ONLY" -o "$ONLY" = whole ] && python3 ../../heavy.py 7 2 -- $P keys.py whole K 1:all w=$W spp=$S minutes=9 >> $L 2>&1
[ -z "$ONLY" -o "$ONLY" = flower ] && python3 ../../heavy.py 5 2 -- $P keys.py flower K 2:all nofly w=$W spp=$S minutes=9 >> $L 2>&1
[ -z "$ONLY" -o "$ONLY" = place ] && python3 ../../heavy.py 7 2 -- sh -c "$P keys.py whole P14b 1:120 w=960 light=0; $P keys.py eye P14 0:8 w=960 light=0; $P keys.py flower P01 2:8.2 w=960 light=0" >> $L 2>&1
[ "$ONLY" = clean ] && python3 ../../heavy.py 5 2 -- $P keys.py flower P01c 2:8.2 nofly w=1440 spp=10 >> $L 2>&1
