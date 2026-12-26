"""a picture of a piece of music: pitch upwards, time to the right, loudness underneath.   python3 tools/see_music.py out.jpg a.wav b.wav …"""
import sys,numpy as np,cv2
from scipy.io import wavfile
from scipy.signal import stft
R=[]
for f in sys.argv[2:]:
    sr,x=wavfile.read(f);x=x.astype(np.float32).mean(1)/32768;F,T,S=stft(x,sr,nperseg=8192,noverlap=8192-480);P=np.abs(S);m=np.arange(24,108,.25);q=440*2**((m-69)/12);I=np.stack([np.interp(q,F,P[:,i]) for i in range(P.shape[1])],1);I=np.clip((20*np.log10(I+1e-7)+92)/60,0,1);w=1500;I=cv2.resize(I[::-1],(w,336));im=cv2.applyColorMap((I*255).astype(np.uint8),cv2.COLORMAP_MAGMA)
    for o in range(24,108,12):y=int((108-o)/84*336);cv2.line(im,(0,y),(w,y),(90,90,90),1);cv2.putText(im,f'C{o//12-1}',(3,y-3),0,.4,(230,230,230),1,16)
    e=np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same'))[::len(x)//w][:w];db=20*np.log10(e+1e-6);L=np.zeros((90,w,3),np.uint8)
    for i,v in enumerate(db):cv2.line(L,(i,89),(i,int(np.clip(89-(v+60)*1.5,0,89))),(120,200,90),1)
    for s in range(int(len(x)/sr)+1):p=int(s*sr/len(x)*w);cv2.line(im,(p,0),(p,336),(70,70,70),1);cv2.putText(L,str(s),(p+2,12),0,.4,(255,255,255),1,16)
    cv2.putText(im,f.split('/')[-1],(60,24),0,.7,(255,255,255),2,16);R+=[im,L];print(f.split('/')[-1],'length',round(len(x)/sr,2),'loudness',round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1),'dB  quietest',round(float(np.sort(db)[20]),1),' stereo peak ok')
cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
