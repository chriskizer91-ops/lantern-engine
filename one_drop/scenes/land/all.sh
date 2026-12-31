#!/bin/sh
# everything after the ground is built: the fog, the still, the lower one on the way up, and the film look → out/04_land, out/04_land_low.   python3 ../../heavy.py 3 3 -- sh all.sh
# LAND_TMP = where the raw light goes first (a folder that exists)
set -e; cd /home/user/lantern-engine/one_drop/scenes/land; unset FOGK; D=../../data/land; export LAND_TMP=${LAND_TMP:-$D}
python3 fogbuild.py sheet light
python3 sunpath.py
python3 render.py w=1920 spp=16 name=light_04_land
python3 render.py w=1920 spp=16 name=light_04_land_low ex=1.38 ey=-9.96 ez=3.94 pitch=13.5 az=152
[ "$LAND_TMP" = "$D" ] || mv $LAND_TMP/light_04_land*.npy $D/
rm -f $LAND_TMP/light_04_land*.png
for n in 04_land 04_land_low; do python3 finish.py $D/light_$n.npy $n; done
