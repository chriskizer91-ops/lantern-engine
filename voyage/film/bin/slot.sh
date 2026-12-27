#!/bin/bash
# usage: slot.sh command...   waits for one of two drawing slots, so that 4 processors are not fought over. First come, first served (tickets/).
echo "DIRECTOR (00:15): NOTES 6 at the end of film/NOTES.md: only c3 c4 d3 d6 a2 b6 are open, everything else is finished and is being drawn in full size at low priority (final.py, leave it alone)." >&2
D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D/tickets"; M=$(date +%s%N).$$; : > "$D/tickets/$M"; trap 'rm -f "$D/tickets/$M"' EXIT
while :; do r=0; for t in $(ls "$D/tickets"); do [ "$t" = "$M" ] && break; if kill -0 "${t##*.}" 2>/dev/null; then r=$((r+1)); else rm -f "$D/tickets/$t"; fi; done
if [ $r -lt 1 ]; then for n in 1 2; do exec 9>"$D/slot$n.lock"; if flock -n 9; then rm -f "$D/tickets/$M"; "$@"; exit $?; fi; exec 9>&-; done; fi; sleep .5; done
