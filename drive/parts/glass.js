/* WATER AND MUD ON THE FRONT GLASS, AND WATER RUNNING OFF A TRUCK. Loaded after kit.js, models.js and salt.js; lens.js calls it when a picture's light is
   finished. The mud on the trucks themselves (K.mudDirt, car.mud) is in lens.js. Everything is worked out from the clock: any picture comes out the same
   whichever were drawn before it. A film that asks for nothing pays nothing.

   K.wetLens({at, k, from, mud, life, soft, wind, seed, bead, run, sheet})     a splash hits the lens. Say it in each() for every picture (or list it: shot({wetLens:[{...}]}))
     at     film second of the hit (needed)      k 1   how much: .3 a few drops, 1 a good splash, 2 the lens is drowned for a moment
     from   [x,y] where in the picture it strikes, 0..1 from the left and from the bottom ([.5,.2])
     mud    0..1 how muddy it is (0): brown water that clears, and specks that stay       life 2.6   seconds until the drops have dried or gone (specks: twice that)
     soft   how far out of focus the glass is, in dots of a 1920 picture (11): 7 a wide camera with a small hole, 11 a crew's camera beside a wheel, 26-40 a long lens
     wind   [x,y] the air that pushes the drops, picture heights a second ([0,0]; beside a fast truck [-.35,.1])
     seed   another number, other drops       bead 1, run 1   how many small ones, how many that run
     The drops live on the stunt clock: in slow motion they run slowly too.
   K.lensClear(T0,T1)  in each(): between these film seconds whatever is on the glass is wiped off, softly from left to right
     What was said for a film second T holds until another T is drawn. On an open set, when a splash, a wipe or drips are taken OUT of a shot, draw another
     second first, or the old ones are still there. A render never meets this.
   K.glassDirt=0..1    specks dried on the glass (0). Seen only where a lamp or the sun shines into the lens. Stays until changed
   K.drips({car, k, at, life, rate, rings})     water runs off a truck: say it in each() for every picture
     car 0   which truck      k 1   how much (.4 a truck that has stood a while, 1 one that just stopped, 2 one that was just hit)
     at      film second the water hit it (left out: it has been dripping for ever, evenly). First strings of drops, then single ones
     life 1.6   seconds until it has eased      rate 2.2   drops a second from every edge once it has      rings 1   the small rings in the water (0 none)
     T is not needed (say at, a film second). Seen within 30 m of the lens; the flood must be there.
     The drops hang and grow, let go, and fall as things fall, with the speed the truck had; where one meets the flood it makes its small ring */
(()=>{
const K=window.K,G=R.G,{cl,ss,mix}=K,Y=window.__glass||(window.__glass={P:{},ev:new Map()}),TA=Math.PI*2;
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.0-1.0,1.0,1.0);}';
const prog=(n,fs,vs=VS)=>{const key=vs+fs,h=Y.P[n];if(h&&h.key===key)return h.p;const p=G.program('glass '+n,vs,fs,{});G.finish(p);p.own=true;Y.P[n]={key,p};return p;};
const need=(k,w,h,f,o)=>{const q=Y[k];if(q&&q.w===w&&q.h===h)return q;if(q){G.delTarget(q.fb);G.del(q);}const t=G.texture(w,h,f,o);Y[k]=t;t.fb=G.target([t]);return t;};
const rnd=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
/* boxes of numbers, one per drop: six corners each */
const inst=(n,k)=>{const vao=gl.createVertexArray(),b=[];gl.bindVertexArray(vao);for(let i=0;i<k;i++){const f=gl.createBuffer();b.push(f);gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferData(gl.ARRAY_BUFFER,n*16,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(i,1);}gl.bindVertexArray(null);
  return {vao,n:0,A:b.map(()=>new Float32Array(n*4)),max:n,add(...v){if(this.n>=n)return;v.forEach((q,i)=>this.A[i].set(q,this.n*4));this.n++;},send(){b.forEach((f,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,f);gl.bufferSubData(gl.ARRAY_BUFFER,0,this.A[i].subarray(0,this.n*4));});},draw(){gl.bindVertexArray(vao);gl.drawArraysInstanced(gl.TRIANGLES,0,6,this.n);gl.bindVertexArray(null);}};};
const QUAD='vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);';

/* ---------- 1. THE WET LENS ----------
   The water on the glass is one height, added up from round heaps (drops, the trails behind them, the sheet of the first moment): heaps that touch flow
   into one another, as water does. From its slopes follows how every place bends the view. That picture is then put out of focus and laid over the film's. */
