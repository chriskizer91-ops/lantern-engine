#!/bin/sh
# go.sh GB CORES log -- command: run in the queue, in this folder
cd /home/user/lantern-engine/one_drop/scenes/land; g=$1; c=$2; l=$3; shift 4; exec python3 ../../heavy.py $g $c -- "$@" > /tmp/claude-0/s/325160146313/scratchpad/land/$l.log 2>&1
