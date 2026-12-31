"""the block of repeating noise of scenes/planets/make08.py (nz), alone, so that galaxy.py can be read without the star files"""
import math
from numba import njit
@njit(fastmath=True,cache=True)
def nz(N,x,y,z):
    n=N.shape[0];x*=6.;y*=6.;z*=6.;i=math.floor(x);j=math.floor(y);k=math.floor(z);a=x-i;b=y-j;c=z-k;i=int(i)%n;j=int(j)%n;k=int(k)%n;i1=(i+1)%n;j1=(j+1)%n;k1=(k+1)%n
    return ((N[i,j,k]*(1-c)+N[i,j,k1]*c)*(1-b)+(N[i,j1,k]*(1-c)+N[i,j1,k1]*c)*b)*(1-a)+((N[i1,j,k]*(1-c)+N[i1,j,k1]*c)*(1-b)+(N[i1,j1,k]*(1-c)+N[i1,j1,k1]*c)*b)*a
