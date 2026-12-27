// Trees for low flights.  scripts:['lib/treetop.js']
//   TREES.top(x,z,r)          how high the highest tree top within r metres is (absolute), or the ground
//   TREES.over(P,a,b,{r,up,hold,soft}) -> y(s): a smooth height that clears every top along a FLYPATH P between seconds a and b
//   TREES.clear(fn)           fn(x,z) -> true where no tree may stand (call it in setup, before the shot begins)
window.TREES={slots:()=>AETHER.use('treeSlots'),tiles:new Map(),
 near(x,z,r){const o=[],S=this.slots(),q=32;for(let i=Math.floor((x-r)/q);i<=Math.floor((x+r)/q);i++)for(let j=Math.floor((z-r)/q);j<=Math.floor((z+r)/q);j++){const k=i+'/'+j;if(!this.tiles.has(k))this.tiles.set(k,S.inTile(i*q,j*q,q));for(const t of this.tiles.get(k))if(Math.hypot(t.x-x,t.z-z)<r)o.push(t)}return o},
 top(x,z,r=4){let y=AETHER.groundY(x,z);for(const t of this.near(x,z,r))y=Math.max(y,AETHER.groundY(t.x,t.z)+t.height*(1-.25*Math.hypot(t.x-x,t.z-z)/r));return y},
 over(P,a,b,{r=4,up=1.5,hold=.3,soft=.35}={}){const h=1/40,n=Math.ceil((b-a)/h)+1,T=[],M=[],Y=[];for(let i=0;i<n;i++){const p=P(a+i*h);T.push(this.top(p.x,p.z,r))}
  const w=Math.round(hold/h),g=Math.round(soft/h);for(let i=0;i<n;i++){let m=-1e9;for(let j=-w;j<=w;j++)m=Math.max(m,T[Math.max(0,Math.min(n-1,i+j))]);M.push(m)}
  for(let i=0;i<n;i++){let s=0,W=0;for(let j=-2*g;j<=2*g;j++){const e=Math.exp(-j*j/(g*g));s+=e*M[Math.max(0,Math.min(n-1,i+j))];W+=e}Y.push(s/W+up)}
  this.last={T,Y};return s=>{const f=Math.max(0,Math.min(n-1.001,(s-a)/h)),i=Math.floor(f);return Y[i]+(Y[i+1]-Y[i])*(f-i)}},
 clear(fn){const V=AETHER.use('settlements'),old=V.clearTrees;V.clearTrees=(x,z)=>fn(x,z)?true:(old?old.call(V,x,z):V.clear(x,z));this.slots().reset();this.tiles.clear()}};
