import esbuild from 'esbuild';import fs from 'fs';
const r=await esbuild.build({entryPoints:['stage.js'],bundle:true,format:'iife',write:false,target:'es2022',logLevel:'warning',plugins:[{name:'t',setup(b){b.onLoad({filter:/patched\/.*\.js$/},a=>({contents:fs.readFileSync(a.path,'utf8'),loader:'text'}));}}]});
fs.writeFileSync('../stage.html','<!doctype html><meta charset=utf8><style>body{margin:0;overflow:hidden;background:#000}</style><body><script>'+r.outputFiles[0].text.replace(/<\/script/g,'<\\/script')+'</script>');console.log('built');