K.wetLens=(o={})=>{if(o.at===undefined)return;const L=Y.now&&Y.stamp===K.T?Y.now:(Y.stamp=K.T,Y.now=[]);const id=[o.at,o.from,o.seed].join();const i=L.findIndex(q=>q.id===id);const q=Object.assign({k:1,from:[.5,.2],mud:0,life:2.6,soft:11,wind:[0,0],seed:1,bead:1,run:1,sheet:1},o,{id});if(i<0)L.push(q);else L[i]=q;};
K.lensClear=(a,b)=>{Y.clear={a,b,T:K.T};};
/* what one splash leaves behind, thrown once: places in picture heights, x from the left edge */
const LAW=(o,asp)=>{const R=rnd(Math.round(o.seed*7919+o.k*31+o.from[0]*977+o.from[1]*131)),k=o.k,X=o.from[0]*asp,Yy=o.from[1],d=[],gs=()=>(R()+R()+R()-1.5)/1.5;
  /* the splash came from a side: most of the water lies in a few broad tongues that point away from where it struck */
  const T0=R()*TA,tong=[0,1,2,3].map(i=>[T0+i*1.7+gs()*.6,.35+.5*R()]);
  const put=(r,m)=>{const t=tong[R()*4|0],a=t[0]+gs()*(.5+.5*R()),l=Math.pow(R(),.75)*(.28+.62*Math.sqrt(k))*(m||1)*t[1]*1.6;return R()<.45?[(.03+.94*R())*asp,.04+.94*R()]:[X+Math.cos(a)*l*1.25,Yy+Math.sin(a)*l*.95];};
  const clump=Array.from({length:7},()=>put(0));
  const N1=Math.round(70*k*o.bead),N2=Math.round(24*Math.pow(k,.8)),N3=Math.round(7*Math.pow(k,.7)*o.run);
  for(let i=0;i<N3;i++){const p=put(0,.8),r=.052+.060*Math.pow(R(),1.5);
    /* a big one runs in fits and starts: it waits, gathers, slips, sticks */
    const st=[];let t=.06+.5*R(),y=0;for(let j=0;j<9;j++){const l=(.05+.30*R()*R())*(r/.06),w=.16+.40*R();st.push([t,w,l]);y+=l;t+=w*(.55+.6*R())+.35*R()*R();}
    d.push({x:p[0],y:p[1]+.10,r,h:1,late:.02*R(),life:o.life*(.75+.35*R()),st,wob:R()*50,mud:R(),s:R()*TA,big:1});}
  for(let i=0;i<N2;i++){const p=put(0);d.push({x:p[0],y:p[1],r:.022+.042*R()*R()+.010*R(),h:1,late:.03*R(),life:o.life*(.5+.6*R()),mud:R(),s:R()*TA,sag:R()});}
  for(let i=0;i<N1;i++){const c=clump[R()*7|0],a=R()*TA,l=.02+.26*R()*R(),far=R()<.4,p=far?put(0,1.25):[c[0]+Math.cos(a)*l*1.2,c[1]+Math.sin(a)*l];d.push({x:p[0],y:p[1],r:.0065+.0155*Math.pow(R(),1.8),h:1,late:R()<.8?.03*R():.05+.5*R(),life:o.life*(.45+.75*R()),mud:R(),s:R()*TA});}
  /* specks: what the mud leaves on the glass when the water has gone */
  const sp=[],N4=Math.round((8+44*k)*Math.pow(o.mud,.8));for(let i=0;i<N4;i++){const c=clump[R()*7|0],near=R()<.55,p=near?[c[0]+gs()*.16,c[1]+gs()*.13]:put(0,1.15),big=R();sp.push({x:p[0],y:p[1],r:big<.10?.026+.026*R():big<.4?.010+.012*R():.0035+.006*R(),late:.03*R(),life:o.life*(1.4+1.6*R()),s:R()*TA,run:R()<.35?.02+.05*R():0});}
  return {d,sp};};
