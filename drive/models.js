/* THE MODEL SHOP. New solid things in the game's world, lit by the game's own lights: its sun with shadows, its lamps,
   its mirrors, its fog. Loaded after kit.js; everything here hangs on K.  Metres; x east, y up, z south.

   K.mesh({pos,nrm,uv,col,idx})     a shape: flat arrays, 3/3/2/4 numbers a corner (uv and col may be left out; nrm left out: worked out, smooth)
   K.mat(name,{...})                what it is made of. Pieces of GLSL (all optional):
       decl     uniforms and functions of its own
       vert     void vertex(inout vec3 p,inout vec3 n){...}            moves a corner before the model's matrix (aUV, aCol, uTime at hand; shadows follow)
       surf     void surface(inout Surf s,inout vec3 em,inout float mirror){...}   s.diff colour, s.F0 mirror colour at right angles (.04 stone, .9 chrome),
                s.rough 0..1, s.N, s.ao, s.trans light through thin things, s.clear/.clearR/.Nc a varnish; em its own light;
                mirror 0..1 how much of the world it mirrors. vUV vC vL (its own place) vP (place from the camera's origin) at hand; may discard
       glow     vec3 glow(){...}      instead of surf: only light, added over the picture (kind:'add'), nothing solid
       two:true both sides are drawn.   bias: metres it is pulled towards the lens (paint on the ground)
   K.props.push({mesh,mat,M,u:{uName:value},tex:{uName:texture},id,shadow:true,mirror:true})   stands in the shot. M: K.M4(...) in the world.
       id lets it be found again next picture, so that moving things blur rightly. K.props is empty at the start of every shot.
   K.grounds.push({in:(x,z)=>bool, at:(x,z,o)=>{o.y=..;o.n[0..2]=..;o.surf='concrete'}})   ground of our own: trucks drive on it. Kept until K.grounds is emptied.
   K.lamps.push({p:[x,y,z],r:reach,col:[r,g,b],type:0})   a lamp for this picture (set it in each(), the list is emptied for every picture)
       type 1 is a spot: dir, cosO.   type 3 is a ring of light: dir the way it faces, cosO its radius in metres. 16 lamps at most, trucks' roof lamps among them */
(()=>{
const K=window.K,G=R.G,L=SL3.GLSL,first=!window.__shop,SH=window.__shop||(window.__shop={mats:{}});
K.props=[];K.grounds=K.grounds||[];
/* ---------- small sums for shapes ---------- */
/* a place in the world: p, turned yaw (+ left), pitch (nose up), roll, size s (a number or [x,y,z]) */
K.M4=(p,yaw=0,pitch=0,roll=0,s=1)=>{const q=K.qE(yaw,pitch,roll),[x,y,z,w]=q,k=Array.isArray(s)?s:[s,s,s];return [
  (1-2*(y*y+z*z))*k[0],2*(x*y+w*z)*k[0],2*(x*z-w*y)*k[0],0, 2*(x*y-w*z)*k[1],(1-2*(x*x+z*z))*k[1],2*(y*z+w*x)*k[1],0, 2*(x*z+w*y)*k[2],2*(y*z-w*x)*k[2],(1-2*(x*x+y*y))*k[2],0, p[0],p[1],p[2],1];};
/* a place given by where its own x, y and z point */
K.M4b=(p,X,Y,Z)=>[X[0],X[1],X[2],0,Y[0],Y[1],Y[2],0,Z[0],Z[1],Z[2],0,p[0],p[1],p[2],1];
K.mul4=(a,b)=>{const o=Array(16).fill(0);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;};
K.normals=(pos,idx)=>{const n=new Float32Array(pos.length);for(let i=0;i<idx.length;i+=3){const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3,ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const k of [a,b,c]){n[k]+=x;n[k+1]+=y;n[k+2]+=z;}}
  for(let i=0;i<n.length;i+=3){const l=Math.hypot(n[i],n[i+1],n[i+2])||1;n[i]/=l;n[i+1]/=l;n[i+2]/=l;}return n;};
K.mesh=d=>{const pos=Float32Array.from(d.pos),N=pos.length/3,idx=d.idx?Uint32Array.from(d.idx):Uint32Array.from({length:N},(_,i)=>i),nrm=d.nrm?Float32Array.from(d.nrm):K.normals(pos,idx),vao=gl.createVertexArray();gl.bindVertexArray(vao);
  const b=(loc,a,n)=>{const f=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,a,d.dyn?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,n,gl.FLOAT,false,0,0);return f;};
  const m={vao,n:idx.length,bufs:{pos:b(0,pos,3),nrm:b(1,nrm,3),uv:b(2,d.uv?Float32Array.from(d.uv):new Float32Array(N*2),2),col:b(3,d.col?Float32Array.from(d.col):new Float32Array(N*4).fill(1),4)}};
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);gl.bindVertexArray(null);let r=0;for(let i=0;i<pos.length;i+=3)r=Math.max(r,Math.hypot(pos[i],pos[i+1],pos[i+2]));m.rad=r;return m;};
/* new numbers for a shape made with dyn:true. n: how many corners of idx to draw */
K.meshSet=(m,k,a,n)=>{gl.bindBuffer(gl.ARRAY_BUFFER,m.bufs[k]);gl.bufferSubData(gl.ARRAY_BUFFER,0,a);if(n!==undefined)m.n=n;};
/* a turned shape: profile [[r,y],...] from bottom to top round the y axis; bump(a,i,[r,y]) may change [r,y] at angle a */
K.lathe=(prof,seg=48,bump)=>{const pos=[],uv=[],idx=[],n=prof.length;for(let j=0;j<=seg;j++){const a=j/seg*Math.PI*2;for(let i=0;i<n;i++){const q=bump?bump(a,i,prof[i]):prof[i];pos.push(Math.cos(a)*q[0],q[1],Math.sin(a)*q[0]);uv.push(j/seg,i/(n-1));}}
  for(let j=0;j<seg;j++)for(let i=0;i<n-1;i++){const a=j*n+i,b=a+n;idx.push(a,a+1,b, b,a+1,b+1);}return {pos,uv,idx};};
