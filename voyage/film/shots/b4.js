// the lighthouse, tiny, under red cliffs hundreds of metres high; the ship comes from under the wall, crosses in front of it and grows past us
const {moods}=require('../lib/look.js'),d=moods.dusk;
module.exports={mood:{...d,az:40,el:7,mood:{...d.mood,seaShade:[.24,.28,.47],seaSun:[.86,.60,.50]}},ship:true,near:1,shutter:1/120,film:{treeMul:1.6},code:require('../lib/shipshade.js')({fill:.24,lamp:1.4})+require('../lib/landfx.js')({water:{k:.85,rough:.05,guess:1100}})
 // the far pines and ruins at the foot of the cliff are blue-green by nature; the blue shade would turn them into pure blue among brown rock; the pale grass slope behind them gets the rock's warmth (not the lighthouse)
 +"\nF.post=F.post.replace('col*=onSea?',()=>'if(!isSky&&!onSea&&far>200.&&length(Q.xz-vec2(43036.,19229.))>30.){float gY=dot(col,vec3(.3,.6,.1)),bk=smoothstep(1.0,1.5,col.b/max(col.r,.001))*.9,pk=smoothstep(.66,.86,col.g/max(col.r,.001))*(1.-shadow)*.7*(1.-bk);col=mix(mix(col,gY*vec3(1.05,1.04,.45),bk),gY*vec3(1.22,.93,.60)*.62,pk);}col*=onSea?');",page(X,{A}){
 // loose stones hang in the air in front of so steep a wall: leave them out
 X.before=()=>A.scene.traverse(o=>{if(o.isMesh&&(o.name==='Outcrop silhouettes'||o.name==='Scree and fallen wood'||o.name==='Exposed beds'&&o.material.uniforms.extent.value>2000)&&o.material.visible)o.material.visible=false});
 const K=[[-.4,43352,19324,31.5],[0,43355,19311,31],[1.12,43364,19276,30],[2.06,43381,19243,29.5],[2.6,43398,19222,30],[3.2,43424,19198,31]];
 const P=s=>SMO(K,s,.5);
 X.seat=s=>{const [x,z,y]=P(s),a=P(s-.05),b=P(s+.05);return {x,z,y:y+.5*Math.sin(s*1.9),yaw:Math.atan2(b[0]-a[0],b[1]-a[1]),roll:.09-.15*EASE(.5,2.1,s),pitch:-.03+.05*EASE(1.0,2.2,s),rudder:.14,wheel:s*.5,furnace:1.5}};
 X.cam=s=>({x:43482-4.5*s,z:19296-7*s,y:9.5+1.0*s,look:[43036,112+4*s,19229-9*s],fov:39.5-.5*s,roll:.008*Math.sin(s*1.5)})}};
