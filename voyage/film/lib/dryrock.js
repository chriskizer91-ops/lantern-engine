// Water stays off steep rock. The page paints far rivers by the survey's coarse cells, and where such a cell touches a wall a pale blue patch climbs up it.
//   code:…+require('../lib/dryrock.js')   and in page(): X.before=s=>{DRYROCK('3.00');…}     '3.00': rivers and falls higher than this many metres are not drawn at all
module.exports=`
window.DRYROCK=y=>AETHER.scene.traverse(o=>{for(const m of [].concat(o.material||[])){if(m.__dry||typeof m.fragmentShader!=='string')continue;m.__dry=1;
 const f=m.fragmentShader.replace('water*=mix(1.,smoothstep(.25,.81,trueUp.y),(.92*lakePart+.48*(1.-lakePart))*(1.-smoothstep(2400.,6800.,d)));','water*=smoothstep(.80,.96,trueUp.y);').replace('if(body.a<.012||','if(wPos.y>'+y+'||body.a<.012||');
 if(f!==m.fragmentShader){m.fragmentShader=f;m.needsUpdate=true}}});
`;