/* a tube along points p [[x,y,z],...]; r a number or r(i,u) */
K.tube=(p,r,seg=10,closed=false)=>{const pos=[],uv=[],idx=[],n=p.length;let up=[0,1,0];const V=K;for(let i=0;i<n;i++){const a=p[closed?(i-1+n)%n:Math.max(0,i-1)],b=p[closed?(i+1)%n:Math.min(n-1,i+1)],t=V.nrm(V.sub(b,a));let s=V.sub(up,[t[0]*V.dot(up,t),t[1]*V.dot(up,t),t[2]*V.dot(up,t)]);if(V.len(s)<1e-3)s=V.cross(t,[1,0,0]);s=V.nrm(s);up=s;const q=V.cross(t,s),R=typeof r==='function'?r(i,i/(n-1)):r;
    for(let k=0;k<=seg;k++){const w=k/seg*Math.PI*2,c=Math.cos(w)*R,d=Math.sin(w)*R;pos.push(p[i][0]+s[0]*c+q[0]*d,p[i][1]+s[1]*c+q[1]*d,p[i][2]+s[2]*c+q[2]*d);uv.push(k/seg,i/(n-1));}}
  const m=seg+1,N=closed?n:n-1;for(let i=0;i<N;i++)for(let k=0;k<seg;k++){const a=i*m+k,b=((i+1)%n)*m+k;idx.push(a,b,a+1, b,b+1,a+1);}return {pos,uv,idx};};
/* several shapes into one; each may carry col:[r,g,b,a] for all its corners, or a full list */
K.join=(...S)=>{const o={pos:[],nrm:[],uv:[],col:[],idx:[]};for(const s of S.flat()){const b=o.pos.length/3,N=s.pos.length/3,nr=s.nrm||K.normals(s.pos,s.idx);for(let i=0;i<s.pos.length;i++){o.pos.push(s.pos[i]);o.nrm.push(nr[i]);}for(let i=0;i<N*2;i++)o.uv.push(s.uv?s.uv[i]:0);
  const c=s.col||[1,1,1,1];for(let i=0;i<N;i++)for(let k=0;k<4;k++)o.col.push(c.length>4?c[i*4+k]:c[k]);for(const i of s.idx)o.idx.push(i+b);}return o;};
