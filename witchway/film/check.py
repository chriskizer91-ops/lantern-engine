"""before the long render: is anything in front of the lens, does the light jump?   python3 film/check.py [every nth picture] [shots 3,9]"""
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
st=int(sys.argv[1]) if len(sys.argv)>1 else 4; F=film.Film(.3,False,(192,82)); bad=0
for n in ([int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(film.CUT)-1)):
    R=[]
    for i in range(int(np.ceil(film.CUT[n]*24)),int(np.ceil(film.CUT[n+1]*24)),st):
        x,a=F.light(i/24,spp=1,clean=2,keep=0,half=0,more=1,seed=i); d=a[...,6]; R.append((i/24,np.quantile(d,.002),(d<.45).mean(),np.log(x.mean(-1).clip(1e-4)).mean()))
    R=np.array(R); j=np.abs(np.diff(R[:,3])).max(); w=R[R[:,2].argmax()]; print(f'shot {n}: nearest thing {R[:,1].min():.2f} m, closer than 45 cm on at most {100*w[2]:.0f}% of the picture (at {w[0]:.2f} s), biggest change of light {j:.2f}',flush=True)
