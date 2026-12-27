// The mark a low flier leaves on water: two running ridges and a torn bright line behind her, drawn in the finishing pass on the water plane.
//   const WK=require('../lib/wake.js');  code:WK.code({c:[r,g,b]})   scripts:['lib/wake.js']   in page:  X.before=s=>WAKE.at({x,y (water),z,f:[fx,0,fz] (heading),v,amp 0..1})
if(typeof window==='undefined')module.exports={code:(o={})=>{const v=a=>'vec3('+a.map(x=>(+x).toFixed(4)).join(',')+')';return `
{const u0=F.uniforms;F.uniforms=(T,A)=>Object.assign(u0(T,A),{wkA:{value:new T.Vector4(0,0,1,0)},wkB:{value:new T.Vector4(0,0,15,0)}});
 F.head+='\\nuniform vec4 wkA,wkB;\\n';const mark='float Y=dot(col,vec3(.26,.65,.09));',p0=F.post;
 F.post=p0.replace(mark,()=>\`float tw=(wkB.x-model[3].xyz.y)/(abs(dir.y)<1e-5?1e-5:dir.y);if(wkB.y>.001&&tw>0.&&tw<far+.06){vec3 QW=model[3].xyz+dir*tw;vec2 rl=QW.xz-wkA.xy;float b=-dot(rl,wkA.zw),l=dot(rl,vec2(-wkA.w,wkA.z));
   if(b>-1.2&&b<26.){float bb=max(b,0.),k=smoothstep(-1.2,.5,b)*exp(-bb/9.)*wkB.y;vec4 n1=texture2D(filmWind,vec2(l*.42,(b-wkB.z*aetherTime*.0)*.07)+QW.xz*.05),n2=texture2D(filmWind,QW.xz*.55+aetherTime*.02);
    float w=.10+.045*bb,arm=.16+.26*bb+.10*(n1.r-.5),e=(abs(l)-arm)/w,ridge=e*exp(-e*e)*2.3;        // slope of the ridge: one side bright, one dark
    float e2=(abs(l)-arm*1.75-.1)/(w*1.3),ridge2=e2*exp(-e2*e2)*1.4;
    float torn=exp(-l*l/(.05+.03*bb))*smoothstep(.42,.72,n2.g*.55+n1.g*.45+.12*exp(-bb*.5));
    col*=1.+k*(ridge*.55+ridge2*.30);col+=${v(o.c||[.7,.36,.24])}*k*(max(0.,ridge)*.16+torn*.42);}}
  \`+mark);if(F.post===p0)console.error('no wake');}
`}};
else window.WAKE={at(o){const U=FILM.U;if(!U?.wkA)return;U.wkA.value.set(o.x,o.z,o.f[0],o.f[2]);U.wkB.value.set(o.y,o.amp??1,o.v??15,0)}};
