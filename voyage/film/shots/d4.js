// the owl altar in the oldest pines, last light coming through the trunks behind it
const L=require('../lib/look.js'),W=require('../lib/woodlight.js'),m=L.moods.after;
module.exports={mood:{...m,az:350,el:6,mood:{...m.mood,mistB:0}},near:.25,film:{age:'altars'},
 code:W({green:.75,rays:{k:1.5,c:[1.25,.50,.24],far:[30,110],depth:14},lamps:[{p:[12524,195.2,6072],c:[1.0,.52,.20],r:7,air:.012}],mist:{k:.03,h:2.2,y:193,c:[.20,.16,.26],size:50}}),
 page(X,{A}){X.cam=s=>({x:12525,y:194,z:6090-1.2*s,look:[12524,195.4,6072],fov:46})}};
