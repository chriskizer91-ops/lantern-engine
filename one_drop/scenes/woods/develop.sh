# the look of the finished still. develop.sh TAG NAME [more settings]
cd /home/user/lantern-engine/one_drop/scenes/woods; T=$1;N=$2;shift 2;SUNF=${SUNF:-sun_z.npz} python3 mist.py $T $N sung=.72 sunb=.40 contrast=1.33 colour=1.25 ar=.48 ag=.40 ab=1.35 glint=20 near=.5 low=.003 sky=.5 thick=.010 sun=70 amb=.18 ev=.0 g=.62 $*
