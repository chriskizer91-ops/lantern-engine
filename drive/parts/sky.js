/* THE SKY. A real one, worked out beforehand by drive/sky/make.py (air, clouds, Milky Way) and hung round the whole world as a picture; the
   ground, the trucks, the mirrors and the far haze all take their light from it.   Needs parts/sky.patch.js (loaded by itself).

   The skies: dusk ember blue night dawn (the film PAN), and one tropical night in four lights: stars moon storm stormlit.
   await K.sky.load(['dusk','night'])   once, before the shots that use them (about 1 s and 89 MB each). K.sky.load() loads all that are there: nine are 800 MB, better name them.
        K.sky.load(['stars','moon'],{half:['dusk','ember','blue','dawn']})   those in half: at half the size, 22 MB instead of 89 (soft skies hardly show it; never the four nights)
        K.sky.drop('dusk') gives its room back.  K.sky.size() how many MB are taken
   A whole day at the place of the four nights: day-10 day-7 day-4.5 day-2 day0.7 day4 day12 day35 day78, named by the sun's height in degrees (first violet, purple, rose, sunrise, gold, day, noon). They are
        baked only when named (make.py). To run through them see hour(e) in films/saltpan.js: mix the two neighbours, then set the sun itself to the exact height.
   look:{like:'sea', sky:'dusk', sunAz:1.2}   a look with a sky. sunAz: where its sun stands, as a yaw (0 east, + toward north, default PI/2: north).
        The whole picture is turned so that the sun stands there. With 'night' there is no sun: the Milky Way stands on the other side, at sunAz+PI.
        The sky brings its own sunDir sunCol ambUp ambDn skyZen skyHor fogCol fogAmb fogDen night key stars... ; what the look itself says still wins
        (what it took over with like: does not, unless that look had a sky too). skyGain: 1, the picture brighter or darker. sunSize: the disc's
        half width in radians (.0075; the true one is .0047; the moon .0135), sunDisc: 1, the disc brighter or darker (0: none).  A look without sky: is as it always was.
   THE FOUR NIGHTS are one place: islands, clouds on the horizon and every star stand still while the light changes. sunAz is where the last rose glow stands. To aim instead at
        something else that is in the sky:   look:{sky:'moon', skyAt:{moon:1.2}}   the moon stands at yaw 1.2 (any one of: glow cone milky storm moon isles; instead of sunAz)
        K.sky.yaw('milky')   the yaw where that thing stands now;  K.sky.dir('cone',.03)  the direction to it as [x,y,z], at a height in radians, for a camera
        From the glow, in degrees to the right: cone -17 (the tall volcano, 3.2 high), milky 50 (the bright middle, 10 high, the band climbs to the right), storm 104 (12 high),
        moon -124 (13 high), isles -146 (low ones).
        The moon is a lamp (sunCol, hard shadows): moonKey:1 in the look makes it stronger or weaker, sky and stars as they are. 1 when it stands before the lens, 1.5 to 2 when it lights from the side or from behind.
        stars:1.5 (moon .95) how bright the stars are, key:.085 how bright the whole picture; both may stand in the look.
   K.sky.mix('dusk','ember',t)   in a shot's each(): the light goes over from one to the other, t 0..1. Both turned to the look's sunAz, and the disc sinks or rises from one height to the other. Costs under .1 s a picture
        while t is between; at 0 and 1 nothing. Give the look sky:'dusk' as well.
        lightning: K.sky.mix('storm','stormlit',K.sky.flash(T,at))   up in .05 s, down in .3 s, flickering once on its way; at: when, or a list [[when,strength],...]
   K.sky.lapse(['ember','blue','stars'],t)   night falls: t 0..1 over the whole way. Every stretch darkens at the same pace (as an eye sees it), and the stars come out one by one, the great ones
        first. Give the look sky:'ember'.  K.sky.lapse(list,t,{ease:[.12,.35], out:.42}): ease the soft start and the soft stop, as parts of the way (the long stop lets the blue turn to violet slowly), out: from which part of the way the first stars may show
   K.sky.info.dusk   the numbers of a sky (out/skies/dusk.json) */
