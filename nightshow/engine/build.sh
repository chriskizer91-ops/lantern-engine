#!/bin/sh
# compiles the painter (about 40 seconds). works on processors with and without AVX-512
set -e
cd "$(dirname "$0")"; B="${NIGHTSHOW_BUILD:-$PWD/../build}"; mkdir -p "$B"; export NIGHTSHOW_BUILD="$B"
T=avx2-i32x8; grep -q avx512vl /proc/cpuinfo && T=avx512skx-x16
python3 pre.py
"$B/ispc/bin/ispc" -O3 --opt=fast-math --target=$T --pic -o "$B/paint.o" -h "$B/paint_ispc.h" "$B/paint.ispc" --woff
g++ -O3 -march=native -ffast-math -shared -fPIC -w -I"$B" -o "$B/p.so.new" comp.cpp "$B/paint.o" && mv -f "$B/p.so.new" "$B/p.so"
g++ -O3 -march=native -ffast-math -shared -fPIC -w -pthread -o "$B/sculpt.so.new" whale/sculpt.cpp && mv -f "$B/sculpt.so.new" "$B/sculpt.so"
echo "painter ready ($T)"
