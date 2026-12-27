"""where everything is. Christopher's game stays in its own private repo: this folder only reads it."""
import os,sys
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.path.join(HERE,'build')
def _find():
    for p in (os.environ.get('WITCH_WAY'),os.path.join(HERE,'..','..','ww3d'),os.path.join(HERE,'..','..','follow-me-down-witch-way')):
        if p and os.path.exists(os.path.join(p,'versions','3d','Follow Me Down Witch Way 3D.html')): return os.path.abspath(p)
    sys.exit('Set WITCH_WAY= to a folder holding the game (its branch witch-way-3d, with versions/3d inside).')
WW=_find(); V3=os.path.join(WW,'versions','3d'); GAME=os.path.join(V3,'Follow Me Down Witch Way 3D.html')
SONG=os.path.join(WW,'game','music','moonlit_forest_path_1.mp3'); TITLES=os.path.join(WW,'witch_game_assets','title')
