const out=[];const src=fs.readFileSync('/tmp/claude-0/s/342291951561/scratchpad/witches/poses.js','utf8');const body=src.slice(src.indexOf('()=>{')+5,src.lastIndexOf('});return'));
const railsrc=fs.readFileSync('/tmp/claude-0/s/342291951561/scratchpad/witches/lib.js','utf8');const rail=/rail:(\{.*\}),/.exec(railsrc)[1];
await p.evaluate(([b,r])=>{window.STAGE={P:{rail:(0,eval)('('+r+')')},T:{},THREE:THREE_FOR_TESTS};(0,eval)('(()=>{'+b+'})()');window.P=STAGE.P;},[body,rail]);
const S=async(name,fn,q=90)=>{const t=Date.now();const r=await p.evaluate(fn);await shot('g_'+name+'.jpg',q);out.push([name,r,Date.now()-t]);};
// high over the Moonwood
await S('dive',()=>{const h=G.place(0,120, -3.2,46,5.5, 0.4,42.6,0);const w=G.io;G.only(w);G.put(w,0.4,h+42,120,2.6,2.45,0.1);G.hold(w,P.dive,[0,17,0]);G.M.composer.render();return [h,w.D.reach];});
await S('leap',()=>{const w=G.kore,h=G.M.world.h(0,120);G.only(w);G.put(w,0.4,h+41.6,120,Math.PI,-0.95,0.12);G.hold(w,P.leapBack,[0,13,-1]);G.M.composer.render();});
await S('level',()=>{const h=G.place(20,60, 2.6,24.5,4.2, 0,24.9,0);const w=G.io;G.only(w);G.put(w,20,h+24,60,0.9,1.25,0.35);G.hold(w,P.level,[-4.5,5,-3.6]);G.M.composer.render();});
await S('crouch',()=>{const h=G.place(6,170, -1.7,0.85,2.5, 0,0.62,0.2);const w=G.io;G.only(w);G.put(w,6,h,170,0);G.hold(w,P.crouch,[-0.6,0,-0.4],50,h);G.M.composer.render();return w.D.reach;});
await S('land',()=>{const h=G.place(6,170, -1.5,0.9,4.4, 0,0.95,0);const w=G.kore;G.only(w);G.put(w,6,h,170,0.3);G.hold(w,P.land,[0,7,0],50,h);G.M.composer.render();});
return out;