const run=(q,t)=>{let y=0;for(const [a,w,l] of q.st){if(t<=a)break;y+=l*K.s5((t-a)/w);}return y;};
const FLV=`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;uniform float uAsp;out vec2 vQ;flat out vec4 vA;flat out vec4 vB;
void main(){${QUAD}float w=aA.z*1.95;vQ=q*1.95;vA=aA;vB=aB;vec2 p=aA.xy+q*vec2(w,w*aB.z);gl_Position=vec4(vec2(p.x/uAsp,p.y)*2.-1.,0.,1.);}`;
/* one heap. R the heap, G the heap times how high it stands, B mud, A how brown its water is */
const FLF=`in vec2 vQ;flat in vec4 vA;flat in vec4 vB;out vec4 o;
void main(){float a=atan(vQ.y,vQ.x),r=length(vQ),s=vB.x,e=1.+.13*sin(2.*a+s)+.09*sin(3.*a+s*2.7)+.05*sin(5.*a+s*4.1);r/=e;if(vB.w<0.)r*=1.+.28*vQ.y*step(0.,vQ.y);   /* a running drop is heavy below and thin above */
  float k=max(0.,1.-r*r/2.89);k*=k*vA.w;if(k<=0.)discard;float d=abs(vB.w);o=vB.y<0.?vec4(0.,0.,k,0.):vec4(k,k*vB.y,0.,k*d);}`;
const NZ=`float hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float no(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),u.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),u.x),u.y);}
`;
/* the sheet: for a fifth of a second the whole splash lies on the glass as one skin of water; it tears, slides and is gone */
const SHF=`in vec2 vT;out vec4 o;uniform float uAsp;uniform vec4 uS[2];uniform vec2 uWd;${NZ}
void main(){vec2 p=vec2(vT.x*uAsp,vT.y),q=p-vec2(uS[0].x*uAsp,uS[0].y);float t=uS[0].z,k=uS[0].w,sd=uS[1].x,d=length(q),a=atan(q.y,q.x);
  float R=(.20+.95*sqrt(k))*(1.-exp(-(t+.012)/.028));vec2 fl=p-vec2(uWd.x,uWd.y-1.1)*t*(.55+.6*no(vec2(p.x*3.+sd,sd)));   /* the lower layers stick, the upper ones slide */
  float ray=no(vec2(a*3.2+sd,d*2.6-t*5.+sd*3.))*.6+no(vec2(a*8.+sd*5.,d*4.-t*7.))*.4,n=no(fl*vec2(4.6,2.3)+sd)*.55+no(fl*vec2(10.,4.6)+sd*2.)*.30+no(fl*vec2(24.,11.))*.15;n=mix(n,ray,.55*exp(-t*9.));
  float L=1.75*uS[1].z*exp(-pow(t/.24,1.4))-.72-.35*smoothstep(.10,.5,t)-.30*t*(vT.y+.3);float S=clamp((n-.5)*2.6+L,0.,1.35)*(1.-smoothstep(R*.62,R,d+(ray-.5)*.34));
  o=vec4(S,S*(.035+.03*n),0.,S*uS[1].y);}`;
/* what is seen through it */
const SEE=`in vec2 vT;out vec4 o;uniform sampler2D uFld;uniform sampler2D uPyr;uniform vec2 uPx;uniform float uAsp;uniform float uD;uniform vec3 uMudC;uniform float uTop;uniform vec4 uWipe;${NZ}
const float C0=.36;
vec2 hgt(vec2 uv){vec4 f=texture(uFld,uv);float a=clamp((f.r-C0)/(1.-C0),0.,1.6);return vec2(f.g/max(f.r,1e-4)*sqrt(a*(1.+.25*a)),f.r);}
void main(){vec2 w=vec2(no(vT*vec2(uAsp,1.)*9.)-.5,no(vT*vec2(uAsp,1.)*9.+31.)-.5)*.020+vec2(no(vT*vec2(uAsp,1.)*31.)-.5,no(vT*vec2(uAsp,1.)*31.+7.)-.5)*.006;vec2 uv=vT+w*vec2(1./uAsp,1.);
  vec4 f=texture(uFld,uv);float cov=smoothstep(C0-.02,C0+.12,f.r),mk=f.b;float spec=smoothstep(.30,.85,mk+(no(vT*vec2(uAsp,1.)*46.)-.5)*.30*smoothstep(.02,.3,mk));
  if(cov+spec<.002){o=vec4(0.);return;}
  vec2 e=uPx*1.0;float x1=hgt(uv+vec2(e.x,0.)).x,x0=hgt(uv-vec2(e.x,0.)).x,y1=hgt(uv+vec2(0.,e.y)).x,y0=hgt(uv-vec2(0.,e.y)).x;vec2 g=vec2(x1-x0,y1-y0)/(2.*e.y);float gl=length(g);g*=1./(1.+.55*gl);gl=length(g);
  /* a drop is a small strong lens: it squeezes a wide view into itself, upside down */
  vec2 b=vT+g*uD*vec2(1./uAsp,1.);b=clamp(b,-.35,1.35);b=mix(b,1.-abs(1.-abs(b)),step(1.,abs(b*2.-1.)));vec2 z=vec2(textureSize(uPyr,0));vec2 dx=dFdx(b)*z,dy=dFdy(b)*z;float lod=clamp(.5*log2(max(max(dot(dx,dx),dot(dy,dy)),1.)),1.,6.);
  vec3 c=textureLod(uPyr,b,lod).rgb,am=textureLod(uPyr,mix(vT,vec2(.5,.55),.4),7.).rgb;float m=max(max(c.r,c.g),c.b);c*=min(1.,uTop/max(m,1e-6));
  /* the steep rim throws its light elsewhere; just inside it a thin line of the bright sky */
  float rim=smoothstep(.35,1.05,gl);c*=1.-.62*rim;c+=am*.30*smoothstep(.25,.6,gl)*(1.-smoothstep(.7,1.1,gl));
  c+=am*.07*cov;float br=f.a/max(f.r,1e-4)*(.35+.9*min(f.r,1.4));c=c*exp(-br*vec3(1.1,1.75,2.6))+am*uMudC*br*.9;
  /* a speck is dark against the light, a little lit from behind where it is thin */
  vec3 mc=am*uMudC*(.55+.5*(1.-spec));float al=1.-(1.-cov)*(1.-.94*spec);c=mix(c*cov,mc,.94*spec);
  float wp=uWipe.w>.5?smoothstep(uWipe.x-.10,uWipe.x+.10,vT.x+.12*(no(vec2(vT.y*7.,3.))-.5)+.10*vT.y):1.;o=vec4(c,al)*wp;}`;
