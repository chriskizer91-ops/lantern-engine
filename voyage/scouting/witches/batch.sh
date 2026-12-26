#!/bin/bash
# batch.sh port file...  one slot, many scripts
exec /tmp/claude-0/s/342291951561/scratchpad/bin/slot.sh bash -c 'P=$1;shift;for f in "$@";do echo "== $f";curl -s --max-time 280 --data-binary @$f http://127.0.0.1:$P/;done' _ "$@"
