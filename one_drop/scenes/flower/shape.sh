# the drop on the finished petal, then the light it throws
cd /home/user/lantern-engine/one_drop/scenes/flower && python3 drop.py ${1:-27} | grep -E "4 cent|mesh" && python3 caustic.py | grep -A1 "trumpet 1 "
