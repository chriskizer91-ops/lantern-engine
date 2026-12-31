# sh final.sh FROM TO [WORKERS] : the full-size frames between two moments that are not there yet, through the queue, nine minutes at a time, until all are there. carries on where it stopped
cd /home/user/lantern-engine/one_drop/parts/P8; export FILM=final MINUTES=9; N=${3:-2}; A=$1; B=$2; L=${LOG:-/tmp/p8_final}
for r in $(seq 1 40); do
  for i in $(seq 0 $((N-1))); do python3 ../../heavy.py ${GB:-2.6} 1 -- python3 -u run.py $i/$N $A:$B >> $L$i.log 2>&1 & done; wait
  python3 - $A $B <<'P' && break
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop');import film
m=[n for n in film.span('P8') if float(sys.argv[1])<=film.at(n)<=float(sys.argv[2]) and not film.have('P8',n)];print('missing',len(m),flush=True);sys.exit(bool(m))
P
done
