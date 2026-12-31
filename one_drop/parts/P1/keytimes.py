"""the moments of the key pictures: evenly spaced in how much the picture grows"""
import numpy as np,math,path as W
def times(a,b,step):
    t=np.arange(a,b+.005,.01);l=np.array([math.log(W.at(x)['w']) for x in t]);n=max(1,round((l[-1]-l[0])/step));return [round(float(np.interp(v,l,t)),2) for v in np.linspace(l[0],l[-1],n+1)]
PLANT=[0.]+[t for t in times(2.7,14.1,.105) if t>2.8]+times(14.1,24.,.135)[1:]+times(24.,28.6,.20)[1:]
WOOD=sorted(times(14.1,20.,.17)+[19.67]+times(20.,28.6,.115)[1:])                                      # below 18 s the wood is so blurred that small pictures do
if __name__=='__main__':print(len(PLANT),PLANT,len(WOOD),WOOD,sep='\n');print(','.join(map(str,PLANT)));print(','.join(map(str,WOOD)))
