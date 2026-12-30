#!/bin/bash
# run.sh NAME < code : hand a job to the open Hollow and wait
cd /tmp/claude-0/s/937269759220/scratchpad/hollow; mkdir -p scripts; cat > scripts/$1.py; rm -f jobs/$1.log; cp scripts/$1.py jobs/.$1.tmp; mv jobs/.$1.tmp jobs/$1.py
for i in $(seq 1 ${2:-550}); do [ -f jobs/$1.log ] && break; sleep .2; done; cat jobs/$1.log 2>/dev/null || echo "still running"
