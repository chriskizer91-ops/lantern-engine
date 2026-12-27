// Slam: full speed. The keel above, she comes head first past the lens, and we fall after her down the last red cliff into the glowing fog
module.exports=require('../lib/railset.js')({az:220,el:6,code:'window.RAILDRESS={sunP:[1.9,1.15,.85],fillP:[.36,.35,.52]};',moodx:{gain:.88,mistB:1/110,mistH:90,shadeC:[.17,.19,.42],sunC:[1.95,.96,.54]},near:.15,shutter:1/72,cast:{kore:'kore_dive'},page(X,{A,F,shot}){
 const T=shot.a,Q={x:38166,y:392,z:23899,yaw:RS.YAW},at=s=>({...Q,x:Q.x+Math.sin(RS.YAW)*RS.V*s,z:Q.z+Math.cos(RS.YAW)*RS.V*s});
 X.seat=s=>({...RS.seat(T+s),...at(s),y:Q.y+.1*Math.sin(s)});
 X.cast=s=>({kore:RS.free(at(s),-1.0,s*30)});
 // offset from her middle in the ship's measure: outboard, up, to the bow; then what it looks at; fov
 const K=[[-1,1.4,-6.6,-2.4,0,.4,0,44],[0,1.3,-5.2,-2.2,0,.35,0,44],[.40,1.1,-2.6,-1.9,0,.1,0,48],[.76,.95,.7,-1.9,0,-.2,0,54],[1.15,.85,1.9,-1.55,.05,-.6,.05,56],[1.8,.75,2.15,-1.35,.05,-.8,.1,55],[2.8,.65,2.3,-1.30,.05,-.7,.1,54]];
 X.cam=s=>{const m=RS.toShip(CAST.all.kore.middle(s*30,6),-1.0),k=SMO(K,s,.32);return RS.cam(at(s),[m[0]+k[0],m[1]+k[1],m[2]+k[2]],[m[0]+k[3],m[1]+k[4],m[2]+k[5]],k[6],.10*Math.sin(s*1.7+.4)+.10*EASE(.5,2.2,s))};
 X.before=s=>RAIL.at(s,X,1);
 X.after=s=>RAIL.shadow(RS.world(at(s),RS.toShip(CAST.all.kore.middle(s*30,3),-1.0)),s<.5?14:3.2)}});
