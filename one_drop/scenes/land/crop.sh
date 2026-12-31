#!/bin/sh
# crop.sh name x0,y0,x1,y1 spp more…  : a piece of the full-size picture, quickly
cd /home/user/lantern-engine/one_drop/scenes/land; n=$1; b=$2; s=$3; shift 3; OMP_NUM_THREADS=${T:-1} nice python3 render.py w=1920 spp=$s name=$n box=$b $* | grep picture; cd /tmp/claude-0/s/325160146313/scratchpad/land; python3 v1.py $n