/* out of focus: the hole of the lens is round, and so is what becomes of a point */
const DOT=(()=>{const p=[];[[6,.33],[12,.64],[18,.93]].forEach(([n,r],k)=>{for(let i=0;i<n;i++){const a=(i+.5*(k&1))/n*TA;p.push(`vec2(${(Math.cos(a)*r).toFixed(4)},${(Math.sin(a)*r).toFixed(4)})`);}});return p;})();
const SOF=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform vec2 uR;uniform float uLd;const vec2 PT[${DOT.length}]=vec2[](${DOT.join(',')});void main(){vec4 a=texture(uSrc,vT);float w=1.;for(int i=0;i<${DOT.length};i++){float k=i>17?1.18:1.;a+=textureLod(uSrc,vT+PT[i]*uR,uLd)*k;w+=k;}o=a/w;}`;
const LAY=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform vec2 uPx;void main(){vec2 e=uPx*.55;o=(texture(uSrc,vT+e)+texture(uSrc,vT-e)+texture(uSrc,vT+vec2(e.x,-e.y))+texture(uSrc,vT+vec2(-e.x,e.y)))*.25;}`;
const full=(P,fb,u,t)=>{G.use(P);G.bind(fb);if(u)G.set(P,u);if(t)G.tex(P,t);G.fullscreen();};
const listNow=()=>[...(K.shot&&K.shot.wetLens||[]).map(o=>(K.wetLens(o),0)),0]&&Y.stamp===K.T?Y.now||[]:[];
const wet=(rr,gla)=>{const list=listNow();if(!list.length)return;
  const asp=rr.W/rr.H,F=Y.heaps||(Y.heaps=inst(1400,2));F.n=0;let soft=0,sw=0;const sheets=[];
  for(const o of list){const key=JSON.stringify(o)+asp;let q=Y.ev.get(key);if(!q){if(Y.ev.size>40)Y.ev.clear();Y.ev.set(key,q=LAW(o,asp));q.s0={S:null};}if(q.s0.S!==K.shot)q.s0={S:K.shot,s:K.clock(K.shot,o.at)};
    const t=K.s-q.s0.s;if(t<0||t>o.life*3)continue;soft+=o.soft*o.k;sw+=o.k;const bl=[o.wind[0],o.wind[1]],m=o.mud;
    if(t<.75)sheets.push([[o.from[0],o.from[1],t,o.k],[o.seed*3.7%19,m,o.sheet,0],o.wind]);
    for(const d of q.d){const u=t-d.late;if(u<=0||u>=d.life)continue;const g=1-Math.exp(-u/.016),f=1-.66*ss(.45,1,u/d.life),hs=.66*d.r/(1+d.r/.15),br=m*(.06+.80*d.mud*d.mud)*Math.exp(-u*.35);
      if(d.st){const y=run(d,u),W=v=>.013*Math.sin(v*6.3+d.wob)+.0045*Math.sin(v*15+d.wob*2),lose=1-.30*ss(0,.8,y),r=d.r*lose;F.add([d.x+W(y)-W(0)+bl[0]*u*.5,d.y-y+bl[1]*u*.5,r,g*f],[d.s,hs*lose,1.12,-Math.max(br,.001)]);
        /* its trail: a thread of water that thins, then breaks into beads */
        const st=d.r*.34,n=Math.min(70,Math.floor(y/st));if(!d.pt)d.pt=[];while(d.pt.length<=n){const j=d.pt.length;let a=0,b=d.life;for(let i=0;i<22;i++){const c=(a+b)/2;if(run(d,c)<j*st)a=c;else b=c;}d.pt.push(b);}
        for(let j=0;j<=n;j++){const a=u-d.pt[j];if(a<=0)continue;const v=j*st,h=(Math.sin(j*12.9898+d.wob)*43758.5453)%1,z=Math.abs(h),keep=z>.62,z2=Math.abs(h*7)%1;
          /* the thread is gone in half a second; one place in three keeps a bead of it, no two the same size */
          const rt=d.r*(keep?mix(.40,.17+.20*z2,ss(.05,.6,a)):mix(.40,.16,ss(0,.45,a))),q0=ss(0,.05,a)*(keep?1-.25*ss(.3,1,a):1-ss(.10,.40+.25*z,a))*f;if(q0<.36||rt<.001)continue;
          F.add([d.x+W(v)-W(0)+bl[0]*d.pt[j]*.5+(z2-.5)*rt*.5,d.y-v+bl[1]*d.pt[j]*.5+(z-.8)*st*.8*ss(.1,.6,a),rt,q0*.95],[j+d.s,.55*rt,keep?1.05+.2*z2:1.45,br]);}
      }else{const sag=(d.sag||0)*.035*ss(.1,1.2,u);F.add([d.x+bl[0]*u*(d.r>.012?.45:.04),d.y-sag+bl[1]*u*(d.r>.012?.45:.04),d.r*(.75+.25*g),g*f],[d.s,hs,1.04+.25*(d.sag||0)*ss(.2,1,u),br]);}}
    for(const d of q.sp){const u=t-d.late;if(u<=0||u>=d.life)continue;const a=(1-Math.exp(-u/.016))*(1-ss(.6,1,u/d.life));F.add([d.x,d.y-d.run*(1-Math.exp(-u*1.6)),d.r,a*1.05],[d.s,-1,1+d.run*6,0]);}}
  if(!F.n&&!sheets.length)return;soft=Math.max(5,soft/Math.max(sw,1e-3));
  const w=rr.W>>2,h=rr.H>>2,A=need('fld',w,h,'rgba16f'),B=need('see',w,h,'rgba16f',{mips:true}),C=need('sof',w,h,'rgba16f'),px=[1/w,1/h];
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);G.bind(A.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  for(const [a,b,wd] of sheets.slice(-3))full(prog('sheet',SHF),A.fb,{uAsp:asp,uS:new Float32Array([...a,...b]),uWd:wd});
  if(F.n){F.send();const P=G.use(prog('heap',FLF,FLV));G.uni(P,'uAsp',asp);F.draw();}
  gl.disable(gl.BLEND);const ex=Y.ex||1,mc=(K.MUD&&K.MUD.dry||[.36,.28,.20]).map(v=>v*.55),cw=Y.clear&&Y.clear.T===K.T?[mix(-.25,1.25,K.s5((K.T-Y.clear.a)/(Y.clear.b-Y.clear.a))),0,0,1]:[0,0,0,0];
  full(prog('see',SEE),B.fb,{uPx:px,uAsp:asp,uD:.30/Math.max(rr.fov||.9,.25)*.9,uMudC:mc,uTop:400,uWipe:cw},{uFld:A,uPyr:rr.pyr});
  const r=soft*rr.W/1920/4;gl.bindTexture(gl.TEXTURE_2D,B.t);gl.generateMipmap(gl.TEXTURE_2D);full(prog('soft',SOF),C.fb,{uR:[r/w,r/h],uLd:Math.max(0,Math.log2(r*.42))},{uSrc:B});
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);full(prog('lay',LAY),rr.mbFB,{uPx:px},{uSrc:C});
  if(gla){/* behind water a lamp does not dazzle */gl.blendFunc(gl.ZERO,gl.ONE_MINUS_SRC_ALPHA);full(prog('lay',LAY),gla.fb,{uPx:px},{uSrc:C});}gl.disable(gl.BLEND);};
