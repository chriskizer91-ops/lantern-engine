# The ship's own painted pictures (windows, lamp drum, rudder, fins, hatch, brass band), the same pictures four times finer.
# in: a folder with parts_default.webp and band_default.webp (the data: pictures in airship-kit.js)   out: parts*.png and band*.png for lib/ship-in-film.js   use: MODELS=folder python3 build.py IN OUT
# The lines are redrawn by Real-ESRGAN (up.py), then the colours are pulled back onto the old picture so nothing drifts. What is brass, wood or lit glass is decided softly, not pixel by pixel.
import numpy as np,json,sys,os
from PIL import Image
from scipy import ndimage as nd
S=4;MODEL='realesrgan-x4plus'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grow(v,ok):
    i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);return v[tuple(i)]
def fine(rgb,up,wrap=False):
    h,w=rgb.shape[:2];src=np.concatenate([rgb[:,-24:],rgb,rgb[:,:24]],1) if wrap else rgb
    o=up(src,MODEL);W=src.shape[1];d=o.reshape(h,S,W,S,3).mean((1,3))
    e=nd.gaussian_filter(src-d,(1.6,1.6,0),mode='nearest');o=o+nd.zoom(e,(S,S,1),order=1,grid_mode=True,mode='nearest')
    if wrap:o=o[:,24*S:-24*S]
    return np.clip(o,0,1)
def tone(c):
    r,g,b=c[...,0],c[...,1],c[...,2];mx=c.max(-1);mn=c.min(-1);d=np.maximum(mx-mn,1e-6);sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    hue=np.where(mx==r,(g-b)/d*60,np.where(mx==g,(2+(b-r)/d)*60,(4+(r-g)/d)*60));hue=np.where(hue<0,hue+360,hue);return mx,sat,hue
def old_surface(c):
    mx,sat,hue=tone(c);lit=(mx>.88)&(sat>.5)&(hue>18)&(hue<58)&(c[...,1]>.55);br=~lit&(hue>28)&(hue<58)&(sat>.38)&(mx>.34)
    return lit,br,np.where(br,np.minimum(1,(sat-.3)*3)*.95,0),np.where(br,.34,np.where(lit,.3,.82)),np.where(lit,np.minimum(1,(mx-.82)*6),0)
def surface(c,panes,soft):
    # c the fine picture; panes 0..1 where the window openings are; soft (pixels) how far the brass sheen is evened out
    q=nd.gaussian_filter(c,(soft,soft,0),mode='nearest') if soft else c
    mx,sat,hue=tone(q);H=ss(20,32,hue)*(1-ss(56,64,hue))
    br=H*ss(.30,.44,sat)*ss(.28,.40,mx);L=ss(.82,.98,mx)*ss(.42,.60,sat)*ss(14,24,hue)*(1-ss(56,64,hue))
    m1,_,_=tone(c);P=panes*ss(.42,.62,c[...,1])*ss(.80,.93,c[...,0]);L=L*(1-panes)+P;br=br*(1-L)
    metal=br*np.clip((sat-.2)*2.6,0,1)*.95;rough=.82+(.34-.82)*br;rough=rough+(.30-rough)*L
    return metal,rough,L*np.clip((np.maximum(m1,mx)-.80)*6,0,1),L
def gild(c,panes):
    # the whitest glints on rivets and trim (not the glass) turned lilac under the evening sky: they keep a touch of the brass
    k=(1-panes)*ss(.62,.85,c.max(-1));c[...,2]=np.minimum(c[...,2],c[...,0]*(1-.42*k));c[...,1]=np.minimum(c[...,1],c[...,0]*(1-.13*k))
def normal(c,k,wrap):
    # same slopes as before: k is the old strength at the old size
    L=nd.gaussian_filter(c@np.array([.3,.59,.11]),1.5,mode='wrap' if wrap else 'nearest');k=k*S*.8
    P=np.pad(L,1,'edge')
    if wrap:P[1:-1,0]=L[:,-1];P[1:-1,-1]=L[:,0]
    dx=(P[1:-1,:-2]-P[1:-1,2:])*k;dy=(P[2:,1:-1]-P[:-2,1:-1])*k;l=np.sqrt(dx*dx+dy*dy+1);return np.stack([dx/l*.5+.5,dy/l*.5+.5,1/l*.5+.5],-1)
save=lambda a,f:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f,optimize=True)
# name: old place in the 1024 picture, new place in the finer one, openings of its windows (in its own measure)
PLAN={'windows2':((532,383,342,164),(8,8),[(66,38,120,132),(211,38,265,132)]),'hatch':((576,587,134,98),(366,8),[]),'fin':((284,383,236,166),(8,188),[]),
 'furnace':((386,587,178,156),(260,188),[(23,49,60,124),(112,49,152,124)]),'rudder':((852,6,158,218),(524,8),[]),'lantern':((716,6,124,236),(524,242),[(34,96,94,184)]),'windows3':((6,759,144,64),(8,370),[(17,15,41,52),(60,15,84,52),(103,15,127,52)])}
