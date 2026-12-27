"""what the things in the pine captures are made of (d4, d6)"""
import re
PLAIN,LEAF,WATER=0,1,2
SKIP=re.compile(r'Daylight|Woodlight|smoke|hill lights|^Sea$|Hollow light|example-life|Water',re.I)
WOODY=re.compile(r'^Ground|Scree|Exposed|Nurse|Outcrop|Deadfall|Bracket|Lantern beds|altar|owl|/giant|/snag|/stump|/boulder|/stone|/kit|/pebbles|/barkflake|/twig|/cone|/lean|/bridge|/poolstone|/brook|/mound|/bracket|/toadstool|/chanterelle|/snail|/feather|/cap|/lichen|/perch|/beetle|/ant|/woodlouse|/resin',re.I)
def kind(o,extra=None):
    n=o['name'].split(' < ')[0]
    if SKIP.search(n) or not o['painted'] or (n=='?' and o['transparent']):return None
    if extra is not None:
        k=extra(n,o)
        if k is not False:return k
    if n.startswith('Ground'):return dict(kind=PLAIN,rough=.92,spec=.02)
    if re.search(r'/pine\|',n):return dict(kind=PLAIN,cut=.5,rough=.85,trans=.0)
    if re.search(r'/moss|/velvet|Pocket moss|/tuft|/club',n):return dict(kind=LEAF,cut=.5,trans=.25,rough=.85,col=(.80,.80,.70))
    if WOODY.search(n):return dict(kind=PLAIN,cut=.5,rough=.75)
    if 'silhouettes' in n:return dict(kind=PLAIN,cut=.5,rough=.8)
    if n.startswith('Grove') or n.startswith('Tree boughs'):return dict(kind=LEAF,cut=.5,trans=.35,rough=.7,shade=.75)
    return dict(kind=LEAF,cut=.5,trans=.45,rough=.6)
