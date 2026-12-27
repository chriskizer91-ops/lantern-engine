// Extra light for the big map's finishing pass, for shots under trees or beside an altar (wonders group). Use:  code:require('../lib/woodlight.js')({rays:…,lamps:[…]})
//  rays:{k,c:[r,g,b],far:[a,b]}   beams: open air seen between the trunks spreads towards the lens, away from the sun's place in the picture
//  lamps:[{p:[x,y,z],c:[r,g,b],r}]   a warm lamp: lights what is near it and glows in the mist
//  focus:{p,c,r}: farther than r metres from p everything sinks toward the colour c
//  green: how far the leaves are pulled to blue-black,  mist:{k,h,y}: a low ground mist of its own
module.exports=(o={})=>{const n=x=>(+x).toFixed(5),v=a=>'vec3('+a.map(n).join(',')+')';let s='';
 if(o.green!=null)s+=`if(!isSky){float gg=smoothstep(.0,.35,(col.g-max(col.r,col.b*.8))/max(col.g,.001));col=mix(col,vec3(dot(col,vec3(.3,.6,.1)))*${v(o.greenTo||[.62,.92,.86])},gg*${n(o.green)});}`;
 if(o.near)s+=`if(!isSky)col*=mix(${v(o.near.c)},vec3(1.),smoothstep(${n(o.near.a)},${n(o.near.b)},far));`;
 if(o.focus)s+=`if(!isSky){vec3 fq=Q-${v(o.focus.p)};col*=mix(${v(o.focus.c)},vec3(1.),exp(-dot(fq,fq)/${n(o.focus.r*o.focus.r)}));}`;
 for(const l of o.lamps||[])s+=`{vec3 lp=${v(l.p)};vec3 e=Q-lp;float d2=dot(e,e);if(!isSky)col+=(col*2.2+.012)*${v(l.c)}*exp(-d2/${n((l.r||6)*(l.r||6))})*6./(.8+d2);
   vec3 o0=model[3].xyz-lp;float b=dot(o0,dir),h2=max(dot(o0,o0)-b*b,.02),h1=sqrt(h2);float air=(atan((far+b)/h1)-atan(b/h1))/h1;col+=${v(l.c)}*air*${n(l.air??.02)};}`;
 if(o.mist)s+=`{float w=texture2D(filmWind,Q.xz/${n(o.mist.size||60)}+aetherTime*vec2(.012,.005)).r;float o3=${n(o.mist.k)}*fogPath(model[3].xyz.y-${n(o.mist.y)},model[3].xyz.y-${n(o.mist.y)}+dir.y*min(far,400.),${n(o.mist.h)},min(far,400.))*(.35+1.3*smoothstep(.25,.75,w));if(isSky)o3*=.6;
   col=mix(col,${v(o.mist.c)}*(.55+1.1*pow(max(0.,dot(dir,sunDir)),6.)),1.-exp(-o3));}`;
 if(o.rays)s+=`{vec3 Lv=normalize(sunDir*mat3(model));if(Lv.z<-.02){vec2 sp=(Lv.xy/-Lv.z)/vec2(proj[0].x,proj[1].y)*.5+.5;vec2 dl=(sp-p);float len=length(dl);dl*=min(1.,.75/max(len,.001));float acc=0.,wt=0.,dz2=rand(gl_FragCoord.xy+3.);
   for(int i=0;i<30;i++){float f=(float(i)+dz2)/30.;vec2 e=p+dl*f;float w=1.-f*.75;float op=0.;if(e.x>0.&&e.x<1.&&e.y>0.&&e.y<1.){op=smoothstep(${n(o.rays.far[0])},${n(o.rays.far[1])},linearDepth(e));}else op=${n(o.rays.out??.25)};acc+=op*w;wt+=w;}
   acc/=wt;float mu=max(0.,dot(dir,sunDir));col+=${v(o.rays.c)}*acc*acc*${n(o.rays.k)}*(.25+.9*pow(mu,${n(o.rays.pow||5)}))*(1.-exp(-min(far,120.)/${n(o.rays.depth||18)}));}}`;
 return `\nF.post=F.post.replace('float Y=dot(col,vec3(.26,.65,.09));',${JSON.stringify(s+'float Y=dot(col,vec3(.26,.65,.09));')});`+(o.fog?`\nF.fogAt=()=>${o.fog};`:'')+(o.canopy!=null?`\nF.canopyK=${o.canopy};`:'')};
