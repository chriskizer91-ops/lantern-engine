# final.sh : the finished picture in pieces of about ten minutes (each can be stopped and started again)
cd /home/user/lantern-engine/one_drop/scenes/woods; export BLEND=woods_z.blend SUNF=sun_z.npz
[ -f ../../data/woods/sun_z.npz ] || python3 ../../heavy.py 5 2 -- python3 shoot.py sun 10 2>&1 | grep "sun\|most\|wait"
for k in ${*:-0 13 26 39}; do python3 ../../heavy.py 5 3 -- python3 shoot.py 1920 804 13 4 z $k 2>&1 | grep -v "Depr\|Fra:\|Time:\|Saved\|^$\|View"; done
