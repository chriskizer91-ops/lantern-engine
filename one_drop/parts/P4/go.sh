#!/bin/sh
# go.sh FROM TO : waits for turns until that stretch is complete
cd /home/user/lantern-engine/one_drop/parts/P4
for i in 1 2 3 4 5 6 7 8; do python3 ../../heavy.py 1.8 2 -- python3 run.py $1 $2 minutes=8 && break; done
