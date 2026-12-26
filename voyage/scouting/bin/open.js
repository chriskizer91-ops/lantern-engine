// const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js'); const {b,p}=await open({W,H,init}); await p.goto('file://...')
const {chromium}=require('playwright');
exports.open=async({W=1280,H=544,init,dpr=1}={})=>{
  const env=Object.assign({},process.env,{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'});
  const b=await chromium.launch({env,args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--disable-gpu-watchdog','--allow-file-access-from-files']});
  const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:dpr}),p=await c.newPage();p.setDefaultTimeout(600000);
  p.errs=[];p.on('pageerror',e=>p.errs.push(String(e).slice(0,300)));p.on('console',m=>{if(m.type()==='error')p.errs.push('console: '+m.text().slice(0,300));});
  if(init)await p.addInitScript(init);return {b,p};};
