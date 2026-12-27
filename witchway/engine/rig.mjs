// Io walks, kneels and turns exactly as she does in the game: this opens the game's own code in Chrome, walks her along a path and writes down every bone
//   node rig.mjs page.html job.json out_folder
import {createRequire} from 'module';import fs from 'fs';const require=createRequire(import.meta.url);let pw;try{pw=require('playwright')}catch{pw=require((await import('child_process')).execSync('npm root -g').toString().trim()+'/playwright')}
const [,,page,jobf,out]=process.argv,job=JSON.parse(fs.readFileSync(jobf));const b=await pw.chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage();p.on('pageerror',e=>console.log('ERROR',e.message.slice(0,500)));await p.goto('file://'+page);await p.waitForFunction(()=>window.X,null,{timeout:90000});
if(job.list){console.log(await p.evaluate(()=>JSON.stringify({moves:X.In.map(m=>({n:m.n,len:m.len,gait:m.gait,roam:m.roam,props:m.props,hat:!!m.hat,k:Object.keys(m)})),zn:Object.keys(X.zn),V:[0,.5,1].map(X.zn.V),T:[0,.5,1].map(X.zn.T),C:Object.keys(X.C),bones:X.ut.bones.map(b=>b.n)})));await b.close();process.exit()}
for(const t of job.takes){const r=await p.evaluate(({t,g})=>{const X=window.X,C=X.C,B=X.Bt,sub=4,dt=1/t.fps/sub;
  // the ground under her feet
  const G=Float32Array.from(g.h),gn=g.n,at=(x,z)=>{let u=Math.min(Math.max((x+20)/.2,0),gn-1.001),v=Math.min(Math.max((z+20)/.2,0),gn-1.001),i=u|0,j=v|0;u-=i;v-=j;return (G[j*gn+i]*(1-u)+G[j*gn+i+1]*u)*(1-v)+(G[(j+1)*gn+i]*(1-u)+G[(j+1)*gn+i+1]*u)*v+(t.lift||0)};
  const ease=x=>{x=Math.min(Math.max(x,0),1);return x*x*(3-2*x)},P=t.path,cr=(a,b,c,d,x)=>.5*((2*b)+(-a+c)*x+(2*a-5*b+4*c-d)*x*x+(-a+3*b-3*c+d)*x*x*x);
  const pos=s=>{let i=0;while(i<P.length-2&&s>P[i+1][0])i++;const a=P[Math.max(i-1,0)],b=P[i],c=P[i+1]||P[i],d=P[Math.min(i+2,P.length-1)],x=c[0]>b[0]?Math.min(Math.max((s-b[0])/(c[0]-b[0]),0),1):0;return[cr(a[1],b[1],c[1],d[1],x),cr(a[2],b[2],c[2],d[2],x)]};
  const val=(K,s)=>{if(!K||!K.length)return null;if(s<=K[0][0])return K[0][1];for(let i=0;i<K.length-1;i++)if(s<K[i+1][0])return K[i][1]+(K[i+1][1]-K[i][1])*ease((s-K[i][0])/(K[i+1][0]-K[i][0]));return K[K.length-1][1]};
  const set=n=>{const i=X.In.findIndex(m=>m.n===n);if(i<0)throw Error('no move '+n);X.Hf(i);C.idle=0};
  X.In.forEach(m=>{if(m.gait!==undefined&&!m.over&&!m.len)m.len=1e4});C.still=0;C.hide=0;C.idle=0;C.phase=t.phase||0;C.look=C.nod=C.lookTo=C.nodTo=0;C.lookT=1e6;C.blink=1e6;C.bt=0;C.speed=0;C.first=true;C.ground=at;
  const pre=t.pre===undefined?2.5:t.pre;let ev=[...(t.moves||[])].sort((a,b)=>a[0]-b[0]),bl=t.blinks||[],F=[],E=[];set(ev.length&&ev[0][0]<=-pre+.01?ev.shift()[1]:(t.rest||'Roam'));B.b=9;let yaw=null,now=0;const n=Math.round((t.to-t.from)*t.fps),start=t.from-pre,N=Math.round((t.to-start)*t.fps);
  for(let f=0;f<=N;f++){for(let k=0;k<(f?sub:1);k++){const s=start+(f-1)/t.fps+(k+1)*dt,a=pos(s-.02),b=pos(s+.02),q=pos(s),v=Math.hypot(b[0]-a[0],b[1]-a[1])/.04;while(ev.length&&ev[0][0]<=s){const e=ev.shift();set(e[1])}
    C.speed=v<.03?0:v;let y=val(t.yaw,s);if(y===null&&v>.05)y=Math.atan2(b[0]-a[0],b[1]-a[1]);if(y!==null){if(yaw===null)yaw=y;let d=y-yaw;if(!t.yaw)d=Math.atan2(Math.sin(d),Math.cos(d));yaw+=t.yaw?d:d*(1-Math.exp(-dt*9))}C.yaw=yaw||0;C.pos.set(q[0],at(q[0],q[1]),q[1]);
    const lk=val(t.look,s),nd=val(t.nod,s);if(lk!==null)C.lookTo=lk;if(nd!==null)C.nodTo=nd;C.lookT=1e6;C.blink=1e6;const p0=C.phase;X.Rg(now,dt);if(t.step)C.phase=p0+(C.phase-p0)*val(t.step,s);C.first=false;now+=dt}   // step: how fast her feet go. 0: she stands, everything else lives on
   const s=start+f/t.fps;if(f>=N-n&&E.length<n){F.push(...X.Jn);const m=Object.entries(X.gn).length;let sh=0;for(const q of bl)if(s>=q&&s<q+.16)sh=1;const L=X.gn.haL,R=X.gn.haR,H=X.gn.head;E.push([C.pos.x,C.pos.y,C.pos.z,C.yaw,C.fx||0,C.fxm||0,sh,X.At[L].x,X.At[L].y,X.At[L].z,X.At[R].x,X.At[R].y,X.At[R].z,X.At[H].x,X.At[H].y,X.At[H].z,C.noKnife?1:0,C.props?1:0,X.Rt?0:0])}}
  const u=new Uint8Array(Float32Array.from(F).buffer);let q='';for(let k=0;k<u.length;k+=8192)q+=String.fromCharCode.apply(null,u.subarray(k,k+8192));return{b:btoa(q),E,n:F.length/948}},{t,g:job.ground});
 fs.writeFileSync(`${out}/${t.name}.bin`,Buffer.from(r.b,'base64'));fs.writeFileSync(`${out}/${t.name}.json`,JSON.stringify(r.E));console.log(t.name,r.n,'pictures')}
await b.close();
