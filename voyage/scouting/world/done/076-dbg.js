const look=req('look.js');
if(S.f){try{await S.f.close()}catch(e){}}
let code=look(look.moods.day).code;
code=code.replace("float Y=dot(col","{vec4 q=shipMat*vec4(Q,1.);vec3 u=q.xyz*.5+.5;if(all(greaterThan(u.xy,vec2(.002)))&&all(lessThan(u.xy,vec2(.998)))){col=mix(col,vec3(texture2D(shipMap,u.xy).r,u.z,shipOn),.8);}}\n   float Y=dot(col");
S.f=await start({W:640,H:272,film:{treeMul:.5},code});const f=S.f;
log(await f.p.evaluate(req('ship.js')));
await f.p.evaluate(()=>{const A=AETHER;FILM.ship.place(14300,A.groundY(14300,9700)+85,9700,2.2,0,.05)});
const r=await f.shot({x:14300+150,z:9700+210,h:210,look:[14330,262,9720],fov:44},'dbg-shadow.jpg',{n:1});log(r.times,r.tris);
log(await f.p.evaluate(()=>{const gl=AETHER.renderer.getContext();const F=FILM,m=F.U.model.value.elements;return {m:[m[12],m[13],m[14]],cam:AETHER.camera.position.toArray(),same:F.U.model.value===AETHER.camera.matrixWorld,sun:AETHER.sunDir.toArray()}}));
log(f.errs);
