"""mine.cpp (the painter + sky, plates, mist, crystals, grain, smear) + sheer cloth (castpatch.py) + his wet eyes (from work/him/patch.py)  ->  wood.cpp"""
import os,re,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__));s=open(H+'/mine.cpp').read();t=H+'/_a';os.makedirs(t,exist_ok=True)
assert s.count('BONE,CRYS};')==1;open(t+'/in.cpp','w').write(s.replace('BONE,CRYS};','BONE};'));subprocess.check_call([sys.executable,H+'/castpatch.py',t+'/in.cpp',t]);s=open(t+'/wood.cpp').read().replace('BONE,SHEER,CLOTH};','BONE,SHEER,CLOTH,CRYS};')
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
h=open(H+'/himpatch.py').read()
def cut(a,b):i=h.index(a);return h[i:h.index(b,i)]
st='struct Eye{float c[3],R[9],rad,pupil,glow,wet;};struct Glint{float p[3],r,c[3],kind,rot,check;};static vector<Eye>EYS;static vector<Glint>GLI;static float CRISP=0;\n'+cut('static const Eye*eyeat','struct World;static bool blocked_')+cut('struct World;static bool blocked_','static inline float hg(float c,float g){""")')
r('static inline float hg(float c,float g){',st+'static inline float hg(float c,float g){')
r("static inline V refl(V d,V n){return d-n*(2*dot(d,n));}","static inline V refl(V d,V n){return d-n*(2*dot(d,n));}\nstatic bool blocked_(const World*w,V o,V d,float tn,float tf){return blocked(w,o,d,tn,tf);}")
r("else{S.em=S.alb*h.emi*V(s.gain[4]);if(S.kind==FUR)","else if(S.kind==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);S.alb=a;S.em=em*V(s.gain[4]);S.n=nd;S.spec=0;S.rough=1;}else{S.em=S.alb*h.emi*V(s.gain[4]);if(S.kind==FUR)")
r("if(k==CUBE)return h.col*h.E*.3183f+h.T*V(s.gain[3]);","if(k==CUBE)return h.col*h.E*.3183f+h.T*V(s.gain[3]);if(k==EYE&&EYS.size()){V a,em,nd,ns;eyelook(h.p,wo*-1.f,a,em,nd,ns);return a*(V(s.sky)*V(s.gain[1])*.5f)+em*V(s.gain[4]);}")
r("        c=T*c;float m=mx(c),lim=s.clampv*3;","        if(kind==EYE&&EYS.size()){const Eye*e=eyeat(h.p);V n=unit(h.p-V(e->c));float F=fres(dot(n,wo),.045f)*e->wet;c=c*(1-F*.8f)+vmin(view(w,h.p+n*6e-4f,refl(d,n),2e-4f,R),s.clampv)*F;if(CRISP<=0)c+=glints(w,h.p,d);}\n        c=T*c;float m=mx(c),lim=s.clampv*3;")
r("            sum+=C*(1-ks)+V(S0)*ks;}","            sum+=C*(1-ks)+V(S0)*ks;if(CRISP>0&&ok&&h.mat==-1-EYE&&EYS.size())sum+=glints(w,h.p,d);}")
r("if(ks>=1){sum+=V(S0);continue;}","if(ks>=1){sum+=V(S0);if(CRISP>0&&ok&&h.mat==-1-EYE&&EYS.size())sum+=glints(w,h.p,d);continue;}")   # the glint stays lit when the eye is a little out of focus
s=s.rstrip();assert s.endswith('}');s=s[:-1]+"void wood_eyes(int n,const float*r,int m,const float*g,float crisp){EYS.assign((const Eye*)r,(const Eye*)r+n);GLI.assign((const Glint*)g,(const Glint*)g+m);CRISP=crisp;}\n}\n"
open(H+'/wood.cpp','w').write(s)
