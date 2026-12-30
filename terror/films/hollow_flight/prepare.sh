#!/bin/sh
# a fresh machine gets ready to draw the flight: libraries, the Hollow, the painter that can go under water.   sh prepare.sh
set -e
cd "$(dirname "$0")"; F="$PWD"; T="$(cd ../.. && pwd)"
[ -e "$T/build/embree/lib" ] && [ -e "$T/places/ready/hollow/scene.json" ] || sh "$T/build.sh"
S="$T/build/flight"; mkdir -p "$S/films" "$S/build" "$S/pics"
for d in engine creatures films/bitcrushed_terror; do rm -rf "$S/$d"; cp -r "$T/$d" "$S/$d"; done; ln -sfn "$T/places" "$S/places"
ln -sfn "$T/build/embree" "$S/build/embree"; ln -sfn "$T/build/oidn" "$S/build/oidn"; ln -sfn "$T/build/listen.so" "$S/build/listen.so"
cp hollow/base.py hollow/fine.npz "$S/"; cp hollow/wood_underwater.cpp "$S/engine/wood.cpp"
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -I"$T/build/embree/include" -I"$T/build/oidn/include" -o "$S/build/wood.so" "$S/engine/wood.cpp" -L"$T/build/embree/lib" -L"$T/build/oidn/lib" -lembree4 -lOpenImageDenoise -Wl,-rpath,"$T/build/embree/lib:$T/build/oidn/lib"
echo "The flight is ready to be drawn."
