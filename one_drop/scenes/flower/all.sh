# everything from nothing, in order (about 45 min of two processors, 4.5 GB at the most). use new names for drop7 / flower7: old passes are never drawn again
cd /home/user/lantern-engine/one_drop/scenes/flower
mkdir -p ../../data/flower/hdri ../../data/flower/maps ../../data/flower/r
[ -s ../../data/flower/hdri/rainforest_trail_4k.hdr ] || curl -sf -A film-stills-script -o ../../data/flower/hdri/rainforest_trail_4k.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/rainforest_trail_4k.hdr
python3 grow.py coarse; python3 grow.py                          # the plant (a light one for working things out, a fine one for the picture)
python3 maps.py skins; python3 maps.py world -101.2              # veins and wear; the light of the woods
NUMBA_NUM_THREADS=1 python3 drop.py 17 quick wall=.78; python3 caustic.py   # the drop finds its shape (one processor is faster than four when others are working); the light it throws
python3 dew.py coarse; python3 dew.py; python3 glints.py drop coarse; python3 glints.py flower coarse
sh passes.sh drop drop7 12; sh passes.sh flower flower7 10       # the pictures, sixteen light paths a pixel at a time
sh develop.sh
