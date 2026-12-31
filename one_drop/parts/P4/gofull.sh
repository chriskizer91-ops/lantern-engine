#!/bin/sh
# sh gofull.sh from to [GB]     draws what is missing at full size, one processor, in pieces of 9 minutes through the queue; start it several times for more processors. carries on where it stopped. GB: 0.7 is enough up to 98 s, 1 after that
cd /home/user/lantern-engine/one_drop/parts/P4
for i in $(seq 60); do python3 ../../heavy.py ${3:-1} 1 -- python3 full.py draw $1 $2 minutes=8.8 && break; sleep 2; done
