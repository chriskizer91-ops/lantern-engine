#!/bin/bash
# usage: slot.sh command...   waits for one of two drawing slots, so that 4 processors are not fought over
D=$(dirname "$0"); while :; do for n in 1 2; do exec 9>"$D/slot$n.lock"; if flock -n 9; then "$@"; exit $?; fi; exec 9>&-; done; sleep 1; done
