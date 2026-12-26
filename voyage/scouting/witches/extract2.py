import re,json
s=open('/home/user/chriskizer91-ops/altars-of-thariea-/build/home-isle.html',encoding='utf8').read()
# find string literals containing markers
import bisect
def lit_around(i):
    # walk back to find unescaped quote start: esbuild text loader uses " or ' or ` literals
    for q in ['`','"',"'"]:
        pass
    return None
for k,name in [('function makeJester','jester_kit.js'),('window.JESTER_TEX','jester_tex.js'),('window.IO_TEX','io_tex.js'),('function makeIo(','io_plus.js'),('function makeMoonIo','moon-io.js'),('window.IO_BRIM','io_brim.js'),('MF_WITCHES = {','witch_levels.js'),('window.WITCH_LOD = {','lod.js'),('MeshoptSimplifier=','meshopt_simplifier.js'),('MeshoptSimplifier','meshopt'),('IO_PALETTE','palette.js'),('function addKoreFaceVeil','kore_face_veil.js'),('window.addKoreFaceVeil','kv')]:
    ii=[m.start() for m in re.finditer(re.escape(k),s)][:4]
    print(name,ii)
    for i in ii[:1]:
        print(repr(s[max(0,i-60):i+60]))
for a in (4857000,): pass
# show boundaries: find `;var X=` or ',X=`' patterns
for m in re.finditer(r'(?:[,; ])([A-Za-z_$][\w$]*)=(`|"|\')(?=(?:// |window\.|\(function|function |"use|var ))',s):
    print(m.start(),m.group(1),m.group(2),repr(s[m.end():m.end()+70]))
