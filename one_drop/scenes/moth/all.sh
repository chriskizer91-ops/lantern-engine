# both moth pictures from nothing (the flower builder's plant, dew, drop and woods must exist in data/flower)
cd /home/user/lantern-engine/one_drop/scenes/moth
python3 body.py skin eye; python3 ../../heavy.py 2 2 -- python3 body.py wool abdomen; python3 wings.py     # head, eye, wool, belly, wings
sh snap.sh                                                                                                  # a copy of the flower as it is now
sh passes.sh eye eye2 10 16; sh passes.sh whole whole2 8 20                                                 # picks up where it stopped. new settings need a new name
python3 finish.py eye2 14_moth_eye exposure=.98 contrast=1.48
python3 finish.py whole2 14b_moth_on_flower exposure=.80 spark=9
