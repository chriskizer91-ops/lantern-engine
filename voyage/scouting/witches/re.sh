#!/bin/bash
# reopen the stage on a port at a size: re.sh port W H
curl -s http://127.0.0.1:$1/quit >/dev/null; cd /tmp/claude-0/s/342291951561/scratchpad/witches
(setsid nohup node daemon.js "file://$PWD/stage.html" $1 $2 $3 > d$1.log 2>&1 &)
for i in $(seq 1 60); do grep -q ready d$1.log 2>/dev/null && break; sleep 0.5; done
