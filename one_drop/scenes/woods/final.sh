# final.sh : the finished picture in pieces of about ten minutes (each can be stopped and started again).  final.sh sun 0 6 12 18 24 30 36
cd /home/user/lantern-engine/one_drop/scenes/woods; export BLEND=woods_y.blend SUNF=sun_y.npz
for k in ${*:-sun 0 6 12 18 24 30 36}; do
  if [ $k = sun ]; then [ -f ../../data/woods/sun_y.npz ] || python3 ../../heavy.py 6 2 -- python3 shoot.py sun 10 2>&1 | grep "sun\|most\|wait"
  else python3 ../../heavy.py 5 2 -- python3 shoot.py 1920 804 6 4 y $k 2>&1 | grep -v "Depr\|Fra:\|Time:\|Saved\|^$\|View\|Read blend"; fi; done
