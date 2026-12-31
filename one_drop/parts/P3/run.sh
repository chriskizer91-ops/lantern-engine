#!/bin/sh
# the whole part; carries on where it stopped.   python3 ../../heavy.py 2.5 2 -- sh run.sh      (first, once: python3 ../../heavy.py 2.5 2 -- python3 ground3.py)
cd "$(dirname "$0")"; export NUMBA_NUM_THREADS=${HEAVY_CORES:-2} OMP_NUM_THREADS=${HEAVY_CORES:-2}
MINUTES=${LANDMIN:-5} python3 frame.py land; MINUTES=${DRAWMIN:-9} python3 frame.py draw
