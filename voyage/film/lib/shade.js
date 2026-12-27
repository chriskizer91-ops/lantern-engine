// A witch without a ship: she shades herself, light shines through her cloth, a bright rim runs along the side of the sun, and she drops a shadow on the land.
// In a shot file:   scripts:['lib/shade.js'], setup(){SHADE.on('kore',{…})}      (cast must hold 'kore'; not together with ship:true, the ship does her own)
//   r      metres of the shadow box round her middle (2.2)      size  shadow picture (2048)
//   sun    strength of the direct light on her, 1 = the game's     fill [r,g,b] strength and colour of the light in her shade
//   thru   light through cloth when she is between us and the sun   thruC its colour
//   rim    strength of the bright edge, rimC its colour, rimP how thin (higher = thinner)
//   drop   true: her shadow falls on land and water (needs the finishing pass of lib/look.js)
// All numbers can change while the film runs: SHADE.all.kore.sun=…  (call SHADE.all.kore.put() after it).
window.SHADE={all:{},on(name,o={}){const T=THREE,A=AETHER,F=FILM,w=CAST.all[name],R=A.renderer,S=A.sunDir;
 const q=this.all[name]=Object.assign({r:2.2,size:2048,sun:1,fill:[.62,.72,1.0],thru:.9,thruC:[1.25,.62,.36],rim:.8,rimC:[1.3,.66,.36],rimP:2.6,drop:true},o);
 const U={shSun:{value:1},shFill:{value:new T.Vector3()},shThru:{value:new T.Vector3()},shRim:{value:new T.Vector3()},shRimP:{value:2.5}};
 q.put=()=>{U.shSun.value=q.sun;U.shFill.value.set(...q.fill);U.shThru.value.set(...q.thruC).multiplyScalar(q.thru);U.shRim.value.set(...q.rimC).multiplyScalar(q.rim);U.shRimP.value=q.rimP};q.put();
 const cloth=/cloth|veil|ruffle|hair|skirt|robe|tulle|band/i;
 for(const p of w.parts){const m=p.e.material,c=cloth.test(p.e.name)?(m.transparent?1:.75):0;p.e.castShadow=!m.transparent;p.e.receiveShadow=true;
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
   s.fragmentShader='uniform float shSun,shRimP;uniform vec3 shFill,shThru,shRim;\n'+s.fragmentShader.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
    #if NUM_DIR_LIGHTS > 0
    {vec3 sL=directionalLights[0].direction,sV=normalize(vViewPosition);float sn=dot(normal,sL),sO=1.;
     #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
      {vec4 sc=vDirectionalShadowCoord[0];sO=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowBias-.0022,directionalLightShadows[0].shadowRadius*2.,sc);}
     #endif
     reflectedLight.directDiffuse*=shSun;reflectedLight.directSpecular*=shSun;reflectedLight.indirectDiffuse*=shFill;reflectedLight.indirectSpecular*=shFill;
     reflectedLight.directDiffuse+=diffuseColor.rgb*shThru*(${c.toFixed(2)}*max(0.,-sn)*(.35+.65*pow(max(0.,dot(-sV,sL)),2.))*sO);
     float sf=pow(clamp(1.-abs(dot(normal,sV)),0.,1.),shRimP);
     totalEmissiveRadiance+=shRim*(.22+diffuseColor.rgb)*sf*smoothstep(-.45,.55,sn+.55*dot(-sV,sL))*mix(.25,1.,sO)*(${m.transparent?'.45':'1.'});}
    #endif`)};
  m.customProgramCacheKey=()=>'shade'+c+m.transparent;m.needsUpdate=true}
 // three's own shadow map: only she casts and receives
 const sun=A.scene.children.find(c=>c.isDirectionalLight),sh=R.shadowMap,r=q.r;sun.castShadow=true;sun.shadow.mapSize.set(q.size,q.size);sun.shadow.bias=-.0006;sun.shadow.normalBias=.012;A.scene.add(sun.target);
 Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:1,far:40});sun.shadow.camera.updateProjectionMatrix();sh.enabled=true;sh.type=T.PCFSoftShadowMap;sh.autoUpdate=false;
 // her shadow on the land: a depth picture from the sun for the finishing pass
 const N=1024,range=1500,rt=new T.WebGLRenderTarget(N,N,{depthTexture:new T.DepthTexture(N,N,T.UnsignedIntType)}),oc=new T.OrthographicCamera(-r,r,r,-r,1,range),ds=new T.Scene(),Z=new T.Matrix4(),c=new T.Vector3(),b=F.before;
 F.before=(a,m,t)=>{b?.(a,m,t);const g=w.group;if(!g.visible||!g.parent){F.U.shipOn.value=0;return}
  g.updateMatrixWorld(true);const f=w.S?.[1]?.[0]??0,l=w.path[Math.max(0,Math.min(w.path.length-1,f))];c.set(...l).applyMatrix4(g.matrixWorld);q.at=c;
  sun.target.position.copy(c);sun.position.copy(c).addScaledVector(S,20);sun.target.updateMatrixWorld();sun.updateMatrixWorld();sh.needsUpdate=true;
  if(q.drop&&F.U?.shipMap){oc.position.copy(c).addScaledVector(S,60);oc.lookAt(c);oc.updateMatrixWorld();const back=sh.enabled,par=g.parent;sh.enabled=false;ds.add(g);const p=R.getRenderTarget(),ac=R.autoClear;R.autoClear=true;R.setRenderTarget(rt);R.clear();R.render(ds,oc);R.setRenderTarget(p);R.autoClear=ac;par.add(g);sh.enabled=back;sh.needsUpdate=true;
   F.U.shipMap.value=rt.depthTexture;F.U.shipMat.value.multiplyMatrices(oc.projectionMatrix,oc.matrixWorldInverse).premultiply(Z.makeTranslation(0,0,-2*1.5/range));F.U.shipOn.value=1}};
 return q}};
