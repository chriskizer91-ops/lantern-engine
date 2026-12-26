// every function runs in the page; time s in seconds
const leap=(cam)=>'()=>{const A=AETHER;const X={wf:s=>s};const g=(x,z)=>Math.max(A.groundY(x,z),A.waterY(x,z));const y0=g(13900,18300)+330;SHIPF.seat=t=>{const s=t-20;return {x:13900+Math.sin(1.2)*6*s,y:y0+.3*Math.sin(s*.9),z:18300+Math.cos(1.2)*6*s,yaw:1.2,roll:.03*Math.sin(s*.7),pitch:0,rudder:.1,wheel:.1*s,furnace:1}};X.cam=s=>{const c=('+cam+')(s);return SHIPF.cam(20+s,c[0],c[1],c[2])};X.init=()=>{const h=WITCH.group;h.rotation.y=Math.PI/2;h.position.set(2.47,-.015,-1);SHIPF.s.root.add(h)};return X}';
exports.leapdeck={ship:1,witch:'kore',page:leap('s=>[[-2.0+.15*s,1.75,1.1],[2.9,1.75-Math.max(0,s-1.2)*1.2,-1.1],46]')};
exports.leapside={ship:1,witch:'kore',page:leap('s=>[[8.6,.6,5.4],[3.6,1.2-Math.max(0,s-.9)*2.2,-1.1],44]')};
exports.leapabove={ship:1,witch:'kore',page:leap('s=>[[1.2,4.6,-2.6],[3.6+.8*s,.8-3.2*Math.max(0,s-.9),-1.1],50]')};
for(const k of['leapdeck','leapside','leapabove'])exports[k].page={toString:((s)=>()=>s)(exports[k].page)};
// the camera leans over the rail and follows her down
const fol='s=>{const L=WITCH.path,at=f=>{f=Math.max(0,Math.min(L.length-1,f));const i=Math.min(L.length-2,Math.floor(f)),k=f-i,a=L[i],b=L[i+1],m=j=>a[j]+(b[j]-a[j])*k;return [2.47+m(2),-.015+m(1),-1-m(0)]};const av=f=>{let q=[0,0,0];for(let j=-6;j<=6;j++){const a=at(f+j);for(let e=0;e<3;e++)q[e]+=a[e]/13}return q};const w=at(s*30),c=av(s*30-9),k=Math.min(1,Math.max(0,(s-.7)/1.6)),e=k*k*(3-2*k);return [[c[0]-1.9-.9*e,c[1]+1.0+3.0*e,c[2]-1.5-1.2*e],[av(s*30)[0],av(s*30)[1]+.15-.2*e,av(s*30)[2]],44]}';
exports.follow={ship:1,witch:'kore',page:{toString:((s)=>()=>s)(leap(fol))}};
