/* THE SKY. A real one, worked out beforehand by drive/sky/make.py (air, clouds, Milky Way) and hung round the whole world as a picture; the
   ground, the trucks, the mirrors and the far haze all take their light from it.   Needs parts/sky.patch.js (loaded by itself).

   await K.sky.load(['dusk','night'])   once, before the shots that use them (about 1 s and 90 MB each). K.sky.load() loads all that are there.
   look:{like:'sea', sky:'dusk', sunAz:1.2}   a look with a sky. sunAz: where its sun stands, as a yaw (0 east, + toward north, default PI/2: north).
        The whole picture is turned so that the sun stands there. With 'night' there is no sun: the Milky Way stands on the other side, at sunAz+PI.
        The sky brings its own sunDir sunCol ambUp ambDn skyZen skyHor fogCol fogAmb fogDen night key stars... ; what the look itself says still wins
        (what it took over with like: does not, unless that look had a sky too). skyGain: 1, the picture brighter or darker. sunSize: the disc's
        half width in radians (.0075; the true one is .0047), sunDisc: 1, the disc brighter or darker (0: none).  A look without sky: is as it always was.
   K.sky.mix('dusk','ember',t)   in a shot's each(): the light goes over from one to the other, t 0..1. Both turned to the look's sunAz, and the disc sinks or rises from one height to the other. Costs under .1 s a picture
        while t is between; at 0 and 1 nothing. Give the look sky:'dusk' as well.
   K.sky.info.dusk   the numbers of a sky (out/skies/dusk.json) */
