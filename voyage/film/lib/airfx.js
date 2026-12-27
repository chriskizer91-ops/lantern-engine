// Extra air for the finishing pass, written into a shot file as   code:require('../lib/airfx.js')({rays:{…},moon:{…}})
//  rays  shafts of light from the sun or moon through whatever stands before it (trunks, wings, arch): {c:[r,g,b], k: how close to the sun they stay (higher = tighter), far: metres from which a pixel counts as open sky, reach 0..1, haze: glow on near things}
//  moon  a big moon disc where the sun is: {r: radius in radians, c:[r,g,b], halo}
module.exports=(o={})=>{const v=a=>'vec3('+a.map(x=>(+x).toFixed(4)).join(',')+')',n=x=>(+x).toFixed(5);let s='';
 if(o.moon){const m=o.moon;s+=`{const h=F.dayHook;F.dayHook=h.replace(/return max\\(day,0\\.\\);\\}\\s*$/,()=>\`{float mr=length(d-sunDir),R0=${n(m.r||.035)};vec3 mx=normalize(cross(vec3(0.,1.,0.),sunDir)),my=cross(sunDir,mx);vec2 mu=vec2(dot(d,mx),dot(d,my))/R0;
   float md=1.-smoothstep(.965,1.,mr/R0);if(mr<R0*9.){float lim=sqrt(max(0.,1.-dot(mu,mu)));vec4 ma=texture2D(windAtlas,mu*.055+.23),mb=texture2D(windAtlas,mu*.17+.61);float sea=smoothstep(.40,.62,ma.r*.7+ma.g*.3);float face=mix(.60,1.,sea)*(.86+.28*mb.b)*(.62+.38*lim);
   vec3 mc=${v(m.c||[1.05,1.12,1.22])};float open=1.-cover*veil*${n(m.cloud??.9)};day=mix(day,mc*face*open+day*.15,md);day+=mc*${n(m.halo??.22)}*exp(-max(0.,mr-R0)/R0*1.1)*(1.-md)*(.35+.65*open);}}
   return max(day,0.);}\`);if(F.dayHook===h)console.error('no moon');}\n`}
 if(o.rays){const r=o.rays;s+=`{const p0=F.post,mark='float Y=dot(col,vec3(.26,.65,.09));';F.post=p0.replace(mark,()=>\`{vec3 Lv=normalize(sunDir*mat3(model));if(Lv.z<-.02){vec2 sp=(Lv.xy/-Lv.z-vec2(proj[3].x,proj[3].y))/vec2(proj[0].x,proj[1].y)*.5+.5;vec2 dl=(sp-p)*${n(r.reach??.9)};float ac=0.,ws=0.,wt=1.,dz=rand(gl_FragCoord.xy+3.);
   for(int i=0;i<${r.steps||28};i++){vec2 e=p+dl*(float(i)+dz)/${n(r.steps||28)};if(e.x<0.||e.x>1.||e.y<0.||e.y>1.)break;ac+=wt*smoothstep(${n((r.far||160)*.4)},${n(r.far||160)},linearDepth(e));ws+=wt;wt*=${n(r.decay??.965)};}
   float mu=max(0.,dot(dir,sunDir));col+=${v(r.c||[.5,.25,.12])}*(pow(mu,${n(r.k??14)})+${n(r.wide??.12)}*pow(mu,3.))*(ac/max(.001,ws))*(isSky?${n(r.sky??.15)}:min(1.,${n(r.base??.25)}+far/${n(r.full??40)}));}}\n\`+mark);if(F.post===p0)console.error('no rays');}\n`}
 return s+(o.more||'')};
