#!/bin/sh
# film.sh FIRST LAST WORKERS   draws the frames that are missing in final/P5, by workers of one processor each that share the list. the same command carries on where it stopped
cd /home/user/lantern-engine/one_drop; A=$1; B=$2; N=${3:-2}
left(){ python3 -c "
import os;print(sum(not os.path.exists('final/P5/%05d.jpg'%n) for n in range($A,$B+1)))"; }
# each worker begins at its own place in the list, so that neighbouring frames stay with one worker (it keeps what it has worked out)
w(){ while [ "$(left)" != 0 ]; do parts/P5/q.sh ${GB:-2.0} 1 python3 parts/P5/paint.py film $A:$((B+1)) part=$1/$N; sleep 5; done; }
i=0; while [ $i -lt $N ]; do w $i & i=$((i+1)); done; wait; echo done