/* a shape moved by a matrix */
K.moved=(s,M)=>{const o=Object.assign({},s,{pos:[]}),t=(a,i,w)=>[0,1,2].map(k=>M[k]*a[i]+M[4+k]*a[i+1]+M[8+k]*a[i+2]+w*M[12+k]);for(let i=0;i<s.pos.length;i+=3)o.pos.push(...t(s.pos,i,1));if(s.nrm){o.nrm=[];for(let i=0;i<s.nrm.length;i+=3)o.nrm.push(...K.nrm(t(s.nrm,i,0)));}return o;};

/* ---------- the sky as a picture all round (made by parts/sky.js; until then the game's own sky, from its small mirror box) ----------
   uSkyTex: round the horizon left to right (atan(z,x)), and up by the square root of the height, so the horizon has the detail */
K.GL_SKY=`uniform sampler2D uSkyTex;uniform float uSkyOn;uniform float uSkyGain;uniform float uSkyTurn;
vec3 skyDome(vec3 d,float lod){float e=asin(clamp(d.y,-1.,1.))*.63661977;vec2 uv=vec2(atan(d.z,d.x)*.1591549431+uSkyTurn,sqrt(max(e,0.)));return textureLod(uSkyTex,uv,lod).rgb*uSkyGain;}
`;
if(!SH.blank)SH.blank=G.texture(1,1,'rgba16f');
K.skyTex=K.skyTex||SH.blank;Object.assign(R.U,{uSkyOn:0,uSkyGain:1,uSkyTurn:0},SH.sky||{});
/* ---------- the painter ---------- */
const VERT=(m,depth)=>`layout(location=0) in vec3 aPos;layout(location=1) in vec3 aNrm;layout(location=2) in vec2 aUV;layout(location=3) in vec4 aCol;
uniform mat4 uM;uniform mat4 uPrevM;uniform mat4 uVP;uniform mat4 uVPnj;uniform mat4 uPrevVP;uniform vec3 uCam;uniform float uTime;uniform float uBias;
out vec3 vP;out vec3 vN;out vec2 vUV;out vec4 vC;out vec3 vL;out vec4 vCur;out vec4 vPrev;
${m.vdecl||''}
${m.vert||'void vertex(inout vec3 p,inout vec3 n){}'}
void main(){vec3 p=aPos,n=aNrm;vertex(p,n);vec3 w=(uM*vec4(p,1.)).xyz,pw=(uPrevM*vec4(p,1.)).xyz;mat3 q=mat3(uM);vN=normalize(mat3(cross(q[1],q[2]),cross(q[2],q[0]),cross(q[0],q[1]))*n);vUV=aUV;vC=aCol;vL=p;vP=w;
  vCur=uVPnj*vec4(w,1.);vPrev=uPrevVP*vec4(pw,1.);${depth?'':'if(uBias!=0.){vec3 e=uCam-w;w+=e*min(uBias/max(length(e),.01),.5);}'}gl_Position=uVP*vec4(w,1.);}`;