/* ---------- 2. DRIED SPECKS ----------
   Dust, dried drops and the arcs of a cloth on the front glass. They are far out of focus and nearly clear: only light that comes straight in is scattered by them, most of it close to the lamp */
const DUST=`in vec2 vT;out vec4 o;uniform float uAsp;${NZ}
float sp(vec2 p,float s,float n,float r0,float r1){p*=s;vec2 c=floor(p),f=p-c;float a=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),q=c+g+s;if(hh(q)>n)continue;vec2 d=g+vec2(hh(q+7.7),hh(q+3.1))-f;float z=hh(q+19.),R=mix(r0,r1,z*z*z),an=atan(d.y,d.x),l=length(d)*(1.+.12*sin(2.*an+z*40.)+.05*sin(3.*an+z*90.))/R;a+=(1.-smoothstep(.72,1.06,l))*(.55+.45*smoothstep(.35,.92,l))*(.25+.75*hh(q+31.));}return a;}
void main(){vec2 p=vec2(vT.x*uAsp,vT.y);float cl=smoothstep(.30,.72,no(p*2.3)*.6+no(p*5.1+9.)*.4),r=length(p-vec2(uAsp*.42,-.75)),w=no(vec2(r*88.,3.))*.6+no(vec2(r*230.,9.))*.4;
  o=vec4(sp(p,9.,.30,.06,.24)*.55*cl+sp(p,21.,.42,.07,.30)*.7*(.3+cl)+sp(p,46.,.45,.10,.36)*.6*(.35+cl)+.050*no(p*3.)+.16*smoothstep(.55,.95,w)*no(p*1.7+4.),0.,0.,1.);}`;
