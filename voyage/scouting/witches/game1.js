// in the game's own page: freeze it, take hold of her bones, four poses of our own

const out=[];
await p.waitForFunction('window.__ready===true',null,{timeout:270000,polling:500});
await p.evaluate(fs.readFileSync('/tmp/claude-0/s/342291951561/scratchpad/witches/ingame.bundle.js','utf8'));
out.push(await p.evaluate(()=>{const M=__M(),TH=THREE_FOR_TESTS;for(const id of ['hud','toast','touch','castKeys']){const e=document.getElementById(id);if(e)e.style.display='none';}
 M.S.hold=true;M.S.allWitches=true;const cam=M.camera;window.FOV=34;const up=cam.updateProjectionMatrix.bind(cam);Object.defineProperty(cam,'fov',{get(){return FOV;},set(){},configurable:true});
 window.G={M,TH};for(const w of [M.player,M.ally]){w.D=makeDirector(TH,w.m);G[w.kind]=w;if(w.m.veil)w.m.veil.sheer=0.35;}
 // set the place: the world loads round (x,z); then our own root, pose, settled cloth, and one picture
 G.place=(x,z,cx,cy,cz,lx,ly,lz)=>{const h=M.world.h(x,z);for(const w of [M.player,M.ally]){w.pos.set(x+(w.kind==='kore'?3:0),h,z);w.ground=true;}FOV=34;up();M.S.freeCam={pos:[x+cx,h+cy,z+cz],look:[x+lx,h+ly,z+lz]};M.S.snap=true;M.S.noDraw=true;for(const w of [M.player,M.ally])w.D.on=false;for(let i=0;i<4;i++)M.frame(1/30);M.S.noDraw=false;return h;};
 G.put=(w,x,y,z,yaw,pitch=0,roll=0)=>{const r=w.m.root,q=new TH.Quaternion().setFromEuler(new TH.Euler(pitch,yaw,roll,'YXZ')),c=new TH.Vector3(0,1,0).applyQuaternion(q);r.quaternion.copy(q);r.position.set(x-c.x,y+1-c.y,z-c.z);w.m.tilt.rotation.set(0,0,0);};
 G.hold=(w,pose,wind,n=50,floorY=-99)=>{w.D.wind=new TH.Vector3(...wind);w.D.floorY=floorY;w.D.floor=floorY>-50?0.018:null;if(w.kind==='kore')w.m.coven.reset();w.D.set(pose);w.D.settle(n);};
 G.only=(w)=>{for(const v of [M.player,M.ally]){const on=!w||v===w;v.m.root.visible=on;if(v.m.fx)v.m.fx.visible=on;}};
 return {spawn:M.world.SPAWN,marks:M.marks.list.slice(0,30).map(i=>[i.name,Math.round(i.x),Math.round(i.y),Math.round(i.z),Math.round(i.r)])};}));
return out;
