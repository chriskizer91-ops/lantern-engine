# everything from nothing, in order (about 1 h 20 min of two processors, 4.3 GB at the most)
cd /home/user/lantern-engine/one_drop/scenes/flower
mkdir -p ../../data/flower/hdri ../../data/flower/maps ../../data/flower/r
[ -s ../../data/flower/hdri/misty_pines_4k.hdr ] || curl -sf -A film-stills-script -o ../../data/flower/hdri/misty_pines_4k.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/misty_pines_4k.hdr
python3 grow.py coarse; python3 grow.py                          # the plant (a light one for working things out, a fine one for the picture)
python3 maps.py skins; python3 maps.py world -76.5               # veins and wear; the light of the woods
python3 drop.py 27 quick; python3 caustic.py coarse              # the drop finds its shape; the light it throws
python3 dew.py; python3 glints.py drop coarse; python3 glints.py flower coarse
sh passes.sh drop drop4 10; sh passes.sh flower flower4 8        # the pictures, sixteen light paths a pixel at a time
[ -d ../../data/flower/r/dropbox ] && sh develop.sh || { python3 finish.py joined drop4 01_drop exposure=.66 contrast=1.42 colour=1.25; python3 finish.py joined flower4 02_flower exposure=.70 contrast=1.42 colour=1.25; }
