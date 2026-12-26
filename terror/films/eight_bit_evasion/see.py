"""look at a song: one picture for every 8 seconds, low at the bottom, high at the top, brighter is louder. marks at the top: bars (long) and beats.
   python3 see.py SONG.wav FOLDER [ONE]        ONE is where bar 0 starts"""
import sys,json,subprocess,numpy as np,cv2
from scipy.signal import stft
SR=44100;hop=220;p,o=sys.argv[1:3];one=float(sys.argv[3]) if len(sys.argv)>3 else -.068;L=8.
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32);dur=len(x)/SR;E=np.geomspace(28,16000,361)
for n in range(int(np.ceil(dur/L))):
    s=n*L;q=x[max(int((s-.2)*SR),0):int((s+L+.2)*SR)];off=min(s,.2);Q=[]
    for w in(4096,1024):f,t,Z=stft(q,SR,nperseg=w,noverlap=w-hop,nfft=4096);S=np.abs(Z);i=np.interp((E[:-1]*E[1:])**.5,f,np.arange(len(f)));a=i.astype(int);b=np.maximum(np.interp(E[1:],f,np.arange(len(f))).astype(int),a+1);Q.append(np.stack([np.maximum(S[u]*(1-(j-u))+S[u+1]*(j-u),S[u:v].max(0)) for j,u,v in zip(i,a,b)]))
    m=min(q_.shape[1] for q_ in Q);k=np.clip((np.linspace(0,1,360)-.35)/.15,0,1)[:,None];D=20*np.log10(Q[0][:,:m]*(1-k)+Q[1][:,:m]*k+1e-6)+np.linspace(0,14,360)[:,None];D=np.clip((D+75)/62,0,1);W=1900;px=np.arange(W)/W*L;c=np.interp(px+off,np.arange(m)*hop/SR,np.arange(m));D=D[:,np.clip(c.astype(int),0,m-1)];D[:,px+s>dur]=0
    im=cv2.applyColorMap((cv2.resize(D[::-1],(W,900))*255).astype(np.uint8),cv2.COLORMAP_MAGMA);X=lambda t:int((t-s)/L*W)
    for j in range(int((s-one)/.5)-1,int((s+L-one)/.5)+2):
        t=one+j*.5
        if s<=t<s+L:cv2.line(im,(X(t),0),(X(t),34 if j%4==0 else 12),(255,255,255),2 if j%4==0 else 1);cv2.putText(im,f'{t:.2f}',(X(t)+4,30 if j%4==0 else 24),0,.5 if j%4==0 else .36,(255,255,255),1,16)
    for fr in(50,100,200,400,800,1600,3200,6400,12800):y=int((1-np.log(fr/28)/np.log(16000/28))*900);cv2.putText(im,str(fr),(2,y),0,.4,(120,255,120),1,16);cv2.line(im,(0,y),(W,y),(60,90,60),1)
    cv2.imwrite(f'{o}/see_{int(s):03d}.png',im)
