# helper: python3 mk.py  -> writes request json files
import json
D='/tmp/claude-0/s/342291951561/scratchpad/lands/'
EA='/home/user/chriskizer91-ops/io-and-kore-lighting-the-alters-/play/'
AL='/home/user/chriskizer91-ops/altars-of-thariea-/build/'
def op(n,page,q='',click=None,W=1280,H=544): json.dump(dict(page=page,query=q,click=click,W=W,H=H),open(D+n+'.open.json','w'))
def sh(n,shots): json.dump(dict(shots=[dict(js=j,out=D+'pics/'+k+'.jpg') if k[0]!='_' else dict(js=j) for k,j in shots]),open(D+n+'.shots.json','w'))
for r in ['heartisle','frostcrown','glass','harvest','heartwood','mesas','northwood','stormwall','bogmire','mirrormere']:
    op('r-'+r,EA+'region-%s.html'%r,'#auto-laptop')
op('home11',EA+'eleven-altars.html','','[data-q=laptop]')
for c in ['mirrormere','bogmire','heartwood']: op('c-'+c,EA+'chapter-%s.html'%c,'','[data-q=laptop]')
op('mere',AL+'mirrormere.html','?test&preset=laptop')
op('isle',AL+'home-isle.html','?test&preset=laptop')
info="JSON.stringify({sp:L.M().world.SPAWN,wl:L.M().world.WL,sites:(L.M().world.D||{}).sites})"
sh('r-heartisle',[('_i',info),
 ('hi-keep-high','L.orbit(40,-240,0.35,330,120,5,42)'),
 ('hi-keep-low','L.orbit(40,-240,0.1,150,3.5,14,48)'),
 ('hi-altar','L.orbit(40,-240,0.35,26,6,8,52)'),
 ('hi-towers','L.orbit(40,-240,2.4,170,34,10,35)'),
 ('hi-hall','L.put(40,-190);L.cam([40,L.g(40,-172)+3,-172],[40,L.g(40,-240)+9,-240],55);L.go()')])
sh('r-frostcrown',[('_i',info),
 ('fc-wide','L.orbit(-320,610,0.6,520,150,0,45)'),
 ('fc-peaks','L.put(-120,260);L.cam([-120,L.g(-120,260)+60,260],[680,L.g(680,-40)+40,-40],45);L.go()'),
 ('fc-obs','L.orbit(-900,580,1.9,260,70,10,45)')])
sh('r-mesas',[('_i',info),
 ('me-temple','L.orbit(340,900,0.7,46,7,5,48)'),
 ('me-canyon','L.orbit(340,900,3.6,620,150,-20,45)'),
 ('me-rim','L.put(0,0);L.cam([-300,L.g(-300,-300)+90,-300],[700,L.g(700,500)-40,500],45);L.go()')])
sh('r-glass',[('_i',info),('gl-wide','L.orbit(490,-400,0.8,420,90,0,45)'),('gl-dunes','L.orbit(490,-400,4.0,90,10,6,45)')])
sh('r-stormwall',[('_i',info),('sw-cliffs','L.put(20,-1500);L.cam([520,70,-900],[60,60,200],45);L.go()'),('sw-cliffs2','L.put(20,-1500);L.cam([300,16,-1500],[40,60,-1000],50);L.go()')])
sh('r-harvest',[('_i',info),('ha-fields','L.put(180,0);L.cam([620,L.g(620,-500)+130,-500],[0,L.g(0,200),200],45);L.go()'),('ha-mill','L.orbit(180,0,2.6,42,4,9,45)')])
sh('r-heartwood',[('_i',info),('hw-high','L.orbit(140,380,0.9,420,150,0,45)'),('hw-town','L.orbit(140,380,0.2,70,16,3,48)'),('hw-lake','L.put(540,580);L.cam([540,L.g(540,580)+6,580],[573,L.g(573,717)+4,717],50);L.go()')])
sh('r-northwood',[('_i',info),('nw-high','L.put(0,0);L.cam([500,L.g(500,-500)+140,-500],[0,L.g(0,0),0],45);L.go()')])
sh('r-bogmire',[('_i',info),('bo-high','L.orbit(-960,-330,0.9,420,120,0,45)'),('bo-low','L.orbit(-960,-330,2.4,120,5,4,48)')])
sh('mere',[('_i',"JSON.stringify({sp:L.M().world.SPAWN,marks:(L.M().marks.list||[]).map(i=>[i.name,+i.x.toFixed(1),+i.z.toFixed(1),+(i.y||0).toFixed(1)])})"),
 ('mm-altar','L.orbit(46.7,-1.3,-1.1,38,5,5,45)'),
 ('mm-altar-far','L.orbit(46.7,-1.3,1.7,120,10,5,38)'),
 ('mm-high','L.put(46,-1);L.cam([330,150,260],[20,0,-30],45);L.go()'),
 ('mm-lodge','L.orbit(285,-48.8,1.75,45,6,3,45)'),
 ('mm-stones','L.orbit(-191,112.7,-2.2,11,2.2,1.8,50)'),
 ('mm-shore','L.put(166,-46);L.cam([-150,6,60],[60,14,-20],40);L.go()')])
