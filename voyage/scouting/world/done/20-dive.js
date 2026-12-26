const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:640,H:272,film:{treeMul:1},code:look(look.moods.goldclouds).code});const f=S.f;
await f.p.evaluate(req('ship.js'));
// a dive of 8 s from 4200 m through the clouds to 95 m above the wood: 240 pictures, every second one stepped
const r=await f.p.evaluate(()=>{const F=FILM,A=AETHER,out=[];const g=A.groundY(14480,10020);
 const P=u=>{const e=u*u*(3-2*u),x=16500+(14480-16500)*e,z=16500+(10020-16500)*e,h=Math.exp(Math.log(4000)+(Math.log(95)-Math.log(4000))*e);return {x,z,y:g+h,look:[14180+ (1-e)*200,g*(1-0)+0*h+ (300-g)*e, 9300],fov:40}};
 F.settle(F.seat(P(0)),5,60);const px=()=>{const u=F.url(.95);return u};
 for(let i=1;i<=120;i++){const t0=F.real?F.real():0;const q=F.seat(P(i/120));F.step(q,5+i/15,1/15);out.push([A.pending,Math.round(q.y)]);}
 return out});
const p=r.map(x=>+x[0]);log('pending frames',p.filter(x=>x).length,'max',Math.max(...p),JSON.stringify(p));
log('heights',JSON.stringify(r.filter((x,i)=>i%15==14).map(x=>x[1])));
for(const u of [.45,.6,.75,.9]){const a=await f.p.evaluate(u=>{const F=FILM,A=AETHER;const g=A.groundY(14480,10020);
 const P=u=>{const e=u*u*(3-2*u),x=16500+(14480-16500)*e,z=16500+(10020-16500)*e,h=Math.exp(Math.log(4000)+(Math.log(95)-Math.log(4000))*e);return {x,z,y:g+h,look:[14180+ (1-e)*200,g+(300-g)*e, 9300],fov:40}};
 // arrive by flying the last 30 pictures of the dive, one step each
 F.settle(F.seat(P(u-30/240)),5,60);for(let i=1;i<=30;i++)F.step(F.seat(P(u-30/240+i/240)),5+i/30,1/30);
 const q=F.seat(P(u));F.film(q,q,6,0,1);const A1=F.url(.95),pend=A.pending;F.settle(q,6,60);F.film(q,q,6,0,1);return [A1,F.url(.95),pend,q.y]},u);
 fs.writeFileSync('dv-'+u+'-fly.jpg',Buffer.from(a[0].split(',')[1],'base64'));fs.writeFileSync('dv-'+u+'-set.jpg',Buffer.from(a[1].split(',')[1],'base64'));log(u,'pending on arrival',a[2],'y',Math.round(a[3]));}
log(f.errs);
