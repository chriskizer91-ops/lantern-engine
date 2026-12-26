/* THE SPRAY. Water (and mud) that the wheels throw up from the flooded plain: curtains that tear, single drops, haze, crowns where
   something fell. Loaded after salt.js, which knows where the wheels have been and calls W.build and W.spray for every picture. */
(()=>{
const K=window.K,G=R.G,{W,GL,FSV,TA,WHEELS,dyn,was,odo,falls,par,inBox,island,xf}=K.SALT,{cl,ss,mix}=K;
/* ---------- the spray ----------
   Nothing here remembers anything: every curtain, drop and puff knows when it left the wheel, and where it is now follows from that (a thrown
   thing slowed by the air). SW: the numbers of one truck's way over the last seconds, which all three read */
const hsh=(n,k)=>{let h=Math.imul(n^Math.imul(k+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);h^=h>>>16;return (h>>>0)/4294967296;};
const vn1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return hsh(i,k)*(1-u)+hsh(i+1,k)*u;};
const LM=2.6,DS=1/90,SW=(F,s)=>{const n=Math.ceil(LM/DS)+2,k0=Math.floor(s/DS)-n+2,o={k0,n,x:new Float64Array(n),z:new Float64Array(n),c:new Float32Array(n),d:new Float32Array(n),v:new Float32Array(n),on:new Uint8Array(n),w:new Float32Array(n),any:false};
  for(let i=0;i<n;i++){const c=was(F,(k0+i)*DS);o.x[i]=c.x;o.z[i]=c.z;o.c[i]=Math.cos(c.yaw);o.d[i]=-Math.sin(c.yaw);o.v[i]=c.v;o.on[i]=c.on?1:0;o.w[i]=c.w;if(c.on&&c.v>2)o.any=true;
    /* the way it goes, not the way it points, throws the water */
    o.gx=o.gx||new Float32Array(n);o.gz=o.gz||new Float32Array(n);o.gx[i]=c.v>.2?c.vx/c.v:o.c[i];o.gz[i]=c.v>.2?c.vz/c.v:o.d[i];}return o;};
const LAY=[{ /* the low wide curtain */ out:.50,out1:-.22,up:.05,up1:.27,fw:.42,k:1.5,T:.60},{ /* a steeper one behind it */ out:.30,out1:-.16,up:.10,up1:.40,fw:.32,k:1.9,T:.74},{ /* the plume straight up off the tread */ out:.14,out1:-.28,up:.30,up1:.16,fw:.40,k:2.1,T:.80}];
/* how hard a wheel throws at v metres a second: it soon has all the water there is */
const hard=v=>12.5*(1-Math.exp(-v/13));
const NT=30,NQ=9,MSH=72,MDR=64000,MMI=1600;
const SPV=`${GL.FRAME+GL.NOISE+K.GL_SKY}
uniform vec4 uDyn[48];uniform int uNDyn;uniform vec4 uHL[5];uniform vec3 uFogAmb;
/* the light in a drop or a veil of them at X, seen from V away: little of it comes back, most goes on the way it was going */
vec3 inDrop(vec3 X,vec3 V,out vec3 sun){float sd=saturate(dot(-V,uSunDir));sun=uSunCol*(.030+.16*pow(sd,5.)+.55*pow(sd,40.));vec3 c=vec3(0.);
  for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 L=A.xyz-X;int ty=int(B.w+.5);if(ty==3){vec3 h=-L+C.xyz*dot(L,C.xyz);L+=h/max(length(h),1e-3)*C.w;B*=.35;}float d2=dot(L,L);if(d2>A.w*A.w)continue;L*=inversesqrt(d2);float x=d2/(A.w*A.w),a=(1.-x*x);a=a*a/(d2+(ty==1?4.:.6));a*=1.-.65*saturate((B.r-max(B.g,B.b))/max(B.r,1e-4));if(ty==1)a*=smoothstep(C.w,C.w+.12,dot(-L,C.xyz));c+=B.rgb*a*(.045+.30*pow(saturate(dot(-V,L)),4.));}
  if(uHL[0].w>0.){vec3 L=(uHL[0].xyz+uHL[1].xyz)*.5-X;float d2=dot(L,L);if(d2<uHL[4].w*uHL[4].w){L*=inversesqrt(d2);float z=dot(-L,uHL[2].xyz);c+=uHL[4].rgb*smoothstep(.80,.97,z)/(d2+4.)*(.03+.16*pow(saturate(dot(-V,L)),4.))*uHL[0].w;}}
  /* it never drowns the picture: how bright it may get follows how bright the evening is */
  const vec3 Y=vec3(.21,.72,.07);return c/(1.+dot(c,Y)/(.26+1.9*dot(uSkyHor,Y)));}
/* a drop shows the sky behind it, upside down and squeezed: k is which part of it */
vec3 skyAt(vec3 V,float k){vec3 c=mix(uSkyHor,uSkyZen,saturate(k))*.55+mix(uAmbDn,uAmbUp,.6)*.7+uFogAmb*1.5;if(uSkyOn>.5)c=c*.45+skyDome(normalize(vec3(-V.x,.05+.7*k*k,-V.z)),4.)*.72;return c;}
`;
const SOFT=`uniform highp sampler2D uDepth;uniform vec2 uOutRes;uniform float uIn;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float soft(float vz,float r){return uIn>.5?1.:saturate((linz(texture(uDepth,gl_FragCoord.xy/uOutRes).r)-vz)/r);}
`,HAZE=`vec3 haze(vec3 c,float d){return mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*d*.8));}
`;
const SHV=SPV+`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;out vec4 vA;out vec3 vP,vSun,vLm,vSky;out float vZ,vK;
void main(){vA=vec4(aB.xyz,aA.w);vK=aB.w;vP=aA.xyz;vec3 V=normalize(uCam-vP);vLm=inDrop(vP,V,vSun);vSky=skyAt(V,.35*aB.y+.1);vec4 c=uVP*vec4(vP,1.);vZ=c.w;gl_Position=c;}`;
const SHF=GL.FRAME+`in vec4 vA;in vec3 vP,vSun,vLm,vSky;in float vZ,vK;out vec4 o;uniform sampler2D uTear;uniform vec3 uFogAmb;uniform vec2 uBl;uniform float uFade;${SOFT+HAZE}
vec4 tear(vec2 p){float w=max(length(dFdx(p)),length(dFdy(p)));return texture(uTear,p);}
void main(){float m=vA.x,q=vA.y,t=vA.z,fa=vA.w;if(fa<.004)discard;
  /* while the shutter is open the water runs on: the pattern is drawn out along the track by that much */
  vec2 p=vec2(m*.33,q*.36+floor(vA.x*0.));vec4 a=vec4(0.),b=vec4(0.);for(int i=0;i<3;i++){float e=(float(i)-1.)*uBl.x*.33;a+=texture(uTear,p+vec2(e,0.));b+=texture(uTear,p*vec2(2.3,2.7)+vec2(e*2.3+.31,.17));}a/=3.;b/=3.;
  float comb=texture(uTear,vec2(m*.030+q*.05,q*1.15+m*.011)).a;
  float u=t,edge=smoothstep(0.,.16,q)*(1.-smoothstep(.62,1.,q+(a.r-.5)*.6))*(1.-smoothstep(.80,.98,q));
  if(vK>.5){float e=abs(2.*q-1.);edge=smoothstep(.02,.55,e+(a.r-.5)*.5)*(1.-smoothstep(.75,1.,e));}   /* the plume has no ridge along its top: it frays out there */
  /* first an unbroken film, then a web of threads round growing holes, then rows of drops */
  float thick=a.r*.62+b.r*.38,hole=smoothstep(mix(.20,.62,smoothstep(.02,.75,u))-.05,mix(.24,.72,smoothstep(.02,.75,u))+.05,thick);
  float film=hole*(1.-smoothstep(.12,.75,u))*(.34+.62*comb),web=max(a.g,b.g*.8)*smoothstep(.05,.22,u)*(1.-smoothstep(.45,.95,u))*smoothstep(.22,.5,thick),drops=max(a.b,b.b)*smoothstep(.22,.5,u)*smoothstep(.30,.6,thick)*.85;
  float al=min(film*.66+web*(.24+.40*comb)+drops*.62,1.)*edge*fa*(1.-smoothstep(.72,1.,u))*soft(vZ,.10)*uFade;if(al<.004)discard;
  vec3 V=normalize(uCam-vP),N=normalize(cross(dFdx(vP),dFdy(vP))+vec3(a.r-.5,b.r-.5,a.g-.5)*1e-6);float nv=abs(dot(N,V)),gl0=pow(1.-nv,3.);al*=smoothstep(.02,.30,nv);
  vec3 sky=vSky*(.85+.3*comb);float br=.55+.9*web+.8*drops+.35*comb;
  vec3 c=sky*(.42+.5*gl0+.28*br)+vSun*br*(.8+.5*thick)+vLm*br*1.2;c=haze(c,length(vP-uCam));o=vec4(c*al,al*.62);}`;
const DRV=SPV+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;uniform vec3 uVcam;uniform float uDt;uniform vec2 uPix;out vec2 vQ;out vec4 vC;out float vZ,vR;uniform float uFogA;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 p=iA.xyz,rel=(iB.xyz-uVcam)*uDt*.5;vec4 a=uVP*vec4(p-rel,1.),b=uVP*vec4(p+rel,1.),c=uVP*vec4(p,1.);
  if(a.w<.12||b.w<.12){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec2 A=a.xy/a.w*uPix*.5,B=b.xy/b.w*uPix*.5,d=B-A;float l=length(d);vec2 t=l>.01?d/l:vec2(0.,1.),n=vec2(-t.y,t.x);
  float w=iA.w*abs(uProj[1][1])*uPix.y*.5/c.w,W=max(w,.62),al=iB.w*min(1.,w*w/(W*W)*1.0+.0)*pow((2.*W)/(2.*W+l),.55)*smoothstep(.15,.7,c.w)*mix(1.,.22,smoothstep(1.6,5.,w));   /* a big drop close by is clear, not white */
  l=min(l,uPix.x*.06);vec2 C=c.xy/c.w*uPix*.5+n*q.x*(W+.5)+t*q.y*(l*.5+W+.5);
  vec3 V=normalize(uCam-p),sun,lm=inDrop(p,V,sun);float k=fract(iA.w*9173.+iB.x*7.);vec3 col=skyAt(V,k*.9)*(.55+.5*k)+(sun*1.5+lm*2.2)*(.35+1.9*k*k*k);float fg=1.-exp(-uFogDen*c.w*.8);col=mix(col,uFogCol+uFogAmb,fg);
  vC=vec4(col,al);vQ=vec2(q.x*(W+.5),q.y*(l*.5+W+.5));vR=W;vZ=c.w;vC.a=al;gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);vQ.y=q.y*(l*.5+W+.5);vC.rgb=col;gl_PointSize=1.;
  vQ=vec2(vQ.x/(W+.5),abs(l)<.01?q.y:vQ.y/(l*.5+W+.5));}`;
const DRF=GL.FRAME+`in vec2 vQ;in vec4 vC;in float vZ,vR;out vec4 o;${SOFT}
void main(){float x=1.-smoothstep(.35,1.,abs(vQ.x)),y=1.-smoothstep(.45,1.,abs(vQ.y)),a=vC.a*x*y*soft(vZ,.03);if(a<.003)discard;
  /* a drop is a tiny lens: bright in the middle, and most of what is behind it still comes through */
  o=vec4(vC.rgb*(.75+.6*x*smoothstep(1.2,3.,vR))*a,a*.38);}`;
const MIV=SPV+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;uniform vec3 uRt,uUp;out vec2 vQ,vS;out vec4 vC;out float vZ;out vec3 vW;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);float an=iB.y*6.28;vec2 r=vec2(cos(an)*q.x-sin(an)*q.y,sin(an)*q.x+cos(an)*q.y);vec3 w=iA.xyz+(uRt*q.x+uUp*q.y)*iA.w;vec3 V=normalize(uCam-iA.xyz),sun,lm=inDrop(iA.xyz,V,sun);
  vec4 c=uVP*vec4(w,1.);vZ=c.w;vC=vec4(skyAt(V,.25)*.95+sun*2.3+lm*2.,iB.x*smoothstep(.3,1.6,c.w));vQ=q;vS=r;vW=vec3(iB.y,iB.z,w.y);gl_Position=c;}`;
const MIF=GL.FRAME+`in vec2 vQ,vS;in vec4 vC;in float vZ;in vec3 vW;out vec4 o;uniform sampler2D uTear;uniform vec3 uFogAmb;uniform float uY;${SOFT+HAZE}
void main(){float r=dot(vQ,vQ);if(r>1.)discard;vec2 p=vS*.16+vec2(vW.x*7.3,vW.y+vW.x*3.1);float n=texture(uTear,p).r*.65+texture(uTear,p*2.7+.3).r*.35,b=(1.-r);b*=b;float a=vC.a*b*smoothstep(.30,.72,n+.18*b)*soft(vZ,.45)*smoothstep(0.,.18,vW.z-uY);if(a<.002)discard;o=vec4(haze(vC.rgb*(.8+.5*n),vZ)*a,a);}`;
const LAYF=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;void main(){o=textureLod(uSrc,vT,0.);if(o.a<.0015)discard;}`;
const inst=n=>{const vao=gl.createVertexArray(),b=[0,1].map(()=>gl.createBuffer()),A=new Float32Array(n*4),B=new Float32Array(n*4);gl.bindVertexArray(vao);b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,n*16,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(i,1);});gl.bindVertexArray(null);
  return {vao,A,B,n:0,max:n,add(x,y,z,s,a,b2,c,d){const i=this.n;if(i>=n)return;this.n++;const o=i*4;A[o]=x;A[o+1]=y;A[o+2]=z;A[o+3]=s;B[o]=a;B[o+1]=b2;B[o+2]=c;B[o+3]=d;},
    put(){if(!this.n)return;b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferSubData(gl.ARRAY_BUFFER,0,(i?B:A).subarray(0,this.n*4));});},draw(){if(!this.n)return;gl.bindVertexArray(vao);gl.drawArraysInstanced(gl.TRIANGLES,0,6,this.n);gl.bindVertexArray(null);}};};
/* where something thrown from (p) at (v), slowed by the air at rate k, is after t seconds; its speed in V3 */
const V3=[0,0,0],fly=(p,vx,vy,vz,k,t,o)=>{const e=Math.exp(-k*t),f=(1-e)/k,g=9.81/k;o[0]=p[0]+vx*f;o[1]=p[1]+(vy+g)*f-g*t;o[2]=p[2]+vz*f;V3[0]=vx*e;V3[1]=(vy+g)*e-g;V3[2]=vz*e;return o;};
W.ext=W.ext||[];W.extM=W.extM||[];
const build=(S,p)=>{const s=K.s;if(!W.drops){W.drops=inst(MDR);W.mist=inst(MMI);const id=[];for(let q=0;q<MSH;q++)for(let i=0;i<NT-1;i++)for(let j=0;j<NQ-1;j++){const a=(q*NT+i)*NQ+j;id.push(a,a+1,a+NQ,a+1,a+NQ+1,a+NQ);}W.cur=dyn(MSH*NT*NQ,Uint16Array.from(id));W.cA=new Float32Array(MSH*NT*NQ*4);W.cB=new Float32Array(MSH*NT*NQ*4);}
  const D=W.drops,M=W.mist,A=W.cA,B=W.cB,Y=p.lev,X0=RO[0],Z0=RO[2],o=[0,0,0],q0=[0,0,0];D.n=M.n=0;let nc=0;const eye=[S.cam.pos[0]+X0,S.cam.pos[1],S.cam.pos[2]+Z0];
  W.dt=K.shot?K.speedAt(K.shot,K.T)/30*(K.shutter??.5):1/60;
  if(p.spray>0||p.mist>0)K.F.slice(0,6).forEach((F,fi)=>{const w=SW(F,s);if(!w.any)return;const c0=was(F,s),far=Math.hypot(c0.x-eye[0],eye[1],c0.z-eye[2]);if(far>900)return;
    const at=t=>{const u=t/DS-w.k0,i=cl(Math.floor(u),0,w.n-2);return [i,cl(u-i)];},step=far>120?6:far>60?3:1,near2=K.F.length>2&&far>25;
    WHEELS.forEach((wh,wi)=>{const side=wh[1]<0?-1:1,front=wi<2,sd=fi*100+wi*10;
      const birth=t=>{const [i,f]=at(t),x=mix(w.x[i],w.x[i+1],f),z=mix(w.z[i],w.z[i+1],f),c=mix(w.c[i],w.c[i+1],f),d=mix(w.d[i],w.d[i+1],f),R=.47;const bx=wh[0]+(front?.10:-.16),bz=wh[1]+side*.13;q0[0]=x+c*bx-d*bz;q0[1]=Y+.02;q0[2]=z+d*bx+c*bz;return [mix(w.w[i],w.w[i+1],f),w.v[i],w.gx[i],w.gz[i]];};
      /* curtains */
      if(p.spray>0&&nc<MSH&&far<260)for(let l=0;l<3;l++){if(l===2&&front||nc>=MSH)continue;const Q=LAY[l],O=nc*NT*NQ;let seen=false;
        for(let i=0;i<NT;i++){const u=i/(NT-1),t=Q.T*u*(.55+.45*u),t0=s-t,[on,v,gx,gz]=birth(t0),U=hard(v),m=odo(F,t0)*(l?1.0:.8)+wi*3.7+l*11.3,px=q0[0],pz=q0[2],am=on*ss(3.5,11,v)*(front?1:.72)*(l===2?.75:1);if(am>.01)seen=true;
          for(let j=0;j<NQ;j++){const e=j/(NQ-1),n1=vn1(t0*4.6+e*.8,sd+l),n2=vn1(t0*9.5+e*1.2,sd+l+3),kq=.68+.50*n1+.14*n2,lat=(Q.out+Q.out1*e)*U*(l===2?1:side)*(.82+.36*n1),up=.12+(Q.up+Q.up1*(l===2?1-Math.abs(2*e-1):e))*U*kq,fw=Q.fw*v*(.90+.2*n2);
            q0[0]=px;q0[1]=Y+.01;q0[2]=pz;fly(q0,gx*fw-gz*lat,up,gz*fw+gx*lat,Q.k,t,o);const g=(O+i*NQ+j)*4;A[g]=o[0]-X0;A[g+1]=Math.max(o[1],Y-.02);A[g+2]=o[2]-Z0;A[g+3]=am*cl((o[1]-Y+.03)/.06);B[g]=m;B[g+1]=e;B[g+2]=u;B[g+3]=l===2?1:0;}}
        if(seen)nc++;}
      /* drops */
      if(p.spray>0&&far<420){const RATE=front?4200:3600,n0=Math.floor((s-1.3)*RATE),n1=Math.floor(s*RATE),st=step*(near2?2:1);for(let n=n0-n0%st;n<=n1;n+=st){const t0=n/RATE,t=s-t0;if(t<=0)continue;const r=hsh(n,sd),i=Math.floor(t0/DS)-w.k0;if(i<0||i>w.n-2||!w.on[i])continue;const v=w.v[i],m=t0*v;
          /* the water comes off in clots and strings, not evenly: what leaves together flies together */
          const g1=vn1(m*2.3,sd+77),g2=vn1(m*9.,sd+78);if(r>ss(2,15,v)*(.25+1.1*g1*g2+.25*g2))continue;
          const a=cl(.75*vn1(m*5.1,sd+71+n%7)+.5*hsh(n,sd+1)-.12),b=cl(.7*vn1(m*6.7,sd+81+n%7)+.55*hsh(n,sd+2)-.12),c=hsh(n,sd+3),e=hsh(n,sd+4),[,,gx,gz]=birth(t0),U=hard(v);let lat,up,fw;
          if(front?r<2:hsh(n,sd+5)<.5){lat=side*U*(.08+.50*a);up=.3+U*(.03+.50*b*(1.1-.7*a))*(.6+.8*g1);fw=v*(.22+.36*c);}else{lat=U*(a-.5)*.34+side*.5;up=.4+U*(.08+.58*b*b)*(.6+.8*g1);fw=v*(.10+.55*c);}
          const sz=.0013+.0062*e*e*e*e*e+.0012*c,kd=1.0+2.8*(1-e)*(1-e)+.3;fly(q0,gx*fw-gz*lat,up,gz*fw+gx*lat,kd,t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,sz*Math.sqrt(st),V3[0],V3[1],V3[2],Math.min(1,t*30)*p.spray);}}
      /* mist */
      if(p.mist>0&&far<900){const RATE=front?24:46,n0=Math.ceil((s-LM+.05)*RATE),n1=Math.floor(s*RATE);for(let n=n0;n<=n1;n++){const t=s-n/RATE,[on,v,gx,gz]=birth(s-t);if(on<.05||v<4||t<=0)continue;const a=hsh(n,sd+31),b=hsh(n,sd+32),c=hsh(n,sd+33),U=v/(1+v/60),lat=side*hard(v)*(.06+.26*a),up=.3+hard(v)*.24*b,fw=v*(.22+.4*c),k=2.6;
          const e=Math.exp(-k*t),f=(1-e)/k,x=q0[0]+(gx*fw-gz*lat)*f+p.wind[0]*.9*Math.max(0,t-.15),z=q0[2]+(gz*fw+gx*lat)*f+p.wind[1]*.9*Math.max(0,t-.15),y=Y+.12+up*f-.05*t,L=1.3+1.25*a,u=t/L;if(u>=1)continue;const sz=(.16+U*.012)*(1+a*.6)+.62*Math.sqrt(t)*(.6+.05*U);
          M.add(x-X0,Math.max(y,Y+sz*.25),z-Z0,sz*(.8+.5*c),.13*p.mist*ss(4,16,v)*cl(u*9)*Math.pow(1-u,1.5)*(front?.7:1)*(.65+.55*vn1(n*.13,sd+9)),b,c,0);}}});});
  /* crowns: where something came down */
  for(const h of falls(s)){const t1=s-h.at;if(t1>1.6)continue;const hv=[h.v[0]*.42,h.v[1]*.42],q=Math.min(h.q*1.5,5),sq=Math.sqrt(q),sd=Math.floor(h.seed*97);
    if(p.spray>0){for(let l=0;l<4&&nc<MSH;l++){const O=nc*NT*NQ,L=l>>1;for(let i=0;i<NT;i++){const w=(i/(NT-1)+(l&1))*.5,ph=w*TA,cc=Math.cos(ph),d=Math.sin(ph),nn=cl(.5+.22*Math.sin(ph*3+sd+L)+.12*Math.sin(ph*7+sd*1.7+L*2)),c=cc;
          for(let j=0;j<NQ;j++){const e=j/(NQ-1),t0=(1-e)*.11*sq+L*.03,t=t1-t0,g=(O+i*NQ+j)*4;const out=(1.5+3.0*sq)*(L?.55:1)*(.55+.45*e)*(.75+.5*nn),up=(1.2+3.9*sq)*(L?1.15:.72)*(.30+.70*e)*(.55+.75*nn);q0[0]=h.x+c*.16*sq;q0[1]=Y;q0[2]=h.z+d*.16*sq;if(t>0)fly(q0,c*out+hv[0],up,d*out+hv[1],1.3,t,o);else{o[0]=q0[0];o[1]=Y-.02;o[2]=q0[2];}
            A[g]=o[0]-X0;A[g+1]=Math.max(o[1],Y-.02);A[g+2]=o[2]-Z0;A[g+3]=(t>0?1:0)*cl((o[1]-Y+.03)/.06)*Math.min(1,q*1.6);B[g]=ph*1.27+h.seed;B[g+1]=.12+.88*e;B[g+2]=cl(t1/(.50+.22*sq));B[g+3]=0;}}nc++;}
      const N=Math.min(2600,Math.floor(1000*q));for(let n=0;n<N;n++){const a=hsh(n,sd+1),b=hsh(n,sd+2),c=hsh(n,sd+3),e=hsh(n,sd+4),t=t1-.10*sq*c;if(t<=0)continue;const an=a*TA,nn=cl(.5+.34*Math.sin(an*3+sd)+.16*Math.sin(an*7+sd*1.7)+.12*Math.sin(an*17+sd*2.3)),out=(.6+4.2*sq)*(.2+.95*b)*(.5+nn),up=(1.0+5.0*sq)*(.10+.75*c*(.35+.65*e)+.25*(1-b))*(.5+nn);q0[0]=h.x+Math.cos(an)*.2*sq;q0[1]=Y;q0[2]=h.z+Math.sin(an)*.2*sq;fly(q0,Math.cos(an)*out+hv[0],up,Math.sin(an)*out+hv[1],1.2+1.8*(1-e),t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,.0016+.0070*e*e*e*e+.0012*b,V3[0],V3[1],V3[2],.95);}}
    if(p.mist>0)for(let n=0;n<Math.min(22,9*q+3);n++){const a=hsh(n,sd+11),b=hsh(n,sd+12),t=t1-.05*b;if(t<=0||t>1.5)continue;const f=(1-Math.exp(-2.6*t))/2.6,an=a*TA,sz=(.25+.55*Math.sqrt(t))*(.7+.5*sq);M.add(h.x+(Math.cos(an)*2.2*sq*b+h.v[0]*.35)*f-X0,Y+sz*.3+(1+2.6*sq)*b*f,h.z+(Math.sin(an)*2.2*sq*b+h.v[1]*.35)*f-Z0,sz,.20*p.mist*Math.min(1,q)*cl(t*12)*Math.pow(1-t/1.5,1.5),b,a,0);}}
  /* what the film threw in by hand */
  W.ext=W.ext.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.ext){const t=s-e.at;fly(e.p,e.v[0],e.v[1],e.v[2],e.k,t,o);if(o[1]<Y)continue;D.add(o[0]-X0,o[1],o[2]-Z0,e.size,V3[0],V3[1],V3[2],e.a*cl((e.life-t)*4));}
  W.extM=W.extM.filter(e=>s-e.at<e.life&&e.at<=s+.001);for(const e of W.extM){const t=s-e.at,f=(1-Math.exp(-2.4*t))/2.4;M.add(e.p[0]+e.v[0]*f+p.wind[0]*.7*t-X0,Math.max(Y+.2,e.p[1]+e.v[1]*f),e.p[2]+e.v[2]*f+p.wind[1]*.7*t-Z0,e.size*(1+2.2*t),.16*p.mist*cl(t*8)*(1-t/e.life),e.r,1-e.r,0);}
  D.put();M.put();if(nc)W.cur.put(A,B,nc*NT*NQ);W.nc=nc;
  const c=S.cam.pos,e=[c[0]+X0,c[1],c[2]+Z0],h=K.shot?K.speedAt(K.shot,K.T)/30:1/30;W.vc=W.pe&&!S.cut&&K.T>W.pT&&K.T-W.pT<.05&&h>1e-6?[0,1,2].map(i=>(e[i]-W.pe[i])/h):[0,0,0];W.pe=e;W.pT=K.T;};
W.build=build;
/* draws all of it: over the finished picture (fb the picture, inMir false), or into the mirror picture */
W.spray=(U,texs,fb,inMir)=>{const p=K.SALT.now(),nc=W.nc;if(!W.drops||!(W.drops.n||W.mist.n||nc))return;if(W.spKey!==SHV+SHF+DRV+DRF+MIV+MIF){W.spKey=SHV+SHF+DRV+DRF+MIV+MIF;W.shP=G.program('salt curtains',SHV,SHF);W.drP=G.program('salt drops',DRV,DRF);W.miP=G.program('salt mist',MIV,MIF);W.laP=G.program('salt lay',FSV,LAYF);}
  const VP=inMir?U.uVP:U.uVPnj,w=fb.w,h=fb.h,B=R.camBasis,tx={uTear:W.tear,uDepth:inMir?null:R.dT};if(inMir)delete tx.uDepth;const go=(P,x)=>{G.use(P);G.set(P,U);G.uni(P,'uVP',VP);G.uni(P,'uIn',inMir?1:0);G.uni(P,'uOutRes',x||[w,h]);G.uni(P,'uY',p.lev);G.tex(P,tx);if(K.skyTex)G.tex(P,{uSkyTex:K.skyTex});return P;};
  const st=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.CULL_FACE);gl.depthMask(false);if(inMir)gl.enable(gl.DEPTH_TEST);else gl.disable(gl.DEPTH_TEST);};
  /* the haze is soft: drawn at half the size, then laid over */
  if(W.mist.n){let hw=w,hh=h;if(!inMir){hw=w>>1;hh=h>>1;if(!W.hzT||W.hzT.w!==hw||W.hzT.h!==hh){if(W.hzT){G.del(W.hzT);G.delTarget(W.hzF);}W.hzT=G.texture(hw,hh,'rgba16f');W.hzF=G.target([W.hzT]);}/* only the part of the picture that has haze in it is touched */
      let x0=1,x1=-1,y0=1,y1=-1;const A=W.mist.A;for(let i=0;i<W.mist.n;i++){const a=i*4,q=xf(VP,[A[a],A[a+1],A[a+2],1]),z=A[a+3];if(q[3]<z){if(q[3]>-z){x0=y0=-1;x1=y1=1;}continue;}const e=z*1.2*Math.abs(U.uProj[5])/q[3],f=e*h/w;x0=Math.min(x0,q[0]/q[3]-f);x1=Math.max(x1,q[0]/q[3]+f);y0=Math.min(y0,q[1]/q[3]-e);y1=Math.max(y1,q[1]/q[3]+e);}
      const c=(v,n)=>cl(Math.round((v*.5+.5)*n),0,n);W.sc=[c(x0,hw),c(y0,hh),c(x1,hw),c(y1,hh)];G.bind(W.hzF);if(W.sc[2]>W.sc[0]&&W.sc[3]>W.sc[1]){gl.disable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.SCISSOR_TEST);gl.scissor(W.sc[0],W.sc[1],W.sc[2]-W.sc[0],W.sc[3]-W.sc[1]);}else W.sc=null;}
    if(inMir||W.sc){st();const P=go(W.miP,[hw,hh]);G.uni(P,'uRt',B.r);G.uni(P,'uUp',inMir?[B.up[0],B.up[1],B.up[2]]:B.up);W.mist.draw();
    if(!inMir){G.bind(fb);st();gl.scissor(W.sc[0]*2,W.sc[1]*2,(W.sc[2]-W.sc[0])*2,(W.sc[3]-W.sc[1])*2);const L=G.use(W.laP);G.tex(L,{uSrc:W.hzT});G.fullscreen();gl.disable(gl.SCISSOR_TEST);}}}
  st();if(nc){const P=go(W.shP);G.uni(P,'uBl',[W.dt*8,0]);G.uni(P,'uFade',p.spray);gl.bindVertexArray(W.cur.vao);gl.drawElements(gl.TRIANGLES,nc*(NT-1)*(NQ-1)*6,gl.UNSIGNED_SHORT,0);gl.bindVertexArray(null);}
  if(W.drops.n){const P=go(W.drP);G.uni(P,'uVcam',inMir?[W.vc[0],-W.vc[1],W.vc[2]]:W.vc);G.uni(P,'uDt',W.dt);G.uni(P,'uPix',[w,h]);W.drops.draw();}};
/* the game's own dust and spray stay away from the flood, and what a film throws by hand becomes water there */
if(!W.o)W.o={hcsAdd,hcsEmit,fxEmit,fxAdd};
hcsAdd=function(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){if(island(x,z))return;if(!inBox(x,z,par()))return W.o.hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g);if(W.ext.length>14000)return;const r=Math.random();W.ext.push({p:[x,Math.max(y,K.FLOOD.y+.03),z],v:[vx,vy,vz],at:K.s,life:Math.min(life*1.3,1.8),size:.0012+.005*r*r*r,k:1.2+1.6*(1-r),a:.95});
  if(r<.012&&W.extM.length<200)W.extM.push({p:[x,y+.1,z],v:[vx*.8,vy*.6,vz*.8],at:K.s,life:1.6,size:.35,r:r*80});};
hcsEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.hcsEmit(dt,t);};
fxEmit=function(dt,t){if(t&&t.p&&(inBox(t.p[0],t.p[2],par())||island(t.p[0],t.p[2])))return;return W.o.fxEmit(dt,t);};
fxAdd=function(kind,p,v,size,life,col){if(island(p[0],p[2]))return;if(!inBox(p[0],p[2],par()))return W.o.fxAdd(kind,p,v,size,life,col);if(W.extM.length<240)W.extM.push({p:[...p],v:[...v],at:K.s,life,size:size*.8,r:Math.random()});};
return 'the wheels throw water';
})()
