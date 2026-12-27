// Film light for Aethermoor. returns {film,code}. opts: sun:[az°,el°] (azimuth: 0 = north(-z), 90 = east(+x)), mood
module.exports=(o={})=>{
 const az=(o.az??300)*Math.PI/180,el=(o.el??48)*Math.PI/180;
 const sun=[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)];
 const v=(a)=>'vec3('+a.map(x=>(+x).toFixed(4)).join(',')+')',n=x=>(+x).toFixed(6);
 const M=Object.assign({
  sunC:[1.25,1.10,.92], shadeC:[.50,.60,.80], gain:1.05,           // light on sunlit and shaded land
  zen:null,                                                          // null = the game's own day sky
  hazeB:1/52000,hazeH:1500,mistB:0,mistH:60,mistY:0,                 // clear air, and a low mist lying on the valleys
  hazeCool:[.52,.66,.82],hazeWarm:[.95,.88,.78],clouds:.55,cloudSize:9000,sat:1.05,contrast:1.0
 },o.mood||{});
 const horizon=`mix(${v(M.hazeCool)},${v(M.hazeWarm)},pow(clamp(.5+.5*dot(normalize(vec2(DD.x,DD.z)+1e-6),normalize(sunDir.xz)),0.,1.),${n(M.warmPow||2.5)}))`;
 const code=`
 F.sun=${JSON.stringify(sun)};
 F.fogAt=()=>1/240000;                       // the game's flat fog is switched off, the finishing pass makes the air
 F.uniforms=(T,A)=>({filmH:{value:A.textures.height},filmWind:A.uniforms.windAtlas,shipMap:{value:null},shipMat:{value:new T.Matrix4()},shipOn:{value:0}});
 F.air=(A,U,c,h)=>{const m=${JSON.stringify(M.hazeCool.map((x,i)=>(x+M.hazeWarm[i])/2))};c.setRGB(m[0],m[1],m[2])};
 F.head=\`
  uniform sampler2D filmH,filmWind,shipMap;uniform mat4 shipMat;uniform float shipOn;uniform vec3 fogColor;
  float filmHt(vec2 q){return texture2D(filmH,q/vec2(46080.,30720.)).r;}
  float filmSun(vec3 P){vec3 L=sunDir;float s=1.,t=40.;
   for(int i=0;i<34;i++){vec3 q=P+L*t;if(q.y>2760.)break;s=min(s,.55+(q.y-filmHt(q.xz))/t*${n(M.soft||22)});t=t*1.17+14.;}
   return clamp(s,0.,1.);}
  float filmCloud(vec3 P){${M.slab?`vec2 u=(P.xz+sunDir.xz/max(.12,sunDir.y)*(${n(M.slab.y0+200)}-P.y))/${n(M.slab.size)}+aetherTime*vec2(.0005,.0002)+${n(M.slab.off||0)};vec4 A=texture2D(filmWind,u);return P.y>${n(M.slab.y0+300)}?0.:smoothstep(${n(M.slab.c0)},${n(M.slab.c1)},A.r*.72+A.g*.28);`:''}vec2 q=P.xz+sunDir.xz/max(.2,sunDir.y)*(1900.-P.y);q=q/${n(M.cloudSize)}+aetherTime*vec2(-.0011,.0004);
   vec4 a=texture2D(filmWind,q),b=texture2D(filmWind,q*2.7+.31);return smoothstep(.50,.68,a.r*.72+b.r*.28);}
  ${M.slab?`float cDen(vec3 q,float lod){float h=(q.y-${n(M.slab.y0)})/${n(M.slab.y1-M.slab.y0)};if(h<0.||h>1.)return 0.;
   vec2 u=q.xz/${n(M.slab.size)}+aetherTime*vec2(.0005,.0002)+${n(M.slab.off||0)};vec4 a=textureLod(filmWind,u,lod);
   float m=a.r*.72+a.g*.28,rim=mix(${n(M.slab.c0)},${n(M.slab.c1)}+.07,h*sqrt(h));  // a dome: the higher, the less of it is left
   if(m<rim)return 0.;
   vec4 b=textureLod(filmWind,q.xz/2300.+vec2(q.y,-q.y)/5200.,lod),c=textureLod(filmWind,q.xz/610.+vec2(-q.y,q.y)/900.,lod);
   float s=min((m-rim)*${n(M.slab.edge||9)},1.)-((1.-b.r)*.62+(1.-c.g)*.30-.26)*(.35+.65*h)-(1.-smoothstep(0.,.07,h))*.7;
   return clamp(s*2.6,0.,1.);}
  vec4 slabClouds(vec3 dir,float far,float dither,out float hit){
   float y=model[3].xyz.y,ta=(${n(M.slab.y0)}-y)/dir.y,tb=(${n(M.slab.y1)}-y)/dir.y;float a=max(0.,min(ta,tb)),b=min(max(ta,tb),far);hit=0.;
   if(b<=a||a>70000.)return vec4(0.,0.,0.,1.);
   b=min(b,a+${n(M.slab.reach||16000)});float T=1.,st=(b-a)/${n(M.slab.steps||30)};vec3 C=vec3(0.);float mu=max(0.,dot(dir,sunDir));float wsum=0.;
   for(int i=0;i<${M.slab.steps||30};i++){float t=a+(float(i)+dither)*st;vec3 q=model[3].xyz+dir*t;float lod=clamp(log2(t/2600.),0.,4.);float d=cDen(q,lod);
    if(d>.003){float o=d*${n(M.slab.dens||.0075)};float l=cDen(q+sunDir*130.,lod+.5)+cDen(q+sunDir*340.,lod+1.)*1.6;float h=(q.y-${n(M.slab.y0)})/${n(M.slab.y1-M.slab.y0)};
     float beer=exp(-l*1.35)*.86+.14*exp(-l*.3);float ph=.72+1.9*pow(mu,7.)*exp(-l*.8);
     vec3 c=${v(M.slab.sun||[1.55,1.43,1.28])}*beer*ph+${v(M.slab.amb||[.42,.53,.70])}*(.45+.75*h);
     float k=1.-exp(-o*st);C+=T*k*c;wsum+=T*k;hit+=T*k*t;T*=1.-k;if(T<.015)break;}}
   if(wsum>0.)hit/=wsum;return vec4(C,T);}`:''}
  float fogPath(float y0,float y1,float H,float len){float a=exp(-max(y0,-400.)/H),b=exp(-max(y1,-400.)/H),d=(y1-y0)/H;return len*(abs(d)<.001?a:(a-b)/d);}
 \`;
 F.post=\`
  {
   float far=length(ray)*z;bool isSky=texture2D(dist,p).r>=.9999999;
   vec3 DD=dir;
   float shadow=1.;
   float tSea=dir.y<-1e-6?-model[3].xyz.y/dir.y:1e9;bool onSea=model[3].xyz.y>0.&&(tSea<far||isSky&&dir.y<-.0004);
   if(onSea){far=min(tSea,300000.);isSky=false;}
   vec3 Q=model[3].xyz+dir*far;
   if(!isSky){
    shadow=filmSun(Q+vec3(0.,6.+far*.0012,0.));
    shadow*=mix(1.,1.-filmCloud(Q),${n(M.clouds)});
    ${M.near===0?'':`if(!onSea&&far>12.&&far<${n(M.nearFar||4200)}&&shadow>.02){ // shadows of trees, roofs and stones, traced through the picture itself
     vec3 Lv=normalize(sunDir*mat3(model)),Pv=v.xyz/abs(v.z)*z;float dz=rand(gl_FragCoord.xy+7.),hit=0.,len=clamp(far*.10,3.,90.);
     for(int i=0;i<18;i++){float t=len*pow((float(i)+dz+.35)/18.4,1.7);vec3 c=Pv+Lv*t;if(c.z>-.05)break;vec2 e=(c.xy/-c.z-vec2(proj[3].x,proj[3].y))/vec2(proj[0].x,proj[1].y)*.5+.5;
      if(e.x<0.||e.x>1.||e.y<0.||e.y>1.)break;float dd=-c.z-linearDepth(e);if(dd>.10+far*.0022&&dd<3.+far*.012){hit=1.;break;}}
     shadow*=1.-hit*${n(M.nearDark??.70)}*smoothstep(12.,30.,far)*(1.-smoothstep(${n((M.nearFar||4200)*.6)},${n(M.nearFar||4200)},far));}`}
    if(shipOn>.5){vec4 q=shipMat*vec4(Q,1.);vec3 u=q.xyz*.5+.5;if(all(greaterThan(u.xy,vec2(.002)))&&all(lessThan(u.xy,vec2(.998)))){float s=0.;for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.)*.0016;s+=step(u.z-.0016,texture2D(shipMap,u.xy+o).r);}shadow*=mix(.12,1.,s/9.);}}
    col*=onSea?mix(${v(M.seaShade||[.72,.76,.86])},${v(M.seaSun||[1.04,1.,.96])},shadow):mix(${v(M.shadeC)},${v(M.sunC)},shadow)*${n(M.gain)};
   }
   float L1=min(far,140000.);if(isSky)L1=0.;
   float optical=${n(M.hazeB)}*fogPath(model[3].xyz.y,model[3].xyz.y+dir.y*L1,${n(M.hazeH)},L1);
   vec3 T1=exp(-optical*vec3(.80,1.,1.28));
   vec3 hor=${horizon};
   col=col*T1+hor*(1.-T1);
   ${M.mistB?`float L2=min(far,60000.);float w=texture2D(filmWind,Q.xz/5200.+aetherTime*vec2(.0008,.0003)).r;
   float o2=${n(M.mistB)}*fogPath(model[3].xyz.y-${n(M.mistY)},model[3].xyz.y-${n(M.mistY)}+dir.y*L2,${n(M.mistH)},L2)*(.35+1.3*smoothstep(.3,.7,w));
   if(isSky)o2=0.;
   col=mix(col,hor*${n(M.mistL||1)}*mix(.8,1.12,shadow),1.-exp(-o2));`:''}
   ${M.slab?`{float hit;vec4 K=slabClouds(dir,isSky?1e6:far,rand(gl_FragCoord.xy),hit);if(K.a<1.){float op=${n(M.hazeB)}*fogPath(model[3].xyz.y,model[3].xyz.y+dir.y*hit,${n(M.hazeH)},hit);vec3 T3=exp(-op*vec3(.80,1.,1.28));float w=1.-K.a;vec3 cc=K.rgb*T3+hor*(1.-T3)*w;col=col*K.a+cc;}}`:''}
   float Y=dot(col,vec3(.26,.65,.09));
   if(!isSky){float ac=smoothstep(.72,.98,col.g/max(col.r,.001))*smoothstep(.35,.85,(col.g-col.b)/max(col.g,.001));  // calm the acid yellow-greens
    col=mix(col,vec3(Y)*vec3(.93,1.05,.52),ac*${n(M.calm??.55)});}
   col=mix(vec3(Y),col,${n(M.sat)});
   col=max(col,0.);col=pow(col,vec3(${n(M.contrast)}));
   col=col*(1.+col*.18)/(1.+col*.42)*1.12;   // soft shoulder
  }\`;
 ${M.zen?`F.dayHook=\`
   {vec3 DD=d;vec3 hor=${horizon};float ww=pow(clamp(.5+.5*dot(normalize(vec2(d.x,d.z)+1e-6),normalize(sunDir.xz)),0.,1.),2.);
    vec3 midC=mix(${v(M.midCool)},${v(M.midWarm)},ww);
    vec3 sk=mix(hor,midC,smoothstep(0.,.17,y));sk=mix(sk,${v(M.zen)},smoothstep(.10,.8,y));
    sk+=${v(M.glow)}*(.50*sun*sun+.85*corona);
    vec3 lit=mix(${v(M.cloudCool)},${v(M.cloudWarm)},ww);
    vec3 cl=${v(M.cloudShade)}*cover*(.7+.6*ww)+lit*(table.b*${n(M.dusk??1.1)}+table.g*${n(M.top??.45)})+${v(M.glow)}*silver*(.10+1.25*sun);
    float veil=smoothstep(.02,.13,y);
    day=sk*(1.-cover*veil)+cl*veil;
    day+=${v(M.cirrus)}*cirrus*(1.-cover)*veil*(.5+ww);
    day+=${v(M.glow)}*diskEnergy(disc,r)*(1.-cover*.985)*.8;
    ${M.stars?`{vec3 g=d*190.;vec3 id=floor(g);float hs=fract(sin(dot(id,vec3(12.9898,78.233,37.719)))*43758.5453);vec3 fr=fract(g)-.5;day+=vec3(.85,.92,1.)*step(.991,hs)*smoothstep(.16,.0,length(fr))*(1.-cover)*smoothstep(.02,.3,y)*(.3+3.*fract(hs*917.));}`:''}
    return max(day,0.);}\`;`:`F.dayHook=\`{vec3 DD=d;vec3 hor=${horizon};day=mix(hor,day,smoothstep(.0,.13,d.y));return day;}\`;`}
 `;
 return {code,sun};
};
module.exports.moods={
 day:{az:300,el:48,mood:{sat:.90,contrast:1.08,shadeC:[.42,.52,.72],hazeB:1/36000}},
 cumulus:{az:300,el:44,mood:{sat:.93,clouds:.72,slab:{y0:2900,y1:3700,size:30000,c0:.50,c1:.66,edge:7}}},
 golden:{az:285,el:13,mood:{sunC:[2.15,1.36,.76],shadeC:[.40,.44,.64],gain:1.0,contrast:1.12,zen:[.06,.125,.30],midCool:[.36,.42,.56],midWarm:[.98,.66,.40],
   hazeCool:[.56,.50,.55],hazeWarm:[1.18,.74,.40],hazeB:1/26000,glow:[1.35,.80,.38],cloudCool:[.95,.62,.52],cloudWarm:[1.9,1.12,.60],cloudShade:[.27,.24,.33],cirrus:[.85,.52,.40],clouds:.5,sat:1.0}},
 dawn:{az:80,el:7,mood:{sunC:[2.2,1.32,.96],shadeC:[.40,.48,.74],gain:1.05,contrast:1.10,zen:[.09,.16,.34],midCool:[.36,.42,.60],midWarm:[.95,.66,.55],
   hazeCool:[.50,.52,.66],hazeWarm:[1.12,.76,.60],hazeB:1/22000,mistB:1/1500,mistH:60,mistY:40,glow:[1.3,.78,.52],cloudCool:[.80,.58,.62],cloudWarm:[1.7,1.0,.78],cloudShade:[.26,.27,.40],cirrus:[.85,.50,.50],clouds:.3,sat:1.04}},
};

const G=module.exports.moods.golden;
module.exports.moods.goldclouds={...G,mood:{...G.mood,clouds:.65,slab:{y0:1700,y1:2350,size:27000,c0:.47,c1:.63,edge:7,sun:[2.0,1.22,.70],amb:[.34,.31,.44]}}};
const D=module.exports.moods.dawn;
module.exports.moods.cloudsea={...D,el:9,mood:{...D.mood,mistB:0,clouds:.3,slab:{y0:700,y1:1250,size:17000,c0:.34,c1:.56,dens:.011,sun:[1.75,1.08,.78],amb:[.30,.33,.50]}}};

module.exports.moods.night={az:300,el:32,mood:{sunC:[.40,.52,.82],shadeC:[.085,.12,.24],gain:.62,zen:[.010,.022,.060],midCool:[.03,.055,.12],midWarm:[.05,.085,.17],hazeCool:[.040,.062,.125],hazeWarm:[.085,.12,.20],hazeB:1/30000,mistB:1/1100,mistH:60,mistY:60,glow:[.30,.38,.55],cloudCool:[.05,.075,.14],cloudWarm:[.20,.26,.40],cloudShade:[.018,.028,.06],cirrus:[.05,.07,.12],clouds:.3,sat:.85,stars:1}};
// golden2: a calmer meadow. The game's yellow-green under orange light turns acid; hold back yellow as well as green, towards olive
{const g=module.exports.moods.golden;module.exports.moods.golden2={...g,mood:{...g.mood,calm2:.62,sat:.94}};}
{const f=module.exports,w=(o={})=>{const r=f(o);const c2=o.mood&&o.mood.calm2;if(c2)r.code=r.code.replace('smoothstep(.72,.98,col.g/max(col.r,.001))','smoothstep(.62,.84,col.g/max(col.r,.001))').replace('vec3(Y)*vec3(.93,1.05,.52)','vec3(Y)*vec3(1.02,1.02,.58)').replace(/ac\*[\d.]+\)/,'ac*'+c2.toFixed(3)+')');return r};w.moods=f.moods;module.exports=w}
// ---- the evening of this film. az = compass of the sun (0 north, 90 east, 180 south, 270 west): turn it for your shot, keep the rest near this.
{const f=module.exports,m=f.moods,g=m.golden.mood,put=(n,az,el,mood)=>{m[n]={az,el,mood:{...g,calm:.86,calm2:.86,...mood}}};
 // low amber sun, deep violet shade (b1-b7)
 put('dusk',285,7,{sunC:[2.35,1.18,.52],shadeC:[.21,.25,.46],gain:.92,contrast:1.16,sat:.94,zen:[.028,.050,.135],midCool:[.115,.125,.235],midWarm:[.80,.36,.19],hazeCool:[.20,.19,.30],hazeWarm:[.98,.46,.22],hazeB:1/24000,glow:[1.5,.70,.28],cloudCool:[.40,.25,.30],cloudWarm:[1.75,.78,.36],cloudShade:[.085,.080,.140],cirrus:[.60,.28,.22],clouds:.62,dusk:1.0,top:.36,seaShade:[.36,.42,.60],seaSun:[1.10,.80,.62]});
 // the last red light (b9-c4)
 put('ember',285,4,{sunC:[2.45,.92,.38],shadeC:[.165,.20,.42],gain:.90,contrast:1.18,sat:.95,zen:[.018,.034,.105],midCool:[.075,.085,.185],midWarm:[.78,.25,.13],hazeCool:[.135,.135,.245],hazeWarm:[.95,.33,.16],hazeB:1/22000,glow:[1.6,.55,.20],cloudCool:[.30,.17,.23],cloudWarm:[1.8,.60,.27],cloudShade:[.055,.055,.110],cirrus:[.55,.20,.17],clouds:.6,dusk:1.0,top:.32,seaShade:[.27,.33,.52],seaSun:[1.10,.66,.50]});
 // afterglow: blue land, burning horizon (d)
 put('after',285,3,{sunC:[1.05,.62,.52],shadeC:[.17,.235,.44],gain:.92,contrast:1.12,sat:.90,zen:[.012,.030,.095],midCool:[.050,.075,.170],midWarm:[.58,.25,.18],hazeCool:[.095,.130,.255],hazeWarm:[.70,.33,.24],hazeB:1/17000,mistB:1/2200,mistH:55,mistY:40,glow:[1.0,.42,.22],cloudCool:[.17,.14,.23],cloudWarm:[.95,.36,.24],cloudShade:[.040,.048,.100],cirrus:[.32,.15,.17],clouds:.35,dusk:.9,top:.30,seaShade:[.24,.33,.54],seaSun:[.80,.62,.60]});
 // first light: cold blue breaking into red gold (g)
 put('first',88,5,{sunC:[2.15,1.05,.60],shadeC:[.20,.27,.50],gain:.92,contrast:1.14,sat:.94,zen:[.030,.066,.170],midCool:[.115,.160,.300],midWarm:[.86,.45,.30],hazeCool:[.19,.23,.37],hazeWarm:[1.0,.54,.34],hazeB:1/20000,mistB:1/1700,mistH:60,mistY:40,glow:[1.4,.70,.36],cloudCool:[.34,.27,.36],cloudWarm:[1.6,.80,.48],cloudShade:[.080,.090,.165],cirrus:[.50,.28,.28],clouds:.4,dusk:1.0,top:.36,seaShade:[.32,.42,.62],seaSun:[1.0,.80,.70]});
 // storm-lit cloud sea at dusk (a1-a3, b7) and the same at first light (g1)
 const slab={y0:1500,y1:2300,size:24000,c0:.40,c1:.60,edge:8,dens:.010};
 m.stormsea={...m.dusk,el:6,mood:{...m.dusk.mood,clouds:.55,slab:{...slab,sun:[2.1,.95,.42],amb:[.115,.125,.225]}}};
 m.firstsea={...m.first,mood:{...m.first.mood,mistB:0,slab:{...slab,sun:[1.9,.95,.55],amb:[.13,.165,.29]}}};}
