# try.sh TAG W H PASSES SPP : builds woods_y.blend, a quick sun map, and small pictures, in one turn of the queue.  NOBUILD=1 NOSUN=1 leave a step out
cd /home/user/lantern-engine/one_drop/scenes/woods; export BLEND=woods_y.blend SUNF=${SUNF:-sun_t.npz}
f(){ grep -v "Depr\|Fra:\|Time:\|Saved\|^$\|View\|Read blend"; }
[ -z "$PARTS" ] || python3 parts.py 2>&1 | tail -1
[ -n "$NOBUILD" ] || python3 build.py 2>&1 | f | tail -${TAILN:-12}
[ -n "$NOSUN" ] || SUNW=${SUNW:-2600} python3 shoot.py sun ${SUNN:-3} 2>&1 | f | tail -2
[ -z "$2" ] || { [ -n "$CROP$KEEP" ] || rm -rf ../../data/woods/pass_$1; python3 shoot.py $2 $3 $4 $5 $1 2>&1 | f | tail -4; }
