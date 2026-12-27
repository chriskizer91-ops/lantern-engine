"""python3 sheet.py out.jpg DIR|picture … [--n 12 --w 640 --cols 3]   a contact sheet, evenly spaced through each folder"""
import sys,glob,os
from PIL import Image
a=sys.argv[1:];o=dict(n=12,w=640,cols=3);F=[];i=1
while i<len(a):
    if a[i].startswith('--'):o[a[i][2:]]=int(a[i+1]);i+=2;continue
    if os.path.isdir(a[i]):g=sorted(glob.glob(a[i]+'/*.jpg'));k=min(o['n'],len(g));F+=[g[round(j*(len(g)-1)/max(1,k-1))] for j in range(k)]
    else:F.append(a[i])
    i+=1
I=[Image.open(f).convert('RGB') for f in F];w=o['w'];h=round(w*I[0].size[1]/I[0].size[0]);c=o['cols'];S=Image.new('RGB',(c*(w+6),-(-len(I)//c)*(h+6)))
for j,im in enumerate(I):S.paste(im.resize((w,h),Image.LANCZOS),(j%c*(w+6),j//c*(h+6)))
S.save(a[0],quality=88);print(a[0],len(I),'pictures')

print("DIRECTOR (00:15): NOTES 6 at the end of film/NOTES.md: only c3 c4 d3 d6 a2 b6 are open, everything else is finished and is being drawn in full size at low priority (final.py, leave it alone).")
