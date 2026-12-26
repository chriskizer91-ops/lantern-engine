#!/bin/bash
# opens the patched game page on 7711 inside a slot
cd /tmp/claude-0/s/342291951561/scratchpad/witches; curl -s http://127.0.0.1:7711/quit >/dev/null
(setsid nohup node daemon.js "file://$PWD/home-isle-director.html?test&preset=laptop&cap=off" 7711 960 408 > d7711.log 2>&1 9>&- &)
for i in $(seq 1 120); do grep -q ready d7711.log 2>/dev/null && break; sleep 0.5; done
curl -s --max-time 280 --data-binary @game1.js http://127.0.0.1:7711/
