#!/bin/sh
# keeps one worker going until nothing is left.   sh loop.sh GB work.py land      sh loop.sh GB framef.py draw
cd "$(dirname "$0")";export FILM=final;g=$1;shift
for i in $(seq 60);do o=$(python3 ../../heavy.py $g 1 -- python3 "$@" 2>&1);echo "$o";case "$o" in *"left 0"*)exit 0;; *Error*|*error*)sleep 20;;*"made 0"*)sleep 90;;esac;sleep 1;done
