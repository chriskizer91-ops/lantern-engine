#!/bin/sh
# my own painter: patch.py makes wood.cpp out of the painter's, then it is compiled
set -e
cd "$(dirname "$0")"; python3 patch.py
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Ibuild/embree/include -Ibuild/oidn/include -o build/wood.so.new wood.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f build/wood.so.new build/wood.so && echo ok
