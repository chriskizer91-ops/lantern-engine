const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:960,H:408,film:{treeMul:1.6},code:look(look.moods.golden).code});let f=S.f;log('load',f.load,f.errs);
const L={
 keep2:{x:23900,z:13250,h:150,look:[23350,175,12380],fov:34},
 forestridge:{x:9600,z:12600,h:520,look:[12800,250,9200],fov:42},
 fields:{x:11600,z:20700,h:240,look:[9700,150,19700],fov:40},
 mesaG:{x:38600,z:21900,h:120,look:[40100,420,19700],fov:42},
 mesaW:{x:41200,z:15200,h:700,look:[37500,300,16500],fov:40},
 peaks:{x:27600,z:8300,y:3000,look:[31500,2350,5600],fov:36},
 peaksW:{x:36000,z:9000,y:2900,look:[32000,2300,7000],fov:36},
 coastG:{x:3500,z:22600,h:300,look:[5200,60,19000],fov:40},
 fenG:{x:20300,z:28300,h:120,look:[18200,5,25600],fov:44},
 innersea:{x:21000,z:16500,h:380,look:[24500,150,11000],fov:44},
 wick2:{x:13560,z:18560,h:36,look:[13480,152,18380],fov:46},
 river:{x:12800,z:20200,h:160,look:[13900,130,18000],fov:42}};
for(const k in L){const a=Date.now();const r=await f.shot(L[k],'g8-'+k+'.jpg',{n:3});log(k,Date.now()-a,r.times,r.tris,r.q.g|0)}
log(f.errs);
