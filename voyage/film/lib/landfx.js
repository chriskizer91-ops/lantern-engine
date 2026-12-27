// Finishing touches for the land shots, all in the finishing pass. Use:  code:require('../lib/landfx.js')({water:{…},gold:{…},castle:{…}})
//  water  {k,rough,y,far}   water mirrors what stands behind it (cliffs, hills, trees, castle), read out of the picture itself and lit like it. y = height of the water (0 = sea), a number or words for the shader ('mirSet.y' with lib/landmirror.js)
//                           past = 1: where a near thing (a tower with wide eaves) hides what the water mirrors, look just beside it instead of leaving the water bare
//                           even = one light on all of the water (0 shade … 1 sun) instead of hard-edged shadows on it
//  gold   {k,c,p}           water between us and the sun turns the colour c instead of pale lilac
//  grass  {k,c}   yellow-green grass and leaves pulled to the colour c (dry gold) before the light is laid on
//  tight  how close to the sun the warm part of the sky stays (the look has 2, 8 to 12 = only round the sun, blue-violet elsewhere)
//  veil:1 clouds hide the sun's disc completely (without it a speckled ball shows through them)
//  dim    the whole picture darker before the contrast (1 = as is, .7 = a lot)
//  castle {glow}            Hearthstone Keep: slate roofs with rows of tiles in place of flat blue, warm lit windows
module.exports=(o={})=>{const n=x=>(+x).toFixed(5),v=a=>'vec3('+a.map(n).join(',')+')';let pre='',mid='',head='';
 if(o.castle){const c=o.castle;head+='float cHash(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}\n';
  pre+=`vec3 kR=dir*far,kN=normalize(cross(dFdx(kR),dFdy(kR))+1e-9);if(!isSky&&!onSea&&length(Q.xz-vec2(23400.,12400.))<112.&&Q.y>98.){
   float kb=smoothstep(1.5,2.3,col.b/max(col.r,.001));                       // the flat blue of the roofs
   float wall=smoothstep(1.5,1.2,col.b/max(col.r,.001))*smoothstep(.75,.95,col.b/max(col.r,.001))*smoothstep(.10,.03,abs(col.g-(col.r+col.b)*.5)/max(col.g,.001)*.5);
   vec2 tg=normalize(vec2(-kN.z,kN.x)+1e-6);float cu=dot(Q.xz-vec2(23400.,12400.),tg),row=floor(Q.y*1.45);vec2 tc=vec2(cu*.95+.5*mod(row,2.),Q.y*1.45),tf=fract(tc);
   float px=far*fwidth(p.y)*1.2,fade=smoothstep(.9,.25,px);
   float tile=(.58+.42*smoothstep(0.,.34,tf.y))*mix(.72,1.,smoothstep(0.,.13,tf.x)*smoothstep(1.,.87,tf.x))*(.74+.52*cHash(floor(tc)+7.));tile=mix(.82,tile,fade);
   float kl=max(col.b,.02);vec3 slate=kl*${v(c.slate||[.50,.60,.98])}*tile*1.15;slate=mix(slate,kl*vec3(.62,.60,.72)*tile,.35*cHash(floor(tc*.33)));col=mix(col,slate,kb);
   vec2 sc=vec2(cu*.62+.5*mod(floor(Q.y*1.25),2.),Q.y*1.25);float st=(.80+.40*cHash(floor(sc)+3.));col*=mix(1.,mix(1.,st,fade),wall*(1.-kb)*(1.-smoothstep(.5,.8,abs(kN.y))));
   float win=smoothstep(1.12,1.45,col.r/max(col.b,.001))*smoothstep(.16,.34,col.r)*(1.-smoothstep(.4,.7,abs(kN.y)));if(win>.01)cGlow=win*${n(c.glow||1.3)}*vec3(1.5,.52,.08)-win*vec3(0.,.05,.12);}`;
  mid+='col+=cGlow;'}
 if(o.gold){const g=o.gold;pre+=`if(onSea){float gw=pow(max(0.,.5+.5*dot(normalize(dir.xz),normalize(sunDir.xz))),${n(g.p||60)});float gY=dot(col,vec3(.3,.6,.1));col=mix(col,gY*${v(g.c||[1.75,.86,.36])},gw*${n(g.k??.9)});}`}
 if(o.grass){const g=o.grass;pre+=`if(!isSky&&!onSea){float gk=smoothstep(.62,.90,col.g/max(col.r,.001))*smoothstep(.30,.62,(col.g-col.b)/max(col.g,.001));float gY=dot(col,vec3(.3,.6,.1));col=mix(col,gY*${v(g.c||[1.0,.66,.26])},gk*${n(g.k??.7)});}`}
 if(o.water){const w=o.water,Y=typeof w.y==='string'?w.y:n(w.y??0),dry=typeof w.y==='string'?'&&sceneInk.a<.9':'',past=w.past?'for(int m=0;m<7&&dz<far*.8;m++){float q=float(m);e.x=clamp(p.x+(mod(q,2.)<.5?-1.:1.)*ceil(q*.5)*.004,.001,.999);dz=linearDepth(e);}':'';if(w.even!=null)pre+=`{float w0=dir.y<-.0008?(${Y}-model[3].y)/dir.y:1e9;if(w0>0.&&w0<far+.05${dry})shadow=mix(shadow,${n(w.even)},.8);}`;mid+=`{float wt0=dir.y<-.0008?(${Y}-model[3].y)/dir.y:1e9;bool wet=wt0>0.&&wt0<far+.05${dry};if(wet&&wt0<${n(w.far||6000)}){float keepF=far;far=wt0;vec3 keepQ=Q;Q=model[3].xyz+dir*far;
   vec2 a1=texture2D(filmWind,Q.xz/43.+aetherTime*vec2(.013,.007)).rg-.5,a2=texture2D(filmWind,Q.xz/11.-aetherTime*vec2(.016,-.011)).gr-.5,a3=texture2D(filmWind,Q.xz/3.1+aetherTime*vec2(.05,.03)).rg-.5;
   vec2 wv=(a1*.8+a2*.7+a3*.6)*${n(w.rough??.05)};vec3 A=vec3(0.);float W0=0.;
   for(int i=0;i<5;i++){float j=(float(i)+rand(gl_FragCoord.xy+float(i)*17.))/5.-.35;vec3 rd=normalize(vec3(dir.x+wv.x*.4,abs(-dir.y+wv.y)+abs(j)*${n(w.rough??.05)}*1.6+.0004,dir.z+wv.x*.4));float t=max(60.,${n(w.guess||900)}-far);vec2 e=vec2(-1.);float dz=0.;vec3 P=Q;
    for(int k=0;k<3;k++){P=Q+rd*t;vec3 c=(P-model[3].xyz)*mat3(model);if(c.z>-.1){e=vec2(-1.);break;}e=(c.xy/-c.z-vec2(proj[3].x,proj[3].y))/vec2(proj[0].x,proj[1].y)*.5+.5;if(e.x<.001||e.x>.999||e.y<.001||e.y>.999)break;dz=linearDepth(e);${past}t=clamp(length(c)*dz/max(.1,-c.z)-far,2.,60000.);}
    if(e.x<.001||e.x>.999||e.y<.001)continue;float up=1.-smoothstep(.93,.998,e.y);if(up<=0.)continue;e.y=min(e.y,.998);
    if(texture2D(dist,e).r>=.9999999||dz<far*.8)continue;P=Q+rd*t;if(P.y<${Y}+.6)continue;
    float s2=filmSun(P+vec3(0.,6.+t*.0012,0.));A+=texture2D(view,e).rgb*mix(${v(w.shadeC||[.2,.24,.44])},${v(w.sunC||[2.2,1.1,.5])},s2)*${n(w.gain??.92)}*up;W0+=up;}
   float fr=mix(${n(w.min??.35)},1.,pow(1.-clamp(-dir.y,0.,1.),6.));if(W0>0.)col=mix(col,A/W0,W0/5.*fr*${n(w.k??.8)});far=keepF;Q=keepQ;}}`}
 const tight=o.tight?`F.dayHook=F.dayHook.replace('0.,1.),2.);','0.,1.),${n(o.tight)});');if(F.dayHook.indexOf('${n(o.tight)}')<0)throw 'landfx: no sky';`:'';
 const dim=o.dim?`if(F.post.split('col=max(col,0.);').length!==2)throw 'landfx: look.js changed (3)';F.post=F.post.replace('col=max(col,0.);','col=max(col*${n(o.dim)},0.);');`:'';
 const veil=o.veil?`{const q=F.dayHook.split('(1.-cover*.985)*.8');if(q.length!==2)throw 'landfx: no sun disc';F.dayHook=q.join('pow(clamp(1.-cover,0.,1.),4.)*.8');}`:'';
 return `
{F.head+=${JSON.stringify('\n'+head)};const a='col*=onSea?',b='float L1=min(far,140000.)';if(F.post.split(a).length!==2||F.post.split(b).length!==2)throw 'landfx: look.js changed';
 F.post=F.post.replace(a,()=>${JSON.stringify(pre)}+a).replace(b,()=>${JSON.stringify(mid)}+b);F.post='vec3 cGlow=vec3(0.);'+F.post;${tight}${dim}${veil}}
`};
