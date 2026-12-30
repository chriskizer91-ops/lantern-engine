"""the finished pictures.   python3 final.py A B [DIR]   draws pictures number A … B-1 (24 a second, number = time x 24, the Hollow is 430 … 2879) into DIR as f00000.png, carries on where it stopped
   python3 final.py piece A B DIR out.mkv     packs them without loss of anything one can see"""
import sys,os,subprocess
W,H,FPS=1920,1080,24
BIG=dict(moments=4,spp=2,lit=(1280,720),looks=1,draw=(2560,1440));STILL=dict(moments=4,spp=2,lit='full',looks=1)
def still(T):
    """still water seen from above needs its light at full size (1); everything else is drawn larger, with its light at 1280 x 720 (0). in between both are mixed, so nobody sees the change"""
    s=lambda a,b:min(max((T-a)/(b-a),0.),1.)
    return s(28.5,29.5) if T<40.31 else s(103.5,104.5) if 60<T<107.38 else 0.
def draw(S_,W_,T):
    k=still(T);import numpy as np;g=[(q,S_.fine(W_,T,W,H,**r)) for q,r in((1-k,BIG),(k,STILL)) if q>0];return g[0][1] if len(g)==1 else np.clip(g[0][0]*g[0][1].astype(np.float32)+g[1][0]*g[1][1]+.5,0,255).astype(np.uint8)
def main():
    if sys.argv[1]=='piece':
        a,b,d,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];miss=[f for f in range(a,b) if not os.path.exists(f'{d}/f{f:05d}.png')];assert not miss,('missing',miss[:9],len(miss))
        subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-start_number',str(a),'-i',f'{d}/f%05d.png','-frames:v',str(b-a),'-c:v','libx264','-preset','medium','-crf','9','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',o],check=True);print(o,os.path.getsize(o)//1000000,'MB');return
    from fly import way,Stage,corridor,cv2;import time
    a,b=int(sys.argv[1]),int(sys.argv[2]);d=sys.argv[3] if len(sys.argv)>3 else 'out/final';os.makedirs(d,exist_ok=True);W_=way();S_=Stage(corridor(W_));t=time.time();n=0
    for f in range(a,b):
        o=f'{d}/f{f:05d}.png'
        if os.path.exists(o):continue
        g=draw(S_,W_,f/FPS);cv2.imwrite(o+'.part.png',g[...,::-1],[16,3]);os.rename(o+'.part.png',o);n+=1;print(f,n,f'{(time.time()-t)/n:.1f}s a picture',flush=True)
    print('done',a,b,flush=True)
if __name__=='__main__':main()
