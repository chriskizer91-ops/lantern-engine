// Opens the driving game without a screen, loads the film kit into it, and keeps it open.
// const {open}=require('./studio');  const g=await open({W,H,quality});  await g.ev('js in the game')
const fs=require('fs'),path=require('path'),os=require('os');const {chromium}=require('playwright');
const HERE=__dirname;
exports.findGame=()=>{const c=[process.env.HOLLOW_CREEK,path.join(HERE,'../../Hollow-Creek-'),path.join(HERE,'../../Hollow-Creek'),path.join(HERE,'../../hollow-creek-')].filter(Boolean);
  for(const d of c){const g=path.join(d,'game');if(fs.existsSync(g)){const f=fs.readdirSync(g).filter(n=>n.endsWith('.html')).sort((a,b)=>parseInt(a.match(/(\d+)\.html/)?.[1]||0)-parseInt(b.match(/(\d+)\.html/)?.[1]||0)).pop();if(f)return path.join(g,f);}}
  throw Error('The driving game is missing. Put the Hollow-Creek- repository beside this one, or set HOLLOW_CREEK to its folder.');};
/* the same two doors the game's own build puts in its test version: our camera, and a way to reach inside */
exports.patched=()=>{const f=exports.findGame(),o=path.join(os.tmpdir(),'drive-set-'+fs.statSync(f).size+'-'+require('crypto').createHash('md5').update(fs.readFileSync(__filename)).update(fs.readFileSync(path.join(HERE,'patches.json'))).digest('hex').slice(0,8)+'.html');if(fs.existsSync(o))return o;let s=fs.readFileSync(f,'utf8');
  const r=(a,b)=>{if(s.split(a).length!==2)throw Error('This version of the game is different inside; the film kit needs version 11. Looked for: '+a.slice(0,60));s=s.replace(a,()=>b);};
  r("  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));","  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));if(window.__cam){const q=window.__cam;cw=Object.assign({},cw,{eye:q.eye.slice(),fwd:q.fwd.slice(),up:q.up||[0,1,0]},q.fov?{fov:q.fov}:{});}");
  r("  /* the traffic (60_traffic) for the tools */","  window.__ev=s=>eval(s);\n  /* the traffic (60_traffic) for the tools */");
  /* the full moon's seas, laid across its face (the game lays them flat along the ground, so a moon in the north came out striped), and a brighter moon */
  r("float maria=fbm(q.xz*2.+12.);","vec3 mx=normalize(cross(vec3(0.,1.,0.),uSunDir));vec2 mq=vec2(dot(q,mx),dot(q,cross(uSunDir,mx)));float maria=fbm(mq*1.55+vec2(12.3,7.1))*.8+fbm(mq*5.+3.)*.2;disc*=1.-.35*dot(mq,mq);");
  r("c+=uSunCol*disc*mix(40.,1.2,lunar)","c+=uSunCol*disc*mix(40.,3.,lunar)");
  /* no stars in front of the moon */
  r("*smoothstep(.05,.36,d.y)*uStars;","*smoothstep(.05,.36,d.y)*uStars*smoothstep(uSunSize*1.34,uSunSize*1.36,length(d-uSunDir));");
  /* a mirrored bank goes on to the left and right edge of the picture; the game lets it fade there, which looks like glass laid too short */
  r("vec2 e=smoothstep(0.0,.08,puv)*smoothstep(1.0,.92,puv);","vec2 e=smoothstep(vec2(0.),vec2(.002,.08),puv)*smoothstep(vec2(1.),vec2(.998,.92),puv);");
  /* reflections in finer steps than a game can afford: without this a mirrored truck is made of dots */
  r("for(int i=0;i<56;i++){if(i>=uSteps)break;","for(int i=0;i<150;i++){if(i>=uSteps)break;");
  r("dt=max(.2,t*(flat_?(uSteps>40?.13:.24):uSteps>40?.105:.16));","dt=max(.2,t*(uSteps>100?.045:flat_?(uSteps>40?.13:.24):uSteps>40?.105:.16));");
  /* the slow camera (slow.js): its own shake for clean edges, a sharper sum of the four dots around each dot, and a stop before the glow and the exposure where it collects the light */
  r("const j = JIT[this.frameN % (this.scale < .8 ? 32 : 8)];","const j = S.jit || JIT[this.frameN % (this.scale < .8 ? 32 : 8)];");
  r("float w=exp(-2.29*dot(dd,dd));","float w=exp(-(2.29+uSharp)*dot(dd,dd));");
  r("      po.taaU.uJit = this.jit;","      po.taaU.uJit = S.jitR || this.jit;po.taaU.uSharp = S.jit ? 2.2 : 0;");
  r("      const Pb = G.use(this.P.bdown);","      if (S.collect && S.collect(S)) {this.prevVP = this.VPnj;this.frameN++;return;}\n      const Pb = G.use(this.P.bdown);");
  /* and grain that fills every dot evenly over the moments of one picture (dark glass, leaves, fog, reflections) */
  const G0='float ign(vec2 px,int fr){px+=5.588238*float(fr&63);return fract(52.9829189*fract(.06711056*px.x+.00583715*px.y));}';if(s.split(G0).length!==3)throw Error('the grain has moved');
  s=s.split(G0).join('float ign(vec2 px,int fr){float k=0.;if(fr>65535){k=float(fr&65535)*.61803399;fr=fr>>16;}px+=5.588238*float(fr&63);return fract(52.9829189*fract(.06711056*px.x+.00583715*px.y)+k);}');
  /* the evening sky, rings on water, calm water: all asleep until a film asks for them */
  for(const p of JSON.parse(fs.readFileSync(path.join(HERE,'patches.json'),'utf8')))r(p.old,p.new);
  const n=o+'.'+process.pid;fs.writeFileSync(n,s);fs.renameSync(n,o);return o;};
exports.open=async({W=1920,H=864,quality='high',log=()=>{}}={})=>{
  /* Mesa's software renderer is about five times faster than Chrome's own; without it, Chrome's */
  const mesa=['/usr/lib/x86_64-linux-gnu/libEGL_mesa.so.0','/usr/lib64/libEGL_mesa.so.0'].some(f=>fs.existsSync(f))&&!process.env.NO_MESA;
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{});
  const b=await chromium.launch({env,args:[...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog']});
  const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(600000);
  p.on('pageerror',e=>log('page error: '+String(e).slice(0,500)));p.on('console',m=>{if(m.type()==='error')log('console: '+m.text().slice(0,400));});
  const ev=(s,a)=>p.evaluate(([s,a])=>{window.__a=a;return window.__ev(s);},[s,a]),wait=ms=>new Promise(r=>setTimeout(r,ms));
  const until=async(what,f,n=240)=>{for(let i=0;i<n;i++){try{if(await f())return;}catch(e){}await wait(500);}throw Error('waited too long for '+what);};
  await p.goto('file://'+exports.patched()+'?quality='+quality,{waitUntil:'commit'});
  await until('the game',()=>p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2));
  await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
  await ev("mltSand();GAME.car.build.key!=='crawler'&&mlSuvKind(GAME.car)!=='crawler'&&mlSuvSet('crawler');1");
  await until('the ground',()=>p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}));
  await until('the truck',()=>ev('!!hcLow(GAME.car.bi)&&!!hcLow(GAME.car.bi).far'));
  for(const f of ['kit.js','slow.js','speed.js','nature.js','rings.js','looks.js','plucks.js'])await ev(fs.readFileSync(path.join(HERE,f),'utf8'));
  return {page:p,ev,close:()=>b.close(),software:mesa?'mesa':'chrome'};};
