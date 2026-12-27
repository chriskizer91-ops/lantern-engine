// the land behind the rail in g2, drawn by the page; laid behind the painter's picture by shots/g2.py.   node page.js g2.land --W 1920 --H 816 --n 2 --every 1 --out out/plates
const {moods}=require('../lib/look.js'),C=require('../lib/tower/g2cam.json'),E=process.env;
// first light, but deep: violet above, a burning band where the sun comes up, the blossom wood dark with red gold on its crowns
const DEEP={sunC:[3.0,1.22,.52],shadeC:[.20,.20,.44],contrast:1.20,sat:1.06,zen:[.012,.020,.075],midCool:[.050,.056,.150],midWarm:[.56,.20,.13],hazeCool:[.105,.095,.21],hazeWarm:[.80,.31,.16],glow:[1.3,.50,.20],cloudCool:[.17,.11,.19],cloudWarm:[1.30,.48,.22],cloudShade:[.036,.034,.085],cirrus:[.22,.09,.10],top:.24,dusk:.8,mistB:.0022,mistY:165,mistH:22,mistL:.75};
const P=(E.LAND||'13950,10230,62,100,46').split(',').map(Number);
module.exports={mood:{...moods.first,az:96,el:+(E.EL||3.4),mood:{...moods.first.mood,...DEEP,...JSON.parse(E.OV||'{}')}},film:{treeMul:1.5},C,shutter:1/96,near:1,
 setup:`function(){window.G2=${JSON.stringify({C,P})}}`,
 page(X,{A}){const {C,P}=window.G2,[x0,z0,h,az,v]=P,y0=A.groundY(x0,z0)+h,k=az*Math.PI/180,q=(s,j)=>{const u=(s-C.t0)/C.dt,i=Math.max(0,Math.min(C.rows.length-2,Math.floor(u)));return C.rows[i][j]+(C.rows[i+1][j]-C.rows[i][j])*(u-i)};
  X.cam=s=>({x:x0+Math.sin(k)*v*s+q(s,0),y:y0+q(s,1)-1.2*s,z:z0-Math.cos(k)*v*s+q(s,2),yaw:q(s,3),pitch:q(s,4),roll:q(s,5),fov:q(s,6)})}};
