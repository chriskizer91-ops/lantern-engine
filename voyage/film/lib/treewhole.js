// Trees fade in and change their amount of detail one by one instead of all together. The page lets every tree of a far wood fade over a wide range of distance through one and the same
// screen of dots, and mixes two degrees of detail in it the same way: a whole hillside turns into a net of dots. Here each tree has its own moment: before it the tree is not there, after it
// the tree is solid, with a short soft step between, so that nothing pops. On average as many trees as before. No drawing time.
// In a shot file:   code:… + require('../lib/treewhole.js')      and in page():   X.before=()=>FILM.wholeTrees()
module.exports=`
F.wholeTrees=(w=.11)=>{const A=AETHER,S=A.woodStats;if(!S)return;const D=S.density,sc=Math.min(1,.63+.43*D),cl=x=>x<=0?0:x>=1?1:x*x*(3-2*x),pr=(p,lo,hi)=>cl((p-lo)/(hi-lo));
 const own=(a,h)=>a<=0?0:a>=1?1:cl((a-h*(1-2*w))/(2*w)),hash=(k,s)=>{const x=Math.sin(k*12.9898+s*78.233)*43758.5453;return x-Math.floor(x)};   // a: how much of the tree should show, h: its own moment
 for(const m of A.scene.children){const b=m.userData.lineage;if(!b||!b.n||!m.visible||b.whole===b.data.version)continue;const a=b.data.array;
  for(let i=0;i<b.n;i++){const u=b.refs[i],o=12*i,k=u.t.x*.731+u.t.z*1.377,px=u.weight*D,fine=own(u.veil,hash(k,3)),all=(1-fine)*own(pr(u.cover*sc,.96,2.87),hash(k,1));
   const L=px>64?3:px>32?2:px>16?1:0,q=L?own(pr(px*(L===3?.026:L===2?.052:.104),1.664,2.946),hash(k,2)):1,hi=a[o+11]===L;
   a[o+9]=all*(hi?q:1-q);a[o+10]=hi?fine:fine+all*q;}
  b.data.needsUpdate=true;b.whole=b.data.version;
  const H=m.material.uniforms.handoff.value;F.wholeKeys??=new Map();if(F.wholeH!==H.version){  // the nearest trees, whose twigs are real
   const P=H.image.data;for(const g of A.scene.children){const c=g.userData.lineage;if(c?.n)for(let i=0;i<c.n;i++){const u=c.refs[i];F.wholeKeys.set(4*u.k,u.t.x*.731+u.t.z*1.377)}}
   for(const [s,k] of F.wholeKeys)if(P[s]>0&&P[s]<255)P[s]=Math.round(255*own(P[s]/255,hash(k,3)));H.needsUpdate=true;F.wholeH=H.version}
 }};
`;
