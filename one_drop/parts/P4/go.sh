#!/bin/sh
# sh go.sh from to      draws what is missing. ROUGH=<folder> draws into another folder first
cd /home/user/lantern-engine/one_drop/parts/P4
for i in 1 2 3 4 5 6; do python3 ../../heavy.py 2.4 2 -- python3 run.py $1 $2 minutes=8.7 && break; done
