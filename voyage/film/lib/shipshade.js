// Light and shade ON the ship (and on whoever stands on her) in the finishing pass. Without this the whole ship is tinted as if the sun shone on every side of her:
// flat orange. With it the sides turned from the sun take the cool shade of the evening, the sunny sides stay gold, sails let light through, crystals and lamps keep their glow.
// In a shot file:   code:require('../lib/shipshade.js')({fill:.17,sail:.7,thru:.35,lamp:1.25})        (add other code with +)
//  halo  glow of the two crystal lamps in misty air (0 off, .3 clear), haloR its size in metres
//  fill  how much of the sun's colour the shaded sides still get (0 black-blue … .3 soft)   sail  the same for sailcloth   thru  light that shines through a sail from behind   lamp  strength of crystals, lamps, windows
module.exports=({fill=.17,sail=.7,soft=.30,thru=.35,thruC=[1.0,.60,.30],lamp=1.25,halo=0,haloR=1.6}={})=>`
{const u0=F.uniforms;F.uniforms=(T,A)=>Object.assign(u0(T,A),{shipInv:{value:new T.Matrix4()},shipL1:{value:new T.Vector3()},shipL2:{value:new T.Vector3()}});F.head+='\\nuniform mat4 shipInv;uniform vec3 shipL1,shipL2;\\n';
 const at='col*=onSea?';if(F.post.split(at).length!==2)throw 'shipshade: look.js changed';
 F.post=F.post.replace(at,()=>\`vec3 sR=dir*far,sN=normalize(cross(dFdx(sR),dFdy(sR))+1e-9);
   if(shipOn>.5&&!onSea&&far<900.){vec3 l=(shipInv*vec4(Q,1.)).xyz;if(all(lessThan(abs(l-vec3(0.,4.5,-.5)),vec3(8.,12.5,17.)))){
     float nl=dot(sN,sunDir),lit=smoothstep(-.02,${soft.toFixed(3)},nl),mx=max(col.r,max(col.g,col.b)),br=col.b/max(col.r,.001);
     float glow=smoothstep(.34,.62,col.r)*smoothstep(.55,.33,br);
     {float cz=min(length(l.xz-vec2(0.,-4.78)),length(l.xz-vec2(0.,3.31)));glow=max(glow,smoothstep(1.55,1.35,cz)*smoothstep(1.1,1.5,l.y)*smoothstep(5.2,4.6,l.y)*smoothstep(.10,.24,col.r));}  // the two crystal lamps, whatever way their facets look
     float cloth=smoothstep(3.4,3.9,l.y)*smoothstep(.10,.22,mx)*smoothstep(.45,.62,br);
     lit=max(lit,max(glow,cloth*${sail.toFixed(3)}*smoothstep(0.,.25,abs(nl))));
     sAdd=cloth*max(0.,-nl)*${thru.toFixed(3)}*vec3(${thruC.map(x=>x.toFixed(3)).join(',')})*(.55+mx)+glow*(1.-smoothstep(-.02,.3,nl)*.5)*${(lamp-1).toFixed(3)}*vec3(1.,.62,.26);
     shadow*=mix(${fill.toFixed(3)},1.,lit);}}
   \`+at).replace('float optical=',()=>'col+=sAdd;float optical=');
${halo?` F.post=F.post.replace('float Y=dot(col,vec3(.26,.65,.09));',()=>\`if(shipOn>.5){for(int i=0;i<2;i++){vec3 c=(i==0?shipL1:shipL2)-model[3].xyz;float t=dot(c,dir);if(t>0.){float d2=dot(c,c)-t*t;float back=isSky?1.:smoothstep(t-3.,t+1.5,length(ray)*z);col+=vec3(1.,.50,.17)*${halo.toFixed(3)}*back*(1./(1.+d2/${(haloR*haloR).toFixed(3)})/(1.+d2/${(haloR*haloR*30).toFixed(3)}));}}}float Y=dot(col,vec3(.26,.65,.09));\`);`:''}
 F.post='vec3 sAdd=vec3(0.);\\n'+F.post;if(F.post.indexOf('col+=sAdd')<0)throw 'shipshade: look.js changed (2)';
 const set=()=>{if(window.SHIPF?.s&&F.U?.shipInv){const M=SHIPF.s.root.matrixWorld;F.U.shipInv.value.copy(M).invert();F.U.shipL1.value.set(0,2.8,-4.78).applyMatrix4(M);F.U.shipL2.value.set(0,2.8,3.31).applyMatrix4(M)}};
 let hook=null;Object.defineProperty(F,'before',{configurable:true,get(){const h=hook;return h&&((a,m,t)=>{h(a,m,t);set()})},set(v){hook=v}});}
`;