const VARY=`in vec3 vP;in vec3 vN;in vec2 vUV;in vec4 vC;in vec3 vL;in vec4 vCur;in vec4 vPrev;
`,OUT=`layout(location=0) out vec4 oCol;
#ifndef PROBE
layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#endif
`;
K.GL_LIT=()=>L.FRAME+L.NOISE+L.PACK+`uniform samplerCube uProbe;uniform float uProbeLod;
`+K.GL_SKY+L.LIGHTING+L.SHADE+`
/* what is seen in direction d: the sky picture above the horizon, the small mirror box round the truck below it */
vec3 envAt(vec3 d,float rough){vec3 b=textureLod(uProbe,d,rough*uProbeLod).rgb;if(uSkyOn<.5)return b;return mix(b,skyDome(d,rough*7.),smoothstep(-.01,.03,d.y));}
vec3 envMix(vec3 F0,float NoV,float r){vec4 a=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float k=min(a.x*a.x,exp2(-9.28*NoV))*a.x+a.y;vec2 AB=vec2(-1.04,1.04)*k+a.zw;return F0*AB.x+AB.y;}
`;
const FRAG=m=>m.glow?`${L.FRAME+L.NOISE+K.GL_SKY}${VARY}layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;
${m.decl||''}
${m.glow}
void main(){vec3 c=glow();float d=length(vP-uCam);c*=exp(-uFogDen*max(d-160.,0.));oCol=vec4(max(c,0.),0.);oNrm=vec4(0.);oVel=vec4(0.);}`
:K.GL_LIT()+VARY+OUT+`${m.decl||''}
${m.surf||'void surface(inout Surf s,inout vec3 em,inout float mirror){}'}
void main(){Surf s;s.P=vP;s.V=normalize(uCam-vP);s.N=normalize(vN);${m.two?'if(!gl_FrontFacing)s.N=-s.N;':''}s.diff=vec3(.5)*vC.rgb;s.F0=vec3(.04);s.rough=.6;s.ao=1.;s.clear=0.;s.clearR=.05;s.Nc=s.N;s.spec=1.;s.trans=0.;
  vec3 em=vec3(0.);float mirror=1.,vd=length(uCam-vP);surface(s,em,mirror);s.N=normalize(s.N);
  /* tiny highlights are widened where the surface turns within one dot, or they sparkle */
  {vec3 dx=dFdx(s.N),dy=dFdy(s.N);float a2=s.rough*s.rough;s.rough=sqrt(sqrt(saturate(a2*a2+min(.5*(dot(dx,dx)+dot(dy,dy)),.2))));}
  s.ao*=carOcc(s.P);vec3 col=em+directAll(s,gl_FragCoord.xy,vd)+ambient(s);float NoV=max(dot(s.N,s.V),1e-3);vec3 ew=envMix(s.F0,NoV,s.rough)*mirror;float so=saturate(pow(NoV+s.ao,exp2(-16.*s.rough-1.))-1.+s.ao);vec3 Rf=reflect(-s.V,s.N);
#ifdef PROBE
  col+=(uSkyOn>.5?skyDome(Rf,s.rough*7.):mix(uSkyHor,uSkyZen,saturate(Rf.y*2.)))*ew*so;
#else
  /* mirrors: what is on the screen is found by the game's own search (weight in oNrm.w); a tinted or rough one takes the sky */
  float w=0.;if(s.rough>.4||(max(s.F0.r,max(s.F0.g,s.F0.b))-min(s.F0.r,min(s.F0.g,s.F0.b)))>.25)col+=envAt(Rf,s.rough)*ew*so;else w=lum(ew)*so;
#endif
  if(s.clear>0.){float Fc=(.04+.96*pow(1.-max(dot(s.Nc,s.V),0.),5.))*s.clear;vec3 e=
#ifdef PROBE
    uAmbUp;
#else
    envAt(reflect(-s.V,s.Nc),s.clearR);
#endif
    col=mix(col,e,Fc*so);}
  float far=max(vd-160.,0.),fogA=1.-exp(-uFogDen*exp(-max(vP.y,0.)*uFogFall)*far);if(fogA>.002){vec3 h=normalize(vec3(vP.x-uCam.x,.02*vd,vP.z-uCam.z));col=mix(col,mix(uFogCol,uSkyOn>.5?skyDome(h,4.):uSkyHor,smoothstep(160.,700.,vd)),fogA);}
  if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),s.rough,w*(1.-fogA));oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
K.mat=(name,m)=>{const key=JSON.stringify(m),h=SH.mats[name];if(h&&h.key===key)return h;const o={name,key,two:!!m.two,add:!!m.glow,bias:m.bias||0},D=m.defs||{};
  o.P=G.program(name,VERT(m),FRAG(m),Object.assign({NOTOWN:1},D));G.finish(o.P);
  if(!m.glow){o.Pp=G.program(name+' probe',VERT(m),FRAG(m),Object.assign({NOTOWN:1,PROBE:1},D));G.finish(o.Pp);o.Pd=G.program(name+' depth',VERT(m,true),VARY+(m.cut?L.NOISE+(m.decl||'')+m.cut:'void cut(){}')+'void main(){cut();}',D);G.finish(o.Pd);}
  return SH.mats[name]=o;};
const rel=M=>{const m=Float32Array.from(M);m[12]=M[12]-RO[0];m[13]=M[13]-RO[1];m[14]=M[14]-RO[2];return m;};
const uni=(P,p)=>{for(const k in p.u||{})G.uni(P,k,p.u[k]);if(p.tex)G.tex(P,p.tex);};
const paint=(p,P,U,texs,probe)=>{G.use(P);if(U)G.set(P,U);if(texs)G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});G.uni(P,'uM',p._m);G.uni(P,'uPrevM',p._q);G.uni(P,'uBias',p.bias??p.mat.bias);uni(P,p);if(p.mat.two)gl.disable(gl.CULL_FACE);else{gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);}gl.bindVertexArray(p.mesh.vao);gl.drawElements(gl.TRIANGLES,p.mesh.n,gl.UNSIGNED_INT,0);};
const HOOK={was:{},now:{},
  prepare(){this.was=this.now;this.now={};K.props.forEach((p,i)=>{const id=p.id??('#'+i),q=this.was[id];this.now[id]=p.M;p._m=rel(p.M);p._q=q&&!CAM.cut?rel(q):p._m;});},
  shadow(R,Pd,VP){for(const p of K.props){if(p.mat.add||p.shadow===false)continue;const P=p.mat.Pd;G.use(P);G.uni(P,'uVP',VP);G.uni(P,'uTime',R.U.uTime||0);G.uni(P,'uM',p._m);G.uni(P,'uPrevM',p._m);uni(P,p);gl.bindVertexArray(p.mesh.vao);gl.drawElements(gl.TRIANGLES,p.mesh.n,gl.UNSIGNED_INT,0);}gl.bindVertexArray(null);G.use(Pd);},
  opaque(R,U,texs){for(const p of K.props)if(!p.mat.add)paint(p,p.mat.P,U,texs);gl.bindVertexArray(null);gl.disable(gl.CULL_FACE);},
  glass(R,U,texs){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);for(const p of K.props)if(p.mat.add)paint(p,p.mat.P,U,texs);gl.bindVertexArray(null);gl.disable(gl.CULL_FACE);},
  probe(R,U,texs){for(const p of K.props)if(!p.mat.add&&p.mirror!==false)paint(p,p.mat.Pp,U,texs);gl.bindVertexArray(null);gl.disable(gl.CULL_FACE);}};
if(SH.hook)Object.assign(SH.hook,{prepare:HOOK.prepare,shadow:HOOK.shadow,opaque:HOOK.opaque,glass:HOOK.glass,probe:HOOK.probe});else{SH.hook=HOOK;R.extra.unshift(HOOK);}
/* ground of our own, under the wheels and under the camera */
if(first){const g0=RANCH.world.groundAt;RANCH.world.groundAt=(x,z,o)=>{for(const g of window.K.grounds||[])if(g.in(x,z)){g.at(x,z,o);return;}return g0(x,z,o);};}
/* trucks for trying things: a pearl one, and more when a shot asks for them */
K.PAINT=K.PAINT||['#dfe5e6','#0b4f5c','#c04a30','#0b0b0d','#8f9ba3'].map(paint=>({paint,rim:'#17181a',clad:'#0c0d0f',liv:0}));
K.crew=n=>{if(!K.A.length)K.A.push(null);while(K.A.length<n)K.A.push(K.make('crawler',K.PAINT[K.A.length]));};K.crew(1);
/* two lights to try things in: the flooded salt at sunset, and at night (the salt plain is x -4000..4000, z -1000..-9000, flat at y -0.06; wet:1 floods it) */
Object.assign(K.LOOKS,{sea:{base:'golden',sunDir:[Math.PI/2,.035],sunCol:[9,2.6,1.5],sunSize:.03,skyZen:[.012,.075,.12],skyHor:[.95,.22,.20],ambUp:[.07,.085,.13],ambDn:[.05,.03,.045],fogCol:[.30,.085,.10],fogAmb:[.045,.022,.034],fogDen:.0011,cloud:.42,stars:.15,night:.3,key:.12,grade:[1.05,1.02],bloom:.085,lightsOn:.6,lamps:true,pods:.3,wet:1,LOOK:{hl:.35}},
 deep:{base:'night',sunDir:[2.2,.5],sunCol:[.16,.26,.42],sunSize:0,skyZen:[.0022,.0075,.018],skyHor:[.012,.026,.046],ambUp:[.010,.020,.036],ambDn:[.006,.007,.012],fogCol:[.012,.018,.03],fogAmb:[.004,.006,.010],fogDen:.0009,cloud:.2,stars:1,key:.09,grade:[1.04,1.02],bloom:.09,lamps:true,pods:.3,wet:1,LOOK:{hl:.35}}});
return 'the shop is open';
})()
