#!/bin/sh
# everything part P5 still lacks for the final, by N workers of one processor each
cd /home/user/lantern-engine/one_drop; N=${1:-3}; parts/P5/keys.sh $N
while [ $(ls data/parts/P5/far_*.npz 2>/dev/null | grep -v tmp | wc -l) -lt 26 ]; do parts/P5/q.sh 2.0 1 python3 parts/P5/paint.py far; done
parts/P5/film.sh 3015 3902 $N; FILM=final python3 film.py strip P5; FILM=final python3 film.py seams P5
