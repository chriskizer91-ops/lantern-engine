const {start}=require('./lib/film.js');(async()=>{const f=await start({W:320,H:180});
const r=await f.p.evaluate(()=>{const t=AETHER.textures.kinds,i=t.image;return {w:i.width,h:i.height,d:i.data?btoa(Array.from(i.data.subarray(0,i.width*i.height*(i.data.length/(i.width*i.height))),x=>String.fromCharCode(x)).join('')):null,flip:t.flipY,nm:i.nodeName}});
require('fs').writeFileSync('pic/kinds.json',JSON.stringify(r));console.log(r.w,r.h,r.nm,r.flip,r.d&&r.d.length);await f.close()})()
