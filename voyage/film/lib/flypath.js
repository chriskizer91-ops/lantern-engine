// A flight path for someone who glides:  const P=FLYPATH({x,z,at:0,az:s=>300,v:s=>24,y:(s,x,z)=>…,from:-1,to:4})
//   x,z = where she is at second `at`;  az = compass heading in degrees (0 north, 90 east);  v metres a second;  y absolute height
//   P(s) -> {x,y,z,yaw (for her group),pitch,az,f:[fx,fy,fz] forward, r:[rx,0,rz] her right hand side}
//   P.cam(s,[right,up,forward],[right,up,forward],fov,roll) -> a camera seat in her own flat frame (right, up, forward in metres from her middle, not tilted by her bank)
//   P.cast(s,step,{roll,pitch}) -> an entry for X.cast (captures whose middle is at 0,0,0 and who fly along +z, like cast/kore_glide)
window.FLYPATH=o=>{const h=1/240,a=o.from??-1,b=o.to??5,at=o.at??0,D=Math.PI/180,az=typeof o.az==='function'?o.az:()=>o.az,v=typeof o.v==='function'?o.v:()=>o.v,n=Math.ceil((b-a)/h),X=[0],Z=[0];
 for(let i=0;i<n;i++){const s=a+(i+.5)*h,q=az(s)*D;X.push(X[i]+Math.sin(q)*v(s)*h);Z.push(Z[i]-Math.cos(q)*v(s)*h)}
 const L=(T,s)=>{const f=Math.max(0,Math.min(n-1e-6,(s-a)/h)),i=Math.floor(f);return T[i]+(T[i+1]-T[i])*(f-i)},x0=o.x-L(X,at),z0=o.z-L(Z,at),pos=s=>{const x=x0+L(X,s),z=z0+L(Z,s);return [x,o.y(s,x,z),z]};
 const P=s=>{const p=pos(s),q=az(s)*D,e=.02,A=pos(s-e),B=pos(s+e),dy=(B[1]-A[1])/(2*e),hv=Math.max(.01,Math.hypot(B[0]-A[0],B[2]-A[2])/(2*e));return {x:p[0],y:p[1],z:p[2],az:az(s),yaw:Math.PI-q,pitch:-Math.atan2(dy,hv),f:[Math.sin(q),0,-Math.cos(q)],r:[Math.cos(q),0,Math.sin(q)]}};
 P.at=(s,[r,u,f],w)=>{const p=w||P(s);return [p.x+p.r[0]*r+p.f[0]*f,p.y+u,p.z+p.r[2]*r+p.f[2]*f]};
 P.cam=(s,c,l,fov,roll=0,w)=>{const p=w||P(s),A=P.at(s,c,p);return {x:A[0],y:A[1],z:A[2],look:P.at(s,l,p),fov,roll}};
 P.cast=(s,f,e={})=>{const p=P(s);return {f,x:p.x,y:p.y,z:p.z,yaw:p.yaw,pitch:p.pitch*(e.follow??.8)+(e.pitch||0),roll:e.roll||0}};return P};
