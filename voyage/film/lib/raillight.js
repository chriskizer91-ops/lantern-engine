// Light for people and the ship close to the lens (rail group). Two parts:
//  node side:  code:require('../lib/raillight.js').code({far:140})      her pixels and the ship's keep the light they are painted with; the land keeps the film's own light
//  page side:  scripts:['lib/raillight-page.js'], setup(){RAIL.dress({…})}, and in page(): X.before=(s)=>RAIL.at(s,X)
exports.code=(o={})=>`\nF.post=F.post.replace('col*=onSea?mix(',${JSON.stringify(`float own=(abs(sceneInk.a-.6)<.07&&far<${(o.far||140).toFixed(1)})?1.:0.;if(own<.5)col*=onSea?mix(`)});if(F.post.indexOf('float own=')<0)throw new Error('raillight: the look changed');`;
