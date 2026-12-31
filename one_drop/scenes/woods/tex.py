"""the flat scans (bark, leaves, pebbles) at 2k → data/woods/tex/<name>/"""
import sys,os;sys.path.insert(0,'/home/user/lantern-engine/one_drop');import fetch
D=fetch.D+'/woods/tex/'
for n in'bark_brown_02 bark_brown_01 bark_willow_02 forest_leaves_03 dry_decay_leaves ganges_river_pebbles'.split():
    j=fetch.S.get('https://api.polyhaven.com/files/'+n,timeout=60).json()
    for k in('Diffuse','Displacement','nor_gl','Rough'):
        if k in j:fetch.get(j[k]['2k']['jpg']['url'],f'{D}{n}/{k}.jpg')
