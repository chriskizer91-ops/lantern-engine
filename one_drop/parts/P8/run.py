"""the frames of P8.   python3 run.py [i/n] [from:to] [again]     missing frames only, unless again.   python3 run.py small   → the whole part tiny, as a film strip in data/parts/P8/small"""
import os,sys,time
HERE='/home/user/lantern-engine/one_drop';sys.path[:0]=[HERE+'/parts/P8',HERE]
import film,cv2,numpy as np;from path import look,ss
JOIN=(228.2,229.2)                                                                                                  # the painted comb and Blender's comb are the same lenses in the same places
def light(T):
    a=ss(*JOIN,T);I=0
    if a<1:import lights;I=lights.picture(T)
    if T>227.2:
        import weave;G=weave.light(T)
        if a>=1:return G
        # the loose scales on the eye come in from the edge of the frame by themselves, they do not fade in
        zo=film.W/960;g=cv2.GaussianBlur(G,(0,0),1.*zo);m=np.clip((g[...,2]/(g[...,0]+1e-4)-.42)/.2,0,1)*np.clip((g.mean(-1)-.018)/.02,0,1);m=np.minimum(cv2.GaussianBlur(cv2.dilate(m,np.ones((2*round(zo)+1,)*2,np.uint8)),(0,0),1.2*zo),1)*ss(227.2,227.5,T);a=np.maximum(a,m)[...,None].astype(np.float32);I=I*(1-a)+G*a
    return I
def picture(T):return film.look(light(T),**look(T))
if __name__=='__main__':
    A=sys.argv[1:];i,n=(int(x) for x in next((a for a in A if '/' in a),'0/1').split('/'));r=next((a for a in A if ':' in a),None);lo,hi=(float(x) for x in r.split(':')) if r else (0,999);F=[f for f in film.span('P8') if lo<=film.at(f)<=hi];t0=time.time();lim=float(os.environ.get('MINUTES','9'))*60
    if 'small' in A:
        d=HERE+'/data/parts/P8/small';os.makedirs(d,exist_ok=True)
        for f in F[::4]:cv2.imwrite(f'{d}/{f:05d}.jpg',cv2.resize(picture(film.at(f)),(240,100),interpolation=cv2.INTER_AREA)[...,::-1])
        sys.exit()
    F=np.array_split(F,n)[i] if n>1 else F;k=0
    for f in F:
        f=int(f)
        if film.have('P8',f) and 'again' not in A:continue
        if film.FINAL and film.at(f)>227.2 and 'anyway' not in A:
            import weave;q=weave.lacking(film.at(f))
            if q:print(f,'needs first:',q);continue
        if time.time()-t0>lim:print('time is up at',film.at(f));break
        film.save('P8',f,picture(film.at(f)));k+=1
    print(k,'frames',round(time.time()-t0),'s, processor',round(time.process_time()))
