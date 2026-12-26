// find the beat: every possible tempo walks through the song at once, and the best-fitting walk wins
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
// act[T]: how much something starts in each frame (0..1). lo..hi: frames per beat. lam: how hard it is to change speed. prior[tau-lo].
int beats(const float*act,int T,int lo,int hi,float lam,const float*prior,int obsdiv,int*out){
  int nt=hi-lo+1,S=0;int*st=malloc(sizeof(int)*(nt+1));for(int i=0;i<nt;i++){st[i]=S;S+=lo+i;}st[nt]=S;
  float*v=malloc(4*S),*w=malloc(4*S);uint8_t*bk=malloc((size_t)T*nt);for(int i=0;i<nt;i++)for(int k=0;k<lo+i;k++)v[st[i]+k]=prior[i]-logf((float)(lo+i));
  float*tr=malloc(4*nt*nt);for(int a=0;a<nt;a++){float s=0;for(int b=0;b<nt;b++){tr[a*nt+b]=expf(-lam*fabsf((float)(lo+b)/(lo+a)-1.f));s+=tr[a*nt+b];}for(int b=0;b<nt;b++)tr[a*nt+b]=logf(tr[a*nt+b]/s+1e-30f);}
  for(int t=0;t<T;t++){float a=act[t];a=a<1e-4f?1e-4f:a>.9999f?.9999f:a;float on=logf(a),off=logf((1.f-a)/(obsdiv-1));
    for(int b=0;b<nt;b++){float m=-1e30f;int k=0;for(int x=0;x<nt;x++){float q=v[st[x+1]-1]+tr[x*nt+b];if(q>m){m=q;k=x;}}bk[(size_t)t*nt+b]=(uint8_t)k;w[st[b]]=m+prior[b]*.02f;}
    for(int b=0;b<nt;b++){int L=lo+b;float*W=w+st[b],*V=v+st[b];memcpy(W+1,V,4*(L-1));int B=L/obsdiv;if(B<1)B=1;for(int k=0;k<L;k++)W[k]+=k<B?on:off;}
    float*q=v;v=w;w=q;}
  int bi=0;float m=-1e30f;for(int i=0;i<S;i++)if(v[i]>m){m=v[i];bi=i;}int b=0;while(st[b+1]<=bi)b++;int k=bi-st[b],n=0;
  for(int t=T-1;t>=0;t--){if(k==0){out[n++]=t;b=bk[(size_t)t*nt+b];k=lo+b-1;}else k--;}
  free(st);free(v);free(w);free(bk);free(tr);return n;}
