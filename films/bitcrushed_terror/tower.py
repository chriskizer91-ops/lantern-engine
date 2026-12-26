"""the Honeysuckle Tower and its wood (1 km, 245 m tall), from the page "Honeysuckle Tower - Through the looking glass", for the wide shots."""
from place import *
TDATA=os.environ.get('TOWER',os.path.realpath(HERE+'/../../places/ready/tower'))
if not os.path.exists(TDATA+'/scene.json'):import hollow as _h;_h.unpack('tower')
def tkinds(J):
    K=[]
    for m in J['mats']:
        t=lambda k:int(m[k][1:]) if m.get(k) else -1
        n=m['name'];q=dict(kind=PLAIN,map=t('map'),nrm=t('normal'),bump=-1,cut=m.get('alphaTest') or 0.,col=(m.get('color') or [1,1,1])[:3],em=(0,0,0),rough=m.get('rough') or .8,spec=.03,trans=0.,bk=0.,grp=-1,shade=1.)
        if (m.get('metal') or 0)>.5:q.update(kind=METAL)
        elif q['cut']>0:q.update(kind=LEAF,trans=.5,rough=.7)
        elif 'foliage' in n or 'honey lips' in n or 'coral' in n or 'pollen' in n or 'petals' in n.lower():q.update(kind=LEAF,trans=.45,rough=.5)
        elif n=='bone':q.update(kind=BONE,rough=.6)
        elif n in('crystal','Amethyst heart','Star opal','amethyst','Lilac growth'):q.update(rough=.16,em=(.30,.10,.60) if 'opal' not in n else (.10,.45,.36),grp=2)
        elif n in('lamp','aura','Candle amber','Amber vessel','pane','Violet glass','glowMush','glowWitch','runeWitch'):q.update(em=(2.6,1.25,.42) if n not in('Violet glass','runeWitch','glowWitch','pane') else (1.1,.35,1.9),grp=2)
        if m.get('transparent') and q['kind']==PLAIN and q['grp']<0:q.update(kind=-1)
        K.append(q)
    return K
def tower(verbose=True,**k):return load(TDATA,tkinds(json.load(open(TDATA+'/scene.json'))),.25,1600.,skip=lambda o:o['name'].startswith('Sky of'),flip=lambda k:0 if k in(0,7,8,9) else 1,verbose=verbose,**k)
TU=.25     # block sizes here: 2 = 1 m, 3 = 2 m, 4 = 4 m, 5 = 8 m, 6 = 16 m, 7 = 32 m
DAWN=dict(sun=az(118,20),sunc=(30.,18.,8.5),sunr=.015,sky=(.62,.78,1.45),gnd=(.42,.36,.46),fogc=(.62,.55,.78),sig=.0008,fogh=.010,g=.62,skyglow=.10)
TBOX={2:[((-62,-6,-62),(62,250,62),.45)],3:[((-250,-12,-250),(250,250,250),.45)],4:[((-480,-20,-480),(480,250,440),.40)],5:[((-900,-20,-900),(900,250,520),.36)],6:[((-900,-20,-900),(900,250,520),.32)],7:[((-900,-32,-900),(900,250,520),.26)]}
def tworld(levels=(2,3,4,5,6,7)):
    w=tower(verbose=False);w.mood('morning',**DAWN);w.S.spare[0]=.52;w.S.spare[1]=.42;w.blk={};w.unit=TU;w.reach={2:70.,3:240.,4:470.};light(w,'tower',18,2)
    for L in levels:
        f=f'{TDATA}/cut_{L}.npz'
        if os.path.exists(f):z=np.load(f);w.cubes(L,z['c']);D.wood_putcE(w.w,L,p(f32(z['E'])));w.blk[L]=z['c']
        else:
            t=time.time();c=np.concatenate([w.voxels(L,*b) for b in TBOX[L]]);w.cubes(L,c);w.bakecubes(L,16 if L<5 else 32,2);E=np.zeros((len(c),54),np.float32);D.wood_getcE(w.w,L,p(E));np.savez(f,c=c,E=E);w.blk[L]=c;print('tower blocks',L,len(c),f'{time.time()-t:.0f}s',flush=True)
    w.gain(2,.5);w.commit();return w
