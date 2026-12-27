"""ISPC does not see a variable declared earlier in the same statement: give every one its own"""
import re,sys,os;from where import BUILD
s=open('paint.ispc').read();o=[];i=0;n=len(s);T=re.compile(r'((?:uniform )?(?:float|int|f3|f4|bool|unsigned int) )(?=[A-Za-z_])')
dep=0;start=True
while i<n:
    c=s[i]
    if s.startswith('//',i):
        j=s.index('\n',i);o.append(s[i:j]);i=j;continue
    if c=='#':
        j=s.index('\n',i);o.append(s[i:j]);i=j;continue
    if start and dep==0:
        m=T.match(s,i)
        if m and not s.startswith('struct',i):
            j=m.end();d=0;parts=[];k=j
            while True:
                ch=s[k]
                if ch in '([{':d+=1
                elif ch in ')]}':d-=1
                elif ch==',' and d==0:parts.append(s[j:k]);j=k+1
                elif ch==';' and d==0:parts.append(s[j:k]);break
                elif ch=='{' :pass
                k+=1
                if d<0:parts=None;break
            if parts and len(parts)>1 and all('=' in p for p in parts):
                o.append(' '.join(m.group(1)+p+';' for p in parts));i=k+1;continue
    o.append(c)
    if c=='(':dep+=1
    elif c==')':dep-=1
    if not c.isspace():start=c in ';{}' or (c==')' and False)
    i+=1
open(BUILD+'paint.ispc','w').write(''.join(o))
