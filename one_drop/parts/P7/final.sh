#!/bin/sh
# sh final.sh web|cells K/N     draws share K of N of what is still missing, in jobs of at most 9 minutes through the queue, until all is there. the same command carries on
cd "$(dirname "$0")"; export FILM=final
if [ "$1" = web ]; then A=193; B=206.4; GB=1.8; export WEB_THIN=1; else A=206.4; B=221; GB=4.4; export WEB_THIN=1; fi
i=0; while [ $i -lt 25 ] && [ "$(python3 draw.py missing $2 $A $B)" != 0 ]; do python3 ../../heavy.py $GB 1 -- python3 draw.py all $2 $A $B; i=$((i+1)); done
echo "$1 $2 finished, still missing: $(python3 draw.py missing $2 $A $B)"
