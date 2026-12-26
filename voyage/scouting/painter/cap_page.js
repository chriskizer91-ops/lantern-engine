// runs inside the page before anything else. window.__cap.go(opts) takes every triangle of the scene as the graphics card would see it (after all vertex shaders),
// and paints every triangle's own colour (after the original fragment shader, sun and fog taken out) into its own little cell of a big picture.
(()=>{
const P=WebGL2RenderingContext.prototype,src=new WeakMap(),att=new WeakMap();
const ss=P.shaderSource;P.shaderSource=function(s,t){src.set(s,t);return ss.call(this,s,t)};
const as=P.attachShader;P.attachShader=function(p,s){let a=att.get(p);if(!a)att.set(p,a=[]);a.push(s);return as.call(this,p,s)};
const cap=window.__cap={on:false,busy:false,cur:null,log:[],progs:new Map(),out:[]};
for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){const f=P[n];cap['_'+n]=f;P[n]=function(...a){if(cap.on&&!cap.busy){cap.busy=true;try{cap.grab(this,n,a)}catch(e){cap.log.push('FAIL '+(cap.cur?.name)+' '+String(e.stack||e).slice(0,700))}cap.busy=false}else return f.apply(this,a)}}
cap.fixed={};
// the light his shaders paint in by themselves, taken out, so that only the material's own colour is left
const FIX=[[/vec3 lit=warm\*light\*shadow\+cool[^;]+;/,'vec3 lit=vec3(1.);'],[/color\+=gleam\*shadow[^;]+;/,''],
[/c\*=vec3\(\.40,\.43,\.50\)[^;]+;/,'c*=1.08;'],[/c=c\*\(vec3\(\.30,\.32,\.39\)[^;]+;/,'c=c*1.05;'],[/vec3 lighting=vec3\(\.48,\.58,\.74\)[^;]+;/,'vec3 lighting=vec3(1.15);'],[/\(vec3\(\.57,\.63,\.78\)\+vec3\(1\.15,1\.02,\.82\)\*max\(0\.,dot\(nt,sunDir\)\)\)/,'vec3(1.35)'],
[/float shaft=smoothstep\(\.39,\.73,/,'float shaft=.55+0.*smoothstep(.39,.73,'],[/float mist=smoothstep\(9\.,68\.,viewD\);/,'float mist=0.;'],[/col\*=\.48\+\.24\*max\(0\.,dot\(N,viewMatrix\[1\]\.xyz\)\)[^;]+;/,'col*=1.;'],
[/lightWindow=pow\(max\(dot\(sunDir,-toEye\),0\.\),3\.\)/,'lightWindow=0.'],[/grazing=pow\(1\.-clamp\(abs\(dot\(normal,toEye\)\),0\.,1\.\),2\.\)/,'grazing=0.']];
const SZ={float:1,vec2:2,vec3:3,vec4:4,mat3:9,mat4:16,int:1,uint:1,ivec2:2};
function comp(gl,vs,fs,before){const p=gl.createProgram(),e=[];for(const [t,s] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const h=gl.createShader(t);ss.call(gl,h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))e.push(gl.getShaderInfoLog(h));as.call(gl,p,h)}before?.(p);gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))e.push('LINK '+gl.getProgramInfoLog(p));p.err=e.join('\n').slice(0,900);return p}
function build(gl,prog){
 const [a,b]=att.get(prog).map(s=>[gl.getShaderParameter(s,gl.SHADER_TYPE),src.get(s)]).sort((x,y)=>y[0]-x[0]).map(x=>x[1]),vs=a,fs=b;   // vertex 0x8B31 > fragment 0x8B30
 const clean=vs.replace(/\/\*[\s\S]*?\*\//g,'').replace(/\/\/.*$/gm,''),names=new Map();
 for(const m of clean.matchAll(/(?<=^|[\s;{}])(flat\s+)?varying\s+(?:(?:lowp|mediump|highp)\s+)?(\w+)\s+([^;]+);/g))for(const q of m[3].split(',')){const z=q.trim().match(/^(\w+)(?:\s*\[\s*(\d+)\s*\])?$/);if(z)names.set(z[1],{type:m[2],flat:!!m[1],arr:z[2]?+z[2]:0})}
 let vs2=vs;const arrs=[...names].filter(([n,q])=>q.arr);   // lists cannot be recorded: copy each element out by itself
 if(arrs.length){let d='',c='';for(const [n,q] of arrs){names.delete(n);for(let j=0;j<q.arr;j++){const z='aeEl_'+n+'_'+j;names.set(z,{type:q.type,flat:q.flat,arr:0,of:n,ix:j,size:q.arr});d+=`${q.flat?'flat ':''}out ${q.type} ${z};\n`;c+=`${z}=${n}[${j}];`}}vs2=vs.replace(/void\s+main\s*\(\s*(void)?\s*\)/,'void aeVM()')+`\n${d}void main(){aeVM();${c}}`}
 const na=gl.getProgramParameter(prog,gl.ACTIVE_ATTRIBUTES),bind=p=>{for(let i=0;i<na;i++){const q=gl.getActiveAttrib(prog,i);if(q&&!q.name.startsWith('gl_'))gl.bindAttribLocation(p,gl.getAttribLocation(prog,q.name),q.name)}};
 let list=[...names.keys()].filter(n=>SZ[names.get(n).type]),tf,tries=0;
 for(;;){tf=comp(gl,vs2,'#version 300 es\nprecision highp float;out vec4 o;void main(){o=vec4(1.);}',p=>{bind(p);gl.transformFeedbackVaryings(p,['gl_Position',...list],gl.INTERLEAVED_ATTRIBS)});
  if(!tf.err)break;const bad=list.filter(n=>new RegExp('\\b'+n+'\\b').test(tf.err));if(!bad.length||tries++>12){return {err:'TF '+tf.err}}list=list.filter(n=>!bad.includes(n))}
 let off=4;const lay=list.map(n=>{const q=names.get(n),r={n,...q,k:SZ[q.type]*(q.arr||1),off};off+=r.k;return r});
 // what the fragment shader wants but the vertex shader no longer writes
 let R=`#version 300 es\nprecision highp float;precision highp int;layout(location=0) in vec2 aeAt;\n`,body='';let L0=1;const seen=new Set();lay.forEach(q=>{q.loc=L0;const m=q.type.startsWith('mat')?+q.type[3]:1;R+=`layout(location=${L0}) in ${q.type} ae_${q.n};\n`;L0+=m;const O=q.of||q.n;if(!seen.has(O)){seen.add(O);R+=`${q.flat?'flat ':''}out ${q.type} ${O}${q.of?`[${q.size}]`:''};\n`}body+=q.of?`${q.of}[${q.ix}]=ae_${q.n};`:`${q.n}=ae_${q.n};`});R+=`void main(){${body}gl_Position=vec4(aeAt,0.,1.);}`;
 const lin=!/vec4 linearToOutputTexel\s*\([^)]*\)\s*\{\s*return\s*\(?\s*sRGB/.test(fs)||!/=\s*linearToOutputTexel\s*\(/.test(fs);
 let fz=fs;for(const [q,r] of FIX)if(q.test(fz)){fz=fz.replace(q,r);cap.fixed[q.source.slice(0,40)]=(cap.fixed[q.source.slice(0,40)]||0)+1}
 let F=fz.replace(/gl_FragCoord/g,'vec4(.14062,0.,.5,1.)').replace(/void\s+main\s*\(\s*(void)?\s*\)/,'void aeMain()');
 F+=`\nvoid main(){aeMain();vec3 aeC=clamp(pc_fragColor.rgb,0.,1.);${lin?'aeC=mix(aeC*12.92,1.055*pow(max(aeC,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,aeC));':''}pc_fragColor=vec4(aeC,clamp(pc_fragColor.a,.004,1.));}`;
 const rp=comp(gl,R,F);if(rp.err)return {err:'REPLAY '+rp.err,tf,lay,stride:off};
 return {tf,rp,lay,stride:off,lin}}
function copyU(gl,from,to,over,white){const n=gl.getProgramParameter(to,gl.ACTIVE_UNIFORMS);gl.useProgram(to);for(let i=0;i<n;i++){const q=gl.getActiveUniform(to,i);if(!q)continue;const base=q.name.replace(/\[0\]$/,'');for(let j=0;j<q.size;j++){const nm=q.size>1||q.name.endsWith('[0]')?base+'['+j+']':base,l=gl.getUniformLocation(to,nm),f=gl.getUniformLocation(from,nm);if(!l||!f)continue;let v=over&&base in over?over[base]:gl.getUniform(from,f);if(v===null)continue;const A=(typeof v==='number'||typeof v==='boolean')?[+v]:v;
 switch(q.type){case gl.FLOAT:gl.uniform1fv(l,A);break;case gl.FLOAT_VEC2:gl.uniform2fv(l,A);break;case gl.FLOAT_VEC3:gl.uniform3fv(l,A);break;case gl.FLOAT_VEC4:gl.uniform4fv(l,A);break;case gl.FLOAT_MAT3:gl.uniformMatrix3fv(l,false,A);break;case gl.FLOAT_MAT4:gl.uniformMatrix4fv(l,false,A);break;case gl.FLOAT_MAT2:gl.uniformMatrix2fv(l,false,A);break;case gl.INT_VEC2:gl.uniform2iv(l,A);break;case gl.INT_VEC3:gl.uniform3iv(l,A);break;case gl.INT_VEC4:gl.uniform4iv(l,A);break;case gl.UNSIGNED_INT:gl.uniform1uiv(l,A);break;default:gl.uniform1iv(l,A)}}}}
cap.white=(gl)=>{if(cap._w)return;const u=gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)-1,old=gl.getParameter(gl.ACTIVE_TEXTURE);cap._w=gl.createTexture();cap.wu=u;gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,cap._w);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));gl.activeTexture(old)};
// ------------- cells: every size has its own blocks of 256 dots
const PG=4096,BL=256;
class Atlas{constructor(gl){this.gl=gl;this.pages=[];this.open={};this.nb=1e9}
 page(){const gl=this.gl,t=gl.createTexture(),f=gl.createFramebuffer(),u=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0+cap.wu-1);const o=gl.getParameter(gl.TEXTURE_BINDING_2D);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,PG,PG);gl.bindTexture(gl.TEXTURE_2D,o);gl.activeTexture(u);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.clearColor(0,0,0,0);gl.disable(gl.SCISSOR_TEST);gl.colorMask(true,true,true,true);gl.clear(gl.COLOR_BUFFER_BIT);this.pages.push({t,f});this.nb=0}
 // returns page*2^26 ... as [page,x,y,flip]
 get(s,o){let q=this.open[s];const per=BL/s;if(!q||q.i>=per*per*2){if(this.nb>=(PG/BL)**2)this.page();const p=this.pages.length-1,b=this.nb++;q=this.open[s]={p,x:(b%(PG/BL))*BL,y:Math.floor(b/(PG/BL))*BL,i:0}}const c=q.i>>1;o[0]=q.p;o[1]=q.x+(c%per)*s;o[2]=q.y+Math.floor(c/per)*s;o[3]=q.i&1;q.i++}}
