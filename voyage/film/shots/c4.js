// She pulls out of the dive along the burning cliff; the lens swings from her sea side round to her front as she opens her arms (arrive on 65.0 to 65.5), her veiled face to the low sun, the ship she left small behind her
module.exports=require('../lib/railset.js')({az:228,el:6.5,code:'window.RAILDRESS={sunP:[2.3,1.40,1.0],fillP:[.40,.38,.56]};',moodx:{gain:.80,mistB:1/120,mistH:85,mistL:.95,shadeC:[.17,.19,.42],sunC:[1.75,.92,.56]},near:.15,shutter:1/72,cast:{kore:'kore_dive'},page(X,{A,F,shot}){
 const Q={x:38470,y:452,z:23975,yaw:-3.037},f=s=>(s+2.53)*30;
 X.seat=s=>({...RS.seat(shot.a),x:38605-9*s,y:368,z:23930+2.4*s});
 X.cast=s=>({kore:RS.free(Q,-1.0,f(s))});
 // offset from her middle: the way she flies, up, to her right (the cliff; minus = the sea side); what it looks at; fov
 const K=[[-1,.0,-.9,-4.2,.3,-.3,0,38],[0,.2,-.45,-3.7,.3,-.2,0,38],[.9,1.35,.22,-2.7,.25,0,0,39],[1.7,1.95,.42,-1.45,.05,.04,.05,41],[2.5,1.35,.30,-1.12,.05,.07,.05,45],[3.3,.5,.20,-1.05,.1,.07,.05,46]];
 X.cam=s=>{const m=RS.toShip(CAST.all.kore.middle(f(s),6),-1.0),k=SMO(K,s,.42);return RS.cam(Q,[m[0]+k[0],m[1]+k[1],m[2]+k[2]],[m[0]+k[3],m[1]+k[4],m[2]+k[5]],k[6],-.12+.17*EASE(.5,2.4,s))};
 X.before=s=>RAIL.at(s,X,0);
 X.after=s=>RAIL.shadow(RS.world(Q,RS.toShip(CAST.all.kore.middle(f(s),3),-1.0)),3.2)}});
