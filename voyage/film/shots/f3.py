# f3: see lib/tower/shots.py (the shot) and lib/tower/tset.py (the place). python3 shots/f3.py --W 1920 --H 816 --n 4 --every 1 --out out/final
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../lib/tower')
from run import main
main('f3')
