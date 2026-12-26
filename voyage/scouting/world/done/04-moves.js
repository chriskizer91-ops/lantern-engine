// 12 frames of flight at 25 m/s (30 a second) over leafy forest, 640 wide canvas is not possible without reopening, so 960; n=1
const f=S.f;
const r=await f.p.evaluate(async()=>{const F=FILM,A=AETHER,out=[];if(F.ship)F.ship.g.visible=false;
 const at=i=>{const q=F.seat({x:14420+i*.83,z:9940-i*.1,y:360,pitch:-.2,yaw:.18,fov:40});return q};
 F.settle(at(0),20,60);const frames=[];let prev=null;
 const small=()=>{const c=F.c2,g=c.getContext('2d');return g.getImageData(0,0,c.width,c.height).data};
 for(let i=0;i<12;i++){const a=F.real();let n=0;do{F.step(at(i),20+i/30,n?0:1/30);n++}while(n<12&&A.pending);const b=F.real();const d=F.film(at(i),at(i),20+i/30,0,3);
  const D=small();let sum=0,big=0;const W=F.c2.width,H=F.c2.height;const tiles=new Float32Array(Math.ceil(W/16)*Math.ceil(H/16));
  if(prev)for(let y=0;y<H;y++)for(let x=0;x<W;x++){const o=(y*W+x)*4,e=Math.abs(D[o+1]-prev[o+1]);sum+=e;tiles[(y>>4)*Math.ceil(W/16)+(x>>4)]+=e/256}
  const s=[...tiles].sort((a,b)=>b-a);frames.push({n,cpu:b-a|0,draw:d.times,tris:d.tris,mean:+(sum/W/H).toFixed(2),top:s.slice(0,3).map(v=>+v.toFixed(1)),p99:+(s[Math.floor(s.length*.01)]||0).toFixed(1),live:A.liveTiles,trees:A.woodStats.trees});prev=new Uint8ClampedArray(D);
  if(i===0||i===11)out.push(F.url(.9));}
 // cold check: go far away, come back to frame 11, compare with the frame that was flown to
 const warm=prev;F.settle(F.seat({x:39465,z:21860,h:300,pitch:-.2,yaw:.5,fov:40}),5,40);const ss=F.settle(at(11),20+11/30,60);F.film(at(11),at(11),20+11/30,0,3);const D=small();let mx=0,sm=0,cnt=0;for(let o=1;o<D.length;o+=4){const e=Math.abs(D[o]-warm[o]);mx=Math.max(mx,e);sm+=e;if(e>8)cnt++}
 out.push(F.url(.9));
 return {frames,cold:{max:mx,mean:sm/(D.length/4),over8:cnt/(D.length/4),settle:ss.n},out}});
r.out.forEach((u,i)=>fs.writeFileSync('move-'+['first','last','cold'][i]+'.jpg',Buffer.from(u.split(',')[1],'base64')));delete r.out;
for(const q of r.frames)log(q);log(r.cold);log(f.errs);