const DLIT=`in vec2 vT;out vec4 o;uniform sampler2D uD;uniform sampler2D uPyr;uniform sampler2D uExpo;uniform sampler2D uGla;uniform float uK;uniform float uG;
void main(){float ex=texture(uExpo,vec2(.5)).r;vec3 a=vec3(0.);if(uG>0.){a=texture(uGla,vT).rgb*ex*9.;a/=1.+.8*max(max(a.r,a.g),a.b);}for(int i=0;i<4;i++){vec3 c=textureLod(uPyr,vT,5.+float(i)).rgb*ex;float m=max(max(c.r,c.g),c.b),t=.55-.10*float(i);c*=max(0.,m-t)/max(m,1e-5);a+=c/(1.+.12*m)*(i==0?.10:i==1?.22:.45);}
  float d=texture(uD,vT).r;o=vec4(a*d*uK/max(ex,1e-6),0.);}`;
const dust=(rr,gla)=>{const k=cl(K.glassDirt||0);if(!(k>0))return;const w=rr.W>>1,h=rr.H>>1;if(!Y.dust||Y.dust.w!==w||Y.dust.h!==h){const t=need('dust',w,h,'r8');gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);full(prog('dust',DUST),t.fb,{uAsp:w/h});}
  gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);full(prog('dust lit',DLIT),rr.mbFB,{uK:k*.55,uG:gla?1:0},{uD:Y.dust,uPyr:rr.pyr,uGla:gla||rr.pyr,uExpo:rr.expo[rr.expoI]});gl.disable(gl.BLEND);};
K.glassDirt=K.glassDirt||0;
K.__wet=(rr,gla)=>{dust(rr,gla);wet(rr,gla);};K.__wet.on=()=>K.glassDirt>0||listNow().length>0;

/* ---------- 3. WATER RUNS OFF ----------
   Places where water gathers: under edge of bumpers, steps, arches and flaps, in the truck's own metres. Each lets go of drops by a clock of its own */
const EDGE=(()=>{const R=rnd(90210),e=[],p=(x,y,z,w=1)=>e.push({p:[x,y,z],w:w*(.15+1.7*R()*R()),f:R(),r:.0030+.0017*R(),j:R()*97});
  for(let i=0;i<14;i++){const z=1.7*R()-.85;p(2.62-.10*Math.abs(z),.600,z);}for(let i=0;i<12;i++)p(-2.42,.585,1.7*R()-.85);
  for(const z of [-1,1]){for(let i=0;i<20;i++)p(-.66+1.52*R(),.530+.01*R(),z*(.96+.05*R()),1.2);for(const [x,a0] of [[1.53,0],[-1.36,.6]])for(let i=0;i<5;i++){const a=.55+i*.5+.15*R();p(x+Math.cos(a)*.60,.50+Math.sin(a)*.60,z*(1.10+.03*R()),.8);}for(const x of [.86,-2.03])for(let i=0;i<2;i++)p(x,.345,z*(.78+.2*i+.05*R()),1);}
  return e;})();
