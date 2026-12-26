const f=S.f;
log(await f.p.evaluate(()=>{const F=FILM,A=AETHER,R=A.renderer,T=THREE;const o={on:F.U.shipOn?.value,map:!!F.U.shipMap?.value,mat:F.U.shipMat?.value.elements.map(x=>+x.toFixed(4)),ship:F.ship.g.position.toArray()};
 const p=new T.Vector4(14366,253,9738,1).applyMatrix4(F.U.shipMat.value);o.p=p.toArray();
 const gl=R.getContext();const pr=R.info.programs.filter(q=>q.name===''||true).map(q=>{const u=q.getUniforms().map;return u.shipMat?Object.keys(u).filter(k=>/ship|film|lamp/.test(k)):null}).filter(Boolean);o.pr=pr;
 let vis=[];A.scene.traverse(m=>{if(m.isMesh&&m.layers.mask&32)vis.push(m.name)});o.layer5=vis.length;return o}));
const r=await f.p.evaluate(()=>{const F=FILM,A=AETHER,R=A.renderer,T=THREE;F.before(A,null,0);const m=F.U.shipMap.value;
 const s=new T.Scene(),q=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{m:{value:m}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D m;void main(){gl_FragColor=vec4(vec3(texture2D(m,u).r),1.);}',depthTest:false}));q.frustumCulled=false;s.add(q);R.setRenderTarget(null);R.render(s,new T.OrthographicCamera(-1,1,1,-1,0,1));
 const c=document.createElement('canvas');c.width=512;c.height=512;c.getContext('2d').drawImage(R.domElement,0,0,512,512);return c.toDataURL('image/png')});
fs.writeFileSync('dbg-ship.png',Buffer.from(r.split(',')[1],'base64'));