(()=>{
const K=window.K,G=R.G,U=R.U,S=window.__sky||(window.__sky={tex:{},info:{},look:null,env:null}),V3=['sunCol','ambUp','ambDn','skyZen','skyHor','fogCol','fogAmb'];
K.sky={info:S.info,names:['dusk','ember','blue','night','dawn','stars','moon','storm','stormlit']};
const FS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
const hang=(t,two=t,both=t)=>{K.skyTex=both;Object.assign(R.seenRanges,{uSkyTex:t,uSkyTwo:two});R.texs=null;};   /* both: one picture of the two, for things that can only look at one */
/* a sky at half its size: the first of its own smaller copies becomes the whole */
const smaller=t=>{const o=G.texture(t.w>>1,t.h>>1,'rgba16f',{mips:true}),f=G.target([o]);if(!S.half){S.half=G.program('half a sky',FS,'in vec2 vT;out vec4 o;uniform sampler2D uA;void main(){o=textureLod(uA,vT,1.);}');G.finish(S.half);}
  G.use(S.half);G.bind(f);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);G.tex(S.half,{uA:t});G.fullscreen();gl.depthMask(true);G.bind(null,[0,0,R.canvas.width,R.canvas.height]);G.delTarget(f);
  gl.bindTexture(gl.TEXTURE_2D,o.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.generateMipmap(gl.TEXTURE_2D);R.texs=null;G.del(t);return o;};
K.sky.size=()=>Object.values(S.tex).reduce((a,t)=>a+t.w*t.h*8*4/3/1e6,0);
/* the picture goes up in strips, each with its smaller copies for soft mirrors; round the back it joins up */
K.sky.load=async(names,opt={})=>{const o=[];for(const n of names?[].concat(names):K.sky.names){if(S.tex[n]){o.push(n);continue;}let J;try{J=JSON.parse(new TextDecoder().decode(await K.file('out/skies/'+n+'.json')));}catch(e){if(names)throw Error('no sky called '+n+': run  python3 drive/sky/make.py '+n);continue;}
  const d=new Uint16Array(await K.file('out/skies/'+n+'.bin')),t=G.texture(J.w,J.h,'rgba16f',{mips:true}),a=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const was=gl.getParameter(gl.TEXTURE_BINDING_2D);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,J.w,J.h,gl.RGBA,gl.HALF_FLOAT,d);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.generateMipmap(gl.TEXTURE_2D);gl.bindTexture(gl.TEXTURE_2D,was);gl.activeTexture(a);S.tex[n]=(opt.half||[]).includes(n)?smaller(t):t;S.info[n]=J;o.push(n);}
  return o.join(' ');};
K.sky.drop=n=>{if(S.tex[n]){G.del(S.tex[n]);delete S.tex[n];delete S.info[n];}};
/* what a sky says about light, as a look */
const says=n=>{const J=S.info[n];if(!J)throw Error("the sky '"+n+"' is not loaded: await K.sky.load(['"+n+"']) first");const o={base:J.night>.6?'night':'golden',sunSize:.0075,sunDisc:1,expoRange:[.02,60],lamps:true};for(const k of [...V3,'night','key','stars','fogDen','cloud','expoRange','grade','bloom','sunEl','trueEl','soft','sunSize'])if(J[k]!==undefined)o[k]=J[k];return o;};
/* the four nights are one place: what stands where in it, as an angle to the right of the last glow */
const mark=k=>{for(const n in S.info){const m=S.info[n].marks;if(m){if(m[k]===undefined)throw Error('nothing in the sky is called '+k+'; there is: '+Object.keys(m).join(' '));return m[k]*Math.PI/180;}}throw Error('load one of the nights first (stars moon storm stormlit)');};
K.sky.yaw=k=>(S.cur?S.cur.az:Math.PI/2)-mark(k);
K.sky.dir=(k,el=0)=>K.sunAt(K.sky.yaw(k),el);
const lampYaw=(az,n)=>az-(S.info[n].lampAt||0);
/* a look with everything it stands on: what it is like, then its sky, then what it says itself */
const full=b=>{if(typeof b==='string')b=K.LOOKS[b]||TOD[b]||{};const p=b.like?full(b.like):{};const o=Object.assign({},p,b.sky?says(b.sky):{},b);if(b.sky&&b.sunDir===undefined)delete o.sunDir;delete o.like;if(o.skyAt&&b.skyAt){const k=Object.keys(o.skyAt)[0];o.sunAz=o.skyAt[k]+mark(k);}if(o.moonKey&&o.sky&&S.info[o.sky].lunar)o.sunCol=says(o.sky).sunCol.map(v=>v*o.moonKey);return o;};
const disc=o=>(S.info[o.sky].disc||[0,0,0]).map(v=>v*o.sunDisc);
const turnTo=az=>.5+az/(2*Math.PI);   /* the sun stands in the middle of the picture */
if(K.look.__sky)K.look=K.look.__sky;
{const l0=K.look;K.look=b=>{const o=full(b);S.cur=null;if(!o.sky){U.uSkyOn=0;U.uSunSoft=.003;l0(b);return;}
  const az=o.sunAz??Math.PI/2,la=lampYaw(az,o.sky),J=S.info[o.sky];if(!o.sunDir)o.sunDir=[la,o.sunEl];l0(o);S.cur={o,az};hang(S.tex[o.sky]);U.uSkyOn=1;U.uSkyGain=S.gain=o.skyGain??1;U.uSkyTurn=turnTo(az)%1;U.uSunSoft=o.soft??.003;U.uSunDisc=disc(o);U.uSkyMix=0;U.uDiscDir=o.sunDir[1]===o.sunEl?K.sunAt(la,o.trueEl):K.sunAt(...o.sunDir);U.uStarry=J.starry||0;U.uStarMin=0;U.uMoon=J.lunar||0;};K.look.__sky=l0;}
Object.assign(U,{uSunSoft:U.uSunSoft??.003,uSunDisc:Array.isArray(U.uSunDisc)?U.uSunDisc:[0,0,0],uDiscDir:U.uDiscDir||[0,1,0],uSkyFlash:[0,0,0],uSkyMix:U.uSkyMix||0,uStarry:U.uStarry||0,uStarMin:U.uStarMin||0,uMoon:U.uMoon||0});
/* lightning also lights the picture: K.flash is read for every picture, after the shot's own each() */
{const r0=K.sky.r0=R.render.__sky||R.render;R.render=function(q){if(S.cur){const f=K.flash||0;U.uSkyGain=S.gain*(1+f*1.4);U.uSkyFlash=[.65*f,.74*f,.9*f];}return r0.call(this,q);};R.render.__sky=r0;}
/* two skies into one. The sky itself and the mirrors look at both; for glass and paint of other parts, which know one picture, a small one is mixed */
K.sky.mix=(a,b,t)=>{const c=S.cur;if(!c)return;t=K.cl(t);const A=says(a),B=says(b),o=c.o,own=k=>c.set&&k in c.set;const m=k=>A[k]===undefined?B[k]:B[k]===undefined?A[k]:K.mix(A[k],B[k],t);
  if(!c.set){const L=typeof K.shot.look==='string'?K.LOOKS[K.shot.look]:K.shot.look;c.set=L||{};}
  for(const k of [...V3,'night','key','stars','fogDen','cloud'])if(!own(k))SKY[k]=m(k);
  /* a sun that has set goes over into a broad lamp: how broad, and how high, go over with it */
  const Ja=S.info[a],Jb=S.info[b],nw=Ja.starry||Jb.starry;
  if(nw){U.uStarry=K.mix(Ja.starry||0,Jb.starry||0,t);U.uStarMin=0;if(!own('expoRange'))SKY.expoRange=[0,1].map(i=>Math.exp(K.mix(Math.log(A.expoRange[i]),Math.log(B.expoRange[i]),t)));}
  /* two lamps in two places: the stronger one leads */
  if(!own('sunDir')){if(Ja.lampAt||Jb.lampAt){const w=v=>v[0]+v[1]+v[2],p=w(A.sunCol)*(1-t)+1e-6,q=w(B.sunCol)*t;SKY.sun=K.nrm(K.add(K.sunAt(lampYaw(c.az,a),A.sunEl).map(v=>v*p),K.sunAt(lampYaw(c.az,b),B.sunEl),q));}else SKY.sun=K.nrm(K.sunAt(c.az,m('sunEl')));}U.uSunSoft=Math.exp(K.mix(Math.log(A.soft??.003),Math.log(B.soft??.003),t));{const p=S.info[a].disc,q=S.info[b].disc,f=p[0]?q[0]?1-t:1:0,g=q[0]?p[0]?t:1:0;U.uSunDisc=p.map((v,i)=>(v*f+q[i]*g)*o.sunDisc);U.uDiscDir=K.sunAt(c.az,m('trueEl'));const L=q[0]?Jb:p[0]?Ja:null;if(L&&(Ja.lampAt||Jb.lampAt)&&!(Ja.lunar&&Jb.lunar)&&(Ja.lunar||Jb.lunar)){const M=Ja.lunar?Ja:Jb;U.uDiscDir=K.sunAt(lampYaw(c.az,M.name),M.trueEl);}if(L){U.uMoon=L.lunar||0;if(!own('sunSize'))SKY.sunSize=L.sunSize||.0075;}}   /* the disc itself sinks or rises: going from dusk to ember it sets */
  U.uSkyMix=t<=0||t>=1?0:t;
  if(t<=0||t>=1){hang(S.tex[t<=0?a:b]);R.probeFilled=0;return;}
  const TA=S.tex[a],TB=S.tex[b];if(!S.mt){S.mt=G.texture(2048,512,'rgba16f',{mips:true});gl.bindTexture(gl.TEXTURE_2D,S.mt.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);S.mf=G.target([S.mt]);S.mp=G.program('two skies',FS,'in vec2 vT;out vec4 o;uniform sampler2D uA;uniform sampler2D uB;uniform float uK;void main(){o=mix(textureLod(uA,vT,2.),textureLod(uB,vT,2.),uK);}');G.finish(S.mp);}
  G.use(S.mp);G.bind(S.mf);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);G.uni(S.mp,'uK',t);G.tex(S.mp,{uA:TA,uB:TB});G.fullscreen();gl.depthMask(true);G.bind(null,[0,0,R.canvas.width,R.canvas.height]);gl.bindTexture(gl.TEXTURE_2D,S.mt.t);gl.generateMipmap(gl.TEXTURE_2D);hang(TA,TB,S.mt);R.probeFilled=0;};
