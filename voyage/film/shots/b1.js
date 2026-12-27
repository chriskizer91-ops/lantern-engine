// low over the flowering wood, along the sun: she comes on with the light on her bow, sweeps past the lens a few metres off (planks and rivets), and goes away dark into the burning sky
const {moods}=require('../lib/look.js');
module.exports={mood:{...moods.dusk,az:285,el:7},ship:true,near:.6,shutter:1/480,film:{treeMul:1.45},code:require('../lib/shipshade.js')({fill:.26,sail:.8,thru:.6,lamp:1.35})+require('../lib/treewhole.js'),page(X,{A}){
 X.before=()=>FILM.wholeTrees();   // no net of dots in the far wood and on the crest
 const D=Math.PI/180,yaw=-105*D,sx=Math.sin(yaw),sz=Math.cos(yaw),px=14560,pz=9960,T=[[-1,34],[.3,34],[1.2,40],[2.0,36],[4,36]];
 const run=s=>{let a=0;const n=40;for(let i=0;i<n;i++)a+=SMO(T,(i+.5)*s/n,.5)[0]*s/n;return a},r1=run(.95);
 const g0=Math.max(A.groundY(px,pz),A.groundY(px-60,pz-10),A.groundY(px+60,pz+10));
 X.seat=s=>{const d=run(s)-r1;return {x:px+sx*d,z:pz+sz*d,y:g0+36+.5*Math.sin(s*1.9),yaw:yaw+.02*Math.sin(s),roll:-.05-.05*EASE(.2,.9,s)+.10*EASE(1.0,2.2,s),pitch:.02*Math.sin(s*1.6+.6),rudder:.18-.3*EASE(.9,1.8,s),wheel:s*.6,furnace:1.2}};
 // the lens in her own measure (x to port, y up, z to the bow)
 const K=[[-.3,-10.5,-2.6,40, 0,2.2,2,42],[0,-10.2,-2.4,32, 0,2,2,42],[.5,-8.6,-1.9,17, -.5,.9,3,44],[.8,-7.4,-1.5,7, -1,.2,0,46],[1.13,-7.4,-1.2,-6, -1,.3,-9,46],[1.6,-9.4,-.4,-19, 0,1.4,-8,44],[2.05,-11,.4,-29, 0,2.4,-2,43],[2.6,-12,1.0,-41, 0,2.8,0,42]];
 X.cam=s=>{const k=SMO(K,s,.45);return {...X.ship(s,k.slice(0,3),k.slice(3,6),k[6]),roll:.05*EASE(.3,.9,s)-.07*EASE(1.0,2.1,s)}}}};
