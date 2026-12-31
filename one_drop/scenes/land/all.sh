#!/bin/sh
# everything after the ground is built: the fog, the still, and the lower one on the way up.   python3 ../../heavy.py 3 3 -- sh all.sh
set -e; cd /home/user/lantern-engine/one_drop/scenes/land; unset FOGK
python3 fogbuild.py sheet light
python3 render.py w=1920 spp=16 name=full
python3 render.py w=1920 spp=16 name=low ex=1.38 ey=-9.96 ez=3.94 pitch=13.5 az=152
