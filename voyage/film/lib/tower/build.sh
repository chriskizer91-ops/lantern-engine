cd $(dirname $0); python3 compose.py || exit 1
B=/tmp/claude-0/s/342291951561/scratchpad/painter/terror/build; g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -I$B/embree/include -I$B/oidn/include -o wood.so.new wood.cpp -L$B/embree/lib -L$B/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,$B/embree/lib:$B/oidn/lib && mv -f wood.so.new libpaint.so
