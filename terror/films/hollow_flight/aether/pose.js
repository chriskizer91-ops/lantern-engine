// node pose.js Y [fov] -> pose on the one fall down to the honeysuckle spot: 48 degrees steep at the top, 67 degrees near the woods
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const T=[14405,228,9938],P0=[20500,36000,42000],C=[21000,0,15000];
exports.at=(y,fov=40)=>{const w=sm(Math.log(7000),Math.log(36000),Math.log(y)),l=T.map((v,i)=>v+(C[i]-v)*w),st=(67-19.4*sm(Math.log(900),Math.log(30000),Math.log(y)))*Math.PI/180,r=(y-T[1])/Math.tan(st),dx=P0[0]-T[0],dz=P0[2]-T[2],n=Math.hypot(dx,dz);return {x:+(T[0]+dx/n*r+.3).toFixed(1),y,z:+(T[2]+dz/n*r).toFixed(1),look:l.map(v=>+v.toFixed(1)),fov}};
if(require.main===module)console.log(JSON.stringify(exports.at(+process.argv[2],+(process.argv[3]||40))));
