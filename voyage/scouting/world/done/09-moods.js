const look=req('look.js');
for(const [mood,L] of [
 ['cloudsea',{cs1:{x:26000,z:15500,y:1900,look:[31500,1500,6500],fov:42}}],
 ['goldclouds',{gc1:{x:20500,z:33500,y:5200,look:[22500,600,17000],fov:42},gc3:{x:33500,z:24500,y:3600,look:[24500,900,12000],fov:38}}],
 ['dawn',{pinemist:{x:12200,z:15400,h:260,look:[9800,150,11800],fov:42},fenmist:{x:20300,z:28000,h:90,look:[18200,5,25200],fov:44}}],
 ['night',{keepn:{x:23900,z:13250,h:150,look:[23350,175,12380],fov:34},wickn:{x:13560,z:18560,h:36,look:[13480,152,18380],fov:46}}]]){
 if(S.f){try{await S.f.close()}catch(e){}}
 S.f=await start({W:960,H:408,film:{treeMul:1.4},code:look(look.moods[mood]).code});const f=S.f;
 for(const k in L){const a=Date.now();const r=await f.shot(L[k],'m9-'+k+'.jpg',{n:3});log(mood,k,Date.now()-a,r.times,r.tris)}
 if(f.errs.length)log(f.errs);
}
