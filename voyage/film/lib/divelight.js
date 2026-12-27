// The light of Kore's fall (c3, c4): the last sun only reaches the upper edges of the cliffs, the walls below stand in cold blue-violet shade, the sea is clear turquoise with real waves.
//   node:   code:require('../lib/divelight.js').code()      page:  scripts:['lib/divelight.js'], then DIVE.set({line:[y0,y1,k,blue], rock:[r,g,b], sea:[r,g,b,k], …})
//   line  the height where the sunlight ends (metres, soft from y0 to y1), how much of the shade is ours, how far the rock turns to the colour `rock` in it
//   top   how much sun the rock above the line gets even where a hill stands in the way (0..1), and how strong the line wanders (metres), light on the shaded rock, on the lit rock
//   sea   colour of the clear water far off, k how strong       ship  [x,y,z,r] a ball that keeps the light it is painted with (the far ship)      her  [x,y,z,r] a ball round Kore: all of her cloth, the sheer one too, keeps the light it is painted with
//   wave  [x,z,height in metres,k] real waves, worked out for every point of the water, seen from near x,z      wdeep, wlit [r,g,b] the water's depth and the light in the crests
//   mark  [x,z,fx,fz] and wake [amp,speed,…]  the torn water under her when she skims it
if(typeof window==='undefined')exports.code=()=>`
{let T;const V3=(a)=>({value:new T.Vector3(...a)}),V4=(a)=>({value:new T.Vector4(...a)});const u0=F.uniforms;F.uniforms=(t,A)=>{T=t;return Object.assign(u0(t,A),{dvLine:V4([380,450,1,.85]),dvTop:V4([.9,60,.85,1]),dvFar:V4([260,900,1300,0]),dvRock:V3([.75,.88,1.75]),dvSea:V4([.45,1.35,1.45,.75]),dvShip:V4([0,0,0,0]),dvHer:V4([0,0,0,0]),dvWave:V4([0,0,.5,1]),dvBed:V4([.38,.47,.50,.17]),dvLand:V4([.75,.7,.75,0]),dvVeg:V4([1.6,3.7,2.5,0]),dvDeep:V3([.006,.085,.125]),dvLit:V3([.10,.80,.78]),dvMark:V4([0,0,1,0]),dvWake:V4([0,30,1,0]),dvGlint:V4([1.0,.55,.35,1.]),dvMist:V4([.62,.66,.80,.22])})};
 F.head+=\`
uniform vec4 dvVeg,dvFar,dvBed,dvLand,dvLine,dvSea,dvShip,dvHer,dvTop,dvWave,dvMark,dvWake,dvGlint,dvMist;uniform vec3 dvRock,dvDeep,dvLit;
float dvN(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.,0.),vec2(127.1,311.7)),dot(i+vec2(0.,1.),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453);return -1.+2.*mix(mix(h.x,h.y,u.x),mix(h.z,h.w,u.x),u.y);}
float dvOct(vec2 u,float c){u+=dvN(u);vec2 w=1.-abs(sin(u)),s=abs(cos(u));w=mix(w,s,w);return pow(1.-pow(w.x*w.y,.65),c);}
float dvMap(vec2 q,int n){float f=.17,a=1.,c=3.6,h=0.,tm=aetherTime*1.1;q.x*=.78;for(int i=0;i<6;i++){if(i>=n)break;h+=(dvOct((q+tm)*f,c)+dvOct((q-tm)*f,c))*a;q*=mat2(1.6,1.2,-1.2,1.6);f*=1.9;a*=.24;c=mix(c,1.,.2);}
 return h*.42;}   // 0 … about 1
float dvRip(vec2 q){float tm=aetherTime;return (dvN(q*2.1+vec2(tm*1.3,-tm*.7))*.5+dvN(q.yx*4.7+vec2(-tm*1.9,tm*1.1))*.3+dvN(q*10.3+tm*2.3)*.2);}
\`;
 const a='float own=(abs(',b='if(own<.5)col*=',c='float L1=min(far,140000.)',p0=F.post;if(p0.split(a).length!==2||p0.split(b).length!==2||p0.split(c).length!==2)throw 'divelight: raillight changed';
 F.post='bool dvW=false;float dvSurf=0.,dvBk=0.;vec3 dvVg;'+p0.replace(a,()=>\`bool dvH=!isSky&&length(Q-dvHer.xyz)<dvHer.w&&Q.y>.5,dvO=dvH||abs(sceneInk.a-.6)<.07&&far<140.;dvW=onSea||(!isSky&&!dvO&&Q.y<.45);
  if(!isSky&&!dvO){if(length(Q-dvShip.xyz)<dvShip.w)dvH=true;else
   if(!dvW){float dn=texture2D(filmWind,Q.xz/700.).r+.5*texture2D(filmWind,Q.xz/130.+Q.y/300.).g-.75;float ln=smoothstep(dvLine.x,dvLine.y,Q.y+dn*dvTop.y-dvFar.x*smoothstep(dvFar.y,dvFar.z,far));shadow=mix(shadow,max(shadow,dvTop.x)*ln,dvLine.z);
    float dy=dot(col,vec3(.42,.43,.15));
    // gullies, slabs and stones that the page's own rock paint leaves out
    {vec2 lq=Q.xz-dvWave.xy;float px=far*2./proj[1].y/rez.y,wa=dvN(Q.xz*.011)*1.6;float g1=dvN(vec2(lq.x*.075+wa,Q.y*.012))*.55+dvN(vec2(lq.x*.21+wa*2.,Q.y*.03+lq.y*.02))*.30+dvN(vec2(lq.y*.12-wa,Q.y*.02))*.25,g2=dvN(lq*.55)*.5+dvN(lq*1.6+Q.y)*.5;
     float st=smoothstep(12.,60.,Q.y);dy*=1.+dvLand.x*(g1*mix(.35,1.,st)/(1.+px*px*.12)+g2*.45/(1.+px*px*6.));
     float ins=smoothstep(.75,1.25,Q.y+dvN(lq*.11)*.25+dvN(lq*.45)*.12),low=1.-smoothstep(3.,14.,Q.y),tuft=smoothstep(.05,.45,dvN(lq*.17)*.8+dvN(lq*.52)*.5);
     float bc=(1.-ins)*low;dy*=1.+dvLand.y*low*(mix(1.,mix(.15,-.42,tuft),ins));dvBk=bc;}
    float dk=1.-smoothstep(.0,.55,shadow);float ct=clamp(pow(dy/.42,.55),.35,1.35);ct=mix(ct,1.5,smoothstep(.10,.02,dy));float vg=smoothstep(1.02,1.30,col.g/max(col.r,.001))*(1.-dvBk);
    dvVg=dot(col,vec3(.3,.6,.1))*dvVeg.rgb;col=mix(col,mix(dy*ct*mix(dvRock,vec3(2.25,1.98,1.36),dvBk*.85),dvVg,vg),dvLine.w*dk)*mix(dvTop.w,dvTop.z,dk);}
   else{onSea=true;dvSurf=smoothstep(dvBed.w,dvBed.w+.30,col.r)*smoothstep(.22,.55,-dir.y);float dy=dot(col,vec3(.25,.50,.25));col=mix(col,dy*dvSea.rgb,dvSea.a);}}
  \`+a).replace(b,()=>'if(dvH)own=1.;'+b).replace(c,()=>\`if(dvW&&dvWave.w>0.&&dir.y<-.0005&&far<2600.){
   float H=dvWave.z;vec3 eo=vec3(model[3].x-dvWave.x,model[3].y,model[3].z-dvWave.y);float t0=max(0.,(-H*.5*step(25.,eo.y)-eo.y)/dir.y),t1=(-H-eo.y)/dir.y,ta=t0,tb=min(t1,t0+60.),t=ta;
   if(t0<220.&&eo.y<25.){float ha=H-dvMap((eo+dir*ta).xz,3)*H,hb;hb=(eo+dir*tb).y+H-dvMap((eo+dir*tb).xz,3)*H;ha=max(ha,1e-4);
    for(int i=0;i<6;i++){t=mix(ta,tb,clamp(ha/(ha-hb),.02,.98));vec3 q=eo+dir*t;float h=q.y+H-dvMap(q.xz,3)*H;if(h<0.){tb=t;hb=h;}else{ta=t;ha=h;}}}
   vec3 q=eo+dir*t;float foot=max(.004,t*fwidth(p.y)*proj[1].y*.0+t*(2./proj[1].y)/float(textureSize(dist,0).y));     // metres a pixel covers
   float ep=max(.012,foot*.9);int oc=t<60.?6:t<400.?5:4;float h0=dvMap(q.xz,oc),hx=dvMap(q.xz+vec2(ep,0.),oc),hz=dvMap(q.xz+vec2(0.,ep),oc);
   float calm=1./(1.+foot*foot*9.);vec3 N=normalize(vec3((h0-hx)*H*mix(.35,1.,calm),ep,(h0-hz)*H*mix(.35,1.,calm)));
   if(t<45.){float rk=1.-smoothstep(8.,45.,t),er=max(.02,foot),r0=dvRip(q.xz);N=normalize(N-vec3(dvRip(q.xz+vec2(er,0.))-r0,0.,dvRip(q.xz+vec2(0.,er))-r0)/er*.045*rk);}
   // the torn water under her
   float foam=0.;if(dvWake.x>.001){vec2 rl=q.xz-(dvMark.xy-dvWave.xy);float bb=-dot(rl,dvMark.zw),l=dot(rl,vec2(-dvMark.w,dvMark.z));if(bb>-2.&&bb<60.){float k=dvWake.x*smoothstep(-1.5,.8,bb)*exp(-max(bb,0.)/22.),w=.22+.085*max(bb,0.);
     float n1=dvN(q.xz*vec2(2.3))*.5+dvN(q.xz*5.1)*.3+dvN(q.xz*11.)*.2,arm=.35+.13*max(bb,0.)+.12*n1,e=(abs(l)-arm)/w*1.6,mid=l/(w*.9);
     N=normalize(N+vec3(-dvMark.w,0.,dvMark.z)*sign(l)*e*exp(-e*e)*.9*k);foam=k*(smoothstep(.05,.55,exp(-e*e)*.75+n1*.55-.12)*.8+smoothstep(.10,.7,exp(-mid*mid)*.8+n1*.6-.10));}}
   vec3 V=-dir;float fr=.02+.98*pow(1.-max(dot(N,V),0.),5.);fr=min(fr,.72);
   vec3 rd=reflect(dir,N);rd.y=abs(rd.y)+.015;rd=normalize(rd);
   vec3 sk;{vec3 c1=rd*mat3(model);vec2 e=c1.z<-.02?(c1.xy/-c1.z-vec2(proj[3].x,proj[3].y))/vec2(proj[0].x,proj[1].y)*.5+.5:vec2(.5,2.);vec2 e2=clamp(e,vec2(.01),vec2(.99));e2.x=mix(e2.x,.5+.49*sin((e.x-.5)*2.),step(.5,abs(e.x-.5)));
     float up=max(rd.y,0.);vec3 far0=mix(mix(vec3(.16,.13,.30),vec3(.050,.066,.20),smoothstep(0.,.35,up)),vec3(.012,.032,.13),smoothstep(.3,.9,up));vec4 cw=texture2D(filmWind,rd.xz/(up+.25)*.10+.3);far0+=vec3(.42,.20,.26)*smoothstep(.5,.72,cw.r)*(1.-smoothstep(.5,1.,up))*.8;
     vec3 s0=texture2D(view,e2).rgb;bool skyThere=texture2D(dist,e2).r>=.9999999;float inn=smoothstep(1.10,.92,e.y)*step(0.,e.y);
     vec3 rk=dot(s0,vec3(.42,.43,.15))*dvRock*vec3(.17,.19,.42)*1.3;sk=mix(far0,skyThere?s0:rk,inn)*vec3(.72,.96,1.10);}
   vec3 dvMe=vec3(0.);float dvMk=0.;   // she herself in the water
   {vec3 C=dvHer.xyz-model[3].xyz,W=dir*t;vec3 r2=normalize(vec3(rd.x,rd.y,rd.z));float tc=dot(C-W,r2);if(tc>0.&&dvHer.w>0.){vec3 M=W+r2*tc;float dc=length(M-C);if(dc<1.7){vec3 c1=M*mat3(model);if(c1.z<-.1){vec2 e=(c1.xy/-c1.z-vec2(proj[3].x,proj[3].y))/vec2(proj[0].x,proj[1].y)*.5+.5;
     if(e.x>0.&&e.x<1.&&e.y>0.&&e.y<1.){float dd=linearDepth(e);if(abs(dd+c1.z)<2.4){dvMe=texture2D(view,e).rgb;dvMk=.5*smoothstep(1.7,1.1,dc);sk=mix(sk,dvMe,.9);}}}}}}
   float crest=clamp(h0-.35,0.,1.)*(1./(1.+t*t*.0009));vec3 L=normalize(sunDir);
   float df=pow(max(dot(N,normalize(vec3(L.x,.35,L.z)))*.4+.6,0.),6.);
   // the ground seen through the clear water: sand, weed and reef, lost in blue the deeper it lies
   vec2 bq=q.xz+N.xz*1.2,bw=vec2(dvN(bq*.021),dvN(bq*.021+37.))*16.;float bd=max(.35,-filmHt(q.xz+dvWave.xy)),r1=dvN((bq+bw)*.034)*.55+dvN((bq+bw)*.085+5.)*.28+dvN(bq*.21+9.)*.17,r2=dvN(bq*.55+3.)*.6+dvN(bq*1.3)*.4;
   float reef=smoothstep(-.02,.30,r1+r2*.12),cau=1.-abs(dvN(q.xz*1.15+vec2(aetherTime*.35,-aetherTime*.2)+dvN(q.xz*.6)*1.1)),ca2=1.-abs(dvN(q.zx*1.7-vec2(aetherTime*.3,aetherTime*.25)+dvN(q.xz*.8+7.)));cau=pow(cau*ca2,3.5)*(.4+.6*dvN(q.xz*.12))/(1.+foot*foot*30.);
   vec3 bed=mix(vec3(.60,.72,.58)*(.88+.22*r2),vec3(.10,.17,.13)*(.8+.7*r2),reef)*(.80+.75*cau)*dvBed.rgb,T=exp(-bd*(1.+.6/max(.3,V.y))*vec3(.62,.115,.085));
   vec3 wc=mix(dvDeep*(.8+.5*df)+dvLit*(.045+df*.10),bed,T)+dvLit*crest*.42;wc*=1.+dvLand.z*clamp(dot(N.xz,normalize(L.xz)),-.7,.9);
   vec3 sea=mix(mix(wc,sk,fr),dvMe,dvMk)+dvGlint.rgb*dvGlint.w*pow(max(dot(rd,L),0.),260.)*.9;
   float ln1=1.-abs(dvN(q.xz*2.6+dvN(q.xz*1.3)*.8)),ln2=1.-abs(dvN(q.xz*7.3+dvN(q.xz*4.)*.7)),ln3=1.-abs(dvN(q.xz*19.+dvN(q.xz*9.)*.8)),lace=ln1*ln1*ln1*.45+ln2*ln2*ln2*.35+ln3*ln3*ln3*.35*smoothstep(26.,8.,t);lace=mix(.40,lace,1./(1.+foot*foot*60.));
   float fo=smoothstep(.80,1.12,h0+dvN(q.xz*.9)*.16)*(1.-smoothstep(30.,170.,t))*dvWake.z;foam=max(foam,fo*.95);float fk=clamp(max(foam,dvSurf*.9*smoothstep(8.,30.,t)),0.,1.);foam=smoothstep(.0,.60,fk*1.18-(1.-lace)*1.02)*.85+fk*fk*.08;sea=mix(sea,mix(vec3(.20,.46,.56),vec3(.60,.64,.76),smoothstep(.25,.8,lace*fk+.15)),clamp(foam,0.,.9));
   col=mix(sea,col,smoothstep(500.,2400.,far)*.85+(1.-dvWave.w));}
  if(dvWake.x>.001){float am=0.;for(int i=0;i<10;i++){float bi=.4+float(i)*float(i)*.34+float(i)*.5,ri=.20+.036*bi;vec3 M=vec3(dvMark.x-dvMark.z*bi,.02+ri*.45,dvMark.y-dvMark.w*bi)-model[3].xyz;float tc=dot(M,dir);if(tc<.2)continue;float vis=smoothstep(-.5,.4,far-tc);vec3 W=dir*tc-M;float d2=dot(W,W)/(ri*ri);if(d2>5.)continue;
     vec2 u=vec2(dot(W.xz,dvMark.zw)+bi,W.y*1.4+dot(W.xz,vec2(-dvMark.w,dvMark.z)));float nn=dvN(u*3.1+float(i)*7.)*.55+dvN(u*8.3+3.)*.3+dvN(u*21.)*.15;am+=vis*exp(-d2)*smoothstep(-.25,.6,nn)*exp(-bi/dvWake.y);}
   col=mix(col,dvMist.rgb,clamp(am*dvMist.w*dvWake.x,0.,.85));}
  \`+c);}
`;
else window.DIVE={set(o){const U=FILM.U;if(!U?.dvLine)return;for(const [k,n] of Object.entries({line:'dvLine',top:'dvTop',far:'dvFar',rock:'dvRock',sea:'dvSea',ship:'dvShip',her:'dvHer',wave:'dvWave',bed:'dvBed',land:'dvLand',veg:'dvVeg',wdeep:'dvDeep',wlit:'dvLit',mark:'dvMark',wake:'dvWake',glint:'dvGlint',mist:'dvMist'}))if(o[k])U[n].value.set(...o[k])},
 // the direction her light comes from (it need not be the sky's sun), and her own shadows from that side
 key(az,el){const a=az*Math.PI/180,e=el*Math.PI/180;(this.dir??=new THREE.Vector3()).set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));RAIL.U.rDir.value.copy(this.dir)},
 shadow(pos,r){const l=AETHER.scene.children.find(o=>o.isDirectionalLight&&o.castShadow);if(!l)return;const c=l.shadow.camera;l.target.position.set(...pos);l.position.set(...pos).addScaledVector(this.dir||AETHER.sunDir,40);if(c.right!==r){Object.assign(c,{left:-r,right:r,top:r,bottom:-r,near:1,far:90});c.updateProjectionMatrix();l.shadow.normalBias=Math.min(.03,.0035*r);l.shadow.bias=-.0002*Math.max(1,r/6)}l.target.updateMatrixWorld();l.updateMatrixWorld()},
 // her sheer cloth writes its distance too: without that the finishing pass takes the hull or the rock behind a veil for the veil itself and tints it. k = how much light the sheer cloth takes (under 1: deeper wine)
 solid(w,k=1){for(const p of w.parts){const m=p.e.material;if(m.transparent&&!m.__dv){m.__dv=1;m.depthWrite=true;const b=m.userData.rail?.rBoost;if(b&&!m.userData.rail.uVeilMask)b.value*=k;m.alphaTest=Math.max(m.alphaTest||0,.12);m.needsUpdate=true}}},
 sun(az,el){const a=az*Math.PI/180,e=el*Math.PI/180;AETHER.sunDir.set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));RAIL.U.rDir.value.copy(AETHER.sunDir)}};
