"""how every film is signed: NOIZY STUDIO PRODUCTIONS, letters far apart, the light going down as the name comes up.
   S=Sign(1920,1080); picture=S.on(picture,T,a,b)      a..b: from when to when, in seconds of the film"""
import os,numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
class Sign:
    def __init__(s,W,H,text='NOIZY STUDIO PRODUCTIONS',size=.041,track=.40):
        z=int(H*size);n='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf';f=ImageFont.truetype(n,z) if os.path.exists(n) else ImageFont.truetype(HERE+'/../fonts/cg600.ttf',int(z*1.25));s.W,s.H=W,H;x=0;o=[];pad=z//3
        for c in text:
            w=f.getlength(c)
            if c!=' ':im=Image.new('L',(int(w)+2*pad,int(z*1.4)+2*pad));ImageDraw.Draw(im).text((pad,pad),c,font=f,fill=255);o.append((x+w/2,im))
            x+=w+z*track
        s.L=[(q-(x-z*track)/2,im) for q,im in o]
    def on(s,im,T,a,b,y=.5):
        if T<a-.5:return im
        k=ss(a,a+.7,T)*(1-ss(b-.6,b,T))*.92;d=ss(a-.5,a+.8,T);p=im.astype(np.float32);p=255*np.clip(p/255,0,1)**(1+1.1*d)*(1-.14*d)
        for x,l in s.L:
            w,h=l.size;cx,cy=s.W/2+x*(1+.02*(T-a)),s.H*y;x0,y0=int(np.floor(cx-w/2)),int(np.floor(cy-h/2));m=np.asarray(l.transform((w+1,h+1),Image.AFFINE,(1,0,-(cx-w/2-x0),0,1,-(cy-h/2-y0)),Image.BICUBIC),np.float32)[...,None]/255*k;q=p[y0:y0+h+1,x0:x0+w+1];q+=(246-q)*m
        return (p+.5).clip(0,255).astype(np.uint8)
