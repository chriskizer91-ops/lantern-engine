#!/bin/sh
# gets the moonlit studio ready. Needs ../terror/build.sh once before (light tracing and grain removal, free and open)
set -e
cd "$(dirname "$0")"; mkdir -p build/enlarger; T=../terror/build
[ -e $T/embree/lib ] && [ -e $T/oidn/lib ] || sh ../terror/build.sh
python3 -c "import ncnn,onnxruntime" 2>/dev/null || pip install --break-system-packages -q ncnn onnxruntime
[ -e build/enlarger/realesrgan-x4plus.bin ] || { curl -sL -o build/enlarger/z.zip https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-ubuntu.zip; python3 -c "import zipfile;z=zipfile.ZipFile('build/enlarger/z.zip');[open('build/enlarger/'+n.split('/')[-1],'wb').write(z.read(n)) for n in z.namelist() if 'realesrgan-x4plus.' in n]"; rm build/enlarger/z.zip; }
[ -e build/enlarger/depth.onnx ] || curl -sL -o build/enlarger/depth.onnx https://github.com/fabio-sim/Depth-Anything-ONNX/releases/download/v2.0.0/depth_anything_v2_vits_dynamic.onnx
mkdir -p build/fonts; [ -e build/fonts/jacquard24.ttf ] || curl -sfL -o build/fonts/jacquard24.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/jacquard24/Jacquard24-Regular.ttf   # open licence (OFL): the finer sister of the game's own title lettering
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -I$T/embree/include -I$T/oidn/include -o build/moon.so.new engine/moon.cpp -L$T/embree/lib -L$T/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/../../terror/build/embree/lib:$ORIGIN/../../terror/build/oidn/lib' && mv -f build/moon.so.new build/moon.so
echo "The moonlit studio is ready."
