"""python3 join.py SKYDIR WOODDIR W FPS out.mp4 [crf]   the dive, the flight, the words over the sky, the song"""
import sys,os,math,subprocess,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
sky,wood,W,fps,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];crf=sys.argv[6] if len(sys.argv)>6 else '19';H=W*9//16//2*2
FT=os.path.dirname(os.path.abspath(__file__))+'/../../../fonts/cg600.ttf';ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(max((x-a)/(b-a),0.),1.))
def board(text,size):
    F=ImageFont.truetype(FT,int(size*W/1280));im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);L=text.split('\n');lh=size*1.18*W/1280;y=H*.80-lh*len(L)/2
    for l in L:d.text((W*.075,y),l,font=F,fill=255,features=['lnum']);y+=lh
    return np.asarray(im).astype(np.float32)/255
B=board('Aethermoor. 166 islands.\nWe are looking for one wood.',58);A0,B0=4.0,9.3
def rd(d,i):
    f=f'{d}/f{i:05d}.jpg';g=cv2.imread(f);return cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA) if g is not None and g.shape[1]!=W else g
PALE=(226,214,220);last=None;p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',os.environ.get('SONG','two_minutes.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf',crf,'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE);miss=0
for i in range(120*fps):
    T=i/fps;w=ss(17.95,18.95,T);g=None
    if T<17.9:g=rd(sky,i)
    if T>=17.9:h=rd(wood,i);g=None if h is None else (np.full_like(h,1)*np.float32(PALE)*(1-w)+h.astype(np.float32)*w).astype(np.uint8)
    elif g is not None and T>17.3:k=ss(17.4,17.85,T);g=np.minimum(g.astype(np.float32),255*(1-k)+np.float32(PALE)*k).astype(np.uint8)
    if g is None:miss+=1;g=last if last is not None else np.zeros((H,W,3),np.uint8)
    last=g;x=g
    if A0<=T<B0:
        k=ss(A0,A0+.9,T)*(1-ss(B0-.9,B0,T));z=1+.012*(T-A0);M=np.float32([[z,0,W*.075*(1-z)],[0,z,H*.80*(1-z)]]);t=cv2.warpAffine(B,M,(W,H));s1=W/1280;sh=np.clip(cv2.GaussianBlur(t,(0,0),11*s1)*1.7+cv2.GaussianBlur(t,(0,0),2.4*s1)*.7,0,.7)[...,None]*k;x=x*(1-sh);x=x*(1-t[...,None]*k)+t[...,None]*k*np.float32([228,243,250])
    x=np.asarray(x,np.float32)*ss(0,1.4,T)*(1-ss(119.2,119.95,T));p.stdin.write(np.clip(x,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print(out,'missing',miss)
