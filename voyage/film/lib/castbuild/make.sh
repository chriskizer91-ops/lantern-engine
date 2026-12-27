#!/bin/sh
# sh make.sh            the painter's own source + sheer cloth  ->  castbuild/wood.so
# sh make.sh NAME SRC   another copy of wood.cpp + sheer cloth  ->  castbuild/NAME/wood.so
set -e; cd "$(dirname "$0")"; H=$PWD; O=$H${1:+/$1}; mkdir -p $O; [ -e $O/embree ] || ln -s $H/embree $O/embree; [ -e $O/oidn ] || ln -s $H/oidn $O/oidn
python3 patch.py "${2:-/tmp/claude-0/s/342291951561/scratchpad/painter/terror/engine/wood.cpp}" $O
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Iembree/include -Ioidn/include -o $O/wood.so.new $O/wood.cpp -Lembree/lib -Loidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f $O/wood.so.new $O/wood.so && echo built $O/wood.so
