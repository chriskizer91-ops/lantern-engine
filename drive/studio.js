// Opens the driving game without a screen, loads the film kit into it, and keeps it open.
// const {open}=require('./studio');  const g=await open({W,H,quality});  await g.ev('js in the game')
const fs=require('fs'),path=require('path'),os=require('os');const {chromium}=require('playwright');
const HERE=__dirname;
exports.findGame=()=>{const c=[process.env.HOLLOW_CREEK,path.join(HERE,'../../Hollow-Creek-'),path.join(HERE,'../../Hollow-Creek'),path.join(HERE,'../../hollow-creek-')].filter(Boolean);
  for(const d of c){const g=path.join(d,'game');if(fs.existsSync(g)){const f=fs.readdirSync(g).filter(n=>n.endsWith('.html')).sort((a,b)=>parseInt(a.match(/(\d+)\.html/)?.[1]||0)-parseInt(b.match(/(\d+)\.html/)?.[1]||0)).pop();if(f)return path.join(g,f);}}
  throw Error('The driving game is missing. Put the Hollow-Creek- repository beside this one, or set HOLLOW_CREEK to its folder.');};
/* parts/*.js are things a film can use (a sky, models, a lens); parts/*.patch.js change the game's own shaders for them: module.exports=r=>{r('old text','new text');}
   DRIVE_PARTS=sky,pan opens a set with only those (none: DRIVE_PARTS=-) */
exports.parts=end=>{const d=path.join(HERE,'parts'),w=process.env.DRIVE_PARTS;return (fs.existsSync(d)?fs.readdirSync(d):[]).filter(n=>n.endsWith(end)&&(end!=='.js'||!n.endsWith('.patch.js'))&&(!w||w.split(',').includes(n.split('.')[0]))).sort().map(n=>path.join(d,n));};
/* the same two doors the game's own build puts in its test version: our camera, and a way to reach inside */
exports.patched=()=>{const f=exports.findGame(),o=path.join(os.tmpdir(),'drive-set-'+fs.statSync(f).size+'-'+require('crypto').createHash('md5').update([__filename,...exports.parts('.patch.js')].map(q=>fs.readFileSync(q)).join()).digest('hex').slice(0,8)+'.html');if(fs.existsSync(o))return o;let s=fs.readFileSync(f,'utf8');
  const r=(a,b)=>{if(s.split(a).length!==2)throw Error('This version of the game is different inside; the film kit needs version 11. Looked for: '+a.slice(0,60));s=s.replace(a,()=>b);};
  r("  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));","  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));if(window.__cam){const q=window.__cam;cw=Object.assign({},cw,{eye:q.eye.slice(),fwd:q.fwd.slice(),up:q.up||[0,1,0]},q.fov?{fov:q.fov}:{});}");
  r("  /* the traffic (60_traffic) for the tools */","  window.__ev=s=>eval(s);\n  /* the traffic (60_traffic) for the tools */");
  /* the full moon's seas, laid across its face (the game lays them flat along the ground, so a moon in the north came out striped), and a brighter moon */
  r("float maria=fbm(q.xz*2.+12.);","vec3 mx=normalize(cross(vec3(0.,1.,0.),uSunDir));vec2 mq=vec2(dot(q,mx),dot(q,cross(uSunDir,mx)));float maria=fbm(mq*1.55+vec2(12.3,7.1))*.8+fbm(mq*5.+3.)*.2;disc*=1.-.35*dot(mq,mq);");
  r("c+=uSunCol*disc*mix(40.,1.2,lunar)","c+=uSunCol*disc*mix(40.,3.,lunar)");
  /* lamps in the shape of a ring (type 3): dir is the way it faces, cosO its radius; the light comes from the nearest place on the ring, and falls off like a tube's */
  r("  vec3 Lv=Lc-s.P;float d2=dot(Lv,Lv);if(d2>r*r)return vec3(0);","  if(type==3){vec3 q=s.P-Lc,h=q-C.xyz*dot(q,C.xyz);float hl=length(h);vec3 e=hl>1e-3?h/hl:normalize(cross(C.xyz,vec3(.31,.1,.95)));vec3 v=Lc+e*C.w-s.P,v2=Lc-e*C.w-s.P;float a=length(v),b=length(v2);if(a>r)return vec3(0);float w=saturate(1.-pow(a/r,4.));vec3 c=brdfL(s,v/a,col*w*w/(a*(1.+.6*a/max(C.w,.1))+.12),.04);if(b<r){float u=saturate(1.-pow(b/r,4.));c+=.5*brdfL(s,v2/b,col*u*u/(b*(1.+.6*b/max(C.w,.1))+.12),.04);}return c;}\n  vec3 Lv=Lc-s.P;float d2=dot(Lv,Lv);if(d2>r*r)return vec3(0);");
  r("for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 Lv=A.xyz-X;float d2=dot(Lv,Lv);","for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 Lv=A.xyz-X;if(int(B.w+.5)==3){vec3 h=-Lv+C.xyz*dot(Lv,C.xyz);Lv+=h/max(length(h),1e-3)*C.w;B*=.5;}float d2=dot(Lv,Lv);");
  /* reflections in finer steps than a game can afford: without this a mirrored truck is made of dots */
  r("for(int i=0;i<56;i++){if(i>=uSteps)break;","for(int i=0;i<150;i++){if(i>=uSteps)break;");
  r("dt=max(.2,t*(flat_?(uSteps>40?.13:.24):uSteps>40?.105:.16));","dt=max(.2,t*(uSteps>100?.045:flat_?(uSteps>40?.13:.24):uSteps>40?.105:.16));");
  for(const f of exports.parts('.patch.js'))require(f)(r,s=>s);
  const n=o+'.'+process.pid;fs.writeFileSync(n,s);fs.renameSync(n,o);return o;};
