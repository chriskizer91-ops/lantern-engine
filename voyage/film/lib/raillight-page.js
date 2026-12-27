// Lights captured people (CAST) and the airship (SHIPF) as things close to the lens: a real low sun with their own shadows, light shining through veils and sails,
// violet sky from above, burning horizon from one side, warm crystal lamps, a soft fill from the lens, silk that turns gold at a slant (the witches' own cloth, read back with them).
// RAIL.dress({sun,up,away,to,ground,fill,rim,lamp,boost,…}); RAIL.at(s,X) before every picture; RAIL.pulse = t => 1
window.RAIL=(()=>{const T=THREE,v3=a=>new T.Vector3(...a),U={rSun:{value:v3([2.7,1.12,.46])},rUp:{value:v3([.20,.22,.47])},rAway:{value:v3([.155,.165,.33])},rTo:{value:v3([.50,.215,.15])},rGround:{value:v3([.11,.075,.085])},rFill:{value:v3([.10,.085,.125])},rRim:{value:1},rLampP:{value:[v3([0,0,0]),v3([0,0,0])]},rLampC:{value:[v3([1.7,.74,.24]),v3([1.7,.74,.24])]},rLampR:{value:2.2},rDir:{value:v3([0,1,0])},rEnv:{value:1},rEm:{value:.40},rSunP:{value:v3([1.45,.90,.72])},rFillP:{value:v3([.30,.29,.45])}};
 const head=`
 uniform vec3 rSun,rUp,rAway,rTo,rGround,rFill,rDir;uniform vec3 rLampP[2];uniform vec3 rLampC[2];uniform vec3 rSunP,rFillP;uniform float rRim,rLampR,rEnv,rEm,rThin,rBoost,rHair,rWho;`;
 const body=`
 { vec3 N=normal,W=normalize(vViewPosition),L=normalize((viewMatrix*vec4(rDir,0.)).xyz),NW=inverseTransformDirection(N,viewMatrix);
   float sh=1.;
 #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
   if(receiveShadow)sh=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]);
 #endif
   float nl=dot(N,L),nv=saturate(dot(N,W)),through=pow(saturate(dot(-W,L)),4.);
   vec3 A=diffuseColor.rgb*(1.-metalnessFactor)*rBoost;
   vec2 h=normalize(NW.xz+1e-5);float tw=pow(max(.5+.5*dot(h,normalize(rDir.xz)),0.),2.);
   vec3 side=mix(rAway,rTo,tw),amb=NW.y>0.?mix(side,rUp,smoothstep(0.,1.,NW.y)):mix(side,rGround,smoothstep(0.,1.,-NW.y));
   float shT=mix(sh,1.,rThin*.75);
   vec3 sunN=mix(rSun,rSunP,rWho),fil=mix(rFill,rFillP,rWho);
   vec3 sunD=sunN*(max((nl+.12)/1.12,0.)*sh+rThin*max((-nl+.25)/1.25,0.)*(.30+1.5*through)*shT);
   vec3 rim=rSun*rRim*pow(1.-nv,3.)*saturate(nl+.55)*mix(sh,1.,.25)*.55*mix(1.,.25+.75*smoothstep(.55,-.35,dot(W,L)),rWho);
   vec3 D=A*(sunD+amb+rim+fil*(.25+.75*nv))+rim*(1.+.7*rWho)*(.045+.075*rWho+.10*metalnessFactor*diffuseColor.rgb);
   vec3 Sp=BRDF_GGX(L,W,N,material)*PI*saturate(nl)*sh*rSun;
   for(int i=0;i<2;i++){vec3 e=(viewMatrix*vec4(rLampP[i],1.)).xyz+vViewPosition;float d2=dot(e,e);vec3 l=e/sqrt(d2);float a=rLampR*rLampR/(rLampR*rLampR*.6+d2);float w=max((dot(N,l)+.25)/1.25,0.)+rThin*.35*max(-dot(N,l),0.);
    D+=A*rLampC[i]*a*w;Sp+=BRDF_GGX(l,W,N,material)*PI*saturate(dot(N,l))*a*rLampC[i];}
   float lit=dot(sunD+amb+fil,vec3(.4,.45,.15));
   outgoingLight=D+min(Sp,vec3(3.))+reflectedLight.indirectSpecular*rEnv+totalEmissiveRadiance*rEm;
   RAIL_SHEEN
 }`;
 const inject=(m,o={})=>{if(m.__rail)return;m.__rail=true;const first=m.onBeforeCompile,k0=m.customProgramCacheKey?.bind(m),L=o.look||{},own={rThin:{value:o.thin??0},rBoost:{value:o.boost??1},rHair:{value:0},rWho:{value:o.who??0}};const sheen=L.uSheenK!=null,veil=!!o.veilMask,face=!!o.face,tag='rail'+(sheen?'s':'')+(L.uShotK>0?'t':'')+(veil?'v':'')+(face?'f':'')+(m.transparent?'x':'');
  if(sheen)Object.assign(own,{uSheenC:{value:v3(L.uSheenC)},uSheenP:{value:L.uSheenP},uSheenK:{value:L.uSheenK}});if(L.uShotK>0)Object.assign(own,{uShotC:{value:v3(L.uShotC)},uShotK:{value:L.uShotK},uShotP:{value:L.uShotP}});
  if(veil)Object.assign(own,{uVeilMask:{value:o.veilMask},uVeilCloth:{value:o.veilCloth??L.uVeilCloth},uVeilGold:{value:L.uVeilGold??1},uVeilShade:{value:L.uVeilShade??1},uSheenC:{value:v3(L.uVSheenC)},uSheenP:{value:2.2},uSheenK:{value:.20},uShotC:{value:v3(L.uVShotC)},uShotK:{value:.72},uShotP:{value:1.25}});
  if(face)Object.assign(own,{uSide:{value:o.face.side},uSideA:{value:o.face.sideA},uPlain:{value:v3(L.uPlain)}});m.userData.rail=own;
  m.onBeforeCompile=(sh,r)=>{first?.call(m,sh,r);Object.assign(sh.uniforms,U,own);
   sh.vertexShader='varying vec2 vRailUv;'+(face?'attribute vec3 faceMix;attribute vec2 uvSide;varying vec3 vFaceMix;varying vec2 vUvSide;':'')+'\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvRailUv=uv;'+(face?'vFaceMix=faceMix;vUvSide=uvSide;':''));
   let f=sh.fragmentShader,h='varying vec2 vRailUv;'+(face?'varying vec3 vFaceMix;varying vec2 vUvSide;uniform sampler2D uSide,uSideA;uniform vec3 uPlain;vec3 gFace;':'')+(veil?'uniform sampler2D uVeilMask;uniform float uVeilCloth,uVeilGold,uVeilShade;float gGold=0.;':'')+(sheen||veil?'uniform vec3 uSheenC;uniform float uSheenP,uSheenK;':'')+(L.uShotK>0||veil?'uniform vec3 uShotC;uniform float uShotK,uShotP;':'');
   if(f.indexOf('#include <common>')<0)throw new Error('raillight: no common');f=f.replace('#include <common>','#include <common>'+head+h);
   if(face)f=f.replace('#include <map_fragment>','vec4 sampledDiffuseColor=texture2D(map,vMapUv);float fS=texture2D(uSideA,vUvSide).r*vFaceMix.x;gFace=(sampledDiffuseColor.rgb*max(0.,1.-fS-vFaceMix.y)+texture2D(uSide,vUvSide).rgb*fS+uPlain*vFaceMix.y)*vFaceMix.z;diffuseColor.rgb*=gFace;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance*=gFace;');
   if(veil)f=f.replace('#include <alphamap_fragment>','vec4 vm=texture2D(uVeilMask,vRailUv);gGold=vm.g;diffuseColor.rgb*=mix(uVeilShade,1.,vm.g);float vC=clamp(uVeilCloth*(.80+.40*vm.b),0.,1.);vC=1.-pow(1.-vC,1.+1.1*smoothstep(.78,1.,vRailUv.y));diffuseColor.a*=mix(vC,max(vC,uVeilGold),vm.g)*vm.r*step(0.,vRailUv.y);').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance*=mix(uVeilShade,1.,gGold);');
   const shot=(L.uShotK>0||veil)?`float sT=smoothstep(.10,.85,pow(1.-saturate(abs(dot(N,W))),uShotP))*uShotK*${veil?'(1.-gGold)':'1.'};outgoingLight=mix(outgoingLight,uShotC*(dot(outgoingLight,vec3(.3,.59,.11))*2.2+.006),sT);`:'',she=(sheen||veil)?'outgoingLight+=uSheenC*pow(1.-saturate(abs(dot(N,W))),uSheenP)*uSheenK*min(lit,2.)*(.35+.65*saturate(N.y*.5+.5));':'';
   f=f.replace('#include <opaque_fragment>',body.replace('RAIL_SHEEN',shot+she)+(veil?'\n{float q=saturate(abs(dot(normalize(vViewPosition),normal)));diffuseColor.a=mix(1.-pow(1.-diffuseColor.a,1./max(.45,q)),diffuseColor.a,gGold);}':'')+'\n#include <opaque_fragment>\n'+(m.transparent?'':'gl_FragColor.a=.6;'));
   if(f.indexOf('rBoost;')>0&&f.indexOf('float shT')<0)throw new Error('raillight: the painter of '+m.name+' has another shape');sh.fragmentShader=f};
  m.customProgramCacheKey=()=>tag+(k0&&first?k0():'');m.needsUpdate=true};
 // a small burning sky for brass and gold to mirror
 const sky=(o)=>{const es=new T.Scene();es.add(new T.Mesh(new T.SphereGeometry(100,48,32),new T.ShaderMaterial({side:T.BackSide,uniforms:{s:{value:AETHER.sunDir},z:{value:v3(o.zen)},c:{value:v3(o.cool)},w:{value:v3(o.warm)},g:{value:v3(o.land)},d:{value:v3(o.disc)}},vertexShader:'varying vec3 d0;void main(){d0=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 d0;uniform vec3 s,z,c,w,g,d;void main(){vec3 n=normalize(d0);float k=pow(max(.5+.5*dot(normalize(n.xz+1e-5),normalize(s.xz)),0.),2.5),m=max(dot(n,normalize(s)),0.);vec3 h=mix(c,w,k);float bands=.75+.5*sin(n.y*26.+3.*sin(atan(n.z,n.x+1e-6)*3.))*smoothstep(.02,.2,n.y);
   vec3 q=n.y>0.?mix(h*mix(1.,bands,.6),z,smoothstep(0.,.65,n.y)):mix(h*.8,g,smoothstep(0.,-.35,n.y));q+=d*(pow(m,14.)*.10+smoothstep(.988,.997,m));gl_FragColor=vec4(q,1.);}`})));
  const pm=new T.PMREMGenerator(AETHER.renderer),t=pm.fromScene(es,.015,1,300).texture;pm.dispose();return t};
 const get=(u,t)=>new Promise((ok,no)=>{const x=new XMLHttpRequest();x.open('GET',u);x.responseType=t;x.onload=()=>ok(x.response);x.onerror=()=>no(new Error('cannot read '+u));x.send()}),pics={};
 const pic=async(dir,id,srgb,clamp)=>{const k=dir+id+srgb;if(pics[k])return pics[k];const im=new Image();im.src=dir+id+'.png';await im.decode();const t=new T.Texture(im);t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;if(!clamp)t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return pics[k]=t};
 const R={U,inject,dress:async(o={})=>{for(const [k,n] of Object.entries({sun:'rSun',up:'rUp',away:'rAway',to:'rTo',ground:'rGround',fill:'rFill',sunP:'rSunP',fillP:'rFillP'}))if(o[k])U[n].value.set(...o[k]);if(o.rim!=null)U.rRim.value=o.rim;if(o.lamp)for(const c of U.rLampC.value)c.set(...o.lamp);R.lamp0=U.rLampC.value.map(c=>c.clone());if(!R.hooked){R.hooked=1;const b=FILM.before;FILM.before=(a,m,t)=>{b?.(a,m,t);
   // the ship rolls and dips inside her frame: whoever stands on her rides on the hull itself, so that hands and boots stay on the rail
   const S=window.SHIPF?.s;if(S?.body)for(const w of Object.values(window.CAST?.all||{}))if(w.group.visible&&w.group.parent===S.root){S.body.add(w.group);w.group.updateMatrixWorld(true)}
   window.X?.after?.(t-20,m)}}if(o.lampR)U.rLampR.value=o.lampR;if(o.em!=null)U.rEm.value=o.em;U.rDir.value.copy(AETHER.sunDir).normalize();
   const env=sky({zen:o.zen||[.030,.045,.13],cool:o.cool||[.14,.14,.26],warm:o.warm||[1.15,.42,.20],land:o.land||[.07,.055,.075],disc:o.disc||[26,10,4]});
   if(window.SHIPF?.s){const M=SHIPF.s.art.M;const done=new Set();SHIPF.s.root.traverse(q=>{for(const m of [].concat(q.material||[]))if(m.isMeshStandardMaterial&&!done.has(m)&&!m.__rail){done.add(m);m.envMap=env;m.envMapIntensity=o.shipEnv??.8;const key=Object.keys(M).find(k=>M[k]===m);inject(m,{thin:key==='canvas'?(o.sail??.26):key==='flag'?.35:0,boost:key==='canvas'?(o.sailBoost??.62):(o.shipBoost??1)})}})}
   for(const [name,w] of Object.entries(window.CAST?.all||{})){const M=JSON.parse(await get(w.dir+'meta.json','text'));let ex=null;const boost=/io_/.test(w.dir)?(o.boostIo??1.15):(o.boost??1.15);
    for(let i=0;i<M.length;i++){const m=M[i],e=w.parts[i].e,q=e.material,L=m.look||{};q.envMap=env;q.envMapIntensity=(m.metal>.5?1.15:.55)*(o.castEnv??1);if(m.rep&&m.rep.length>5&&q.map)q.map.offset.set(m.rep[5],m.rep[6]);if(m.bump){q.bumpMap=await pic(w.dir,m.bump,0);q.bumpScale=(m.bumpK||1)*1}
     const opt={who:1,look:L,boost:m.name==='face'||m.name==='hand'?boost*.8:boost,thin:m.transparent?(o.sheer??.38):/cloth|ruffle|robe|skirt|sleeve|tulle|fern/.test(m.name)?.05:/hair|tress/.test(m.name)?.16:0};
     if(L.uVeilMask)opt.veilMask=await pic(w.dir,L.uVeilMask,0,1),opt.veilCloth=o.veil??.40;
     if(m.face!=null){ex??=await get(w.dir+'extra.bin','arraybuffer');const f=new Float32Array(ex,m.face,m.v*5),a=new Float32Array(m.v*3),b=new Float32Array(m.v*2);for(let k=0;k<m.v;k++){a.set(f.subarray(k*5,k*5+3),k*3);b.set(f.subarray(k*5+3,k*5+5),k*2)}e.geometry.setAttribute('faceMix',new T.BufferAttribute(a,3));e.geometry.setAttribute('uvSide',new T.BufferAttribute(b,2));q.emissiveMap=null;opt.face={side:await pic(w.dir,L.uSide,1,1),sideA:await pic(w.dir,L.uSideA,0,1)}}
     inject(q,opt);if(o.each)o.each(m,q,opt,e)}}
   },
  // where her own shadows are worked out: a square of 2r metres round pos (small = crisp). Without a call it stays round the ship
  shadow(pos,r){const l=AETHER.scene.children.find(o=>o.isDirectionalLight&&o.castShadow);if(!l)return;const c=l.shadow.camera;l.target.position.set(...pos);l.position.set(...pos).addScaledVector(AETHER.sunDir,40);if(c.right!==r){Object.assign(c,{left:-r,right:r,top:r,bottom:-r,near:1,far:90});c.updateProjectionMatrix();l.shadow.normalBias=Math.min(.03,.0035*r);l.shadow.bias=-.0002*Math.max(1,r/6)}l.target.updateMatrixWorld();l.updateMatrixWorld()},
  // the two crystal lamps ride with the ship; k = how bright they are now
  at:(s,X,k=1)=>{if(!window.SHIPF?.s){for(const c of U.rLampC.value)c.set(0,0,0);return}const q=X.seat(s),c=Math.cos(q.yaw||0),n=Math.sin(q.yaw||0);[-4.78,3.31].forEach((z,i)=>{U.rLampP.value[i].set(q.x+z*n,q.y+2.55,q.z+z*c);U.rLampC.value[i].copy(R.lamp0[i]).multiplyScalar(k)});if(R.gem0==null)R.gem0=SHIPF.s.art.M.gem.emissiveIntensity;SHIPF.s.art.M.gem.emissiveIntensity=R.gem0*(R.gemK??1)*k}};
 // low drums as light: quick up (it starts before the hit and arrives on it), slow down
 R.drum=(hits,T)=>{let v=0;for(const [t,k] of hits){const d=T-t;if(d>-.07&&d<.6)v=Math.max(v,k*(d<0?1+d/.07:Math.exp(-d*6.5)))}return v};
 return R})();
