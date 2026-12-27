// The Coven of the Moon Faire's night towns as a film set (runs inside a zone page). Real reflections in the water, moon shadows, every lantern
// and window a real lamp, haze that catches the light, a huge moon.   COVEN.init({...}) ; await COVEN.go(x,z) ; COVEN.film(q,q2,t,shutter,n)
window.COVEN=(()=>{const T=THREE,w=__w3d,R=w.renderer,P=w.P,S=P.scene,gl=R.getContext(),C={};let O;
 const V3=T.Vector3,U={uMoonP:{value:new V3(0,.4,-1).normalize()},uMoonD:{value:new V3(0,.4,-1).normalize()},uMoonC:{value:new V3(.30,.38,.62)},uSkyC:{value:new V3(.070,.080,.150)},uGndC:{value:new V3(.020,.018,.034)},
  uShadowT:{value:null},uShadowM:{value:new T.Matrix4()},uShadowOn:{value:0},uLP:{value:[]},uLC:{value:[]},uClip:{value:0},uWY:{value:-1e4},uWin:{value:3.2},uTm:{value:0},uSeed:{value:0},
  tRefl:{value:null},uRes:{value:new T.Vector2()},uOver:{value:1.12},uPx:{value:new T.Vector2(1,1)},uGlowMul:{value:.55},uWet:{value:0},uRough:{value:1},uDeep:{value:new V3(.006,.010,.016)},
  uMoonR:{value:.09},uMoonL:{value:1},uZen:{value:new V3(.010,.014,.040)},uMid:{value:new V3(.040,.045,.120)},uHor:{value:new V3(.085,.085,.180)},uCloud:{value:.6},uStars:{value:1},uHalo:{value:new V3(.30,.34,.62)},uCloudOff:{value:new T.Vector2(0,0)}};
 const NL=22;
 const NOISE=`
  float fh(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
  float fn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(fh(i),fh(i+vec2(1,0)),f.x),mix(fh(i+vec2(0,1)),fh(i+vec2(1,1)),f.x),f.y);}
  float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*fn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.7;a*=.5;}return s;}
  float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}`;
 const SHADOW=`uniform sampler2D uShadowT;uniform mat4 uShadowM;uniform float uShadowOn;
  float moonSh(vec3 P,float soft,float dz){if(uShadowOn<.5)return 1.;vec4 q=uShadowM*vec4(P,1.);vec3 u=q.xyz*.5+.5;if(any(lessThan(u.xy,vec2(.003)))||any(greaterThan(u.xy,vec2(.997))))return 1.;
   float s=0.,a=dz*6.2832;for(int i=0;i<6;i++){float r=sqrt((float(i)+.5)/6.)*soft;a+=2.399963;s+=step(u.z-.0011,texture2D(uShadowT,u.xy+vec2(cos(a),sin(a))*r).r);}return s/6.;}`;
 const HEAD=NOISE+SHADOW+`uniform vec3 uMoonD,uMoonC,uSkyC,uGndC,uLP[${NL}];uniform vec4 uLC[${NL}];uniform float uClip,uWY,uWin,uTm,uSeed,uGlowMul,uWet;
  float gDz(){return ign(gl_FragCoord.xy+uSeed*17.3);}`;
 // every surface: the same pictures and shapes, new light
 const patchSolid=m=>{let f=m.fragmentShader;const hasG=/uniform [^;]*uGlow\b/.test(f);const rep=(re,to)=>{const g=f.replace(re,()=>to);if(g===f)return false;f=g;return true};
  rep(/vec3 fogged\(vec3 c, vec3 w\) \{[^\n]*\}/,'vec3 fogged(vec3 c,vec3 w){return c;}');
  rep(/vec4 outC\(vec3 c\) \{[^\n]*\}/,'vec4 outC(vec3 c){return vec4(max(c,0.),1.);}');
  rep(/float shade\(vec3 w\) \{[^\n]*\}/,'float shade(vec3 w){return mix(1.,texture2D(uShade,paintUv(w)).r,uShadeK*.45);}');
  rep(/vec3 lampLight\(vec3 w, vec3 n\) \{[\s\S]*?\n    \}/,`vec3 lampLight(vec3 w,vec3 n){vec3 g=${hasG?'':'vec3(0.);//'}toLin(texture2D(uGlow,paintUv(w)).rgb)*uGlowK*uGlowMul*clamp(1.-max(w.y-uWY-1.8,0.)*.45,0.,1.)*(.35+.65*clamp(n.y,0.,1.));
    for(int i=0;i<${NL};i++){vec3 d=uLP[i]-w;float r2=dot(d,d);if(r2>uLC[i].w)continue;float k=1.-r2/uLC[i].w;d*=inversesqrt(r2);g+=uLC[i].rgb*max(dot(n,d)*.85+.15,0.)*k*k/(.35+r2);if(uWet>0.&&n.y>.55){vec3 hv=normalize(d+normalize(cameraPosition-w));float gr=fn(w.xz*vec2(9.,7.))*.6+fn(w.xz*31.)*.4;g+=uLC[i].rgb*uWet*pow(max(dot(n,hv),0.),70.)*k*(.25+1.9*gr*gr)/(1.2+r2*.35);}}return g;}`);
  rep(/vec3 nightLight\(vec3 w, vec3 n, float sh\) \{[\s\S]*?\n    \}/,`vec3 nightLight(vec3 w,vec3 n,float sh){vec3 hemi=mix(uGndC,uSkyC,n.y*.5+.5);float m=max(dot(n,uMoonD),0.);if(m>0.)m*=moonSh(w+n*.06,.0011,gDz());return hemi*sh+uMoonC*m;}`);
  f=f.replace('vec3 paintUvDummy','').replace(/c = mix\(c, alb \* 1\.15, gw\);/,'c=mix(c,alb*uWin,gw);').replace(/\+ alb \* \(1\.0 - uLit\)/,'+ alb*(1.0-uLit)*uWin*.55');
  f=f.replace(/uMoon \* pow\(max\(dot\(n, h\), 0\.0\), 40\.0\) \* uSpec \* sh/,'uMoonC*pow(max(dot(n,normalize(v+uMoonD)),0.),40.)*uSpec*sh');
  f=f.replace(/vec2 paintUv\(vec3 w\)/,HEAD+'\n    vec2 paintUv(vec3 w)').replace(/void main\(\) \{/,'void main(){if(uClip>.5&&vW.y<uWY+.004)discard;');
  // roofs and walls keep a little shine from the damp
  m.fragmentShader=f;Object.assign(m.uniforms,U);m.needsUpdate=true};
 const waterFrag=`varying vec3 vW;varying vec3 vN;varying vec2 vUv;uniform sampler2D tWater,uGlow,tRefl;uniform vec4 uMapK;uniform vec2 uRes,uPx;uniform float uTime,uOver,uRough;uniform vec3 uDeep;`+HEAD+`
  vec2 rip(vec2 p,float t,float far){vec2 g=vec2(0.);float a=.016;mat2 r=mat2(.8,.6,-.6,.8);float f=1.3;vec2 q=p;for(int i=0;i<4;i++){float k=a*(1.-smoothstep(6.,70.,far*f*.35));float e=.04;q=r*q;vec2 s=q*f+vec2(t*.22*(1.+float(i)*.35),-t*.13);float n0=fn(s),nx=fn(s+vec2(e,0.)),ny=fn(s+vec2(0.,e));vec2 d=vec2(nx-n0,ny-n0)/e;g+=k*(d*r);f*=2.1;a*=.72;}
   return g+.007*vec2(sin(dot(p,vec2(.7,.9))+t*.8),sin(dot(p,vec2(-.8,.55))+t*.6));}
  void main(){if(uClip>.5)discard;vec3 vv=cameraPosition-vW;float far=length(vv);vec3 v=vv/far;vec2 g=rip(vW.xz,uTm,far)*uRough;
   vec2 fd=normalize(v.xz+1e-6),sd=vec2(-fd.y,fd.x);float sf=dot(g,fd),ss=dot(g,sd),dz=gDz();
   vec2 uv0=(gl_FragCoord.xy/uRes-.5)/uOver+.5;vec3 rc=vec3(0.);
   for(int i=0;i<7;i++){float j=(float(i)+dz)/7.-.5;float b=(.010+.012*uRough)*j;vec2 o=vec2(2.*ss*(.25+v.y),2.*sf+b*2.)*uPx*.5/uOver;rc+=texture2D(tRefl,clamp(uv0+o,.002,.998)).rgb;}
   rc/=7.;float cs=clamp(v.y+sf,0.,1.),F=.035+.965*pow(1.-cs,4.2);
   vec3 tx=texture2D(tWater,vUv*.7+uTm*.002).rgb;vec3 g0=texture2D(uGlow,vec2(vW.x*uMapK.x+uMapK.z,vW.z*uMapK.y+uMapK.w)).rgb;
   vec3 body=uDeep*(.6+3.*tx.g)+uDeep*2.5*(uSkyC+uMoonC*.4*moonSh(vW,.002,dz))+g0*g0*vec3(.05,.030,.016);
   gl_FragColor=vec4(body*(1.-F)+rc*F*vec3(.86,.90,.95),1.);}`;
 const skyV='varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}';
 const skyF=NOISE+`varying vec3 vD;uniform vec3 uMoonP,uZen,uMid,uHor,uHalo;uniform float uMoonR,uMoonL,uTm,uCloud,uStars;uniform vec2 uCloudOff;
  void main(){vec3 d=normalize(vD);float y=max(d.y,0.);float mu=clamp(dot(d,uMoonP),-1.,1.),ang=acos(mu);
   vec3 c=mix(uHor,uMid,smoothstep(0.,.20,y));c=mix(c,uZen,smoothstep(.14,.75,y));
   float near=exp(-ang/(uMoonR*1.1));c+=uHalo*(.55*exp(-max(ang-uMoonR,0.)/(uMoonR*.55))+.34*exp(-ang/(uMoonR*3.6)));
   // stars
   {vec3 g=d*210.;vec3 id=floor(g);float h=fract(sin(dot(id,vec3(12.9898,78.233,37.719)))*43758.5453);vec3 o=fract(g)-.5;c+=vec3(.80,.88,1.)*uStars*step(.985,h)*smoothstep(.22,.0,length(o))*smoothstep(.03,.3,y)*(.10+1.1*pow(fract(h*917.),4.))*(1.-exp(-ang*ang*9.));}
   // the moon: seas, bright rays, small craters, a soft limb
   vec3 e1=normalize(cross(uMoonP,vec3(0.,1.,0.))),e2=cross(e1,uMoonP);vec2 q=vec2(dot(d,e1),dot(d,e2))/sin(uMoonR);float r=length(q);
   if(mu>0.&&r<1.05){float zz=sqrt(max(0.,1.-min(r*r,1.)));vec2 s=q*(1.+.25*(1.-zz));s=mat2(.86,.5,-.5,.86)*s;
     float sea=smoothstep(.44,.62,fbm(s*1.9+vec2(4.1,1.7))*.75+.25*fn(s*5.+9.)+.10*(s.x*.6-s.y*.5));
     float fine=fbm(s*8.+20.);float tone=mix(.98,.60,sea)*(.80+.36*fine);
     for(int i=0;i<26;i++){float fi=float(i);vec2 cp=vec2(fh(vec2(fi,3.1)),fh(vec2(fi,8.7)))*2.-1.;cp*=.92;float rr=.022+.075*pow(fh(vec2(fi,1.3)),3.);float dd=length(s-cp)/rr;tone+=(.16*exp(-pow((dd-1.)*4.,2.))-.09*exp(-dd*dd*1.6))*step(dd,3.)+.035*exp(-dd*.55)*step(.055,rr);}
     vec3 mo=mix(vec3(1.0,.86,.66),vec3(1.0,.95,.86),clamp(tone,0.,1.))*tone*(.72+.28*pow(zz,.45));
     float edge=1.-smoothstep(1.-.010,1.+.004,r);c=mix(c,mo*uMoonL+uHalo*.04,edge);}
   // cloud: long torn banks, lit from the moon's side
   {vec2 p=d.xz/(d.y+.16)*1.5+uCloudOff+vec2(uTm*.012,uTm*.003);float a=fbm(p*vec2(.8,2.1)),b=fbm(p*vec2(2.1,5.3)+7.);float dn=a*.72+b*.28;float k=smoothstep(.50,.72,dn)*uCloud*smoothstep(.015,.10,y);
    vec2 pl=p+normalize(uMoonP.xz/(uMoonP.y+.16)*1.5+uCloudOff-p+1e-4)*.12;float lit=clamp((dn-(fbm(pl*vec2(.8,2.1))*.72+fbm(pl*vec2(2.1,5.3)+7.)*.28))*3.2+.42,0.,1.);
    vec3 cc=mix(uHor*.28,uMid*.9+uHor*.55,lit)+uHalo*(1.9*exp(-ang/(uMoonR*1.5))+.55*exp(-ang/(uMoonR*5.)))*(.25+.95*lit)*(1.05-.55*k);c=mix(c,cc,k*.93);}
   c=mix(uHor*1.02,c,smoothstep(-.02,.05,d.y));gl_FragColor=vec4(c,1.);}`;
 const postF=NOISE+SHADOW+`varying vec2 vUv;uniform sampler2D tC;uniform highp sampler2D tD;uniform mat4 uInv;uniform vec3 uEye,uMoonP,uFogA,uFogM,uLP2[32];uniform vec4 uLC2[32];uniform vec2 uRes;uniform float uTm,uSeed,uWY,uFogK,uFogH,uFogB,uAir,uAO,uExpo,uFar,uHazeTop,uCon,uSat,uAirR;uniform vec3 uTintS,uTintH;
  vec3 wp(vec2 p,float z){vec4 q=uInv*vec4(vec3(p,z)*2.-1.,1.);return q.xyz/q.w;}
  void main(){float z=texture2D(tD,vUv).r;vec3 c=texture2D(tC,vUv).rgb,W=wp(vUv,z);bool sky=z>.99999;vec3 ray=W-uEye;float L=length(ray);vec3 d=ray/L;if(sky)L=uFar;float dz=ign(gl_FragCoord.xy+uSeed*17.3);
   if(!sky&&uAO>0.){vec2 px=1./uRes;vec3 A=wp(vUv+vec2(px.x,0.),texture2D(tD,vUv+vec2(px.x,0.)).r)-W,B=wp(vUv+vec2(0.,px.y),texture2D(tD,vUv+vec2(0.,px.y)).r)-W,A2=W-wp(vUv-vec2(px.x,0.),texture2D(tD,vUv-vec2(px.x,0.)).r),B2=W-wp(vUv-vec2(0.,px.y),texture2D(tD,vUv-vec2(0.,px.y)).r);
    if(dot(A2,A2)<dot(A,A))A=A2;if(dot(B2,B2)<dot(B,B))B=B2;vec3 N=normalize(cross(A,B));if(dot(N,d)>0.)N=-N;
    float oc=0.,a=dz*6.2832,Rm=.9,rp=clamp(Rm/L*uRes.y*.9,3.,90.);for(int i=0;i<10;i++){a+=2.399963;float r=(float(i)+.6)/10.;vec2 o=vec2(cos(a),sin(a))*r*rp*px;float z2=texture2D(tD,vUv+o).r;vec3 e=wp(vUv+o,z2)-W;float l2=dot(e,e);oc+=max(0.,dot(e,N)/sqrt(l2+1e-5)-.08)*smoothstep(Rm*Rm*3.,0.,l2);}
    float ao=clamp(1.-oc/10.*2.1*uAO,.16,1.);c*=mix(ao,1.,smoothstep(.25,1.2,max(c.r,max(c.g,c.b))));}
   // air: moonlight falling between the houses, and the glow of every lamp
   float Lm=min(L,uFar),acc=0.,tr=1.;vec3 sc=vec3(0.);float mu=max(0.,dot(d,uMoonP));vec3 ph=uFogA+uFogM*(.18+.9*pow(mu,3.)+1.6*pow(mu,18.));vec3 am=uFogA;
   const int NS=22;float pt=0.;for(int i=0;i<NS;i++){float f=(float(i)+1.)/float(NS);float t=Lm*f*f,st=t-pt;float tt=mix(pt,t,dz);pt=t;vec3 q=uEye+d*tt;float h=q.y-uWY;
     float n=fbm(q.xz*.055+vec2(uTm*.05,uTm*.018))*.7+.3*fn(q.xz*.31+vec2(-uTm*.11,h*.5+uTm*.03));
     float den=uFogK*exp(-max(h,0.)/uFogH)*(.12+2.0*smoothstep(.30,.74,n))+uFogB*exp(-max(h,0.)/uHazeTop);
     float s=moonSh(q,.004,fract(dz+f*7.));float o=den*st;float k=1.-exp(-o);sc+=tr*k*mix(am,ph,s);tr*=1.-k;}
   c=c*tr+sc;
   for(int i=0;i<32;i++){vec3 o0=uEye-uLP2[i];float b=dot(o0,d),h2=max(dot(o0,o0)-b*b,0.)+uLC2[i].w,h1=sqrt(h2);float air=(atan((Lm+b)/h1)-atan(b/h1))/h1;air*=1./(1.+h2/(uAirR*uAirR));c+=uLC2[i].rgb*air*uAir;}
   c*=uExpo;float Y=dot(c,vec3(.25,.65,.10));c=mix(vec3(Y),c,uSat);c*=mix(uTintS,uTintH,smoothstep(.02,.45,Y));
   c=max(c,0.);c=c*(1.+c*.10)/(1.+c*.62);c=pow(c,vec3(uCon))*1.18;gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);}`;
 let sum,buf,post,quadS,quadC,rtM,rtR,rtS,rtO,moonCam,camR;
 const mk=(W,H,o={})=>{const r=new T.WebGLRenderTarget(W,H,Object.assign({type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true},o));r.texture.generateMipmaps=false;return r};
 C.U=U;C.lampsAll=[];
 C.init=(o)=>{O=o;sum=buf=null;R.setPixelRatio(1);R.setSize(o.W,o.H,false);gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear');
  const ff=gl.frontFace.bind(gl);gl.frontFace=m=>ff(C.mirror?(m===gl.CW?gl.CCW:gl.CW):m);
  rtM=mk(o.W,o.H);rtM.depthTexture=new T.DepthTexture(o.W,o.H,T.UnsignedIntType);rtM.depthTexture.format=T.DepthFormat;rtR=mk(Math.round(o.W*.75),Math.round(o.H*.75));rtO=new T.WebGLRenderTarget(o.W,o.H,{depthBuffer:false});
  const SM=o.shadowSize||4096;rtS=mk(SM,SM,{type:T.UnsignedByteType});rtS.depthTexture=new T.DepthTexture(SM,SM,T.UnsignedIntType);rtS.depthTexture.minFilter=rtS.depthTexture.magFilter=T.NearestFilter;
  U.uRes.value.set(o.W,o.H);U.tRefl.value=rtR.texture;U.uShadowT.value=rtS.depthTexture;U.uLP.value.length=U.uLC.value.length=0;for(let i=0;i<NL;i++){U.uLP.value.push(new V3(0,-1e4,0));U.uLC.value.push(new T.Vector4(0,0,0,1))}
  const u2={tC:{value:rtM.texture},tD:{value:rtM.depthTexture},uInv:{value:new T.Matrix4()},uEye:{value:new V3()},uFogA:{value:new V3(.050,.052,.105)},uFogM:{value:new V3(.20,.24,.42)},uLP2:{value:[]},uLC2:{value:[]},uFogK:{value:.05},uFogH:{value:1.3},uFogB:{value:.0035},uHazeTop:{value:14},uAir:{value:.05},uAirR:{value:1.6},uAO:{value:1},uExpo:{value:1},uFar:{value:420},uCon:{value:1.10},uSat:{value:1.05},uTintS:{value:new V3(.94,.98,1.08)},uTintH:{value:new V3(1.03,1,.97)}};
  for(let i=0;i<32;i++){u2.uLP2.value.push(new V3(0,-1e4,0));u2.uLC2.value.push(new T.Vector4(0,0,0,1))}
  post=C.post=new T.ShaderMaterial({uniforms:Object.assign({},U,u2),vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:postF,depthTest:false,depthWrite:false});
  for(const e of [post.fragmentShader])if(/uniform vec2 uRes;[\s\S]*uniform vec2 uRes;/.test(e))console.error('twice');
  quadS=new T.Scene();const m=new T.Mesh(new T.PlaneGeometry(2,2),post);m.frustumCulled=false;quadS.add(m);quadC=new T.OrthographicCamera(-1,1,1,-1,0,1);
  moonCam=new T.OrthographicCamera(-60,60,60,-60,1,400);camR=new T.PerspectiveCamera();camR.matrixAutoUpdate=false};
 const seen=new Set();
 C.patch=()=>{let a=0,b=0,k=[];S.traverse(x=>{if(!x.isMesh)return;for(const m of [].concat(x.material)){if(!m||seen.has(m))continue;seen.add(m);
   if(m.uniforms&&m.uniforms.tWater){Object.assign(m.uniforms,U);m.fragmentShader=waterFrag;m.needsUpdate=true;m.userData.water=1;b++}
   else if(m.isShaderMaterial&&/vec4 outC\(/.test(m.fragmentShader)){patchSolid(m);a++}
   else if(x.name==='sky'||m.uniforms&&m.uniforms.uMoonDir&&!m.uniforms.uGlow){m.vertexShader=skyV;m.fragmentShader=skyF;Object.assign(m.uniforms,U);m.needsUpdate=true;C.sky=x;k.push('sky:'+x.name)}
   else k.push(x.name+':'+m.type)}});return {a,b,k:[...new Set(k)].slice(0,30)}};
 // the land builds round the walker: stand her there, then let it finish
 C.go=(x,z)=>{w.setIo(x/.04+768,z/.05+512,0);w.step(.3,30,false);for(let i=0;i<80&&__land.pending();i++)w.step(.1,30,false);w.step(.05,30,false);w.A.root.visible=false;C.patch();
  const lamps=C.lampsAll=[],v=new V3();S.traverse(o=>{if(o.isMesh&&/Basic|Sprite/.test([].concat(o.material)[0].type)&&o.renderOrder===2)o.visible=false;
   if(o.name==='halos'){o.updateMatrixWorld(true);const g=o.geometry.attributes,names=Object.keys(g),p=g.position,cn=names.find(n=>/col/i.test(n)),sn=names.find(n=>/size|sz|^aS$|^s$/i.test(n));for(let i=0;i<p.count;i+=4){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const c=g[cn];lamps.push({p:[v.x,v.y,v.z],c:c?[c.getX(i),c.getY(i),c.getZ(i)]:[1,.6,.3],s:sn?g[sn].getX(i):1})}o.visible=false}
   if(o.name==='land-hills')o.visible=false});return {lamps:lamps.length,pend:__land.pending()}};
 C.hide=re=>{const h=[];S.traverse(o=>{if(re.test(o.name||'')){o.visible=false;h.push(o.name)}});return h.length};
 // moon shadows, drawn once: nothing that casts one moves
 C.shadow=(x,y,z,r)=>{const d=U.uMoonD.value;moonCam.left=moonCam.bottom=-r;moonCam.right=moonCam.top=r;moonCam.near=1;moonCam.far=4*r;moonCam.position.set(x+d.x*2*r,y+d.y*2*r,z+d.z*2*r);moonCam.up.set(0,1,0);moonCam.lookAt(x,y,z);moonCam.updateProjectionMatrix();moonCam.updateMatrixWorld();
  const off=[];S.traverse(o=>{if(o.isMesh&&o.visible&&([].concat(o.material)[0].userData.water||o===C.sky||o.userData.noShadow)){off.push(o);o.visible=false}});U.uShadowOn.value=0;R.setRenderTarget(rtS);R.clear();R.render(S,moonCam);R.setRenderTarget(null);off.forEach(o=>o.visible=true);
  U.uShadowM.value.multiplyMatrices(moonCam.projectionMatrix,moonCam.matrixWorldInverse);U.uShadowOn.value=1};
 const pickLamps=(eye,look)=>{const f=O.lampK??1,sc=O.lampPower||(l=>l.s>1.9?1.4:l.s<.9?1:.55);const L=C.lampsAll.concat(C.extraLamps||[]).map(l=>{const dx=l.p[0]-eye[0],dy=l.p[1]-eye[1],dz=l.p[2]-eye[2],d=Math.hypot(dx,dy,dz);const ah=(dx*look[0]+dy*look[1]+dz*look[2])/d;return {l,k:d*(ah<-.2?3:1)}}).sort((a,b)=>a.k-b.k);
  return L.map(e=>e.l).filter(l=>l.p[1]>-1e3).map(l=>{const p=sc(l)*f;return {p:l.p,c:l.c.map(x=>x*x*p),s:l.s}})};
 const N=40;
 C.fixLamps=(eye,look)=>{const L=C.near=pickLamps(eye,look);for(let i=0;i<NL;i++){const l=L[i];if(l){U.uLP.value[i].set(...l.p);U.uLC.value[i].set(l.c[0]*2.2,l.c[1]*2.2,l.c[2]*2.2,l.r2||110)}else U.uLC.value[i].set(0,0,0,.001)}
  for(let i=0;i<32;i++){const l=L[i],q=post.uniforms;if(l){q.uLP2.value[i].set(...l.p);q.uLC2.value[i].set(l.c[0],l.c[1],l.c[2],l.s<.9?.012:.10)}else q.uLC2.value[i].set(0,0,0,1)}return L.length};
 const cam=new T.PerspectiveCamera();const MIR=new T.Matrix4();
 C.lin=new Float32Array(256);for(let i=0;i<256;i++)C.lin[i]=Math.pow(i/255,2.2);
 
 const drawOnce=(q,t,i,n)=>{const W=O.W,H=O.H,hx=[.5,.25,.75,.125,.625,.375,.875,.0625,.5625],hy=[.333,.667,.111,.444,.778,.222,.556,.889,.05];
  U.uTm.value=t;U.uSeed.value=i;P.U.uTime.value=t;if(P.U.uCut)P.U.uCut.value=0;if(P.U.uCutW)P.U.uCutW.value=0;
  cam.fov=q.fov;cam.aspect=W/H;cam.near=O.near||.08;cam.far=1200;cam.updateProjectionMatrix();U.uPx.value.set(cam.projectionMatrix.elements[0],cam.projectionMatrix.elements[5]);
  if(n>1){cam.projectionMatrix.elements[8]-=2*(hx[i%9]-.5)/W;cam.projectionMatrix.elements[9]-=2*(hy[i%9]-.5)/H;cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}
  cam.position.set(q.x,q.y,q.z);cam.up.set(0,1,0);cam.rotation.set(q.pitch,q.yaw,q.roll||0,'YXZ');cam.updateMatrixWorld();if(C.sky){C.sky.matrixAutoUpdate=true;C.sky.position.set(q.x,q.y,q.z);C.sky.scale.setScalar(C.skyScale||1);C.sky.frustumCulled=false;C.sky.updateMatrixWorld(true)}
  C.before&&C.before(t);
  if(U.uWY.value>-1e3){MIR.set(1,0,0,0, 0,-1,0,2*U.uWY.value, 0,0,1,0, 0,0,0,1);camR.fov=cam.fov;camR.aspect=cam.aspect;camR.near=cam.near;camR.far=cam.far;camR.projectionMatrix.copy(cam.projectionMatrix);const o=U.uOver.value;camR.projectionMatrix.elements[0]/=o;camR.projectionMatrix.elements[5]/=o;camR.projectionMatrixInverse.copy(camR.projectionMatrix).invert();
   camR.matrix.multiplyMatrices(MIR,cam.matrixWorld);camR.matrixWorldNeedsUpdate=true;camR.updateMatrixWorld(true);
   if(C.sky)C.sky.updateMatrixWorld(true);C.mirror=true;U.uClip.value=1;R.resetState&&R.resetState();R.state.reset();R.setRenderTarget(rtR);R.clear();R.render(S,camR);C.mirror=false;U.uClip.value=0;R.state.reset()}
  R.setRenderTarget(rtM);R.clear();R.render(S,cam);
  post.uniforms.uInv.value.multiplyMatrices(cam.matrixWorld,cam.projectionMatrixInverse);post.uniforms.uEye.value.copy(cam.position);R.setRenderTarget(rtO);R.render(quadS,quadC);
  buf??=new Uint8Array(W*H*4);R.readRenderTargetPixels(rtO,0,0,W,H,buf)};
 C.seat=s=>{let yaw=s.yaw||0,pitch=s.pitch||0;if(s.look){const dx=s.look[0]-s.x,dy=s.look[1]-s.y,dz=s.look[2]-s.z;yaw=Math.atan2(-dx,-dz);pitch=Math.atan2(dy,Math.hypot(dx,dz))}return {x:s.x,y:s.y,z:s.z,yaw,pitch,roll:s.roll||0,fov:s.fov||40}};
 C.film=(q,q2,t,dt,n)=>{const W=O.W,H=O.H,a=performance.now();sum??=new Float32Array(W*H*3);sum.fill(0);q2={...q2,yaw:q.yaw+Math.atan2(Math.sin(q2.yaw-q.yaw),Math.cos(q2.yaw-q.yaw))};
  const lin=C.lin;for(let i=0;i<n;i++){const u=n>1?i/n:0,m={};for(const k in q)m[k]=q[k]+(q2[k]-q[k])*u;R.info.reset();drawOnce(m,t+dt*u,i,n);for(let y=0,o=0;y<H;y++){let c=(H-1-y)*W*4;for(let x=0;x<W;x++,o+=3,c+=4){sum[o]+=lin[buf[c]];sum[o+1]+=lin[buf[c+1]];sum[o+2]+=lin[buf[c+2]]}}}
  const cv=C.c2??=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d'),im=g.createImageData(W,H),D=im.data;for(let i=0,o=0;i<D.length;i+=4,o+=3){for(let j=0;j<3;j++)D[i+j]=255*Math.pow(sum[o+j]/n,1/2.2)+.5;D[i+3]=255}g.putImageData(im,0,0);return {ms:Math.round(performance.now()-a),tris:R.info.render.triangles}};
 C.url=(q=.95)=>C.c2.toDataURL('image/jpeg',q);
 // captured people (cast/<name>/) as plain dark shapes: silhouettes against the moon
 C.cast=async(dir,o={})=>{const get=(f,t)=>new Promise((ok,no)=>{const x=new XMLHttpRequest();x.open('GET',dir+f);x.responseType=t||'arraybuffer';x.onload=()=>ok(x.response);x.onerror=()=>no(new Error('cannot read '+dir+f));x.send()});
  const M=JSON.parse(await get('meta.json','text')),St=await get('static.bin'),g=new T.Group(),parts=[];let o4=0,v=0;const pics={};const pic=async id=>{if(pics[id])return pics[id];const im=new Image();im.src=dir+id+'.png';await im.decode();const t=new T.Texture(im);t.needsUpdate=true;return pics[id]=t};
  for(const m of M){let idx=null;if(m.i){idx=new Uint32Array(St,o4,m.i);o4+=m.i*4}const uv=new Float32Array(St,o4,m.v*2);o4+=m.v*8;if(m.vc)o4+=m.v*12;const G=new T.BufferGeometry(),Pp=new T.BufferAttribute(new Float32Array(m.v*3),3);Pp.usage=T.DynamicDrawUsage;G.setAttribute('position',Pp);G.setAttribute('uv',new T.BufferAttribute(uv,2));if(idx)G.setIndex(new T.BufferAttribute(idx,1));
   let map=null;const aid=m.alpha||((m.alphaTest||m.transparent)&&m.map);if(aid){map=(await pic(aid)).clone();if(m.rep){map.repeat.set(m.rep[0],m.rep[1]);map.wrapS=m.rep[2]===1000?T.RepeatWrapping:m.rep[2]===1002?T.MirroredRepeatWrapping:T.ClampToEdgeWrapping;map.wrapT=map.wrapS;map.flipY=m.rep[3]}map.needsUpdate=true}
   const mat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{map:{value:map},uR:{value:new T.Vector2(m.rep?m.rep[0]:1,m.rep?m.rep[1]:1)},uC:{value:new V3(...(o.color||[.006,.006,.012]))},uA:{value:m.alpha?1:0}},vertexShader:'varying vec2 vU;uniform vec2 uR;void main(){vU=uv*uR;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:(map?'uniform sampler2D map;uniform float uA;varying vec2 vU;uniform vec3 uC;void main(){vec4 t=texture2D(map,vU);if(mix(t.a,t.g,uA)<.42)discard;gl_FragColor=vec4(uC,1.);}':'uniform vec3 uC;void main(){gl_FragColor=vec4(uC,1.);}')});
   const e=new T.Mesh(G,mat);e.frustumCulled=false;e.userData.noShadow=1;e.name='cast '+m.name;seen.add(mat);g.add(e);parts.push({P:Pp,a:v,n:m.v,e,op:m.opacity});v+=m.v}
  const path=(await get('path.txt','text')).trim().split('\n').map(l=>l.split(' ').map(Number)),cache=new Map();const w={g,parts,path,n:v,M};
  w.ready=async f=>{f=Math.max(0,Math.min(path.length-1.001,f));const i=Math.floor(f);w.S=[];for(let j=-1;j<=3;j++){const h=Math.max(0,Math.min(path.length-1,i+j));if(!cache.has(h)){cache.set(h,await get(String(h).padStart(4,'0')+'.bin'));if(cache.size>9)cache.delete(cache.keys().next().value)}w.S.push([h,cache.get(h)])}};
  w.set=f=>{f=Math.max(0,Math.min(path.length-1.001,f));let h=0;while(h<3&&w.S[h+1][0]<=f)h++;const A=w.S[h],B=w.S[h+1],k=Math.min(1,Math.max(0,f-A[0])),j=1-k,s=6/32767,la=path[A[0]],lb=path[B[0]],pa=new Int16Array(A[1],0,v*3),pb=new Int16Array(B[1],0,v*3);for(const p of parts){const X=p.P.array;for(let i=0,a=p.a;i<p.n;i++,a++)for(let e=0;e<3;e++)X[i*3+e]=(pa[a*3+e]*s+la[e])*j+(pb[a*3+e]*s+lb[e])*k;p.P.needsUpdate=true}};
  w.mid=f=>{f=Math.max(0,Math.min(path.length-1.001,f));const i=Math.floor(f),k=f-i;return path[i].map((x,e)=>x+(path[i+1][e]-x)*k)};
  g.name='cast';S.add(g);return w};
 return C})();
