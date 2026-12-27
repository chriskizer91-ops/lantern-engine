#!/bin/sh
# makes everything ready: about 2 minutes and 1.6 GB on disk the first time.  needs python3, g++, gcc, ffmpeg, curl
set -e
cd "$(dirname "$0")"; export NIGHTSHOW_BUILD="${NIGHTSHOW_BUILD:-$PWD/build}"; mkdir -p "$NIGHTSHOW_BUILD"; B="$NIGHTSHOW_BUILD"
python3 -c "import numpy,scipy,cv2,PIL,cairocffi" 2>/dev/null || pip install -q --break-system-packages numpy scipy opencv-python-headless pillow cairocffi
[ -e "$B/ispc/bin/ispc" ] || { echo "fetching the ISPC compiler"; mkdir -p "$B/ispc"; curl -sL https://github.com/ispc/ispc/releases/download/v1.27.0/ispc-v1.27.0-linux.tar.gz | tar xz -C "$B/ispc" --strip-components=1; }
sh engine/build.sh
python3 engine/unpack.py
[ -e "$B/paper.npy" ] && [ -e "$B/salt.npy" ] && [ -e "$B/decals.npy" ] || { echo "making paper, salt and 730 moons"; (cd engine && python3 assets.py); }
[ -e "$B/skies/stars.bin" ] || { echo "painting the night sky"; python3 engine/sky/make.py stars; }
[ -e "$B/sky4k.npy" ] || { echo "painting the Milky Way finer"; python3 engine/sky4k.py; }
echo "ready.  try:  python3 examples/looks.py still 2 7 12 17 22 27 32 37"
