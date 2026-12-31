# passes.sh drop|flower OUT PASSES : full pictures, pass after pass, in turns of nine minutes through the queue
cd /home/user/lantern-engine/one_drop
for i in 1 2 3 4 5; do n=$(ls data/flower/r/$2/[0-9]*.exr 2>/dev/null | wc -l); [ "$n" -ge "$3" ] && break; python3 heavy.py 4.5 2 -- python3 scenes/flower/scene.py $1 spp=16 raw passes=$3 minutes=${5:-9} out=$2 $4; done
