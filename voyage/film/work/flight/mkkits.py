# plants the Orathen kits on Aethermoor (scratch copy only)
import re
L='/home/user/Thariea-system-maps/not-on-the-thariea-globe/orathen/living-lands/'
s=open('/tmp/claude-0/s/342291951561/scratchpad/world/aether-film.html',encoding='utf-8').read();ok=[];bad=[]
def rep(a,b,n=1):
    global s
    k=s.count(a)
    if k!=n: bad.append((k,a[:90]));return
    s=s.replace(a,b);ok.append(a[:60])
src=open(L+'make.py',encoding='utf-8').read()
k=s.count("A.use('settlements')?.clear(x,z)");s=s.replace("A.use('settlements')?.clear(x,z)","(A.use('settlements')?.clear(x,z)||A.cleared?.(x,z))");print('clear calls',k)
rep("if(village?.clearTrees?.(x,z)??village?.clear(x,z))return null;","if(A.cleared?.(x,z)||(village?.clearTrees?.(x,z)??village?.clear(x,z)))return null;")
# every other rep(...) line of make.py, run as is, tolerant
body=src[src.index('rep("(g.index?.count'):src.index("m=\"\\n// Aethermoor")]
import os
cwd=os.getcwd();os.chdir(L);exec(body);os.chdir(cwd)
m="\n// Aethermoor · smaller landforms between the survey points.";i=s.index(m);i=s.rindex('<script',0,i);kits=''
for f in 'leafy meadow crag desert fen'.split():kits+=open(L+f'kits/kit-{f}.html',encoding='utf-8').read().strip()+'\n'
for f,id_,job,fn,scene in [('giant-wrapped.js','pine-giant',3,'wrapped','true'),('gap.js','pine-gap',3,'makePineKit','true'),('spring.js','pine-spring',3,'makePineKit','true'),('example-kit.js','example-life','[3,4,5]','makeKit','false')]:
    extra=',extra:true' if id_.startswith('example') else ''
    kits+=f'<script data-kit="{id_}">\n(window.ORATHEN_KITS=window.ORATHEN_KITS||[]).push({{id:"{id_}",job:{job},scene:{scene}{extra},make:(function(){{\n{open(L+"kits/"+f,encoding="utf-8").read()}\nreturn {fn};\n}})()}});\n</script>\n'
g=open(L+'gardens.js',encoding='utf-8').read()
a="const cap=A.quality==='high'?1880000:";assert g.count(a)==1;g=g.replace(a,"const cap=window.FILMCAP?window.FILMCAP*.6:A.quality==='high'?1880000:")
s=s[:i]+kits+'<script>'+g+'</script>\n'+s[i:]
open('/tmp/claude-0/s/342291951561/scratchpad/film/work/flight/aether-film-kits.html','w',encoding='utf-8').write(s);print('ok',len(ok));[print('MISSED',b) for b in bad];print(round(len(s)/1e6,1),'MB')
