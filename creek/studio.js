// Opens "What the Water Brings" without a screen, with the film's own painter in place of the pixel one, and keeps it open.
// const {open}=require('./studio'); const g=await open({W,H,ss}); await g.ev('js inside the game')
// The game is never changed: a patched copy goes to the temp folder.
const fs=require('fs'),path=require('path'),os=require('os'),crypto=require('crypto');const {chromium}=require('playwright');
const HERE=__dirname;
exports.findGame=()=>{for(const d of [process.env.WATER_BRINGS,path.join(HERE,'../../what-the-water-brings')].filter(Boolean)){const f=path.join(d,'index.html');if(fs.existsSync(f))return f;}
  throw Error('The game is missing. Put the what-the-water-brings repository beside this one, or set WATER_BRINGS to its folder.');};
exports.patched=()=>{const f=exports.findGame();let s=fs.readFileSync(f,'utf8');const P=fs.readFileSync(path.join(HERE,'painter.js'),'utf8');
  const h=crypto.createHash('md5').update(s).update(P).update(fs.readFileSync(__filename)).digest('hex').slice(0,10),o=path.join(os.tmpdir(),'creek-set-'+h+'.html');if(fs.existsSync(o))return o;
  const r=(a,b)=>{if(s.split(a).length!==2)throw Error('This version of the game is different inside. Looked for: '+a.slice(0,70));s=s.replace(a,()=>b);};
  r("  window.WWB = {\n","  window.__ev = function (s) { return eval(s); };\n  window.WWB = {\n");                       // a way inside
  r("var px = PKPixel3D.create(renderer,","var px = FILM.painter(renderer,");                                      // our painter
  r("  T.rampMat = rampMat;","  rampMat = T.rampMat = FILM.ramp(rampMat, T);");                                    // richer paints
  r("leafy: LEAFY[key] || 0,","leafy: LEAFY[key] || 0, kind: key,");
  r("var nb = Dd > 3 ? 3 : Dd > 1 ? 2 : 0;","FILM.leaves(B, key, r, x, y, z, sy || 0.8); var nb = Dd > 3 ? 3 : Dd > 1 ? 2 : 0;");   // real leaves
  r("b.z + Math.sin(a2) * rr, BR() * 3, BR() * 3, BR() * 3, 1, 0.75, 1)); }","b.z + Math.sin(a2) * rr, BR() * 3, BR() * 3, BR() * 3, 1, 0.75, 1)); FILM.leaves(B, b.key, r2, b.x + Math.cos(a2) * rr, h + r2 * 0.55, b.z + Math.sin(a2) * rr, 0.75, 1); }");
  r("sides, Math.min(Dd, 4)), x, h + th0 + (0.55 + f * 1.5) * sz, z, 0, TR() * 3, 0)); }","sides, Math.min(Dd, 4)), x, h + th0 + (0.55 + f * 1.5) * sz, z, 0, TR() * 3, 0)); FILM.needles(B, x, h + th0 + (0.55 + f * 1.5) * sz, z, (0.95 - f * 0.5) * sz, (1.3 - f * 0.3) * sz); }");
  r("W.cave = CAVE;","W.cave = CAVE; W.probe = probe; W.terrain = terrain; W.typeAt = typeAt; W.CHN = CH; W.TYPES = TYPES; W.setNear = function (a, b) { RN = a; RDROP = b; };");
  const i=s.indexOf('<script>');s=s.slice(0,i)+'<script>\n'+P+'\n</script>\n'+s.slice(i);
  const n=o+'.'+process.pid;fs.writeFileSync(n,s);fs.renameSync(n,o);return o;};
// a film is a folder of parts, played in the order of their names (or only the parts named: 'breath/2_day')
exports.film=n=>{const d=path.join(HERE,'films',n);if(fs.existsSync(d+'.js'))return '(function(){'+fs.readFileSync(d+'.js','utf8')+'\n})();1';return 'K.SHOTS.length=0;1;'+fs.readdirSync(d).filter(f=>f.endsWith('.js')).sort().map(f=>'(function(){'+fs.readFileSync(path.join(d,f),'utf8')+'\n})();').join('\n')+'1';};
exports.open=async({W=1920,H=1080,ss=1.5,log=()=>{},threads}={})=>{
  const mesa=['/usr/lib/x86_64-linux-gnu/libEGL_mesa.so.0','/usr/lib64/libEGL_mesa.so.0'].some(f=>fs.existsSync(f))&&!process.env.NO_MESA;
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{},threads?{LP_NUM_THREADS:String(threads)}:{});
  const b=await chromium.launch({env,args:[...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog']});
  const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(600000);
  p.on('pageerror',e=>log('page error: '+String(e).slice(0,900)));p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/AudioContext|ReadPixels|ERR_FAILED/.test(m.text()))log('console: '+m.text().split('1: #version')[0].slice(0,700));});
  await p.route('**/*',r=>r.request().url().startsWith('file:')?r.continue():r.abort());
  await p.addInitScript(ss=>{window.FILM_SS=ss;},ss);
  const ev=(s,a)=>p.evaluate(([s,a])=>{window.__a=a;return window.__ev(s);},[s,a]);
  await p.goto('file://'+exports.patched()+'?fresh&q=high&shots&paused&nowatchdog',{waitUntil:'commit'});
  await p.waitForFunction('window.WWB&&WWB.ready');
  await p.addStyleTag({content:'body>*:not(#view){display:none!important}#view{display:block!important}'});
  await ev(fs.readFileSync(path.join(HERE,'kit.js'),'utf8'));
  return {page:p,ev,close:()=>b.close(),gpu:await p.evaluate('WWB.gpu.name')};};
