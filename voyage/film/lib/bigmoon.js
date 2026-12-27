// A huge moon for the big map's own sky (wonders group). Put it last in `code`:  code:woodlight({...})+require('../lib/bigmoon.js')({r:.08})
// The moon stands where the light comes from (mood az, el). r: half its width in radians, L: how bright, halo: the glow round it, stars: extra faint stars
module.exports=(o={})=>{const n=x=>(+x).toFixed(5),v=a=>'vec3('+a.map(n).join(',')+')',r=o.r??.08;
 const g=`{float mr=${n(r)},mu=dot(d,sunDir),ang=acos(clamp(mu,-1.,1.));vec3 e1=normalize(cross(sunDir,vec3(0.,1.,0.))),e2=cross(e1,sunDir);
  {vec3 g=d*330.;vec3 id=floor(g);float hs=fract(sin(dot(id,vec3(41.13,17.77,93.1)))*43758.5453);vec3 fr=fract(g)-.5;day+=vec3(.80,.88,1.)*${n(o.stars??.8)}*step(.982,hs)*smoothstep(.24,.0,length(fr))*(1.-cover)*smoothstep(.02,.25,y)*(.12+1.1*pow(fract(hs*713.),3.))*(1.-exp(-ang*ang*30.));}
  day+=${v(o.halo||[.16,.21,.40])}*(.75*exp(-max(ang-mr,0.)/(mr*.55))+.42*exp(-ang/(mr*3.8)))*(.55+.75*cover);
  vec2 q=vec2(dot(d,e1),dot(d,e2))/sin(mr);float rr=length(q);if(mu>0.&&rr<1.03){float zz=sqrt(max(0.,1.-min(rr*rr,1.)));vec2 s=mat2(.86,.5,-.5,.86)*q*(1.+.25*(1.-zz));
   vec4 a=texture2D(windAtlas,s*.055+vec2(.31,.62)),b=texture2D(windAtlas,s*.17+vec2(.12,.40)),c0=texture2D(windAtlas,s*.55+.2);
   float sea=smoothstep(.43,.60,a.r*.62+b.g*.38);float tone=mix(1.02,.56,sea)*(.80+.40*c0.r);vec3 mo=mix(vec3(.94,.84,.72),vec3(1.,.97,.90),clamp(tone,0.,1.))*tone*(.70+.30*pow(zz,.45))*${n(o.L??1.5)};
   day=mix(day,mo,(1.-smoothstep(.985,1.004,rr))*(1.-.75*cover));}}
  return max(day,0.);`;
 return `\nF.dayHook=F.dayHook.replace('return max(day,0.);',${JSON.stringify(g)});`};