const DG=9.81;
/* drops let go by one edge up to u seconds after the water came: a flood that eases to a trickle. The other way round: when the nth lets go */
const gone=(o,e,u)=>o.at===undefined?u*o.rate*e.w*.7*o.k:(u<=0?0:e.w*o.k*(9*o.life*(1-Math.exp(-u/o.life))+o.rate*.7*u));
const when=(o,e,n,u)=>{if(o.at===undefined)return n/(o.rate*e.w*.7*o.k);let a=0,b=u;for(let i=0;i<22;i++){const c=(a+b)/2;if(gone(o,e,c)<n)a=c;else b=c;}return b;};
const drops=(o,s,put)=>{const s0=o.at===undefined?-1e3:K.clock(K.shot,o.at),u=s-s0;if(u<0||!(o.k>0))return;const back=.75;
  for(const e of EDGE){const N1=gone(o,e,u+.30),N0=Math.max(0,gone(o,e,Math.max(0,u-back)));for(let n=Math.ceil(N0-e.f);n<=N1-e.f;n++){if(n+e.f<=0)continue;const h=Math.abs(Math.sin((n*7.13+e.j)*12.9898)*43758.5453)%1;put(e,n,s0+when(o,e,n+e.f,u+.4)+.10*(h-.5)/(1+u*.2>1.3?1:3),h);}}};
K.drips=(o={})=>{const L=Y.dstamp===K.T?Y.dl:(Y.dstamp=K.T,Y.dl=[]);o=Object.assign({car:0,k:1,life:1.6,rate:2.2,rings:1},o);{const i=L.findIndex(q=>q.car===o.car&&q.at===o.at);if(i<0)L.push(o);else L[i]=o;}const S=K.SALT,P=S&&S.par(),t=K.car(o.car),F=K.F&&K.F[o.car];if(!P||!F||!o.rings||K.dry)return;
  /* the rings: said a little ahead, so that they start exactly when the drop is there. One drop in three is large enough to see */
  const M=t.M,cg=t.cg;drops(o,K.s,(e,n,a,h)=>{if(h>.36)return;const x=e.p[0]-cg[0],y=e.p[1]-cg[1],z=e.p[2],w=[0,1,2].map(i=>M[i*3]*x+M[i*3+1]*y+M[i*3+2]*z),H=t.p[1]+w[1]-P.lev,f=Math.sqrt(Math.max(.02,2*H/DG)),c=S.was(F,a),q=S.was(F,K.s),d=c.yaw-q.yaw,C=Math.cos(d),D=Math.sin(d);if(K.s<a)return;
    K.floodHit(+(c.x+C*w[0]+D*w[2]+c.vx*f).toFixed(3),+(c.z-D*w[0]+C*w[2]+c.vz*f).toFixed(3),.0035+.006*h,+(a+f).toFixed(3));});};
const DRV=`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;uniform mat4 uVP;uniform mat4 uVPnj;uniform mat4 uPrevVP;uniform vec3 uCam;uniform vec2 uOut;uniform float uSh;uniform float uLen;out vec2 vQ;flat out vec4 vD;out vec3 vP;flat out vec3 vR;flat out vec3 vU;
void main(){${QUAD}vec4 c=uVP*vec4(aA.xyz,1.),n=uVPnj*vec4(aA.xyz,1.),b=uPrevVP*vec4(aA.xyz-aB.xyz,1.);gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vD=vec4(0.);vP=aA.xyz;vR=vU=vec3(0.);if(c.w<.03)return;
  vec2 m=(n.xy/n.w-b.xy/max(b.w,.01))*.5*uOut*uSh;float L=min(length(m),160.),rp=aA.w*uLen/c.w,r=max(rp,.75),k=min(1.,rp*rp/(r*r));vec2 d=L>.5?m/length(m):vec2(0.,1.);if(L<=.5)L=0.;
  float hl=L*.5+r*aB.w;vec2 e=d*q.y*(hl+1.)+vec2(d.y,-d.x)*q.x*(r+1.);vQ=vec2(q.x*(r+1.)/r,q.y*(hl+1.)/r);vD=vec4(hl/r,k,r,aB.w);vec3 V=normalize(uCam-aA.xyz);vec3 R=normalize(cross(vec3(0.,1.,0.),V)),U=cross(V,R);vR=R*d.y-U*d.x;vU=R*d.x+U*d.y;
  gl_Position=vec4(c.xy+e*2./uOut*c.w,c.zw);}`;
