#!/bin/bash
# bash work.sh NAME A B [A B …]     draws the pictures A … B-1 of each piece, packs them, uploads them. Run it again and it carries on.
# NAME (helper-1, helper-2 …) is the branch this helper uploads to. What the film needs stands in film.conf, nothing here has to be changed.
cd "$(dirname "$0")" || exit 1; R="$PWD"; N="$1"; no() { echo "NOTHING DONE: $1. It goes like this: bash work.sh helper-1 0 70 70 140"; exit 1; }
[[ $N == helper-?* ]] || no "the first word must be a name such as helper-1"; shift; [ $# -ge 2 ] && [ $(($#%2)) = 0 ] || no "after the name come pairs of numbers"
. "$R/film.conf" || exit 1; : "${DRAW:?film.conf must say DRAW}" "${FPS:?film.conf must say FPS}" "${FIRST:?film.conf must say FIRST}" "${LAST:?film.conf must say LAST}"
W=(); while [ $# -ge 2 ]; do [[ $1$2 =~ ^[0-9]+$ ]] || no "$1 $2 are not two numbers"; A=$((10#$1)); B=$((10#$2)); shift 2      # 10#: 070 is seventy
  [ $A -lt $B ] && [ $A -ge $FIRST ] && [ $B -le $LAST ] || no "$A $B is not a piece of this film ($FIRST to $LAST, the smaller number first)"; W+=($A $B); done; set -- "${W[@]}"
CRF="${CRF:-9}"; O="$R/out/pictures"
git config user.name >/dev/null || git config user.name "film helper"; git config user.email >/dev/null || git config user.email "helper@example.invalid"
git fetch -q origin "+refs/heads/$N:refs/remotes/origin/$N" 2>/dev/null      # what this helper has uploaded before, perhaps from another machine
git checkout -q "$N" 2>/dev/null || git checkout -q --no-track -b "$N" "origin/$N" 2>/dev/null || git checkout -q -b "$N" || exit 1; git merge -q --ff-only "origin/$N" 2>/dev/null; mkdir -p pieces "$O"      # git drops empty folders, so they are made here
up() { for w in 5 15 45 120 300 0; do git push -q -u origin "$N" && return 0; sleep $w; done; return 1; }
while [ $# -ge 2 ]; do A=$1; B=$2; shift 2; P=$(printf 'pieces/p%05d_%05d.mkv' "$A" "$B")
  if git cat-file -e "origin/$N:$P" 2>/dev/null; then echo "have $P (to draw it again take another pair of numbers)"; continue; fi
  if ! git cat-file -e "HEAD:$P" 2>/dev/null; then
    (cd "$R" && A=$A B=$B OUT="$O" bash -c "$DRAW") || { echo "FAILED drawing $A $B"; exit 1; }
    for i in $(seq "$A" $((B-1))); do [ -s "$(printf '%s/f%05d.png' "$O" "$i")" ] || { echo "FAILED: picture $i is missing"; exit 1; }; done
    ffmpeg -y -v error -framerate "$FPS" -start_number "$A" -i "$O/f%05d.png" -frames:v $((B-A)) -vf scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$P" || { echo "FAILED packing $A $B"; exit 1; }
    [ "$(stat -c %s "$P")" -lt 95000000 ] || { echo "FAILED: $P is over 95 MB, GitHub takes 100. Use shorter pieces or a higher CRF in film.conf"; rm -f "$P"; exit 1; }
    git add "$P" && git commit -q -m "pictures $A to $B" || { echo "FAILED commit $P"; exit 1; }
  fi
  up || { echo "FAILED upload $P"; exit 1; }
  echo "UPLOADED $P $(date -u +%H:%M) UTC"; for i in $(seq "$A" $((B-1))); do rm -f "$(printf '%s/f%05d.png' "$O" "$i")"; done
done; echo "ALL DONE $N"