WH=(704,512)
def main(tex,out,up):
    im=np.asarray(Image.open(tex+'/parts_default.webp').convert('RGBA'))/255.;W,H=WH
    col=np.zeros((H*S,W*S,3));al=np.zeros((H*S,W*S));pan=np.zeros((H*S,W*S));oldc=np.zeros((H,W,3));rects={}
    for k,((x,y,w,h),(X,Y),wins) in PLAN.items():
        p=6;c=im[max(0,y-p):y+h+p,max(0,x-p):x+w+p];px,py=x-max(0,x-p),y-max(0,y-p);a=c[...,3];rgb=c[...,:3]
        solid=k in('windows2',   # the lamp drum keeps its open slits left and right, they belong to the ship as the client knows it; only their white fringe goes
         'windows3','hatch')
        core=nd.binary_erosion(a>.96,iterations=1,border_value=1)
        fl=grow(rgb,core);u=nd.gaussian_filter(core.astype(float),1.5);rgb=np.where(core[...,None],rgb,nd.gaussian_filter(fl,(1.5,1.5,0),mode='nearest'));f=fine(rgb,up) if k!='lantern' else nd.zoom(rgb,(S,S,1),order=1,grid_mode=True,mode='nearest')
        A=nd.zoom(np.clip(a,0,1),S,order=1,grid_mode=True,mode='nearest');A=nd.gaussian_filter(A,4.5);A=ss(.45,.85,A)
        if solid:A=np.ones_like(A)
        # room round the picture for the smaller copies of it
        g=7;y0,x0=py*S-g*S,px*S-g*S;ff=np.pad(f,((g*S,)*2,(g*S,)*2,(0,0)),'edge')[py*S:(py+h+2*g)*S,px*S:(px+w+2*g)*S];AA=np.pad(A,((g*S,)*2,(g*S,)*2),'edge')[py*S:(py+h+2*g)*S,px*S:(px+w+2*g)*S]
        sl=(slice((Y-g)*S,(Y+h+g)*S),slice((X-g)*S,(X+w+g)*S));col[sl]=ff;al[sl]=AA;oldc[Y:Y+h,X:X+w]=im[y:y+h,x:x+w,:3]
        for a0,b0,a1,b1 in wins:pan[(Y+b0)*S:(Y+b1)*S,(X+a0)*S:(X+a1)*S]=1
        rects[k]=dict(u0=X/W,v0=Y/H,u1=(X+w)/W,v1=(Y+h)/H,w=w,h=h)
    gild(col,nd.gaussian_filter(pan,3));m,r,g,L=surface(col,nd.gaussian_filter(pan,3),1.2);o=old_surface(oldc)
    for k,(_,(X,Y),_w) in PLAN.items():
        w,h=PLAN[k][0][2:];s=(slice(Y,Y+h),slice(X,X+w));t=(slice(Y*S,(Y+h)*S),slice(X*S,(X+w)*S));a=oldc[s].sum(-1)>0
        print(k,'lit',o[0][s].mean().round(3),L[t].mean().round(3),'metal',o[2][s].mean().round(3),m[t].mean().round(3),'rough',o[3][s].mean().round(3),r[t].mean().round(3),'glow',o[4][s].mean().round(3),g[t].mean().round(3))
    n=normal(col,3,False);G=col*g[...,None]
    # the lanterns keep their old picture as it was, only laid into the new sheet: they are always small, and with a finer one their white-hot middle turned grey in g4
    (x,y,w,h),(X,Y),_w=PLAN['lantern'];q=7;c=np.pad(im,((q,q),(q,q),(0,0)),'edge')[y:y+h+2*q,x:x+w+2*q];o=old_surface(c[...,:3]);l=np.pad(c[...,:3]@np.array([.3,.59,.11])*c[...,3],1,'edge');dx=(l[1:-1,:-2]-l[1:-1,2:])*3;dy=(l[2:,1:-1]-l[:-2,1:-1])*3;e=np.sqrt(dx*dx+dy*dy+1)
    big=lambda v:nd.zoom(v,(S,S)+(1,)*(v.ndim-2),order=1,grid_mode=True,mode='nearest');t=(slice((Y-q)*S,(Y+h+q)*S),slice((X-q)*S,(X+w+q)*S))
    col[t]=big(c[...,:3]);al[t]=big(c[...,3]);n[t]=big(np.stack([dx/e*.5+.5,dy/e*.5+.5,1/e*.5+.5],-1));m[t]=big(o[2]);r[t]=big(o[3]);G[t]=big(c[...,:3]*o[4][...,None])
    save(np.dstack([col,al]),out+'/parts.png');save(n,out+'/parts-n.png');save(np.dstack([np.ones_like(m),r,m]),out+'/parts-orm.png');save(G,out+'/parts-glow.png')
    b=np.asarray(Image.open(tex+'/band_default.webp').convert('RGB'))/255.;f=fine(b,up,True);gild(f,0);z=np.zeros(f.shape[:2])
    q=np.concatenate([f[:,-64:],f,f[:,:64]],1);m,r,g,L=surface(q,np.zeros(q.shape[:2]),2.0);m,r,L=m[:,64:-64],r[:,64:-64],L[:,64:-64];o=old_surface(b)
    print('band lit',o[0].mean().round(3),L.mean().round(3),'metal',o[2].mean().round(3),m.mean().round(3),'rough',o[3].mean().round(3),r.mean().round(3))
    save(f,out+'/band.png');save(normal(f,5,False),out+'/band-n.png');save(np.dstack([np.ones_like(m),r,m]),out+'/band-orm.png')
    print('places for ship-in-film.js',json.dumps(rects))
if __name__=='__main__':
    from up import up
    main(sys.argv[1],sys.argv[2],up)
