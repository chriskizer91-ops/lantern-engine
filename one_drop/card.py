"""the quiet card after the last picture: python3 card.py out.png     (texts of the credits: credits.json, a list of [subject, text])"""
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));W,H=1920,804;S=2
def font(name,size):
    import subprocess;f=subprocess.run(['fc-match','-f','%{file}',name],capture_output=True,text=True).stdout;return ImageFont.truetype(f,round(size*S))
def spaced(d,x,y,t,f,sp,fill):                      # letters set wide, centred on x
    w=[d.textlength(c,font=f)+sp*S for c in t];a=x-(sum(w)-sp*S)/2
    for c,v in zip(t,w):d.text((a,y),c,font=f,fill=fill,anchor='lm');a+=v
def wrap(d,t,f,w):
    o=[];l=''
    for q in t.split():
        if d.textlength((l+' '+q).strip(),font=f)>w:o.append(l);l=q
        else:l=(l+' '+q).strip()
    return o+[l]
def card(credits):
    I=Image.new('RGB',(W*S,H*S),(4,4,7));d=ImageDraw.Draw(I);spaced(d,W*S/2,104*S,'NOIZY STUDIO PRODUCTIONS',font('Inter:light',33),13,(232,214,184));f=font('Inter',14.5);b=font('Inter:medium',14.5)
    cols=3;gap=56*S;m=110*S;cw=(W*S-2*m-(cols-1)*gap)/cols;lh=20.5*S;B=[(k,wrap(d,t,f,cw)) for k,t in credits];n=[len(l)+2.1 for _,l in B];best=None
    for i in range(1,len(B)):
        for j in range(i+1,len(B)):
            q=max(sum(n[:i]),sum(n[i:j]),sum(n[j:]));best=min(best or (9e9,),(q,i,j))
    top=206*S
    for c,(a,z) in enumerate(((0,best[1]),(best[1],best[2]),(best[2],len(B)))):
        y=top;x=m+c*(cw+gap)
        for k,l in B[a:z]:
            d.text((x,y),k,font=b,fill=(214,178,120));y+=lh*1.05
            for q in l:d.text((x,y),q,font=f,fill=(158,156,164));y+=lh
            y+=lh*1.05
        assert y<(H-14)*S,f'column {c} is too long: {y/S:.0f}'
    return I.resize((W,H),Image.LANCZOS)
if __name__=='__main__':card(json.load(open(HERE+'/credits.json'))).save(sys.argv[1])
