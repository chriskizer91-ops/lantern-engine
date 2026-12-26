// S.f is the goldclouds set from job 17
const f=S.f;
const r=await f.p.evaluate(()=>{const F=FILM,A=AETHER,out=[];const look=()=>{A.scene.traverseVisible(o=>{if(o.isMesh&&!o.geometry.index&&!o.geometry.attributes.position){let p=[],q=o;while(q){p.push(q.name||q.type);q=q.parent}out.push([p.join('<').slice(0,120),Object.keys(o.geometry.attributes),JSON.stringify(o.userData).slice(0,120),o.geometry.type,o.isInstancedMesh])}})};
 for(const q of [{x:20300,z:28000,h:90,look:[18200,5,25200],fov:44},{x:19700,z:26500,h:150,look:[18200,5,24300],fov:44}]){const n=A.faults.length;const s=F.seat(q);let k=0;for(;k<40;k++){F.step(s,5,0);look();if(out.length)break;if(!A.pending&&k>4)break}out.push(['steps',k,A.faults.map(x=>x.key+' x'+x.count).join('|')]);}
 return out});
log(r);log(f.errs);
