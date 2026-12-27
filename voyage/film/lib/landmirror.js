// The ship mirrored in still water (fen, lake). In a shot file:  const MR=require('../lib/landmirror.js');  code:MR.code, scripts:['lib/landmirror.js'], setup(){MIRROR.on(3.0,{…})}
//   MIRROR.on(y,{amount,ripple,near}) y = height of the water.  Draws only her, upside down under the water, with the same lens, and lays it on the water in the finishing pass before light and haze.
if(typeof window==='undefined')module.exports={code:`
{const u0=F.uniforms;F.uniforms=(T,A)=>Object.assign(u0(T,A),{mirMap:{value:null},mirSet:{value:new T.Vector4(0,0,0,0)}});
 F.head+='\\nuniform sampler2D mirMap;uniform vec4 mirSet;\\n';
 F.post=\`
  if(mirSet.x>.001){float mz=length(ray)*z,mt=dir.y<-1e-5?(mirSet.y-model[3].y)/dir.y:1e9;vec3 W=model[3].xyz+dir*mt;float onW=mt>0.&&mt<mz+.03?1.-smoothstep(1500.,2500.,mt):0.;
   onW*=smoothstep(.02,.15,1.-sceneInk.a);  // only on water: ground, grass and trees have a full alpha there
   if(onW>.001){
    vec2 a=texture2D(filmWind,W.xz/21.+aetherTime*vec2(.011,.007)).rg+texture2D(filmWind,W.xz/7.3-aetherTime*vec2(.017,-.012)).gr-1.;
    vec2 b=texture2D(filmWind,W.xz/2.1+aetherTime*vec2(.05,.03)).rg-.5;
    vec2 off=(a*vec2(.55,1.6)+b*vec2(.25,.9))*mirSet.z;vec4 R=vec4(0.);float ws=0.;
    for(int i=-3;i<=3;i++){float f=float(i)/3.;float w=exp(-f*f*1.6);R+=texture2D(mirMap,p+off+vec2(0.,f*(.006+.55*abs(off.y))))*w;ws+=w;}R/=ws;
    float fres=.30+.70*pow(1.-clamp(-dir.y,0.,1.),5.);
    col=mix(col,R.rgb/max(R.a,.001)*mirSet.w,onW*mirSet.x*fres*R.a);}}
 \`+F.post;}
`};
else window.MIRROR={on(y,o={}){const T=THREE,A=AETHER,F=FILM,s=SHIPF.s.root,sc=new T.Scene(),box=new T.Group();let rt=null;
 sc.add(new T.HemisphereLight(0xfff5ea,0xb19688,1.57));const L=new T.DirectionalLight(0xffdea1,2.18);L.position.copy(A.sunDir).multiplyScalar(100);L.position.y*=-1;sc.add(L);
 box.scale.y=-1;box.position.y=2*y;sc.add(box);this.y=y;
 const b=F.before;F.before=(a,m,t)=>{b?.(a,m,t);const R=A.renderer,cam=A.camera,w=R.domElement.width,h=R.domElement.height;
  if(!rt||rt.width!==w||rt.height!==h){rt?.dispose();rt=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:0})}
  const par=s.parent,p=R.getRenderTarget(),sh=R.shadowMap.enabled,cc=new T.Color();R.getClearColor(cc);const ca=R.getClearAlpha(),n=cam.near;
  R.shadowMap.enabled=false;box.add(s);box.updateMatrixWorld(true);R.setRenderTarget(rt);R.setClearColor(0,0);R.clear();R.render(sc,cam);R.setRenderTarget(p);R.setClearColor(cc,ca);par.add(s);s.updateMatrixWorld(true);R.shadowMap.enabled=sh;
  F.U.mirMap.value=rt.texture;F.U.mirSet.value.set(o.amount??.9,y,o.ripple??.02,o.gain??1)}}};
