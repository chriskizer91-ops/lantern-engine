#!/bin/sh
# get his studio ready: python parts, light tracing and grain removal (both free and open, Apache 2.0), the painter, the listener, the two places
set -e
cd "$(dirname "$0")"; mkdir -p build out
python3 -c "import numpy,scipy,cv2,PIL,skimage" 2>/dev/null || pip install --break-system-packages -q numpy scipy opencv-python-headless pillow scikit-image
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: install it first (apt-get install ffmpeg)"; exit 1; }
[ -e build/embree/lib ] || { mkdir -p build/embree; curl -sL https://github.com/RenderKit/embree/releases/download/v4.3.3/embree-4.3.3.x86_64.linux.tar.gz | tar xz -C build/embree; }
[ -e build/oidn/lib ] || { mkdir -p build/oidn; curl -sL https://github.com/RenderKit/oidn/releases/download/v2.3.3/oidn-2.3.3.x86_64.linux.tar.gz | tar xz -C build/oidn --strip-components=1; }
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Ibuild/embree/include -Ibuild/oidn/include -o build/wood.so.new engine/wood.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib' && mv -f build/wood.so.new build/wood.so
gcc -O3 -march=native -ffast-math -fopenmp-simd -shared -fPIC -w -o build/listen.so.new engine/listen.c -lm -lmvec && mv -f build/listen.so.new build/listen.so
python3 engine/hollow.py unpack
echo "The Terror's studio is ready."
