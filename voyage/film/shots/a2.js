// With her inside the cloud: on deck beside the great crystal lamp, violet cloud tearing past. Kore and Io stand at the port rail against the pale of it, Noi keeps watch in the bow.
const L=require('../lib/look.js').moods;
const box=`vec2 cBox(vec3 ro,vec3 rd){return vec2(.3,190.);}`;
// cP[0] speed, thickness, how white, how closed the distance is     everything in the ship's own measure, running towards her stern
const local=`float cLocal(vec3 q,float t){vec3 p=(cShip*vec4(q,1.)).xyz;float run=cTime*cP[0].x;vec3 u=vec3(p.xy,p.z+run);
  vec4 A=textureLod(cNoi,u*vec3(1.,1.2,.55)/78.,0.),B=textureLod(cNoi,u.zxy*vec3(.40,1.,1.)/21.+.3,0.);
  float hull=smoothstep(.0,1.,length(vec2(p.x/3.4,(p.y+1.)/3.2)));           // she pushes the thick of it aside
  float s=(A.g-.5)*5.2+(A.r-.5)*2.4+(B.g-.5)*1.9-(B.a-.5)*1.1-cP[0].y+smoothstep(45.,150.,t)*cP[0].w;
  if(t<34.){vec4 D=textureLod(cNoi,u.yzx*vec3(1.,.20,1.)/5.6+.6,0.);s+=((D.g-.5)*1.1-(D.a-.5)*.5)*(1.-t/34.);}
  {float li=smoothstep(.42,.70,A.r*.42+A.b*.30+B.g*.28+p.y*.006);vec3 v=normalize(p-vec3(.7,1.,-1.6));float w=.5+.5*dot(v,vec3(.49,.18,.85));cLit=(.02+2.4*li*li*li)*mix(.20,1.25,w*w*w);};                 // light falls in from above, in shafts
  return clamp(s*1.3,0.,1.)*mix(.15,1.,hull)*smoothstep(.4,4.,t);}`;
const C=require('../lib/cloud.js')({after:`for(int i=0;i<2;i++){vec3 c=cLamp[i].xyz-model[3].xyz;float t=dot(c,dir),d=length(c-dir*t),b=isSky?1.:smoothstep(t-.9,t+4.,length(ray)*z);if(t>0.)col+=vec3(1.,.30,.055)*cLamp[i].w*(.010/(.05+d*d*.35)*exp(-d*.42)*(.06+.94*b));}col*=1.08;`,y0:1500,k:.42,base:1000,cut:1e5,local,box,steps:180,lst:1.35,lnear:.30,lext:1.2,sun:[.25,.155,.30],amb:[.007,.007,.036],low:[.002,.002,.011],lsil:.5,lamp:[1.7,.62,.16],shade:false});
const again=async function(){const r=DECK.build({rail:true,hatch:false,drops:260,cut:[[0,1,1.02],[1.8,5.2,1.0],[.9,6,.75],[-1.75,.6,1.05]],barrels:[[-1.98,.62],[-1.93,1.33,1.02],[1.95,5.05,1.05],[1.42,5.62,1.0]],kUp:[.10,.085,.22],kSide:[.075,.060,.165],kDown:[.010,.012,.045],kKey:[.34,.235,.42],kDir:[.49,.18,.85],kLampC:[2.35,.74,.15]});await RAIL.dress({sun:[.80,.58,.95],up:[.17,.15,.34],away:[.06,.055,.15],to:[.30,.23,.44],ground:[.09,.04,.03],fill:[.035,.028,.055],lamp:[2.6,.90,.22],lampR:2.6,zen:[.15,.13,.31],cool:[.10,.085,.22],warm:[.36,.26,.46],land:[.05,.03,.05],disc:[2,1.6,2.4],rim:1.1,shipBoost:.55});return r};
// the steps of the walk through the cloud start elsewhere in every sub-picture, so that no hatching stays
C.code=(k=>{const a='gl_FragCoord.xy,vec2(.06711056,.00583715)))+cSub*.61803399';if(!k.includes(a))throw 'a2: cloud.js changed';return k.split(a).join('gl_FragCoord.xy+cSub*vec2(31.7,12.9),vec2(.06711056,.00583715)))+cSub*.38196601')})(C.code);
module.exports={mood:{az:200,el:9,mood:{...L.dusk.mood,contrast:1.28,sat:1.0,zen:[.016,.018,.075],midCool:[.05,.045,.14],hazeCool:[.085,.07,.17],hazeWarm:[.42,.20,.24]}},ship:true,near:.15,film:{treeMul:.05},shutter:1/60,
 cast:{kore:'kore_rail',io:'io_rail'},scripts:['lib/raillight-page.js','lib/railset-page.js','lib/deck-page.js'],
 code:C.code+require('../lib/raillight.js').code({far:140}),setup:{toString:()=>`async()=>{await (${C.setup})();await (${again})();}`},again,glsl:C.glsl,O:C.O,page(X,{A}){
 const P=s=>{let p=0;for(const [h,a] of [[.16,.6],[.48,1],[.93,.7],[1.24,1],[2.5,1],[3.29,.9],[4.24,1]]){const d=s-h;p+=a*(d<0?Math.exp(-Math.pow(d/.09,2)):Math.exp(-d/.22))}return Math.min(1.3,p)};   // the lamps swell on the low drums
 X.seat=s=>({x:21500+18*s*Math.sin(-1.2),y:2300+3*s,z:26000+18*s*Math.cos(-1.2),yaw:-1.2,pitch:.10-.05*Math.sin(s*1.3),roll:.07*Math.sin(s*1.45+.6),rudder:.12*Math.sin(s),wheel:.6*Math.sin(s*1.4),furnace:1});
 X.cam=s=>X.ship(s,[.78-.03*s,.98+.03*s+.02*Math.sin(s*1.6),-1.9+.16*s],[1.05-.02*s,2.35+.085*s,6],58);
 const zk=1.75,zi=3.35;X.cast=s=>({kore:RS.hold(zk,(s+.15)*30),io:RS.hold(zi,(s+.1)*30)});
 // Noi in the bow, to port of the mast. He is stepped on evenly from a fixed start, so that every picture comes out the same
 const N=SHIPF.noi,up=N.upd0??=N.update.bind(N);N.update=()=>{};N.root.position.set(1.5,.13,6.95);N.root.rotation.y=.5;let T=0;X.before=s=>{const w=1.2+s;while(T<w-1e-6){const d=Math.min(1/60,w-T);if(T<2.1&&T+d>=2.1)N.play('fidget_look');up(d);T+=d}};
 X.after=s=>{const k=.80+.42*P(s);DECK.at(s,k,[[2.36,zk,.30,1.55],[2.36,zi,.28,1.55],[1.5,6.95,.24,1.6]]);RAIL.at(s,X,k);for(const v of RAIL.U.rLampP.value)v.y+=.95};
 X.cloud=(U,s,m,bw)=>{const c=U.cP.value,w=([x,y,z])=>[bw[0]*x+bw[4]*y+bw[8]*z+bw[12],bw[1]*x+bw[5]*y+bw[9]*z+bw[13],bw[2]*x+bw[6]*y+bw[10]*z+bw[14]];
  c[0].set(34,.1+1.35-1.45*EASE(3.7,4.4,s)-1.1*(1-EASE(0,.55,s))-.75*Math.exp(-Math.pow((s-2.05)/.22,2)),1,2.6);
  const a=.75+1.5*P(s);U.cLamp.value[0].set(...w([0,3.7,3.31]),4*a);U.cLamp.value[1].set(...w([0,3.7,-4.78]),4*a)};
}};
