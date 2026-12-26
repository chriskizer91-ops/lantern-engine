// keeps one page open; POST js to /  -> runs it in node with (p,b,fs,shot) ; answers JSON
const http=require('http'),fs=require('fs');const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');
const [,,url,port,W,H]=process.argv;
(async()=>{const {b,p}=await open({W:+W||960,H:+H||408});await p.goto(url,{waitUntil:'load',timeout:600000});
 const shot=async(f,q=90)=>{await p.screenshot({path:f,type:'jpeg',quality:q});return f;};
 const AF=Object.getPrototypeOf(async()=>{}).constructor;
 http.createServer((q,r)=>{let d='';q.on('data',c=>d+=c);q.on('end',async()=>{try{if(q.url==='/quit'){r.end('bye');await b.close();process.exit(0);}const v=await new AF('p','b','fs','shot',d)(p,b,fs,shot);r.end(JSON.stringify({v,errs:p.errs.splice(0)})+'\n');}catch(e){r.end('ERR '+String(e.stack||e).slice(0,900)+'\n');}});}).listen(+port,()=>console.log('ready'));
 setTimeout(()=>{b.close().finally(()=>process.exit(0));},3*3600e3);
})();
