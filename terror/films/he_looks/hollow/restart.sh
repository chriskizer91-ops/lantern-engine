cd /tmp/claude-0/s/937269759220/scratchpad/hollow
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Ibuild/embree/include -Ibuild/oidn/include -o build/wood.so.new engine/wood.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,$PWD/build/embree/lib:$PWD/build/oidn/lib && mv build/wood.so.new build/wood.so
pkill -f "python3 srv.py"; sleep .5; (nohup python3 srv.py > srv.log 2>&1 &)
