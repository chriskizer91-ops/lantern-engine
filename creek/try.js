// stills from an open set:  node try.js <port> <film/part> <shot> <s> <out.jpg> [<s> <out.jpg> ...]
const fs=require('fs'),path=require('path'),http=require('http');const [,,port,film,id,...r]=process.argv;
const post=(q,b)=>new Promise((ok,no)=>{const x=http.request({port:+port,host:'127.0.0.1',path:'/?'+encodeURIComponent(q),method:'POST'},a=>{let d='';a.on('data',c=>d+=c);a.on('end',()=>ok(d));});x.on('error',no);x.end(b);});
(async()=>{const a=await post('',"K.SHOTS.length=0;"+require('./studio').film(film));if(/FAIL/.test(a)){console.log(a);process.exit(1);}
for(let i=0;i<r.length;i+=2){process.stdout.write(await post(path.resolve(r[i+1]),`K.still(${JSON.stringify(id)},${+r[i]})`));}
process.stdout.write('triangles '+await post('','(tris(scene)/1e6).toFixed(1)+" million"'));})().catch(e=>{console.log(String(e));process.exit(1);});
