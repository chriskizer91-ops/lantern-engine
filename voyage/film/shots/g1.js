// first light: she comes up out of the cloud straight at us, seen from above and ahead
const L=require('../lib/look.js').moods,W=require('../lib/sky-wake.js'),P=(process.env.OFF||'3950,13528').split(',').map(Number),ox=P[0]-21500,oz=P[1]-26000;
const C=require('../lib/cloud.js')({after:'col*=1.08;',y0:1500,k:.42,base:1000,off:[ox,oz],local:W.local,box:W.box,lift:W.lift,liftMax:50,steps:+(process.env.ST||300),min:1.2,lst:.9,lext:2.4,sun:[1.25,.50,.25],amb:[.040,.062,.145],low:[.008,.014,.040]});
module.exports={mood:{...L.first,mood:{...L.first.mood,contrast:1.30,sat:1.0,mistB:0,zen:[.018,.045,.125],midCool:[.075,.115,.235],cloudCool:[.20,.17,.26],cloudWarm:[1.3,.62,.36],cloudShade:[.045,.055,.115],cirrus:[.26,.15,.17],dusk:.8,top:.24}},ship:true,near:1.5,film:{treeMul:.05},code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){
 const top=1874,az=(+((typeof process!=='undefined'&&process.env.AZ)||200))*Math.PI/180,hx=Math.sin(az),hz=-Math.cos(az),x0=21500,z0=26000;
 const run=s=>14.5*s,up=s=>24*s-1.9*s*s;
 X.seat=s=>({x:x0+hx*run(s),z:z0+hz*run(s),y:top-17+up(s),yaw:Math.PI-az,pitch:.74-.05*s,roll:.16-.13*s,rudder:-.1,wheel:-.5*s,furnace:1});
 X.cam=s=>{const f=[hx,hz],r=[hz,-hx],k=SMO([[0,60,18,11,40,1],[1.2,60,21,11.5,40,9],[2.6,63,25,12,40,25]],s,1);const h=X.seat(s);return {x:x0+f[0]*k[0]+r[0]*k[2],z:z0+f[1]*k[0]+r[1]*k[2],y:top+k[1],look:[x0+f[0]*3,top+k[4],z0+f[1]*3],fov:k[3],roll:.05-.03*s}};
 X.cloud=(U,s,m,bw)=>{const q=X.cam(s),c=U.cP.value,E=x=>Math.exp(-x),g=EASE(-.6,.25,s)*(1-.8*EASE(.3,2.2,s));
  c[4].set(q.x,q.z,0,0);c[0].set(x0+hx*4,z0+hz*4,17,16*g);c[1].set(9+15*s,6+2.5*s,10*EASE(.05,.7,s)*E(s*.5),0);c[2].set(1.4-.6*EASE(.9,2.4,s),1-EASE(.1,1.2,s),20,0);
  const h=X.seat(s),v=14.5,vy=24-3.8*s+3,p=h.pitch,uy=-(vy*Math.cos(p)-v*Math.sin(p)),uz=-(v*Math.cos(p)+vy*Math.sin(p)),l=Math.hypot(uy,uz);c[3].set(0,uy/l,uz/l,12+30*EASE(0,1.1,s))};
}};
