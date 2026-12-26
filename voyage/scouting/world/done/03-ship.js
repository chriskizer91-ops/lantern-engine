// uses the golden set opened by job 02
const f=S.f;log(await f.p.evaluate(req('ship.js')));
const put=(x,y,z,yaw)=>f.p.evaluate(([x,y,z,yaw])=>{const A=AETHER;const g=Math.max(A.groundY(x,z),0);FILM.ship.place(x,g+y,z,yaw);return g},[x,y,z,yaw]);
log('ground',await put(14300,90,9700,.6));
log(await f.shot({x:14300+75,z:9700+60,h:105,look:[14300,300,9700],fov:38},'ship-gold-near.jpg',{n:5}));
log(await f.shot({x:14300+260,z:9700+170,h:190,look:[14300,270,9700],fov:34},'ship-gold-shadow.jpg',{n:5}));
await put(43300,140,12500,-1.0);
log(await f.shot({x:43300+90,z:12500+20,h:150,look:[43250,440,12480],fov:44},'ship-gold-coast.jpg',{n:5}));
log(f.errs);
