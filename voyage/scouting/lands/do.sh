#!/bin/bash
# do.sh name... : for each, load the page and take its shots (one slot for the whole)
cd /tmp/claude-0/s/342291951561/scratchpad/lands
for n in "$@"; do echo "== $n $(date +%T)"; [ -f $n.open.json ] && curl -s --max-time 420 --data-binary @$n.open.json http://127.0.0.1:7755/open; curl -s --max-time 420 --data-binary @$n.shots.json http://127.0.0.1:7755/list; done; date +%T
