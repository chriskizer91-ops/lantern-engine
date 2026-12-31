#!/bin/sh
# P6 at full size: draws what is missing in final/P6, with one processor at a time; several may run side by side.  sh parts/P6/job.sh [which quarter to begin with, 0 to 3] [a=from b=to, seconds]
cd "$(dirname "$0")"
while :; do
  python3 ../../heavy.py ${GB:-1.9} 1 -- env FILM=final python3 final.py go ${1:-0} minutes=9 $2 $3 > /tmp/P6_final_${1:-0}.log 2>&1
  cat /tmp/P6_final_${1:-0}.log
  grep -q 'left 0' /tmp/P6_final_${1:-0}.log && break
  grep -q '^drew' /tmp/P6_final_${1:-0}.log || break
  grep -q 'drew 0' /tmp/P6_final_${1:-0}.log && sleep 60
done
