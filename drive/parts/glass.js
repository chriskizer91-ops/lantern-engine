/* WATER AND MUD ON THE FRONT GLASS, AND WATER RUNNING OFF A TRUCK. Loaded after kit.js, models.js and salt.js; lens.js calls it when a picture's light is
   finished. The mud on the trucks themselves (K.mudDirt, car.mud) is in lens.js. Everything is worked out from the clock: any picture comes out the same
   whichever were drawn before it. A film that asks for nothing pays nothing.

   K.wetLens({at, k, from, mud, life, soft, wind, seed, bead, run})     a splash hits the lens. Say it in each() for every picture (or list it: shot({wetLens:[{...}]}))
     at     film second of the hit (needed)      k 1   how much: .3 a few drops, 1 a good splash, 2 the lens is drowned for a moment
     from   [x,y] where in the picture it strikes, 0..1 from the left and from the bottom ([.5,.2])
     mud    0..1 how muddy it is (0): brown water that clears, and specks that stay       life 2.6   seconds until the drops have dried or gone (specks: twice that)
     soft   how far out of focus the glass is, in dots of a 1920 picture (11): 7 a wide camera with a small hole, 11 a crew's camera beside a wheel, 26-40 a long lens
     wind   [x,y] the air that pushes the drops, picture heights a second ([0,0]; beside a fast truck [-.35,.1])
     seed   another number, other drops       bead 1, run 1   how many small ones, how many that run
     The drops live on the stunt clock: in slow motion they run slowly too.
   K.lensClear(T0,T1)  in each(): between these film seconds whatever is on the glass is wiped off, softly from left to right
   K.glassDirt=0..1    specks dried on the glass (0). Seen only where a lamp or the sun shines into the lens. Stays until changed
   K.drips({car, k, T, life, rate})     water runs off a truck, in each(), for every picture
     car 0   which truck      k 1   how much      T   film second it began (left out: it has always been dripping, evenly)      life 2.2   seconds until it has eased to single drops
     The drops hang, let go, and fall as things fall, with the speed the truck had; where one meets the flood it makes its small ring */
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
K.wetLens=(o={})=>{if(o.at===undefined)return;const L=Y.now&&Y.stamp===K.T?Y.now:(Y.stamp=K.T,Y.now=[]);const id=[o.at,o.from,o.seed].join();const i=L.findIndex(q=>q.id===id);const q=Object.assign({k:1,from:[.5,.2],mud:0,life:2.6,soft:11,wind:[0,0],seed:1,bead:1,run:1},o,{id});if(i<0)L.push(q);else L[i]=q;};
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
  float L=1.75*exp(-pow(t/.24,1.4))-.72-.35*smoothstep(.10,.5,t)-.30*t*(vT.y+.3);float S=clamp((n-.5)*2.6+L,0.,1.35)*(1.-smoothstep(R*.62,R,d+(ray-.5)*.34));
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
  float br=f.a/max(f.r,1e-4)*(.35+.9*min(f.r,1.4));c=c*exp(-br*vec3(1.1,1.75,2.6))+am*uMudC*br*.9;
  /* a speck is dark against the light, a little lit from behind where it is thin */
  vec3 mc=am*uMudC*(.55+.5*(1.-spec));float al=1.-(1.-cov)*(1.-.94*spec);c=mix(c*cov,mc,.94*spec);
  float wp=uWipe.w>.5?smoothstep(uWipe.x-.10,uWipe.x+.10,vT.x+.12*(no(vec2(vT.y*7.,3.))-.5)+.10*vT.y):1.;o=vec4(c,al)*wp;}`;
/* out of focus: the hole of the lens is round, and so is what becomes of a point */
const DOT=(()=>{const p=[];[[6,.33],[12,.64],[18,.93]].forEach(([n,r],k)=>{for(let i=0;i<n;i++){const a=(i+.5*(k&1))/n*TA;p.push(`vec2(${(Math.cos(a)*r).toFixed(4)},${(Math.sin(a)*r).toFixed(4)})`);}});return p;})();
const SOF=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform vec2 uR;const vec2 PT[${DOT.length}]=vec2[](${DOT.join(',')});void main(){vec4 a=texture(uSrc,vT);float w=1.;for(int i=0;i<${DOT.length};i++){float k=i>17?1.18:1.;a+=texture(uSrc,vT+PT[i]*uR)*k;w+=k;}o=a/w;}`;
const LAY=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform vec2 uPx;void main(){vec2 e=uPx*.55;o=(texture(uSrc,vT+e)+texture(uSrc,vT-e)+texture(uSrc,vT+vec2(e.x,-e.y))+texture(uSrc,vT+vec2(-e.x,e.y)))*.25;}`;
const full=(P,fb,u,t)=>{G.use(P);G.bind(fb);if(u)G.set(P,u);if(t)G.tex(P,t);G.fullscreen();};
const wet=rr=>{const list=[...(K.shot&&K.shot.wetLens||[]).map(o=>(K.wetLens(o),0)),0]&&Y.stamp===K.T?Y.now||[]:[];if(!list.length)return;
  const asp=rr.W/rr.H,F=Y.heaps||(Y.heaps=inst(1400,2));F.n=0;let soft=0,sw=0;const sheets=[];
  for(const o of list){const key=JSON.stringify(o)+asp;let q=Y.ev.get(key);if(!q){if(Y.ev.size>40)Y.ev.clear();Y.ev.set(key,q=LAW(o,asp));q.s0={S:null};}if(q.s0.S!==K.shot)q.s0={S:K.shot,s:K.clock(K.shot,o.at)};
    const t=K.s-q.s0.s;if(t<0||t>o.life*3)continue;soft+=o.soft*o.k;sw+=o.k;const bl=[o.wind[0],o.wind[1]],m=o.mud;
    if(t<.75)sheets.push([[o.from[0],o.from[1],t,o.k],[o.seed*3.7%19,m,0,0],o.wind]);
    for(const d of q.d){const u=t-d.late;if(u<=0||u>=d.life)continue;const g=1-Math.exp(-u/.016),f=1-.66*ss(.45,1,u/d.life),hs=.66*d.r/(1+d.r/.15),br=m*(.06+.80*d.mud*d.mud)*Math.exp(-u*.35);
      if(d.st){const y=run(d,u),W=v=>.016*Math.sin(v*17+d.wob)+.009*Math.sin(v*41+d.wob*2),lose=1-.30*ss(0,.8,y),r=d.r*lose;F.add([d.x+W(y)-W(0)+bl[0]*u*.5,d.y-y+bl[1]*u*.5,r,g*f],[d.s,hs*lose,1.12,-Math.max(br,.001)]);
        /* its trail: a thread of water that thins, then breaks into beads */
        const st=d.r*.34,n=Math.min(70,Math.floor(y/st));if(!d.pt)d.pt=[];while(d.pt.length<=n){const j=d.pt.length;let a=0,b=d.life;for(let i=0;i<22;i++){const c=(a+b)/2;if(run(d,c)<j*st)a=c;else b=c;}d.pt.push(b);}
        for(let j=0;j<=n;j++){const a=u-d.pt[j];if(a<=0)continue;const v=j*st,h=(Math.sin(j*12.9898+d.wob)*43758.5453)%1,z=Math.abs(h),rt=d.r*(.44-.20*ss(0,.7,a)-.20*ss(.3,2.2,a)*(.4+z))*(1+.35*Math.sin(j*2.1+d.wob)*ss(.15,.9,a)),q0=ss(0,.05,a)*(1-ss(.5+z*.9,.9+z*1.6,a)*.75)*f;if(q0<.36||rt<.001)continue;F.add([d.x+W(v)-W(0)+bl[0]*d.pt[j]*.5,d.y-v+bl[1]*d.pt[j]*.5,rt,q0*.95],[j+d.s,.5*rt,1.25,br]);}
      }else{const sag=(d.sag||0)*.035*ss(.1,1.2,u);F.add([d.x+bl[0]*u*(d.r>.012?.45:.04),d.y-sag+bl[1]*u*(d.r>.012?.45:.04),d.r*(.75+.25*g),g*f],[d.s,hs,1.04+.25*(d.sag||0)*ss(.2,1,u),br]);}}
    for(const d of q.sp){const u=t-d.late;if(u<=0||u>=d.life)continue;const a=(1-Math.exp(-u/.016))*(1-ss(.6,1,u/d.life));F.add([d.x,d.y-d.run*(1-Math.exp(-u*1.6)),d.r,a*1.05],[d.s,-1,1+d.run*6,0]);}}
  if(!F.n&&!sheets.length)return;soft=Math.max(5,soft/Math.max(sw,1e-3));
  const w=rr.W>>2,h=rr.H>>2,A=need('fld',w,h,'rgba16f'),B=need('see',w,h,'rgba16f'),C=need('sof',w,h,'rgba16f'),px=[1/w,1/h];
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);G.bind(A.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  for(const [a,b,wd] of sheets.slice(-3))full(prog('sheet',SHF),A.fb,{uAsp:asp,uS:new Float32Array([...a,...b]),uWd:wd});
  if(F.n){F.send();const P=G.use(prog('heap',FLF,FLV));G.uni(P,'uAsp',asp);F.draw();}
  gl.disable(gl.BLEND);const ex=Y.ex||1,mc=(K.MUD&&K.MUD.dry||[.36,.28,.20]).map(v=>v*.55),cw=Y.clear&&Y.clear.T===K.T?[mix(-.25,1.25,K.s5((K.T-Y.clear.a)/(Y.clear.b-Y.clear.a))),0,0,1]:[0,0,0,0];
  full(prog('see',SEE),B.fb,{uPx:px,uAsp:asp,uD:.30/Math.max(rr.fov||.9,.25)*.9,uMudC:mc,uTop:400,uWipe:cw},{uFld:A,uPyr:rr.pyr});
  const r=soft*rr.W/1920/4;full(prog('soft',SOF),C.fb,{uR:[r/w,r/h]},{uSrc:B});
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);full(prog('lay',LAY),rr.mbFB,{uPx:px},{uSrc:C});gl.disable(gl.BLEND);};
K.__wet=rr=>{wet(rr);};
return 'the glass is wet';
})()
