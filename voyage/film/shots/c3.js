// Slam: full speed. The keel above, she comes head first past the lens; it tips over after her and there is nothing below but the turquoise bay, she falls away from us towards the surf, turning, the cliffs beside her in blue shade
const DV=require('../lib/divelight.js');
const S=module.exports=require('../lib/railset.js')({az:232,el:8,code:DV.code()+'window.RAILDRESS={sun:[1.0,.44,.22],up:[.22,.28,.66],away:[.15,.19,.46],to:[.22,.15,.26],ground:[.09,.09,.17],rim:1.8,sunP:[3.0,1.42,1.0],fillP:[.66,.47,.52]};',moodx:{gain:.95,mistB:0,hazeB:1/40000,cloudCool:[.145,.108,.22]},near:.15,shutter:1/96,cast:{kore:'kore_dive'},page(X,{A,F,shot}){
 const T=shot.a,Q={x:38440,y:112,z:24332,yaw:RS.YAW},at=s=>({...Q,x:Q.x+Math.sin(RS.YAW)*RS.V*s,z:Q.z+Math.cos(RS.YAW)*RS.V*s});
 X.seat=s=>({...RS.seat(T+s),...at(s),y:Q.y+.1*Math.sin(s)});
 X.cast=s=>({kore:RS.free(at(s),-1.0,s*30)});
 // offset from her middle in the ship's measure: outboard, up, to the bow; then what it looks at; fov
 const K=[[-1,1.4,-6.6,-2.4,0,.4,0,44],[0,1.3,-5.2,-2.2,0,.35,0,44],[.40,1.1,-2.6,-1.9,0,.1,0,48],[.76,.95,.7,-1.9,0,-.2,0,54],[1.12,.80,2.6,-1.75,.55,-.9,-.15,56],[1.55,.70,3.7,-2.0,.55,-1.4,.35,55],[1.95,.8,3.4,-2.2,-.15,-1.2,.85,54],[2.5,1.0,2.2,-2.3,-1.0,-.9,.95,52],[3.1,1.2,1.2,-2.2,-1.3,-.5,1.0,50]];
 X.cam=s=>{const m=RS.toShip(CAST.all.kore.middle(s*30,6),-1.0),k=SMO(K,s,.32);return RS.cam(at(s),[m[0]+k[0],m[1]+k[1],m[2]+k[2]],[m[0]+k[3],m[1]+k[4],m[2]+k[5]],k[6],.10*Math.sin(s*1.7+.4)+.10*EASE(.5,2.2,s)+.30*EASE(.8,3.0,s))};
 DIVE.solid(CAST.all.kore,0.85);DIVE.key(212,28);
 X.before=s=>{RAIL.at(s,X,1);const b=1-EASE(.45,1.05,s);RAIL.U.rFillP.value.set(.66+.85*b,.47+.58*b,.52+.62*b);const m=RS.world(at(s),RS.toShip(CAST.all.kore.middle(s*30,3),-1.0));DIVE.set({land:[.75,.7,1.8,0],wake:[0,14,.15,0],rock:[.68,.71,1.42],sea:[.42,1.62,1.62,.8],wave:[38380,24400,.7,1],her:[...m,2.7],ship:[0,0,0,0]})};
 X.after=s=>DIVE.shadow(RS.world(at(s),RS.toShip(CAST.all.kore.middle(s*30,3),-1.0)),s<.5?14:3.2)}});
S.scripts.push('lib/divelight.js');
