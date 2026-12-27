// first light, long lens: the ship comes straight at us, low over the blossom wood, out of the notch where the sun stands, and goes over the lens
const {moods}=require('../lib/look.js'),d=moods.first;
module.exports={mood:{...d,az:99.5,el:4.2,mood:{...d.mood,warmPow:6,hazeWarm:[.86,.40,.25],hazeCool:[.15,.19,.35],midWarm:[.30,.135,.17],midCool:[.07,.11,.25],zen:[.02,.05,.15],cloudWarm:[.80,.30,.16],cloudCool:[.19,.20,.36],cloudShade:[.065,.070,.150],glow:[1.02,.46,.20],contrast:1.24,clouds:.05,nearDark:.55,sunC:[2.35,1.08,.56],hazeB:1/38000,mistB:1/1700,mistH:16,mistY:206,mistL:.85}},ship:true,near:.6,shutter:1/480,film:{treeMul:1.7,treeTris:5e6},code:require('../lib/shipshade.js')({fill:.70,sail:.95,thru:.8,lamp:1.7,halo:.10,haloR:1.2})+require('../lib/landfx.js')({tight:9,veil:1,dim:.89}),page(X,{A,F}){
 const D=Math.PI/180,cx=14800,cz=10220,az=98.6*D,sx=Math.sin(az),sz=-Math.cos(az),yc=A.groundY(cx,cz)+30.5;
 // how far off she still is (metres), falling faster and faster
 const K=[[-.4,258],[0,236],[.96,176],[1.76,118],[2.23,83],[2.6,54],[2.97,26],[3.4,-8]];
 const push=s=>9*s;
 X.seat=s=>{const d=SMO(K,s,.4)[0],k=EASE(1.4,2.95,s);return {x:cx+sx*d,z:cz+sz*d,y:yc+4.5+5.6*k+.35*Math.sin(s*2.1),yaw:-az,roll:.045*Math.sin(s*2.4+.5),pitch:.015*Math.sin(s*2),rudder:.05,wheel:s*.3,furnace:1.4}};
 const V=[[-.4,16.5,2.3],[0,16.5,2.3],[1.3,17.3,2.6],[2.0,20.5,3.9],[2.6,31,9],[2.97,41,15.5],[3.4,44,20]];
 X.cam=s=>{const [f,p]=SMO(V,s,.35),u=push(s);
  // when the lens opens the woods on the hills must still reach as far as before
  F.treeMul=Math.max(1.7,4700*Math.tan(f*D/2)/(.5*F.H));F.treeTris=5e6+2e6*EASE(19,26,f);
  return {x:cx+sx*u*.9,z:cz+sz*u*.9,y:yc-.4+.25*s,yaw:-(95.8*D)+.004*Math.sin(s*1.7),pitch:p*D,fov:f,roll:.012*Math.sin(s*1.9)}}}};
