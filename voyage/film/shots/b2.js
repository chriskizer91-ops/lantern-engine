// from the canyon floor, already in shadow, looking up: she slides out from the burning red wall into the notch, in the last sun, before a deep blue evening sky
const {moods}=require('../lib/look.js'),d=moods.dusk;
module.exports={mood:{...d,az:139,el:6.3,mood:{...d.mood,clouds:.06,hazeB:1/30000,sunC:[2.45,1.22,.54],shadeC:[.175,.175,.36],contrast:1.22,zen:[.014,.028,.100],midCool:[.068,.078,.200],midWarm:[.34,.27,.36],hazeCool:[.21,.18,.32],cloudCool:[.60,.29,.32],cloudWarm:[1.5,.80,.46],cloudShade:[.075,.085,.165],cirrus:[.56,.29,.30]}},ship:true,near:.5,film:{treeMul:1.6},code:require('../lib/shipshade.js')({fill:.26,sail:.9,thru:.5,lamp:1.5,halo:.09,haloR:1.2})+require('../lib/landfx.js')({dim:.90})+require('../lib/wholeplants.js'),page(X,{A}){
 const D=Math.PI/180,cx=38535,cz=22560,yaw=15*D,fx=-Math.sin(yaw),fz=-Math.cos(yaw),rx=Math.cos(yaw),rz=-Math.sin(yaw),go=20,g0=A.groundY(cx,cz),g1=A.groundY(cx+fx*go,cz+fz*go);
 X.seat=s=>{const a=-25+14.5*s,f=87-3*s;return {x:cx+fx*f+rx*a,z:cz+fz*f+rz*a,y:g0+28+1.2*s+.5*Math.sin(s*1.9),yaw:Math.atan2(rx-fx*.42,rz-fz*.42),roll:.10-.13*EASE(.3,1.9,s),pitch:-.03+.03*EASE(.5,2,s)+.012*Math.sin(s*1.9),rudder:-.14,wheel:s*.5,furnace:1.9}};
 X.cam=s=>({x:cx+fx*(go+2.6*s)+rx*1.2*s,z:cz+fz*(go+2.6*s)+rz*1.2*s,y:g1+1.7+.42*s,yaw:yaw+.035-.022*s,pitch:.288+.024*s,fov:43-.8*s,roll:.010*Math.sin(s*1.6)});
 // every cactus and boulder keeps one and the same model from the first picture to the last (it changed with the number of triangles left over, picture by picture)
 FILM.plantEyes([0,.25,.5,.75,1,1.25,1.5,1.75,2,2.25,2.5].map(X.cam),{t:[16,210,420]});
 // the flat stand-in slabs for far rocks stick out of the wall like planks: leave them out (as in b4)
 X.before=()=>A.scene.traverse(o=>{if(o.isMesh&&o.name==='Outcrop silhouettes'&&o.material.visible)o.material.visible=false});
 // the middle-sized cacti stand exactly where they would fade out as a net of dots: each one is whole or absent instead, decided once for the middle of the shot
 const G=A.groundDetail,q0=X.cam(1.26),wp=.5*innerHeight/Math.tan(q0.fov*Math.PI/360);A.groundDetail=(t,x,y,z)=>{if(t!=='frontiers3')return G(t,x,y,z);const v=A.screenFade(wp*A.featureWidth[t]/Math.max(1e-5,Math.hypot(x-q0.x,y-q0.y,z-q0.z))),h=Math.abs(Math.sin(x*12.9898+z*78.233)*43758.5453)%1;return v>h*.55?1:0}}};
