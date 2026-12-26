#!/bin/sh
# the deep-water studio: ray tracing and grain removal, both free and open (Apache 2.0)
set -e
cd "$(dirname "$0")"; mkdir -p build
[ -e build/embree ] || { mkdir -p build/embree; curl -sL https://github.com/RenderKit/embree/releases/download/v4.3.3/embree-4.3.3.x86_64.linux.tar.gz | tar xz -C build/embree; }
[ -e build/oidn ] || { mkdir -p build/oidn; curl -sL https://github.com/RenderKit/oidn/releases/download/v2.3.3/oidn-2.3.3.x86_64.linux.tar.gz | tar xz -C build/oidn --strip-components=1; }
g++ -O3 -march=native -ffast-math -shared -fPIC -pthread -o build/sculpt.so.new engine/sculpt.cpp && mv -f build/sculpt.so.new build/sculpt.so
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -Ibuild/embree/include -Ibuild/oidn/include -o build/deep.so.new engine/deep.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f build/deep.so.new build/deep.so
echo "deep studio ready"
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -Ibuild/embree/include -Ibuild/oidn/include -o build/wood.so.new engine/wood.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f build/wood.so.new build/wood.so
echo "forest studio ready"
