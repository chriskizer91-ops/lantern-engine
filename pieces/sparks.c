// sparks: a picture turned into evenly scattered points (the ink of an old newspaper photograph, laid out so that no two dots clump)
#include <stdint.h>
#include <math.h>
// d: how many points each little square wants, 0..1.  returns how many were put down, rows of x y
int stipple(float*d,int W,int H,int most,float*o){int n=0;uint32_t s=1234567;
    for(int y=0;y<H;y++){int r=y&1;for(int q=0;q<W;q++){int x=r?W-1-q:q,e=r?-1:1;float v=d[y*W+x];s=s*1664525u+1013904223u;float j=((s>>8)&0xffff)/65536.f-.5f;int on=v>.5f+j*.35f;float k=v-on;
        if(on&&n<most){s=s*1664525u+1013904223u;o[2*n]=x+.5f+(((s>>8)&0xffff)/65536.f-.5f)*.8f;s=s*1664525u+1013904223u;o[2*n+1]=y+.5f+(((s>>8)&0xffff)/65536.f-.5f)*.8f;n++;}
        if(x+e>=0&&x+e<W)d[y*W+x+e]+=k*7/16;if(y+1<H){if(x-e>=0&&x-e<W)d[(y+1)*W+x-e]+=k*3/16;d[(y+1)*W+x]+=k*5/16;if(x+e>=0&&x+e<W)d[(y+1)*W+x+e]+=k*1/16;}}}
    return n;}
