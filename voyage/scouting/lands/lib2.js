// film controls for all four kinds of page: __M (altars-of-thariea builds), __R (region-*.html), __G (eleven-altars / chapter-*)
window.L=(()=>{const M=()=>window.__M?__M():window.__R?__R():__G();let F=null;
 const o={M,kind:window.__M?'M':window.__R?'R':'G',
 fov(v){F=v;const c=M().camera;if(!c.__f){c.__f=1;let k=c.fov;Object.defineProperty(c,'fov',{get:()=>F??k,set(v){k=v},configurable:true});}c.updateProjectionMatrix();},
 cam(pos,look,fov=45){const m=M();m.S.freeCam={pos,look};m.S.shot={p:pos,l:look};o.fov(fov);},
 g(x,z){return M().world.h(x,z)},w(x,z){const W=M().world;return W.wlAt?W.wlAt(x,z):-1e9},
 hide(v=true){o.hid=v;M().S.hideWitches=v},
 vis(){const m=M();if(o.kind!=='M')for(const w of [m.player,m.ally]){w.m.root.visible=!o.hid}},
 tick(dt){const m=M();if(m.frame)m.frame(dt);else{o.vis();__film.tick(dt*1000);}},
 go(n=8,dt=1/30){const m=M(),R=m.composer||null;const t0=performance.now();
  // settle without drawing, then one drawn picture
  if(m.frame){m.S.noDraw=true;for(let i=0;i<n;i++)m.frame(i?dt:0);m.S.noDraw=false;const t=__film.real();m.frame(0);m.renderer.getContext().finish();return{tris:m.renderer.info.render.triangles,calls:m.renderer.info.render.calls,ms:Math.round(__film.real()-t)}}
  const r=m.renderer.render;m.renderer.render=()=>{};for(let i=0;i<n;i++)o.tick(dt);m.renderer.render=r;const t=__film.real();o.tick(0.0001);m.renderer.getContext().finish();return{tris:m.renderer.info.render.triangles,calls:m.renderer.info.render.calls,ms:Math.round(__film.real()-t)}},
 put(x,z){const m=M();for(const w of [m.player,m.ally]){w.pos.set(x,m.world.h(x,z),z);w.vy=0;w.ground=true}if(o.kind==='M')m.S.hold=true},
 orbit(x,z,a,d,h,lh=0,fov=45,n=8){const y=Math.max(o.g(x,z),o.w(x,z)),X=x+Math.sin(a)*d,Z=z+Math.cos(a)*d;o.put(x,z);o.cam([X,Math.max(y+h,o.g(X,Z)+1.2,o.w(X,Z)+.8),Z],[x,y+lh,z],fov);return o.go(n)}};
 o.hide(true);return o})();0
