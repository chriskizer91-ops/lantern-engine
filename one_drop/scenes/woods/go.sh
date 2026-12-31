# go.sh TAG W H PASSES SPP  : sun map, then pictures (small looks)
cd /home/user/lantern-engine/one_drop/scenes/woods; rm -rf ../../data/woods/pass_$1
[ -n "$BUILD" ] && python3 build.py 2>&1 | grep -v "Depr\|^$" | tail -4
[ -n "$NOSUN" ] || python3 shoot.py sun ${SUNN:-4} 2>&1 | grep -v "Depr\|Fra:\|Time:\|Saved\|^$" ; python3 shoot.py $2 $3 $4 $5 $1 2>&1 | grep -v "Depr\|Fra:\|Time:\|Saved\|^$"
