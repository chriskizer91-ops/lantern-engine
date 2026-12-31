# P2 from nothing, in order. Every step carries on where it stopped; run it again until it says 'complete'
cd /home/user/lantern-engine/one_drop/parts/P2; Q="python3 ../../heavy.py"
python3 far_trunks.py; python3 trees.py                                 # places of the far trunks of still 03; my trees (seconds)
$Q 5 3 -- python3 keys.py 960 402 8 3 30.1 31.7 33.2 34.6 36.0          # the wood of still 03 photographed from further back
$Q 2 2 -- python3 make.py land min=9                                    # the land's light, every second frame
$Q 2 2 -- python3 make.py draw 27.5 59 min=9.5                          # the frames → rough/P2 (about three turns)
# to draw a stretch again after a change: python3 make.py draw T0 T1 again, or write 'first last' (frame numbers) into data/parts/P2/redo.txt and call draw
# second round (after the two viewers): wood.py billows() = shaped clouds 43.2 to 52 s, NEAR/veil/_more = my trees stay longer at the lower right, quieten() = the white gap at the far left, 30 to 35.5 s
# $Q 2 2 -- python3 make.py draw 43.2 51.99 again min=9.5      the frames as they were before are in data/parts/P2/before/
