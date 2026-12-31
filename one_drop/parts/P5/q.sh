#!/bin/sh
# q.sh GB CORES command…   through the queue, at full size
export FILM=final; cd /home/user/lantern-engine/one_drop; g=$1; c=$2; shift 2; [ "$g" = 2.0 ] && g=2.3; exec python3 heavy.py $g $c -- timeout 900 "$@"