(()=>{
const K=window.K,G=R.G,U=R.U,S=window.__sky||(window.__sky={tex:{},info:{},look:null,env:null}),V3=['sunCol','ambUp','ambDn','skyZen','skyHor','fogCol','fogAmb'];
K.sky={info:S.info,names:['dusk','ember','blue','night','dawn']};
const hang=(t,two=t,both=t)=>{K.skyTex=both;Object.assign(R.seenRanges,{uSkyTex:t,uSkyTwo:two});R.texs=null;};   /* both: one picture of the two, for things that can only look at one */
/* the picture goes up in strips, each with its smaller copies for soft mirrors; round the back it joins up */
K.sky.load=async names=>{const o=[];for(const n of names?[].concat(names):K.sky.names){if(S.tex[n]){o.push(n);continue;}let J;try{J=JSON.parse(new TextDecoder().decode(await K.file('out/skies/'+n+'.json')));}catch(e){if(names)throw Error('no sky called '+n+': run  python3 drive/sky/make.py '+n);continue;}
  const d=new Uint16Array(await K.file('out/skies/'+n+'.bin')),t=G.texture(J.w,J.h,'rgba16f',{mips:true}),a=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const was=gl.getParameter(gl.TEXTURE_BINDING_2D);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,J.w,J.h,gl.RGBA,gl.HALF_FLOAT,d);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.generateMipmap(gl.TEXTURE_2D);gl.bindTexture(gl.TEXTURE_2D,was);gl.activeTexture(a);S.tex[n]=t;S.info[n]=J;o.push(n);}
  return o.join(' ');};
K.sky.drop=n=>{if(S.tex[n]){G.del(S.tex[n]);delete S.tex[n];delete S.info[n];}};
/* what a sky says about light, as a look */
const says=n=>{const J=S.info[n];if(!J)throw Error("the sky '"+n+"' is not loaded: await K.sky.load(['"+n+"']) first");const o={base:J.night>.6?'night':'golden',sunSize:.0075,sunDisc:1,expoRange:[.02,60],lamps:true};for(const k of [...V3,'night','key','stars','fogDen','cloud','expoRange','grade','bloom','sunEl','trueEl','soft'])if(J[k]!==undefined)o[k]=J[k];return o;};
/* a look with everything it stands on: what it is like, then its sky, then what it says itself */
const full=b=>{if(typeof b==='string')b=K.LOOKS[b]||TOD[b]||{};const p=b.like?full(b.like):{};const o=Object.assign({},p,b.sky?says(b.sky):{},b);if(b.sky&&b.sunDir===undefined)delete o.sunDir;delete o.like;return o;};
const disc=o=>(S.info[o.sky].disc||[0,0,0]).map(v=>v*o.sunDisc);
const turnTo=az=>.5+az/(2*Math.PI);   /* the sun stands in the middle of the picture */
if(K.look.__sky)K.look=K.look.__sky;
{const l0=K.look;K.look=b=>{const o=full(b);S.cur=null;if(!o.sky){U.uSkyOn=0;U.uSunSoft=.003;l0(b);return;}
  const az=o.sunAz??Math.PI/2;if(!o.sunDir)o.sunDir=[az,o.sunEl];l0(o);S.cur={o,az};hang(S.tex[o.sky]);U.uSkyOn=1;U.uSkyGain=S.gain=o.skyGain??1;U.uSkyTurn=turnTo(az)%1;U.uSunSoft=o.soft??.003;U.uSunDisc=disc(o);U.uSkyMix=0;U.uDiscDir=o.sunDir[1]===o.sunEl?K.sunAt(az,o.trueEl):K.sunAt(...o.sunDir);};K.look.__sky=l0;}
Object.assign(U,{uSunSoft:U.uSunSoft??.003,uSunDisc:Array.isArray(U.uSunDisc)?U.uSunDisc:[0,0,0],uDiscDir:U.uDiscDir||[0,1,0],uSkyFlash:[0,0,0],uSkyMix:U.uSkyMix||0});
/* lightning also lights the picture: K.flash is read for every picture, after the shot's own each() */
{const r0=K.sky.r0=R.render.__sky||R.render;R.render=function(q){if(S.cur){const f=K.flash||0;U.uSkyGain=S.gain*(1+f*1.4);U.uSkyFlash=[.65*f,.74*f,.9*f];}return r0.call(this,q);};R.render.__sky=r0;}
/* two skies into one. The sky itself and the mirrors look at both; for glass and paint of other parts, which know one picture, a small one is mixed */
K.sky.mix=(a,b,t)=>{const c=S.cur;if(!c)return;t=K.cl(t);const A=says(a),B=says(b),o=c.o,own=k=>c.set&&k in c.set;const m=k=>A[k]===undefined?B[k]:B[k]===undefined?A[k]:K.mix(A[k],B[k],t);
  if(!c.set){const L=typeof K.shot.look==='string'?K.LOOKS[K.shot.look]:K.shot.look;c.set=L||{};}
  for(const k of [...V3,'night','key','stars','fogDen','cloud'])if(!own(k))SKY[k]=m(k);
  /* a sun that has set goes over into a broad lamp: how broad, and how high, go over with it */
  if(!own('sunDir'))SKY.sun=K.nrm(K.sunAt(c.az,m('sunEl')));U.uSunSoft=Math.exp(K.mix(Math.log(A.soft??.003),Math.log(B.soft??.003),t));{const p=S.info[a].disc,q=S.info[b].disc,f=p[0]?q[0]?1-t:1:0,g=q[0]?p[0]?t:1:0;U.uSunDisc=p.map((v,i)=>(v*f+q[i]*g)*o.sunDisc);U.uDiscDir=K.sunAt(c.az,m('trueEl'));}   /* the disc itself sinks or rises: going from dusk to ember it sets */
  U.uSkyMix=t<=0||t>=1?0:t;
  if(t<=0||t>=1){hang(S.tex[t<=0?a:b]);R.probeFilled=0;return;}
  const TA=S.tex[a],TB=S.tex[b];if(!S.mt){S.mt=G.texture(2048,512,'rgba16f',{mips:true});gl.bindTexture(gl.TEXTURE_2D,S.mt.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);S.mf=G.target([S.mt]);S.mp=G.program('two skies','out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}','in vec2 vT;out vec4 o;uniform sampler2D uA;uniform sampler2D uB;uniform float uK;void main(){o=mix(textureLod(uA,vT,2.),textureLod(uB,vT,2.),uK);}');G.finish(S.mp);}
  G.use(S.mp);G.bind(S.mf);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);G.uni(S.mp,'uK',t);G.tex(S.mp,{uA:TA,uB:TB});G.fullscreen();gl.depthMask(true);G.bind(null,[0,0,R.canvas.width,R.canvas.height]);gl.bindTexture(gl.TEXTURE_2D,S.mt.t);gl.generateMipmap(gl.TEXTURE_2D);hang(TA,TB,S.mt);R.probeFilled=0;};
return 'the sky is up';
})()
