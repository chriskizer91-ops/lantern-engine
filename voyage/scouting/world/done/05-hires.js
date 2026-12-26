// cost at 1920x816: 9 sub-pictures without msaa, day light
const look=req('look.js'),shots=req('shots.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.6},code:look(look.moods.day).code});const f=S.f;log('load',f.load,f.errs);
const list={high10km:{...shots.high,y:10000,z:30720+2000},ship500:{...shots.leaf,h:500,pitch:-.3},forestfloor:{x:14420,z:9940,h:1.7,pitch:-.02,yaw:.18,fov:50},water:{x:44257,z:11841,h:4,pitch:-.05,yaw:1.03,fov:45}};
for(const k in list){const a=Date.now(),c=cpu();const r=await f.shot(list[k],'hi-'+k+'.jpg',{n:9});log(k,'wall',Date.now()-a,'cpu',(cpu()-c).toFixed(1),{n:r.n,settle:r.ms,times:r.times,tris:r.tris,wood:r.wood,pending:r.pending})}
log('load average',fs.readFileSync('/proc/loadavg','utf8'));log(f.errs);