cap.grab=(gl,fn,a)=>{
 const O=cap.o,mode=a[0],name=(cap.cur?.name||'?')+' < '+(cap.cur?.parent?.name||'');if(O.skip&&O.skip.test(name)){return}
 const el=fn.startsWith('drawElements'),cnt=el?a[1]:a[2],inst=fn.endsWith('Instanced')?(el?a[4]:a[3]):1;if(mode!==gl.TRIANGLES){cap.log.push(`not triangles: ${name} mode ${mode} n ${cnt}`);return}if(!cnt||!inst)return;
 const prog=gl.getParameter(gl.CURRENT_PROGRAM),vao=gl.getParameter(gl.VERTEX_ARRAY_BINDING),fb=gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING),vp=gl.getParameter(gl.VIEWPORT);cap.white(gl);
 let B=cap.progs.get(prog);if(!B){B=build(gl,prog);cap.progs.set(prog,B);if(B.err)cap.log.push(`${name}: ${B.err}`)}
 if(!B.tf||B.tf.err){return}
 const over={fogDensity:0,...(O.over||{})};
 const st=B.stride,N=cnt*inst,t0=performance.now();
 // 1. every point, exactly as the vertex shader puts it (indexed drawing is not allowed while recording, so: record points, then follow the index by hand)
 const ge=w=>{const e=gl.getError();if(e)cap.log.push(`${name}: ${w} gives ${e}`)};ge('before');
 let first=el?0:a[1],nv=cnt,ix=null;if(el){const Tt=a[2]===gl.UNSIGNED_INT?Uint32Array:a[2]===gl.UNSIGNED_SHORT?Uint16Array:Uint8Array;ix=new Tt(cnt);gl.getBufferSubData(gl.ELEMENT_ARRAY_BUFFER,a[3],ix);let mn=4e9,mx=0;for(let i=0;i<cnt;i++){if(ix[i]<mn)mn=ix[i];if(ix[i]>mx)mx=ix[i]}first=mn;nv=mx-mn+1}
 const NP=nv*inst;copyU(gl,prog,B.tf,O.vover||{});ge('numbers');const buf=gl.createBuffer();gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,buf);gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER,NP*st*4,gl.STREAM_READ);const tf=cap._tf||(cap._tf=gl.createTransformFeedback());gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,tf);gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,buf);gl.enable(gl.RASTERIZER_DISCARD);gl.useProgram(B.tf);gl.beginTransformFeedback(gl.POINTS);ge('begin');if(fn.endsWith('Instanced'))cap._drawArraysInstanced.call(gl,gl.POINTS,first,nv,inst);else cap._drawArrays.call(gl,gl.POINTS,first,nv);ge('draw '+fn+' '+a.join());gl.endTransformFeedback();gl.disable(gl.RASTERIZER_DISCARD);gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,null);gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,null);
 gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,null);gl.bindBuffer(gl.COPY_READ_BUFFER,buf);const D=new Float32Array(NP*st);gl.getBufferSubData(gl.COPY_READ_BUFFER,0,D);gl.bindBuffer(gl.COPY_READ_BUFFER,null);ge('read');
 const cor=c=>{const q=Math.floor(c/cnt),r=c-q*cnt;return (q*nv+(ix?ix[r]-first:r))*st};
 // 2. back from the lens to metres, and how big each triangle is in the film picture
 const cam=O.cam,Pm=cam.projectionMatrix.elements,W=cam.matrixWorld.elements,k0=1/Pm[0],k5=1/Pm[5],px=O.px,at=O.eye;const pos=new Float32Array(N*3),keep=[],cell=[],tmp=[0,0,0,0];let far=0,deg=0,n=0;
 const pick=new Int32Array(N/3|0),siz=new Uint16Array(N/3|0);
 for(let t=0;t<N/3;t++){let ok=true,mx=0,mw=1e9,X=[],inx=[1e9,-1e9],iny=[1e9,-1e9];for(let j=0;j<3;j++){const i=cor(t*3+j),x=D[i],y=D[i+1],z=D[i+2],w=D[i+3];if(!(x===x&&w===w)){ok=false;break}const vx=x*k0,vy=y*k5,vz=-w;X.push([W[0]*vx+W[4]*vy+W[8]*vz,W[1]*vx+W[5]*vy+W[9]*vz,W[2]*vx+W[6]*vy+W[10]*vz,w,x,y]);mw=Math.min(mw,w)}
  if(!ok)continue;const d=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]),e=Math.max(d(X[0],X[1]),d(X[1],X[2]),d(X[2],X[0]));if(!(e>1e-7)){deg++;continue}
  const c=[0,1,2].map(i=>(X[0][i]+X[1][i]+X[2][i])/3),dist=Math.max(Math.hypot(...c)-e*.5,O.near||.15);const ahead=X.some(q=>q[3]>0&&Math.abs(q[4])<q[3]*1.35&&Math.abs(q[5])<q[3]*1.5)||e>dist*.4;
  if(dist>O.far||(!ahead&&dist>O.back)){far++;continue}
  const dots=e/dist*px*(ahead?1:.12)*(O.fine||1);let s=4;while(s-3<dots&&s<O.big)s*=2;pick[n]=t;siz[n]=s;for(let j=0;j<3;j++)for(let i=0;i<3;i++)pos[n*9+j*3+i]=X[j][i];n++}
 if(!n){gl.deleteBuffer(buf);gl.bindVertexArray(vao);gl.useProgram(prog);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,fb);cap.log.push(`${name}: all ${N/3|0} left out (far ${far}, empty ${deg})`);return}
 // 3. a cell for each, and paint it there with the page's own fragment shader
 const uv=new Float32Array(n*6),pg=new Uint16Array(n),ndc=new Map();let texels=0;
 if(!cap.atlas)cap.atlas=new Atlas(gl);
 for(let i=0;i<n;i++){const s=siz[i];cap.atlas.get(s,tmp);const L=s-3,[p,x,y,f]=tmp;pg[i]=p;texels+=s*s/2;const g=f?[x+s-.5,y+s-.5,x+s-.5-L,y+s-.5,x+s-.5,y+s-.5-L]:[x+.5,y+.5,x+.5+L,y+.5,x+.5,y+.5+L];uv.set(g,i*6);if(!ndc.has(p))ndc.set(p,[]);ndc.get(p).push(i)}
 let painted=false;
 if(B.rp){gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.STENCIL_TEST);gl.disable(gl.SCISSOR_TEST);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.colorMask(true,true,true,true);const ff=gl.getParameter(gl.FRONT_FACE);gl.frontFace(gl.CCW);
  for(const q of ['shadeMap','litterShadow','clearing_'])over[q]=cap.wu;over.sunDir=O.sun||[0,.001,0];copyU(gl,prog,B.rp,over);gl.useProgram(B.rp);const V=gl.createVertexArray();gl.bindVertexArray(V);
  for(const [p,L] of ndc){const M=new Float32Array(L.length*3*(st-2)),w=st-2;   // atlas place, then the varyings
   L.forEach((i,k)=>{const t=pick[i],sg=uv[i*6]>uv[i*6+2]?-1:1;for(let j=0;j<3;j++){const o=(k*3+j)*w;M[o]=(uv[i*6+j*2]+sg*(j==1?.7:-.3))/PG*2-1;M[o+1]=(uv[i*6+j*2+1]+sg*(j==2?.7:-.3))/PG*2-1;const q=cor(t*3+j)+4;for(let c=0;c<st-4;c++)M[o+2+c]=D[q+c]}});
   const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,M,gl.STREAM_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,w*4,0);gl.vertexAttribDivisor(0,0);
   for(const q of B.lay){const rows=(q.type.startsWith('mat')?+q.type[3]:1)*(q.arr||1),c=q.k/rows;for(let r=0;r<rows;r++){gl.enableVertexAttribArray(q.loc+r);gl.vertexAttribPointer(q.loc+r,c,gl.FLOAT,false,w*4,(2+q.off-4+r*c)*4);gl.vertexAttribDivisor(q.loc+r,0)}}
   gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,cap.atlas.pages[p].f);gl.viewport(0,0,PG,PG);cap._drawArrays.call(gl,gl.TRIANGLES,0,L.length*3);const e2=gl.getError();if(e2)cap.log.push(`${name}: paint error ${e2}`);gl.deleteBuffer(b)}
  gl.bindVertexArray(null);gl.deleteVertexArray(V);gl.frontFace(ff);painted=true}
 const id=cap.out.length;cap.out.push({id,name,mat:cap.cur?.material?.name||'',type:cap.cur?.material?.type,n,all:N/3|0,far,deg,texels,painted,inst,side:cap.cur?.material?.side,transparent:cap.cur?.material?.transparent,lin:B.lin,vary:B.lay.map(q=>q.type+' '+q.n).join(','),ms:Math.round(performance.now()-t0)});
 cap.data=cap.data||[];cap.data.push([pos.slice(0,n*9),uv,pg]);
 gl.deleteBuffer(buf);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,null);gl.useProgram(prog);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,fb);gl.viewport(vp[0],vp[1],vp[2],vp[3])};
