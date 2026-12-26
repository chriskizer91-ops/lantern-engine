import re,json,sys
s=open('/home/user/chriskizer91-ops/altars-of-thariea-/build/home-isle.html',encoding='utf8').read()
print(len(s))
for k in ['jester_kit','makeMoonIo','MF_WITCHES','IO_BRIM','addKoreFaceVeil','window.WITCH_TEX','defStance(','FLYP','__M=','__ready','KORE_CLOTH','PALETTE','const MOVES','MOVES =']:
    ii=[m.start() for m in re.finditer(re.escape(k),s)]
    print(k,len(ii),ii[:12])