exports.open=async({W=1920,H=864,quality='high',log=()=>{}}={})=>{
  /* Mesa's software renderer is about five times faster than Chrome's own; without it, Chrome's */
  const mesa=['/usr/lib/x86_64-linux-gnu/','/usr/lib64/'].some(d=>fs.existsSync(d+'libEGL_mesa.so.0')&&fs.existsSync(d+'libEGL.so.1'))&&!process.env.NO_MESA;
  if(!mesa)log('slow renderer: apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri makes this five times faster');
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{});
  const b=await chromium.launch({env,args:[...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog']});
  const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(600000);
  p.on('pageerror',e=>log('page error: '+String(e).slice(0,500)));p.on('console',m=>{if(m.type()==='error')log('console: '+m.text().slice(0,400));});
  const ev=(s,a)=>p.evaluate(([s,a])=>{window.__a=a;return window.__ev(s);},[s,a]),wait=ms=>new Promise(r=>setTimeout(r,ms));
  const until=async(what,f,n=240)=>{for(let i=0;i<n;i++){try{if(await f())return;}catch(e){}await wait(500);}throw Error('waited too long for '+what);};
  /* K.file('out/skies/dusk.bin') inside the game: any file of this folder, as an ArrayBuffer */
  await p.route('https://lantern.files/**',q=>{const f=path.normalize(path.join(HERE,'..',decodeURIComponent(new URL(q.request().url()).pathname)));if(!f.startsWith(path.join(HERE,'..'))||!fs.existsSync(f))return q.fulfill({status:404,headers:{'access-control-allow-origin':'*'},body:''});return q.fulfill({status:200,headers:{'access-control-allow-origin':'*'},contentType:'application/octet-stream',body:fs.readFileSync(f)});});
  await p.goto('file://'+exports.patched()+'?quality='+quality,{waitUntil:'commit'});
  await until('the game',()=>p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2));
  await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
  await ev("mltSand();GAME.car.build.key!=='crawler'&&mlSuvKind(GAME.car)!=='crawler'&&mlSuvSet('crawler');1");
  await until('the ground',()=>p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}));
  await until('the truck',()=>ev('!!hcLow(GAME.car.bi)&&!!hcLow(GAME.car.bi).far'));
  for(const f of [path.join(HERE,'kit.js'),path.join(HERE,'models.js'),...exports.parts('.js')])await ev(fs.readFileSync(f,'utf8'));
  return {page:p,ev,close:()=>b.close(),software:mesa?'mesa':'chrome'};};
