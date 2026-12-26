#!/bin/sh
# draws a list of shots and carries on where it left off if it stops.   sh tools/draw.sh LOG shot shot ...     two at once is the most for 2 processors and 8 GB
L=$1; shift; cd "$(dirname "$0")/../films/${FILM:-bitcrushed_terror}"
for i in 1 2 3 4 5 6; do python3 film.py go "$@" >> "$L" 2>&1 && break; sleep 3; done
echo FINISHED >> "$L"
