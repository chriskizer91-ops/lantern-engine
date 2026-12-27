"""The music of the film SALT PAN: thirty seconds out of "Pan".   python3 drive/films/saltpan.py Pan.mp3 out/saltpan/saltpan.wav
Bars 64 to 71 (flute, the rise, the held breath), then bars 76 to 81 (the last six of the peak), then the song lets go, with one deep hit under the name. The two parts
meet where the bass is silent, 16 ms before the drum. T(k): the start of bar k of the whole song."""
import numpy as np,subprocess,sys
src,out=sys.argv[1:3];sr=48000;bar=1.96276;T=lambda k:.4004+k*bar;L=30.6
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(np.float64)
n=int(L*sr);o=np.zeros((n,2));t=np.arange(n)/sr;cut=T(72)-T(64)
g=np.clip((t-(cut-.022))/.016,0,1);ca,cb=np.cos(g*np.pi/2),np.sin(g*np.pi/2)          # the join: 16 ms, over before the drum comes
A=a[int(round(T(64)*sr)):][:n];B=a[int(round((T(76)-cut)*sr)):][:n];o=A*ca[:,None]+B*cb[:,None]
end=cut+T(82)-T(76)                                                                       # the name
# one deep hit: the drum and bass of bar 76, everything over 150 Hz taken off
x=a[int(round(T(76)*sr)):][:int(1.6*sr)];F=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/sr);F*=(1/(1+(f/150)**6))[:,None];h=np.fft.irfft(F,len(x),axis=0);q=np.arange(len(h))/sr;h*=(np.exp(-np.maximum(q-.25,0)*2.6)*np.clip((1.6-q)/.4,0,1))[:,None]
i=int(round(end*sr));m=min(len(h),n-i);o[i:i+m]+=h[:m]*1.05
o*=(np.clip(t/.25,0,1)*np.clip((L-.05-t)/1.9,0,1)**1.3)[:,None];p=np.abs(o).max();o*=min(1,.97/p)
print('join',round(cut,3),'name',round(end,3),'length',L,'peak',round(p,3),'source peak',round(np.abs(a).max(),3))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','pcm_s24le',out],input=o.astype('<f4').tobytes(),check=True)
