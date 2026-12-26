#!/bin/sh
# get everything ready: a few Python parts, the fast painter, and the rendered places
set -e
cd "$(dirname "$0")"
python3 -c "import numpy,scipy,cv2,PIL,OpenImageIO" 2>/dev/null || pip install --break-system-packages -q numpy scipy opencv-python-headless pillow OpenImageIO
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: install it first (apt-get install ffmpeg)"; exit 1; }
mkdir -p build out
cd engine
for n in paint:paint fw:fw sky:sky storm:storm listen:listen shadow:shadow duel:duel; do gcc -O3 -march=native -ffast-math -fopenmp-simd -shared -fPIC -w -o ../build/${n#*:}.so.new ${n%:*}.c -lm -lmvec && mv -f ../build/${n#*:}.so.new ../build/${n#*:}.so; done
cd ..
python3 engine/places.py unpack "$@"
echo "Lantern is ready."
