#!/bin/sh
# all dust keys of the final, by N workers of one processor each (they share the list). carries on where it stopped
cd /home/user/lantern-engine/one_drop
left(){ FILM=final python3 -c "
import sys,os;sys.path.insert(0,'parts/P5');import paint
print(sum(not os.path.exists(paint.keyfile(t)) for t in paint.KT))"; }
w(){ while [ "$(left)" != 0 ]; do parts/P5/q.sh 2.0 1 python3 parts/P5/paint.py keys; sleep 5; done; }
i=0; while [ $i -lt ${1:-2} ]; do w & i=$((i+1)); done; wait; echo done