const drP=()=>prog('drop',K.GL_LIT()+`in vec2 vQ;flat in vec4 vD;in vec3 vP;flat in vec3 vR;flat in vec3 vU;layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;
/* a falling drop: a small ball of water that shows the world upside down, dark at its rim, with the lamps as sparks in it; drawn as long as it fell while the shutter was open */
void main(){float hl=vD.x,y=abs(vQ.y)-(hl-1.),l=y>0.?length(vec2(vQ.x,y)):abs(vQ.x),w=1.2/vD.z,a=1.-smoothstep(1.-w*.6,1.+w*.6,l);if(a<=.003)discard;float ex=pow(vD.w/max(hl,1.),.72);   /* a falling drop is thin: a little more of it than the shutter would leave */
  vec2 q=vec2(vQ.x,clamp(vQ.y/hl,-1.,1.));float r=min(length(q),.985);vec3 V=normalize(uCam-vP),N=normalize(vR*q.x+vU*q.y+V*sqrt(1.-r*r)),D=refract(-V,N,.75);D=normalize(D-N*dot(D,N)*.0);D=refract(D,-reflect(N,normalize(D)),1.33);if(dot(D,D)<.1)D=reflect(-V,N);
  float F=.03+.97*pow(1.-sqrt(1.-r*r),5.);vec3 c=envAt(D,.12)*(1.-F)*.96+envAt(reflect(-V,N),.05)*F;Surf s;s.P=vP;s.V=V;s.N=N;s.Nc=N;s.diff=vec3(.03);s.F0=vec3(.10);s.rough=.22;s.ao=1.;s.clear=0.;s.clearR=.1;s.spec=1.;s.trans=.5;c+=dynLights(s)+brdfL(s,uSunDir,uSunCol,.003);
  a*=ex*vD.y;if(any(isnan(c))||any(isinf(c)))c=vec3(0.);oCol=vec4(min(c,vec3(400.))*a,a);oNrm=vec4(0.);oVel=vec4(0.);}`,DRV);
if(!Y.hook){Y.hook={glass(rr,U,texs){window.K.__drips&&window.K.__drips(rr,U,texs);}};R.extra.push(Y.hook);}
K.__drips=(rr,U,texs)=>{const L=Y.dstamp===K.T?Y.dl:null;if(!L||!L.length)return;const B=Y.dr||(Y.dr=inst(900,2)),S=K.SALT;B.n=0;const s=K.s,sp=K.speedAt(K.shot,K.T),sh=(K.shutter??.5),dt=sp/30,P=S&&S.par();
  for(const o of L){const t=K.car(o.car),F=K.F[o.car],M=t.drawPrev&&t.drawPrev.body;if(!M||!F||!S)continue;const n0=S.was(F,s);if(Math.hypot(M[12]-U.uCam[0],M[14]-U.uCam[2])>30)continue;
    drops(o,s,(e,n,a,h)=>{const r=e.r*(.8+.4*h),w=[0,1,2].map(i=>M[i]*e.p[0]+M[4+i]*e.p[1]+M[8+i]*e.p[2]+M[12+i]);
      if(s<a){/* it still hangs, and swells */const g=ss(a-.30,a,s);if(g<.02)return;const v=[n0.vx*dt,0,n0.vz*dt];B.add([w[0],w[1]-r*(.2+1.1*g*g),w[2],r*(.35+.65*g)],[...v,1+.45*g*g]);return;}
      const u=s-a,c=S.was(F,a),d=c.yaw-n0.yaw,C=Math.cos(d),D=Math.sin(d),px=w[0]+RO[0]-n0.x,pz=w[2]+RO[2]-n0.z,y=w[1]-r*1.3-DG*u*u/2;if(P&&y+RO[1]<P.lev)return;
      const wob=1+.16*Math.exp(-u*9)*Math.cos(u*95);B.add([c.x+C*px+D*pz+c.vx*u-RO[0],y,c.z-D*px+C*pz+c.vz*u-RO[2],r],[c.vx*dt,-DG*u*dt,c.vz*dt,wob]);});}
  if(!B.n)return;B.send();const p=drP();G.use(p);G.set(p,U);G.tex(p,texs);G.tex(p,{uSkyTex:K.skyTex});G.uni(p,'uOut',[rr.W,rr.H]);G.uni(p,'uSh',sh);G.uni(p,'uLen',rr.H*.5/Math.tan(rr.fov/2));
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);B.draw();};
return 'the glass is wet';
})()
