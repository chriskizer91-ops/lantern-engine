"""P2: the whole part very small, six pictures a second, to judge the movement.   python3 small.py outdir [T0 T1]   then strips of it: small.jpg"""
import sys,os,cv2,numpy as np,wood,film
o=sys.argv[1];a=float(sys.argv[2]) if len(sys.argv)>2 else 27.6;b=float(sys.argv[3]) if len(sys.argv)>3 else 58.6;m0=wood.mist
wood.mist=lambda K,b,w,col,gx=0,gy=0,nz=0,nm=0,bg=.70:m0(K,b,w,col,*((gx,gy,nz,nm) if gx==480 else (120,50,60,2)),bg)
for n in film.span('P2'):
    if n%4 or not a<=n/24<=b or os.path.exists(f'{o}/{n:05d}.png'):continue
    cv2.imwrite(f'{o}/{n:05d}.png',wood.picture(n/24,240,spp=1,test=True)[...,::-1])
