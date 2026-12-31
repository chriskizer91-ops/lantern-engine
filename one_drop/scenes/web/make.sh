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
python3 look12b.py full12 12_cosmic_web toe=.03 kg=.2 ks=.3 b1=.1 b2=.9 al=.36 b4=.9 b5=.35 b6=.2 kh=.42 hp=1.28 sat=1.2 dim=.85 nr=.004 np=.7 nb=11 n2=.5
python3 trace.py                                       # paths of the five threads → match.json
# --- 11: our own neighbourhood ---
$Q 1.4 2 -- python3 local.py fit 26                    # ripples that grow into the real galaxy map: 164 s
$Q 4 3 -- python3 local.py run 384 768                 # 350 s
$Q 3.2 3 -- python3 lib.py prep local384 768 3         # 79 s
python3 gals.py local384 .06
$Q 2.2 2 -- python3 draw11.py cube f11 1920 5
python3 look11.py f11 11_superclusters fs=5 kn=.045 fw=1.9 kh=.06 b6=.0 b5=.06 b4=.5 lp=1.55 sn=.55 sf=.17 gf=.17 gn=.7 kg=.018 ks=.33 km=.055 toe=.04 dim=.5
