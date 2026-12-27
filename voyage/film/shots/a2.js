// with her inside the cloud: on the quarterdeck beside the mast, white and violet rushing by, the crystals burning through it
const L=require('../lib/look.js').moods;
const box=`vec2 cBox(vec3 ro,vec3 rd){return vec2(.3,190.);}`;
// cP[0] speed, thickness, how white, how closed the distance is     everything in the ship's own measure, running towards her stern
const local=`float cLocal(vec3 q,float t){vec3 p=(cShip*vec4(q,1.)).xyz;float run=cTime*cP[0].x;vec3 u=vec3(p.xy,p.z+run);
  vec4 A=textureLod(cNoi,u*vec3(1.,1.2,.55)/78.,0.),B=textureLod(cNoi,u.zxy*vec3(.40,1.,1.)/21.+.3,0.);
  float hull=smoothstep(.0,1.,length(vec2(p.x/3.4,(p.y+1.)/3.2)));           // she pushes the thick of it aside
  float s=(A.g-.5)*5.2+(A.r-.5)*2.4+(B.g-.5)*1.9-(B.a-.5)*1.1-cP[0].y+smoothstep(45.,150.,t)*cP[0].w;
  if(t<34.){vec4 D=textureLod(cNoi,u.yzx*vec3(1.,.20,1.)/5.6+.6,0.);s+=((D.g-.5)*1.1-(D.a-.5)*.5)*(1.-t/34.);}
  {float li=smoothstep(.42,.70,A.r*.42+A.b*.30+B.g*.28+p.y*.006);cLit=.02+2.3*li*li*li;};                 // light falls in from above, in shafts
  return clamp(s*1.3,0.,1.)*mix(.15,1.,hull)*smoothstep(.4,4.,t);}`;
const C=require('../lib/cloud.js')({after:'col*=1.08;',y0:1500,k:.42,base:1000,cut:1e5,local,box,steps:150,lst:1.6,lnear:.28,lext:1.2,sun:[.27,.20,.36],amb:[.006,.006,.034],low:[.002,.002,.011],lsil:.5,lamp:[1.7,.62,.16],shade:false});
module.exports={mood:{az:200,el:9,mood:{...L.dusk.mood,contrast:1.28,sat:1.0,zen:[.016,.018,.075],midCool:[.05,.045,.14],hazeCool:[.085,.07,.17],hazeWarm:[.42,.20,.24]}},ship:true,near:.25,film:{treeMul:.05},shutter:1/60,code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){
 const P=s=>{let p=0;for(const [h,a] of [[.16,.6],[.48,1],[.93,.7],[1.24,1],[2.5,1],[3.29,.9],[4.24,1]]){const d=s-h;p+=a*(d<0?Math.exp(-Math.pow(d/.09,2)):Math.exp(-d/.22))}return Math.min(1.3,p)};   // the lamps swell on the low drums
 X.seat=s=>({x:21500+18*s*Math.sin(-1.2),y:2300+3*s,z:26000+18*s*Math.cos(-1.2),yaw:-1.2,pitch:.10-.05*Math.sin(s*1.3),roll:.07*Math.sin(s*1.45+.6),rudder:.12*Math.sin(s),wheel:.6*Math.sin(s*1.4),furnace:1});
 X.cam=s=>X.ship(s,[1.9-.15*s,1.42+.10*s+.03*Math.sin(s*1.6),-8.15+.02*s],[-.75+.12*s,3.6+.05*s,3],58);
 X.cloud=(U,s,m,bw)=>{const c=U.cP.value,w=([x,y,z])=>[bw[0]*x+bw[4]*y+bw[8]*z+bw[12],bw[1]*x+bw[5]*y+bw[9]*z+bw[13],bw[2]*x+bw[6]*y+bw[10]*z+bw[14]];
  c[0].set(34,.1+1.35-1.7*EASE(3.6,4.34,s)-1.1*(1-EASE(0,.55,s))-.75*Math.exp(-Math.pow((s-2.05)/.22,2)),1,2.6);
  const a=.75+1.5*P(s);U.cLamp.value[0].set(...w([0,3.7,3.31]),4*a);U.cLamp.value[1].set(...w([0,3.7,-4.78]),3*a)};
}};
