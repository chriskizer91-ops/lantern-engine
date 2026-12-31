# proof that needs.txt is complete: a copy of only those files (hard links), and one tiny job against it with everything else out of sight.   sh prove.sh SCRATCHDIR
cd /home/user/lantern-engine/one_drop; T=$1; rm -rf $T/od; mkdir -p $T/od/data; for d in *.py facts.json scenes parts; do cp -r $d $T/od/ ; done
while read f; do mkdir -p $T/od/data/$(dirname $f); ln data/$f $T/od/data/$f 2>/dev/null || cp data/$f $T/od/data/$f; done < parts/P2/needs.txt
cd $T/od; strace -f -e trace=openat -o $T/trace.txt python3 parts/P2/fkeys.py 33.7 w=320 passes=2 spp=1 2>&1 | tail -3
grep -v ENOENT $T/trace.txt | grep -o '"[^"]*lantern-engine/one_drop/data[^"]*"' | sort | uniq -c | head; ls -la $T/od/data/parts/P2/fk; rm -rf $T/od $T/trace.txt