cap.reset=()=>{const gl=AETHER.renderer.getContext();if(cap.atlas)for(const q of cap.atlas.pages){gl.deleteTexture(q.t);gl.deleteFramebuffer(q.f)}cap.atlas=null;cap.out=[];cap.data=[];cap.log=[]};
// ------------- take the whole scene
cap.go=(A,T,opt={})=>{const R=A.renderer,cam=A.camera,sc=A.scene;const film=opt.film||1920;
 cap.o={cam,eye:cam.position.toArray(),px:film/2*cam.projectionMatrix.elements[0]*(opt.wide||1),far:1500,back:60,big:256,...opt};
 const back=[],rt=new T.WebGLRenderTarget(64,32);sc.updateMatrixWorld();sc.traverseVisible(o=>{if(!(o.isMesh||o.isPoints))return;back.push([o,o.frustumCulled,Object.prototype.hasOwnProperty.call(o,'onBeforeRender')?o.onBeforeRender:null]);const f=o.onBeforeRender;o.frustumCulled=false;o.onBeforeRender=function(...a){cap.cur=o;return f.apply(o,a)}});
 const am=sc.matrixWorldAutoUpdate,sh=R.shadowMap.enabled;R.shadowMap.enabled=false;const old=R.getRenderTarget();R.setRenderTarget(rt);cap.on=true;try{R.render(sc,cam)}finally{cap.on=false;R.setRenderTarget(old);R.shadowMap.enabled=sh;for(const [o,f,b] of back){o.frustumCulled=f;if(b)o.onBeforeRender=b;else delete o.onBeforeRender}R.state.reset();R.resetState?.()}
 return {objs:cap.out,log:cap.log,fixed:cap.fixed,pages:cap.atlas?.pages.length||0,eye:cap.o.eye,ground:A.groundY?.(cam.position.x,cam.position.z),fov:cam.fov,q:cam.quaternion.toArray(),aspect:cam.aspect}};
cap.save=async(url)=>{const put=(n,b)=>fetch(url+n,{method:'POST',body:new Blob([b])});for(let i=0;i<cap.data.length;i++){const [p,u,g]=cap.data[i];await put(`o${i}.p`,p);await put(`o${i}.u`,u);await put(`o${i}.g`,g)}
 const gl=AETHER.renderer.getContext();for(let k=0;k<cap.atlas.pages.length;k++){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,cap.atlas.pages[k].f);gl.bindBuffer(gl.PIXEL_PACK_BUFFER,null);const d=new Uint8Array(PG*PG*4);gl.readPixels(0,0,PG,PG,gl.RGBA,gl.UNSIGNED_BYTE,d);await put(`page${k}.rgba`,d)}};
})();
