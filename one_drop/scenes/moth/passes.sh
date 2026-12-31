# sh passes.sh eye|whole NAME PASSES SPP [more settings]: full pictures, pass after pass, in turns of nine minutes through the queue
cd /home/user/lantern-engine/one_drop/scenes/moth; K=$1; N=$2; P=$3; S=$4; shift 4
for i in 1 2 3 4 5 6; do n=$(ls ../../data/moth/r/$N/[0-9]*.exr 2>/dev/null | wc -l); [ "$n" -ge "$P" ] && break; python3 ../../heavy.py 6.6 2 -- python3 shot.py $K w=1920 spp=$S raw passes=$P minutes=9 out=$N "$@"; done
python3 ../../heavy.py 2.5 1 -- python3 glints.py $N
