#!/bin/sh
# everything from nothing to the two pictures. big steps go through the queue (../../heavy.py GB CORES -- …)
cd "$(dirname "$0")"; Q="python3 ../../heavy.py"
# --- real data (2MRS package + groups from GitHub copies, Cosmicflows-4 groups; see README in data/web/gh) ---
python3 real.py                                        # 210,539 real galaxies with places, fingers of god folded up
python3 sprites_get.py 420 && python3 sprites.py && python3 sprites_ok.py     # photographs of near galaxies
# --- 12: a universe of our own ---
$Q 4 3 -- python3 pm.py run web384 600 384 768 11 32   # 335 s
$Q 3.2 3 -- python3 lib.py prep web384 768 3           # 60 s
python3 gals.py web384 .02                             # galaxies in it
python3 desi.py                                        # compare with real DESI galaxies (needs desi_ngc.fits)
$Q 2 2 -- python3 seek.py web384 200                   # look for the knot and the view
$Q 2.2 3 -- python3 draw12.py 196304 182 220 full12 1920 6                    # 166 s
python3 match.py 196304 182 220 300 500
# look12b.py is the first version; it also makes the grains (full12_s_1.3_0.08.npy) that look12c.py uses
python3 look12b.py full12 old12 toe=.03 kg=.2 ks=.3 b1=.1 b2=.9 al=.36 b4=.9 b5=.35 b6=.2 kh=.42 hp=1.28 sat=1.2 dim=.85 nr=.004 np=.7 nb=11 n2=.5
python3 look12c.py 12_cosmic_web                       # the still: 20 s the first time, then 3 s
python3 trace.py                                       # paths of the five threads → match.json
# --- 11: our own neighbourhood ---
$Q 1.4 2 -- python3 local.py fit 26                    # ripples that grow into the real galaxy map: 164 s
$Q 4 3 -- python3 local.py run 384 768                 # 350 s
$Q 3.2 3 -- python3 lib.py prep local384 768 3         # 79 s
python3 gals.py local384 .06
$Q 2.2 2 -- python3 draw11.py cube f11 1920 5
python3 heroes_get.py && $Q 1.5 1 -- python3 heroes.py   # large photographs of the near galaxies: 41 s and 88 s
python3 near11.py                                      # every far galaxy in the frame, once: 4 s
python3 river11.py 11_superclusters                    # the still: 10 s the first time, then 2 s (look11.py was the first version)
python3 facts11.py                                     # the numbers for the report
