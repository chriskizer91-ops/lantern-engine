// the dive: where the camera is at film time t (0 to 18.8 s).   node way.js  prints a check of speed, turning and jumps
// keys: t, height m, compass a (camera stands on this side of what it looks at: 0 south, 90 east, -90 west), steepness below the horizon, w 0 = island .. 1 = pink woods, roll, lens
const K=(process.env.KEYS?require(process.env.KEYS):require('./keys.js')),D=Math.PI/180;
const C=[21000,0,14800],T=[16150,1500,10750];
// smooth curve through the keys (monotone pieces), then softened over SOFT seconds so that place, speed and force have no corner
const col=K.map((_,i)=>i);const N=7,ts=K.map(k=>k[0]),V=i=>K.map(k=>i===1?Math.log(k[1]):k[i]);
const tan=ys=>{const n=ys.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((ys[i+1]-ys[i])/(ts[i+1]-ts[i]));for(let i=0;i<n;i++){if(i===0||i===n-1){m.push(i?d[n-2]:d[0]);continue}const a=d[i-1],b=d[i];if(a*b<=0){m.push(0);continue}const h0=ts[i]-ts[i-1],h1=ts[i+1]-ts[i],w1=2*h1+h0,w2=h1+2*h0;m.push((w1+w2)/(w1/a+w2/b))}return m};
const cv=[0,1,2,3,4,5,6].map(i=>i?{y:V(i),m:tan(V(i))}:null);
const raw=(i,t)=>{const {y,m}=cv[i],n=ts.length;if(t<=ts[0])return y[0]+m[0]*(t-ts[0]);if(t>=ts[n-1])return y[n-1]+m[n-1]*(t-ts[n-1]);let j=0;while(t>ts[j+1])j++;const h=ts[j+1]-ts[j],u=(t-ts[j])/h,u2=u*u,u3=u2*u;return y[j]*(2*u3-3*u2+1)+m[j]*h*(u3-2*u2+u)+y[j+1]*(3*u2-2*u3)+m[j+1]*h*(u3-u2)};
const SOFT=.42,G=[];{let s=0;for(let i=-12;i<=12;i++){const g=Math.exp(-i*i/32);G.push([i/4*SOFT,g]);s+=g}G.forEach(g=>g[1]/=s)}
const val=(i,t)=>G.reduce((s,[d,g])=>s+g*raw(i,t+d),0);
exports.at=t=>{const y=Math.exp(val(1,t)),a=val(2,t)*D,s=val(3,t)*D,w=val(4,t),L=C.map((c,i)=>c+(T[i]-c)*w),r=(y-L[1])/Math.tan(s);
 return {t,x:L[0]+Math.sin(a)*r,y,z:L[2]+Math.cos(a)*r,yaw:a,pitch:-s,roll:val(5,t)*D,fov:val(6,t),L}};
if(require.main===module){const A=exports.at,h=.02;let last=null;
 // direction of view and speed of the picture: how fast things in the middle pass, turning rate of the whole head
 const rot=q=>{const cy=Math.cos(q.yaw),sy=Math.sin(q.yaw),cp=Math.cos(q.pitch),sp=Math.sin(q.pitch),cr=Math.cos(q.roll),sr=Math.sin(q.roll);return [cy*cr+sy*sp*sr,-cy*sr+sy*sp*cr,sy*cp,cp*sr,cp*cr,-sp,-sy*cr+cy*sp*sr,sy*sr+cy*sp*cr,cy*cp]};
 console.log('   t     x      y      z   yaw steep roll  lens | km/s  gforce-ish(log speed) turn deg/s');
 for(let t=0;t<=18.81;t+=.4){const q=A(t),p=A(t+h),R=rot(q),S=rot(p);let tr=0;for(let i=0;i<9;i++)tr+=R[i]*S[i];const w=Math.acos(Math.min(1,(tr-1)/2))/h/D,v=Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z)/h;
  console.log([t.toFixed(1).padStart(5),(q.x|0+'').toString().padStart(6),(q.y|0).toString().padStart(6),(q.z|0).toString().padStart(6),(q.yaw/D).toFixed(0).padStart(5),(-q.pitch/D).toFixed(0).padStart(4),(q.roll/D).toFixed(0).padStart(4),q.fov.toFixed(0).padStart(4),'|',(v/1000).toFixed(2).padStart(6),(v/q.y).toFixed(2).padStart(6),w.toFixed(1).padStart(6)].join(' '))}}
