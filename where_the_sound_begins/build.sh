#!/bin/sh
# get this film's painter ready: a free compiler for the light (Intel ISPC, BSD), then both halves of the painter
set -e
cd "$(dirname "$0")"; mkdir -p build out
python3 -c "import numpy,scipy,cv2,PIL" 2>/dev/null || pip install --break-system-packages -q numpy scipy opencv-python-headless pillow
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: install it first (apt-get install ffmpeg)"; exit 1; }
[ -x build/ispc/bin/ispc ] || { mkdir -p build/ispc; curl -sSL https://github.com/ispc/ispc/releases/download/v1.27.0/ispc-v1.27.0-linux.tar.gz | tar xz -C build/ispc --strip-components=1; }
grep -q avx512f /proc/cpuinfo && T=avx512skx-x16 || T=avx2-i32x8
build/ispc/bin/ispc -O3 --opt=fast-math --target=$T --pic -Iengine -o build/light.o -h build/light_ispc.h engine/light.ispc --woff
g++ -O3 -march=native -ffast-math -shared -fPIC -w -Iengine -Ibuild -o build/painter.so.new engine/strokes.cpp build/light.o
mv -f build/painter.so.new build/painter.so
echo "The painter is ready."
