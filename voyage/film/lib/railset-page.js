// helpers for the rail group's shots, in the page
window.RS={low:null,X0:38360,Z0:23925,Y0:528,YAW:-1.309,V:9,T0:53.03,
 // where the ship is at film time T
 seat(T,o={}){const d=(o.v??this.V)*(T-this.T0);return {x:(o.x??this.X0)+Math.sin(this.YAW)*d,y:(o.y??this.Y0)+.22*Math.sin(T*.9),z:(o.z??this.Z0)+Math.cos(this.YAW)*d,yaw:this.YAW,roll:.022*Math.sin(T*.7),pitch:.006*Math.sin(T*.6+1),rudder:.08+.05*Math.sin(T*.5),wheel:.12*Math.sin(T*.5),furnace:1}},
 // a captured person standing by the port rail at ship z
 at(z,f,o={}){return Object.assign({f,on:'ship',x:2.47,y:-.035,z,yaw:Math.PI/2},o)},
 // the same with the hands really lying on the handrail (kore_rail, io_rail, io_close, io_watch). Needs RAIL.dress: it seats people on the rolling hull
 hold(z,f,o={}){return this.at(z,f,Object.assign({x:2.478,y:-.042},o))},
 // a place in her capture's own measure (x aft, y up, z outboard) put into the ship's: for cameras that follow her
 toShip(p,z){return [2.47+p[2],-.035+p[1],z-p[0]]},
 // the same, but standing free in the world, for places where the ship is not the ship (q = a seat that nobody sees)
 free(q,z,f,o={}){const w=this.world(q,[2.47,-.035,z]);return Object.assign({f,on:'land',x:w[0],y:w[1],z:w[2],yaw:q.yaw+Math.PI/2},o)},
 world(q,[x,y,z]){const c=Math.cos(q.yaw),n=Math.sin(q.yaw);return [q.x+x*c+z*n,q.y+y,q.z-x*n+z*c]},
 // a camera in the measure of such a seat
 cam(q,p,l,fov,roll){const a=this.world(q,p);return {x:a[0],y:a[1],z:a[2],look:this.world(q,l),fov,roll:roll||0}},
 mix:(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k),
 // the drums as a slow heavy breath of light, 0…1
 drum(T){return RAIL.drum(this.low||window.RAILLOW||[],T)}};
