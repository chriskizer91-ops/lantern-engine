#!/bin/bash
# run.sh PORT MOOD  (env passes through): restart that set
cd /tmp/claude-0/s/937269759220/scratchpad/aether; curl -s -m 5 --noproxy '*' -d '{"quit":1}' http://127.0.0.1:$1/ >/dev/null; sleep 1
(setsid node serve.js $1 $2 > s$1.log 2>&1 &); for i in $(seq 40); do grep -q "ready\|FAIL" s$1.log && break; sleep 1; done; cat s$1.log