/* lightning in the far cloud: up in a twentieth of a second, down in a third, with one flicker on the way (never more than that: see the rule about flashes) */
K.sky.flash=(T,at)=>{let v=0;for(const [a,k] of Array.isArray(at)?at:[[at,1]]){const d=T-a;if(d<-.05||d>.9)continue;v=Math.max(v,(k??1)*(d<0?K.ss(-.05,0,d):Math.exp(-d*8.5)*(1-.45*Math.exp(-Math.pow((d-.075)/.022,2)))*(1-K.ss(.5,.9,d))));}return K.cl(v);};
/* night falls. Every stretch goes from one brightness to the next at the same pace as an eye counts it (by halves, not by steps), so nothing jerks where two meet */
K.sky.lapse=(list,t,opt={})=>{const c=S.cur;if(!c)return;t=K.cl(t);const [e,z]=[].concat(opt.ease??[.12,.35]).concat(.12).slice(0,2),q=t<=0?0:t>=1?1:(x=>x<e?x*x/(2*e):x>1-z?1-e/2-z/2-(1-x)*(1-x)/(2*z):x-e/2)(t)/(1-e/2-z/2),L=list.map(n=>Math.log(S.info[n].level)),W=L.slice(1).map((l,i)=>Math.abs(l-L[i])+.6),sum=W.reduce((a,b)=>a+b);
  let i=0,x=q*sum;while(i<W.length-1&&x>W[i]){x-=W[i];i++;}const u=K.cl(x/W[i]),a=list[i],b=list[i+1],A=Math.exp(L[i]),B=Math.exp(L[i+1]),l=Math.exp(K.mix(L[i],L[i+1],u)),w=Math.abs(A-B)<1e-6?u:(A-l)/(A-B);
  K.sky.mix(a,b,w);const last=S.info[list[list.length-1]];if(!last.starry)return;
  /* the stars: those of the last sky from the start, but only as faint as the sky lets them */
  const own=k=>c.set&&k in c.set,out=opt.out??.42,g=K.cl((q-out)/(1-out));U.uStarry=1;if(!own('stars'))SKY.stars=q<=out?0:(last.stars??1);U.uStarMin=q>=1?0:Math.max(2.6*Math.pow(.0012,Math.pow(g,.85))-.0031,0)*K.ss(1,.97,q);};
return 'the sky is up';
})()
