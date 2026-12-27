// low and fast beside the hull over the golden fields, evening sun behind her, her shadow racing ahead of her over the stubble
const {moods}=require('../lib/look.js'),d=moods.dusk;
module.exports={mood:{...d,az:238,el:24,mood:{...d.mood,clouds:.06,sunC:[1.98,1.34,.66],shadeC:[.165,.235,.33],zen:[.022,.070,.160],midCool:[.10,.175,.27],midWarm:[.62,.44,.24],hazeCool:[.19,.27,.35],hazeWarm:[.92,.62,.32],cloudCool:[.36,.36,.40],cloudWarm:[1.6,1.02,.54],cloudShade:[.075,.095,.145],cirrus:[.42,.34,.28],calm:.45,sat:1.02}},ship:true,near:.6,shutter:1/150,film:{treeMul:1.5},code:require('../lib/shipshade.js')({fill:.26,lamp:1.35})+require('../lib/landfx.js')({grass:{k:.45,c:[.66,.72,.22]},dim:.80}),page(X,{A}){
 const D=Math.PI/180,v=36,g0=A.groundY(12230,20250);
 X.seat=s=>{const x=12172+v*s;return {x,z:20252-3*EASE(.6,2.4,s),y:g0+23.3+.5*Math.sin(s*2)-2.2*EASE(.45,.85,s)+1.4*EASE(1.5,2.1,s),yaw:(90+3*EASE(.6,2.2,s))*D,roll:.05-.10*EASE(.35,.85,s)+.07*EASE(1.6,2.1,s),pitch:-.02+.04*EASE(.3,1.6,s),rudder:-.10,wheel:s*.7,furnace:1.5}};
 const K=[[-.3,-33,10,-17, 5,-8.5,22,50],[0,-32.6,9.8,-16.6, 5,-8.5,22,50],[.8,-29,8.4,-13.5, 5,-8,23,50.5],[2.06,-23.5,6.6,-10, 5,-7,24,52],[2.8,-21,6,-8.5, 5,-6.6,24,52]];
 X.cam=s=>{const k=SMO(K,s,.5);return {...X.ship(s,k.slice(0,3),k.slice(3,6),k[6]),roll:.03-.05*EASE(.4,2.2,s)}}}};
