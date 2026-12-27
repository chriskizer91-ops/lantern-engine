// she bursts up out of the cloud against the burning sky, cloud pouring off her like water
const L=require('../lib/look.js').moods,W=require('../lib/sky-wake.js'),ox=+(process.env.PX||6861)-21500,oz=+(process.env.PZ||19670)-26000;
const C=require('../lib/cloud.js')({after:'col*=1.08;',y0:1500,k:.42,base:1000,off:[ox,oz],local:W.local,box:W.box,lift:W.lift,liftMax:40,steps:330,min:1.1,lst:.9,lext:2.4,sun:[1.35,.42,.13],amb:[.036,.043,.118],low:[.007,.010,.032]});
module.exports={mood:{mood:{...L.dusk.mood,contrast:1.34,sat:1.0,zen:[.012,.020,.070],midCool:[.055,.060,.150],midWarm:[.55,.21,.12],hazeCool:[.13,.115,.23],hazeWarm:[.86,.36,.17],cloudCool:[.17,.11,.17],cloudWarm:[1.35,.50,.20],cloudShade:[.036,.036,.080],cirrus:[.20,.085,.09],dusk:.72,top:.20},az:+((typeof process!=='undefined'&&process.env.SUN)||204),el:6},ship:true,near:2,film:{treeMul:.2},code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){const TOP=+((typeof process!=='undefined'&&process.env.TOP)||1927);
 // sea level of the cloud here is about 1868 m. az = the way she heads: to the right and a little towards us
 const top=TOP,az=(268+126)*Math.PI/180,x0=21446,z0=26004,hx=Math.sin(az),hz=-Math.cos(az);
 const way=s=>15*s,up=s=>{const k=1.05;return 23*(1-Math.exp(-s*k))/k+2.3*s};         // metres run and climbed
 X.seat=s=>{const v=15,vy=23*Math.exp(-s*1.05)+2.3;return {x:x0+hx*way(s),z:z0+hz*way(s),y:top-4+up(s),yaw:Math.PI-az,pitch:.62*Math.atan2(vy,v),roll:-.10+.13*EASE(0,3.2,s)+.02*Math.sin(s*1.2),rudder:.1,wheel:.4*s,furnace:1}};
 X.cam=s=>{const h=X.seat(s),k=SMO([[0,44,1,5,40,-3],[1.7,37,-5,11,40,-3],[6,60,-13,17,40,-5]],s,1.4);const a=268*Math.PI/180,f=[Math.sin(a),-Math.cos(a)],r=[-f[1],f[0]];
  const x=h.x-f[0]*k[0]+r[0]*k[1],z=h.z-f[1]*k[0]+r[1]*k[1];return {x,z,y:top+k[2]+1.2*s,yaw:-a+.0,pitch:.07,fov:k[3]}};
 X.cloud=(U,s,m,bw)=>{const q=X.cam(s),c=U.cP.value,E=x=>Math.exp(-x);const g=EASE(-.6,.25,s)*(1-.8*EASE(.3,2.2,s));
  c[4].set(q.x,q.z,0,0);c[0].set(x0+hx*3,z0+hz*3,20,15*g);c[1].set(10+13*s,7+2*s,8*EASE(.1,.9,s)*E(s*.55),0);
  c[2].set(1.55-.75*EASE(1.8,5.8,s),1-EASE(.15,1.5,s),17,0);const h=X.seat(s),v=15,vy=23*E(s*1.05)+2.3+5,p=h.pitch;           // the run-off: against her way, and down
  const uy=-(vy*Math.cos(p)-v*Math.sin(p)),uz=-(v*Math.cos(p)+vy*Math.sin(p))*.8,l=Math.hypot(uy,uz);c[3].set(0,uy/l,uz/l,10+30*EASE(0,1.2,s)-12*EASE(2.5,5.8,s))};
}};
