// A sea of real cloud for page shots (made for the SKY shots, free for all).   const C=require('../lib/cloud.js')({...});  module.exports={mood:{…}, code:C.code, setup:C.setup, page(X,…){ X.cloud=(U,s)=>{ U.cP.value[0].set(…) } }}
// The cloud is a height map of heaped domes (cloud-height.f32, 20 km, repeats) with a fine 3d noise skin (cloud-noise.rgba), walked ray by ray in the finishing pass, lit by the sun with long shadows worked out beforehand for this sun.
// y0 height of the lanes between the heaps, k how tall the heaps are (1: up to 2000 m, .4 a rolling sea), base underside, cut metres taken off everything (more: open holes), off [x,z] moves the pattern
// local: GLSL  float cLocal(vec3 q,float t)  0..1 extra cloud near the ship, box: GLSL vec2 cBox(vec3 ro,vec3 rd) the piece of the ray where it can be; cP[8] are free vec4 for the shot, cShip = world → ship, cLamp[6] = lights in the cloud (xyz, strength)
module.exports=(o={})=>{
 const O=Object.assign({y0:1500,k:.42,base:1000,cut:0,off:[0,0],tile:20000,sun:[2.3,1.0,.42],amb:[.17,.185,.34],low:[.045,.055,.13],ext:.11,lx:.05,soft:22,skin:1,steps:150,reach:120000,melt:26000,local:null,box:null,lst:1.2,min:2.6,fine:.0075,lamp:[1.,.62,.26],calm:1,hmax:2200},o);
 const n=x=>(+x).toFixed(6),v=a=>'vec3('+a.map(n).join(',')+')';
 const head=`
  uniform highp sampler2D cMap,cFar;uniform highp sampler3D cNoi;uniform float cPix,cSub,cTime;uniform vec2 cOff,cHalf;uniform sampler2D cPic;uniform vec4 cP[8],cLamp[6];uniform mat4 cShip;
  const float cY0=${n(O.y0)},cK=${n(O.k)},cD=${n(74*O.skin)};
  float cDet,cLit;vec2 cW;   // the skin also pushes sideways, so that no wall stands straight
  float cSkin(vec3 q,float px){ // metres that the skin stands out, finer the nearer
   float l=log2(max(px,.002));q.y-=cTime*1.1;q.x+=cTime*2.;
   vec4 a=textureLod(cNoi,q/1500.,max(0.,l-3.5)),b=textureLod(cNoi,q.zxy/370.+.37,max(0.,l-1.5));
   cW=(vec2(a.b,a.a)-.5)*${n(230*O.skin)}+(vec2(b.a,b.r)-.5)*${n(130*O.skin)};
   float d=(a.r-.5)*95.+(a.g-.5)*44.+(b.g-.5)*82.+(b.b-.5)*46.;cDet=(a.g-.5)*.5+(b.g-.5)*1.3+(b.b-.5)*.8;
   if(px<1.6){vec4 c=textureLod(cNoi,q.yzx/83.+.11,max(0.,l+.62));float f=1.-smoothstep(.8,1.6,px);d+=((c.g-.5)*42.+(c.b-.5)*23.-(c.a-.5)*10.)*f;cDet=mix(cDet,cDet*.6+(c.g-.5)*1.5+(c.b-.5)*.9,f);}
   if(px<.30){vec4 c=textureLod(cNoi,q.xzy/19.+.71,max(0.,l+2.8));d+=((c.g-.5)*10.+(c.b-.5)*5.-(c.a-.5)*4.)*(1.-smoothstep(.12,.30,px));}
   return d*${n(O.skin)};}
  vec4 cAt(vec3 q,float px){return textureLod(cMap,(q.xz+${`vec2(${n(O.off[0])},${n(O.off[1])})`})/${n(O.tile)},max(0.,log2(max(px,.002)/9.77)));}
  ${O.lift?O.lift:'float cLift(vec3 q){return 0.;}'}
  float cSkin2(vec3 q,float px){float l=log2(max(px,.002));q.y-=cTime*1.1;q.x+=cTime*2.;return ((textureLod(cNoi,q/1500.,max(0.,l-3.5)).r-.5)*105.+(textureLod(cNoi,q.zxy/370.+.37,max(0.,l-1.5)).g-.5)*92.)*${n(O.skin)};}
  float cDeep2(vec3 q,float px,vec4 m){float s=cSkin2(q,px)+cY0+(m.r-${n(O.cut)})*cK+cLift(q)-q.y;return min(s,(q.y-${n(O.base)})*.7+s*.25);}
  float cDeep(vec3 q,float px,out vec4 m){float s=cSkin(q,px);m=cAt(q+vec3(cW.x,0.,cW.y),px);s+=cY0+(m.r-${n(O.cut)})*cK+cLift(q)-q.y;return min(s,(q.y-${n(O.base)})*.7+s*.25);}
  ${O.local||'float cLocal(vec3 q,float t){return 0.;}'}
  ${O.box||'vec2 cBox(vec3 ro,vec3 rd){return vec2(1.,-1.);}'}
  vec4 cMarch(vec3 ro,vec3 rd,float far,float dth,out float hit){
   hit=0.;float mu=dot(rd,sunDir),mp=max(mu,0.),yT=cY0+(${n(O.hmax)}-${n(O.cut)})*cK+cD+${n(O.liftMax||0)},yB=${n(O.base)};
   float s0=1e9,s1=-1.;
   if(ro.y<yT||rd.y<0.){s0=ro.y>yT?(ro.y-yT)/-rd.y:0.;s1=rd.y<-1e-5?(ro.y-yB)/-rd.y:rd.y>1e-5?(yT-ro.y)/rd.y:1e9;if(ro.y<yB){if(rd.y<=0.)s1=-1.;else{s0=(yB-ro.y)/rd.y;}}}
   s1=min(s1,min(far,${n(O.reach)}));if(s1<=s0){s0=1e9;s1=-1.;}
   vec2 lb=cBox(ro,rd);lb.x=max(lb.x,0.);lb.y=min(lb.y,far);if(lb.y<=lb.x)lb=vec2(1e9,-1.);
   float t=min(s0,lb.x),end=max(s1,lb.y);if(t>1e8)return vec4(0.,0.,0.,1.);
   float T=1.,W=0.,was=0.,walk=0.;vec3 C=vec3(0.);
   float ph=.62+${n(O.glow??.62)}*mp*mp*mp+${n(O.silver??1.1)}*pow(mp,24.);
   t+=dth*max(${n(O.min)},t*.006);
   for(int i=0;i<${O.steps};i++){
    if(t>=end||T<.012)break;
    vec3 q=ro+rd*t;bool inL=t>=lb.x&&t<lb.y,inS=t>=s0&&t<s1;
    if(!inL&&!inS){t=max(t+.01,lb.x>t?min(lb.x,s0>t?s0:1e9):s0>t?s0:end);continue;}
    float px=t*cPix,fine=max(${n(O.min)}*mix(.40,1.,smoothstep(12.,60.,t)),t*${n(O.fine)})*(1.+1.5*(1.-T)),st=1e6,d=0.,s=0.,e=${n(O.ext)}*(1.+${n(O.near??3.6)}*exp(-t*.008));vec4 m=vec4(0.);
    if(inS){m=cAt(q,px);float h=q.y-(cY0+(m.r-${n(O.cut)})*cK+cLift(q));
     float hc=q.y-${O.lift?'(max(0.,cP[0].w)*1.6+max(0.,cP[1].z)*2.1)':'0.'}-cY0+${n(O.cut)}*cK-cD*1.7;   // over the highest top within 3500, 900, 150 m one may stride that far
     if(hc>m.a*cK){vec4 M=textureLod(cFar,(q.xz+vec2(${n(O.off[0])},${n(O.off[1])}))/${n(O.tile)},0.);float hd=max(length(rd.xz),.02),dn=max(-rd.y,1e-4);
      st=max(fine,hc>M.g*cK?min(${n(3300*O.tile/20000)}/hd,(hc-M.g*cK)/dn+90.):hc>M.r*cK?min(${n(820*O.tile/20000)}/hd,(hc-M.r*cK)/dn+40.):min(${n(140*O.tile/20000)}/hd,(hc-m.a*cK)/dn+12.));}
     else if(h>cD*2.2)st=max(fine,min((h-cD*1.7)*.3,fine*9.));
     else{s=cDeep(q,px,m);d=clamp(s/(min(${n(O.soft)},1.6+t*.028)+px*${n(O.softpx||5)}),0.,1.)*smoothstep(2.,20.,t);st=s>0.?fine:max(fine,min(-s*.24,fine*5.+1.5));}
     if(s>0.&&was>fine*1.6&&walk<=0.){t-=was-fine*(.3+.7*dth);walk=was+fine;was=fine;continue;}
     if(walk>0.){st=min(st,fine);walk-=st;}}
    else if(s0>t)st=s0-t;
    float dl=0.,ll=1.;if(inL){cLit=1.;dl=cLocal(q,t);ll=cLit;${O.lnear?`float ls=${n(O.lst)}*mix(${n(O.lnear)},1.,smoothstep(3.,22.,t));`:`const float ls=${n(O.lst)};`}st=min(st,dl<0.?max(ls,-dl):ls*(1.+(1.-T)));dl=max(dl,0.);}else if(lb.x>t)st=min(st,lb.x-t+.01);
    was=st;
    if(d+dl>.002){
     float px1b=max(px*2.,60.);float k=clamp(t/900.,1.,${n(O.kmax||4.)}),lit=1.,od=0.,ao=1.;
     if(d>0.){
      lit=smoothstep(${n(O.lit0??-12)},${n(O.lit1??70)},q.y+px*${n(O.litpx||4)}-(cY0+(m.g-${n(O.cut)})*cK)-cLift(q));
      vec3 a=q+sunDir*15.*k,b=q+sunDir*62.*k;float px1=px*2.,px2=px*4.;
      od=clamp(cDeep2(a,px1,cAt(a+vec3(cW.x,0.,cW.y),px1))/${n(O.lsoft||9)},0.,1.)*24.*k+clamp(cDeep2(b,px2,cAt(b+vec3(cW.x,0.,cW.y),px2))/${n((O.lsoft||9)*1.6)},0.,1.)*60.*k;
      ao=smoothstep(-120.,150.,q.y-(cY0+(m.b-${n(O.cut)})*cK))*(.45+.55*exp(-s*.018));}
     if(dl>0.){if(d<=0.)lit=ll;float a=max(0.,cLocal(q+sunDir*2.2,t)),b=max(0.,cLocal(q+sunDir*6.5,t));od=max(od,(a*3.+b*7.)*${n(O.lext||4)});}
     float x=od*${n(O.lx)};float beer=exp(-x*1.25)*.86+${n(O.bleed??.14)}*exp(-x*.30);
     float thin=exp(-x*.7),dt=d>dl?cDet:0.;beer*=clamp(1.+${n(O.crease??1.5)}*dt,.25,1.9);ao*=clamp(1.+1.0*dt,.30,1.7);
     if(d>dl){vec2 sd=sunDir.xz/length(sunDir.xz);float sl=(cAt(q+vec3(sd.x,0.,sd.y)*170.,px1b).r-cAt(q-vec3(sd.x,0.,sd.y)*60.,px1b).r)*cK/230.;beer*=clamp(${n(O.form0??.80)}-sl*${n(O.form??1.0)},.10,1.35);ao*=clamp(1.-sl*.25,.7,1.2);}   // the big round shape turns to the sun or away from it
     ao=max(ao,.26*clamp(1.+1.7*dt,.1,2.4)); // deep shade keeps its folds
     vec3 c=${v(O.sun)}*lit*beer*(.62+(ph-.62)*(.25+.75*thin)*(dl>d?${n(O.lsil??.45)}:1.))+mix(${v(O.low)},${v(O.amb)},ao);
     for(int j=0;j<6;j++){if(cLamp[j].w>0.){vec3 r=cLamp[j].xyz-q;float r2=dot(r,r);c+=${v(O.lamp)}*cLamp[j].w/(r2+2.)*exp(-sqrt(r2)*.05);}}
     c/=1.+.30*max(0.,max(c.r,max(c.g,c.b))-1.1);
     c=mix(c,vec3(1.12,1.09,1.08)*(.93+.10*lit*beer+.05*ao),cP[2].x);
     float op=1.-exp(-(d*e+dl*${n((O.lext||4)*O.ext)})*st);
     C+=T*op*c;W+=T*op;hit+=T*op*t;T*=1.-op;}
    t+=st;}
   if(W>0.)hit/=W;T=T<.012?0.:T;return vec4(C,T);}`;
 const veil=`float op=1./${n(O.melt)}*hit*(1.+hit/${n(O.melt*1.6)});vec3 T3=exp(-op*vec3(.85,1.,1.18));K=vec4(K.rgb*T3+hor*(1.-T3)*(1.-K.a),K.a);`;
 const dth='fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+cSub*.61803399)';
 const post=`{vec4 K=vec4(0.,0.,0.,1.);vec2 cg=(p-cOff/rez)*cHalf,cb=floor(cg);float cw=0.;K=vec4(0.);
   for(int i=0;i<9;i++){vec2 o=cb+vec2(float(i%3)-.5,float(i/3)-.5),dd=abs(o-cg);vec2 u=o/cHalf;float zz=linearDepth(u+cOff/rez),w=max(0.,1.25-dd.x)*max(0.,1.25-dd.y);if(abs(zz-z)<.12*z){K+=texture2D(cPic,u)*w;cw+=w;}}
   if(cw>.3)K/=cw;else{float hit;K=cMarch(model[3].xyz,dir,isSky?1e6:far,${dth},hit);if(K.a<1.){${veil}}}
   ${O.pre||''}
   col=col*K.a+K.rgb;col=mix(col,vec3(1.16,1.13,1.12),cP[2].y);}
   ${O.after||''}`;
 // the same walk at half size, kept in its own picture: soft cloud does not need more, and the ship's own pixels are walked at full size
 const small=`void main(){vec2 p=coords+cOff/rez;float z=linearDepth(p);vec4 v=proj*vec4(p*2.-1.,1.,1.);vec3 ray=mat3(model)*(v.xyz/abs(v.z)),dir=normalize(ray),DD=dir;float far=length(ray)*z;bool isSky=texture2D(dist,p).r>=.9999999;
   vec3 hor=@HOR@;float hit;vec4 K=cMarch(model[3].xyz,dir,isSky?1e6:far,${dth},hit);if(K.a<1.){${veil}}gl_FragColor=K;}`;
 const shade=(O.shadeNear?`if(distance(P,model[3].xyz)<${n(O.shadeNear)})return 1.;`:'')+(O.shade===false?'':`if(P.y<cY0){vec3 s=P+sunDir*((cY0+120.-P.y)/max(.06,sunDir.y));vec4 m=cAt(s,60.);return smoothstep(-40.,120.,(m.r-${n(O.cut)})*cK+cLift(s)-60.);}`);
 const land=(O.metal?`if(onSea){float tl=smoothstep(.02,.22,col.b-col.r)*${n(O.metal)};col=mix(col,vec3(dot(col,vec3(.26,.65,.09)))*vec3(.50,.66,.86),tl);}`:'')+(O.crag||'');
 const code=()=>`
  {const u0=F.uniforms;F.uniforms=(T,A)=>Object.assign(u0(T,A),{cMap:{value:null},cFar:{value:null},cNoi:{value:null},cPix:{value:.001},cOff:{value:new T.Vector2()},cHalf:{value:new T.Vector2(1,1)},cPic:{value:null},cSub:{value:0},cTime:{value:0},cP:{value:Array.from({length:8},()=>new T.Vector4())},cLamp:{value:Array.from({length:6},()=>new T.Vector4())},cShip:{value:new T.Matrix4()}})}
  F.head=F.head.replace('float filmHt(vec2 q){return texture2D(filmH,q/vec2(46080.,30720.)).r;}','float filmHt(vec2 q){vec2 u=q/vec2(46080.,30720.);return any(lessThan(u,vec2(.002)))||any(greaterThan(u,vec2(.998)))?-200.:texture2D(filmH,u).r;}');
  F.head=F.head.replace('float filmCloud(vec3 P){',${JSON.stringify(head+'\n  float filmCloud(vec3 P){'+shade)});
  F.post=F.post.replace('float Y=dot(col,vec3(.26,.65,.09));',${JSON.stringify(post)}+'float Y=dot(col,vec3(.26,.65,.09));');
  F.post=F.post.replace('col*=onSea?mix(',${JSON.stringify(land)}+'col*=onSea?mix(');
  F.cloudSmall=${JSON.stringify(small)}.replace('@HOR@',F.post.match(/vec3 hor=([\\s\\S]*?);\\n/)[1]);`;
 const setup={toString:()=>`async()=>{const F=FILM,A=AETHER,T=THREE,N=2048,U=F.U;let px=${O.tile}/N,K=${O.k};F.cloudKT=(k,t)=>{const c=k!==K||Math.abs(t/N-px)>1e-9;K=k;px=t/N;return c};
  const get=async u=>(await fetch('file://${__dirname}/'+u)).arrayBuffer();const raw=new Float32Array(await get('${O.map||'cloud-height.f32'}')),noi=new Uint8Array(await get('cloud-noise.rgba'));
  const H=raw.subarray(0,N*N),B=raw.subarray(N*N);${O.heap||''}
  const wide=(a,n,S)=>{let q=a.slice();for(const s of S)for(const d of [1,n]){const b=new Float32Array(n*n),m=n-1;for(let z=0;z<n;z++)for(let x=0;x<n;x++){const l=d===1?z*n+((x-s)&m):((z-s)&m)*n+x,r=d===1?z*n+((x+s)&m):((z+s)&m)*n+x;b[z*n+x]=Math.max(q[z*n+x],q[l],q[r])}q=b}return q};
  F.cloudTop=wide(H,N,[1,2,4,8]);
  {const n=256,k=N/n,a=new Float32Array(n*n).fill(-1e9);for(let z=0;z<N;z++)for(let x=0;x<N;x++){const o=(z/k|0)*n+(x/k|0);a[o]=Math.max(a[o],H[z*N+x])}const m=wide(a,n,[1,2,4,4]),g=wide(m,n,[8,16,9]),D=new Uint16Array(n*n*4);for(let i=0;i<n*n;i++){D[i*4]=T.DataUtils.toHalfFloat(m[i]);D[i*4+1]=T.DataUtils.toHalfFloat(g[i])}
   const t=new T.DataTexture(D,n,n,T.RGBAFormat,T.HalfFloatType);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=t.minFilter=T.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;U.cFar.value=t}
  F.cloudSun=()=>{const L=A.sunDir,h=Math.hypot(L.x,L.z),dx=L.x/h/px,dz=L.z/h/px,tan=L.y/h/K;let S=new Float32Array(N*N),Q=new Float32Array(N*N);const M=N-1;
   const roll=(src,dst,m,own)=>{const ox=Math.round(dx*m),oz=Math.round(dz*m),low=m*tan;for(let z=0;z<N;z++){const r=((z+oz)&M)*N;for(let x=0;x<N;x++){const v=src[r+((x+ox)&M)]-low,o=z*N+x;dst[o]=own?Math.max(src[o],v):v}}};
   roll(H,S,70,false);for(let m=14;m<14000;m*=2){roll(S,Q,m,true);[S,Q]=[Q,S]}
   const D=new Uint16Array(N*N*4),f=T.DataUtils.toHalfFloat;for(let i=0,j=0;i<N*N;i++,j+=4){D[j]=f(H[i]);D[j+1]=f(S[i]);D[j+2]=f(B[i]);D[j+3]=f(F.cloudTop[i])}
   U.cMap.value?.dispose();const t=new T.DataTexture(D,N,N,T.RGBAFormat,T.HalfFloatType);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;U.cMap.value=t};
  F.cloudSun();
  const n3=new T.Data3DTexture(noi,128,128,128);n3.format=T.RGBAFormat;n3.type=T.UnsignedByteType;n3.wrapS=n3.wrapT=n3.wrapR=T.RepeatWrapping;n3.magFilter=T.LinearFilter;n3.minFilter=T.LinearMipmapLinearFilter;n3.generateMipmaps=true;n3.unpackAlignment=1;n3.needsUpdate=true;U.cNoi.value=n3;
  const R=A.renderer,r0=R.render.bind(R);F.cloudRender=null;
  R.render=(s,c)=>{const m=s.children[0]?.name==='Hollow light'&&s.children[0].material;if(!m)return r0(s,c);F.postMat=m;const w=R.domElement.width>>1,h=R.domElement.height>>1;let k=F.cloudRender;
   if(!k){const f=m.fragmentShader,i=f.indexOf('void main(){');const u={...m.uniforms};delete u.cPic;const mm=new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:m.vertexShader,fragmentShader:f.slice(0,i)+F.cloudSmall});const q=new T.Mesh(new T.PlaneGeometry(2,2),mm);q.frustumCulled=false;const sc=new T.Scene();sc.add(q);
    k=F.cloudRender={sc,rt:new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthBuffer:false})};if(i<0)throw 'no main'}
   if(k.rt.width!==w||k.rt.height!==h)k.rt.setSize(w,h);U.cHalf.value.set(w,h);U.cPic.value=null;const p=R.getRenderTarget();R.setRenderTarget(k.rt);r0(k.sc,c);R.setRenderTarget(p);U.cPic.value=k.rt.texture;return r0(s,c)};
  const film0=F.film;F.film=(...a)=>{F.sub=0;return film0(...a)};const b0=F.before;
  F.before=(a,m,t)=>{b0?.(a,m,t);U.cSub.value=F.sub;U.cOff.value.set([.5,-.5,-.5,.5][F.sub&3],[.5,-.5,.5,-.5][F.sub&3]);F.sub++;U.cTime.value=t-20;U.cPix.value=2*Math.tan(A.camera.fov*Math.PI/360)/(F.H+F.PADY);if(window.SHIPF?.s)U.cShip.value.copy(SHIPF.s.body.matrixWorld).invert();window.X?.cloud?.(U,t-20,m,window.SHIPF?.s?.body.matrixWorld.elements)}}`};
 return {code:code(),setup,O,glsl:head};
};
