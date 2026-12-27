// Her sheer cloth as a layer of its own. In the page's one picture a veil has no distance of its own, so the finishing pass takes the hill, the hull or the sea behind it for the veil itself:
// it gave the veil their haze and sunlight, and the sea, drawn last, wiped it out along a straight line. Here the veils are painted into a second picture (hidden only by solid things)
// and laid over the first one after the land has its light and air.
//   node:   code:require('../lib/veil.js').code({lit})      lit: true = the veil takes the film's own sun or shade like the rest of her (shots without lib/raillight.js)     tint [r,g,b]: colour of the light on her sheer cloth
//           with shafts of light (lib/airfx.js rays): VEIL.air({base,full,sky},require('../lib/airfx.js')({rays:{…}})) in its place, and code({air:true}): the haze that lies on her lies on the veil too
//   page:   scripts:['lib/veil.js'], and once the people are there: VEIL.on('kore')
if(typeof window==='undefined')module.exports={code:(o={})=>`
{const u0=F.uniforms;F.uniforms=(T,A)=>Object.assign(u0(T,A),{veilMap:{value:null},veilTint:{value:new T.Vector3(${(o.tint||[1,1,1]).join(',')})}});F.head+='\\nuniform sampler2D veilMap;uniform vec3 veilTint;\\n';
 const mark='float Y=dot(col,vec3(.26,.65,.09));',p0=F.post;let lit='';
 if(${!!o.lit}){const m=p0.match(/:(mix\\(vec3\\([^()]*\\),vec3\\([^()]*\\),shadow\\)\\*[\\d.]+);/),c=p0.match(/1\\.-filmCloud\\(Q\\),([\\d.]+)\\)/);if(!m||!c)throw new Error('veil: the look changed');
  lit='{vec3 Qv=model[3].xyz+dir*3.;float shadow=filmSun(Qv+vec3(0.,6.,0.))*mix(1.,1.-filmCloud(Qv),'+c[1]+');vc*='+m[1]+';}'}
 F.post=p0.replace(mark,()=>\`{vec4 vl=texture2D(veilMap,p);if(vl.a>.002){
   vec3 vb=.25*(texture2D(veilMap,p+vec2(0.,px.y)).rgb+texture2D(veilMap,p-vec2(0.,px.y)).rgb+texture2D(veilMap,p+vec2(px.x,0.)).rgb+texture2D(veilMap,p-vec2(px.x,0.)).rgb),vd=vl.rgb-vb;float vq=luma(vb),vm=.011+.096*vq;   // the same gentle sharpening and tint as the rest of the picture
   vec3 vc=max(vl.rgb+clamp(vd*(1.-smoothstep(.03+.06*vq,.17+.19*vq,luma(abs(vd))))*.245,vec3(-vm),vec3(vm)),0.)/vl.a;
   float vL=max(0.,luma(vc));vc=mix(vc,curve(vc*.815),sky*.24);vc*=mix(vec3(1.),mix(vec3(.98,1.,1.057),vec3(1.038,1.007,.969),smoothstep(.06,.77,vL)),sky);vc=mix(vec3(luma(vc)),vc,1.+sky*.041);
   \`+lit+\`vc*=veilTint;${o.air?'vc+=vR;':''}
   col=col*(1.-vl.a)+vc*vl.a;}}
  \`+mark);if(F.post===p0)throw new Error('veil: the look changed')}
`,
 air:(r,code)=>{const put=t=>`\n{const p0=F.post,mark='float Y=dot(col,vec3(.26,.65,.09));';F.post=p0.replace(mark,()=>\`${t}\n  \`+mark);if(F.post===p0)throw new Error('veil: the look changed')}\n`,n=x=>x.toFixed(4),b=n(r.base??.25),f=n(r.full??40);
  return put('vec3 vA=col;')+code+put(`vec3 vR=(col-vA)*(${b}+3./${f})/max(.001,isSky?${n(r.sky??.15)}:min(1.,${b}+far/${f}));`)}};
else window.VEIL={L:27,all:[],on(...names){const T=THREE,A=AETHER,R=A.renderer,cam=A.camera;
 for(const n of names)for(const p of CAST.all[n].parts)if(p.e.material.transparent){p.e.layers.set(this.L);this.all.push(p.e)}
 if(this.rt)return;this.rt=new T.WebGLRenderTarget(4,4,{colorSpace:T.SRGBColorSpace,minFilter:T.LinearFilter,magFilter:T.LinearFilter,stencilBuffer:false,generateMipmaps:false,depthTexture:FILM.U.dist.value});
 const r0=R.render,sz=new T.Vector2(),c=new T.Color();
 R.render=function(s,q){if(s!==A.scene&&s.children[0]?.name==='Hollow light')VEIL.draw(r0,sz,c);return r0.call(R,s,q)}},
 draw(r0,sz,c){const T=THREE,A=AETHER,R=A.renderer,cam=A.camera,sh=R.shadowMap,rt=this.rt;R.getDrawingBufferSize(sz);if(rt.width!==sz.x||rt.height!==sz.y)rt.setSize(sz.x,sz.y);
  // same lamps and sun as in the first picture; the shadow picture of this moment is already there
  A.scene.traverse(o=>{if(o.isLight)o.layers.enable(this.L)});
  const t=R.getRenderTarget(),ac=R.autoClear,m=cam.layers.mask,au=sh.autoUpdate,nu=sh.needsUpdate,a=R.getClearAlpha();R.getClearColor(c);
  try{R.setRenderTarget(rt);R.setClearColor(0,0);R.clear(true,false,false);R.autoClear=false;sh.autoUpdate=false;sh.needsUpdate=false;cam.layers.set(this.L);r0.call(R,A.scene,cam)}
  finally{cam.layers.mask=m;sh.autoUpdate=au;sh.needsUpdate=nu;R.autoClear=ac;R.setClearColor(c,a);R.setRenderTarget(t)}
  FILM.U.veilMap.value=rt.texture}};
