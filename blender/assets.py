from lib import *
def strip(b,P,w,h,mi=0,n=9,seed=0,lump=.35):
    """a ridge of snow lying along a line of points"""
    P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];m=max(4,int(L[-1]/.035));t=np.linspace(0,L[-1],m);Q=np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;S=np.stack([T[:,1],-T[:,0],np.zeros(m)],1);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9
    k=1+(fbm2(t*4.3+seed*7.1,t*0+seed,4,seed)-.5)*2*lump;e=np.clip(np.minimum(t,L[-1]-t)/max(.05,w*.55),0,1);e=np.sqrt(1-(1-e)**2);a=np.linspace(0,np.pi,n);V=Q[:,None]+S[:,None]*(np.cos(a)*w*.5)[None,:,None]*(.55+.45*e*np.clip(k,.6,1.3))[:,None,None];V[:,:,2]+=np.sin(a)[None]**.8*h*(k*e)[:,None]-.004
    i=np.arange(m*n).reshape(m,n);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)[:,::-1];b.add(V.reshape(-1,3),F,mi)
def blob(b,p,r,h,mi=0,seed=0,n=22,m=9):
    a=np.arange(n)/n*TAU;q=np.linspace(0,1,m);R=r*(1+(fbm2(np.cos(a)*1.4+seed,np.sin(a)*1.4+seed,3,seed)-.5)*.7);V=[];
    for k in q:rr=R*np.cos(k*np.pi/2)**.7;V.append(np.stack([p[0]+np.cos(a)*rr,p[1]+np.sin(a)*rr,np.full(n,p[2]+h*np.sin(k*np.pi/2))],1))
    V=np.concatenate(V);i=np.arange(n*m).reshape(m,n);j=np.roll(i,-1,1);b.add(V,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),mi)
def log(b,p0,p1,r,mi,emi,seed,n=16):
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);k=max(4,int(L/.09));t=np.linspace(0,1,k);d=(p1-p0)/L;P=p0+np.outer(t*L,d);R=r*(1+(fbm2(t*L*1.7+seed*3.1,t*0+seed,3,seed)-.5)*.16);V,F=tube(P,R,n,False);nz=(fbm3(np.c_[V[:,0]*1.2+seed,V[:,1]*1.2,V[:,2]*1.2]*np.array([1+3*abs(d[1]),1+3*abs(d[0]),4]),4,seed)-.5)[:,None];C=np.repeat(P,n,0);V=V+(V-C)*nz*.22;a=(seed*.6180339)%1;b.add(V,F,mi,a)
    for e,s in((0,-1),(k-1,1)):
        ring=V[e*n:(e+1)*n];c=ring.mean(0);W=[c+d*s*.012];Q=[c+(ring-c)*.5+d*s*.012,ring];VV=np.r_[W,Q[0],Q[1]];i=np.arange(n);j=(i+1)%n;FF=np.r_[np.stack([np.zeros(n,int),1+i,1+j,1+j],-1),np.stack([1+i,1+n+i,1+n+j,1+j],-1)];b.add(VV,FF if s<0 else FF[:,::-1],emi,a)
def plank(b,c,s,mi,rot=None,seed=0,j=.004):
    r=np.random.default_rng(seed);V,F=box((0,0,0),s);V=V+r.normal(size=V.shape)*j;V=V if rot is None else V@np.asarray(rot).T;b.add(V+np.asarray(c),F,mi,r.random())
def icicles(b,p0,p1,n,mi,seed,lo=.08,hi=.5):
    r=np.random.default_rng(seed);p0=np.array(p0,float);p1=np.array(p1,float)
    for i in range(n):
        t=r.random();c=vn2(np.array([t*9+seed]),np.array([.5]),seed)[0]
        if c<.36:continue
        L=lo+(hi-lo)*(c-.36)/.64*(.35+.65*r.random())**1.5;q=p0+(p1-p0)*t;k=np.linspace(0,1,8);b.add(*tube(np.c_[np.full(8,q[0])+np.sin(k*7+i)*.003,np.full(8,q[1])+np.cos(k*5+i)*.003,q[2]-k*L],(.011+.022*L)*(1-k)**.75*(1+.13*np.sin(k*34+i))+.0012,7),mi)
def window(b,g,c,w,h,mis,rot,seed,frost=True):
    """frame, bars, sill with snow; the glowing pane goes to g"""
    wood,snow,cloth=mis;R=np.asarray(rot);T=lambda q:np.asarray(c)+R@np.asarray(q,float)
    for x in(-1,1):plank(b,T((x*(w/2+.05),-.03,0)),(.11,.12,h+.22),wood,R,seed+x+5)
    for z in(-1,1):plank(b,T((0,-.035,z*(h/2+.05))),(w+.26,.14,.11),wood,R,seed+z+9)
    plank(b,T((0,-.02,0)),(.045,.06,h),wood,R,seed+20)
    for z in(-.17,.17):plank(b,T((0,-.02,z*h*1.02)),(w,.06,.04),wood,R,seed+21)
    plank(b,T((0,-.10,-h/2-.12)),(w+.36,.24,.06),wood,R,seed+22);strip(b,[T((-w/2-.14,-.11,-h/2-.09)),T((w/2+.14,-.11,-h/2-.09))],.21,.11,snow,seed=seed)
    # snow caught in the corners of the panes
    if frost:
        for sx in(-1,1):blob(b,T((sx*w*.42,-.01,-h/2+.0)),w*.13,h*.16,snow,seed+sx+3,14,6)
    V,F=box((0,0,0),(w,.012,h));g.add(V@R.T+T((0,.035,0)),F,0)
    for x in(-1,1):  # curtains, seen from outside
        n=12;xs=np.linspace(0,1,n);zz=np.linspace(-1,1,8);VV=[]
        for z in zz:
            ww=w*(.17+.11*z*z*(z>0)+.05*(1-z)/2);VV.append(np.stack([x*(w/2-xs*ww),.028-.012*np.sin(xs*19),np.full(n,z*h/2)],1))
        b.add(np.concatenate(VV)@R.T+T((0,0,0)),grid(8,n),cloth,.5)
def roofsnow(b,mi,W,D,rise,eave,th,seed,over=.16,side=1,z0=0,y0=0,nu=150,nv=70):
    """a quilt of snow on one slope; ridge along y at x=0, falling toward side*x"""
    u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);U,Vv=np.meshgrid(u,v,indexing='ij');y=y0-D/2-over+(D+2*over)*U;s=Vv*1.0;x=s*(W/2+over*1.35);z=z0+rise*(1-x/(W/2));eu=np.minimum(U,1-U)*(D+2*over);ev=(1-Vv)*(W/2);e=np.sqrt(np.clip(1-(1-np.clip(eu/.20,0,1))**2,0,1))*np.sqrt(np.clip(1-(1-np.clip(ev/.24,0,1))**2,0,1))
    n=fbm2(y*.9+seed*3,x*.9+seed,4,seed)-.5;n2=fbm2(y*4+seed,x*4,3,seed+5)-.5;t=th*(1+n*.75+n2*.16)*e;ly=np.clip((x-(W/2-.1))/(over*1.3),0,1);wav=(fbm2(y*2.1+seed*5,y*0+3,3,seed+8)-.35);dr=ly**2*(.10+.22*np.clip(wav,0,1));nx=rise/math.hypot(rise,W/2);nz=(W/2)/math.hypot(rise,W/2);top=np.stack([side*(x+nx*t*.55),y,z+nz*t+.02-dr],-1);bot=np.stack([side*(x-ly*.02),y,z+.012-dr*1.15-.03*ly],-1)
    V=np.r_[top.reshape(-1,3),bot.reshape(-1,3)];G=grid(nu,nv);o=nu*nv;f=G if side<0 else G[:,::-1];i=np.arange(o).reshape(nu,nv);E=[]
    for a in(i[0],i[-1]):E.append(np.stack([a[:-1],a[1:],a[1:]+o,a[:-1]+o],-1))
    for a in(i[:,0],i[:,-1]):E.append(np.stack([a[:-1],a[1:],a[1:]+o,a[:-1]+o],-1))
    b.add(V,np.r_[f[:,::-1],f+o,np.concatenate(E)],mi)
def cabin(name,W=6.4,D=7.2,Hw=2.55,rise=2.9,porch=2.0,seed=1,glow='cabin',door='door',cur='red',lit=9.,chim=1,snowth=.42):
    """gable faces -y. returns list of objects, all parented to an empty at the middle of the front wall"""
    r=np.random.default_rng(seed);b=B();g=B();sn=B();M=['log','endgrain','plank','oldwood','stone','snowt','shingle','iron',cur,door,'greenleaf','gold','straw'];I={k:i for i,k in enumerate(M)}
    lr=.135;nl=int(Hw/(lr*1.86));zs=[.42+lr+i*lr*1.86 for i in range(nl)];top=zs[-1]+lr;hw=W/2;dw,dh=1.02,2.05;wx=hw*.56;ww,wh=1.05,1.0;wz=.42+1.45
    def cut(z,opens):  # spans of a wall left between openings
        S=[(-hw-.32,hw+.32)]
        for a,c,z0,z1 in opens:
            if z0-lr*.6<z<z1+lr*.6:S=[q for s in S for q in((s[0],min(s[1],a)),(max(s[0],c),s[1])) if q[1]-q[0]>.12]
        return S
    op=[(-dw/2,dw/2,0,.42+dh),(-wx-ww/2,-wx+ww/2,wz-wh/2,wz+wh/2),(wx-ww/2,wx+ww/2,wz-wh/2,wz+wh/2)];k=0
    for z in zs:
        for x0,x1 in cut(z,op):k+=1;log(b,(x0,0,z),(x1,0,z),lr*(.94+.12*r.random()),0,1,seed*50+k)
        for sx in(-1,1):
            k+=1;so=[(-D*.5-.55,-D*.5+.55,wz-wh/2,wz+wh/2)] if sx else []
            zz=z+lr*.93
            if wz-wh/2-lr<zz<wz+wh/2+lr:log(b,(sx*hw,-.32,zz),(sx*hw,D*.5-.55,zz),lr,0,1,seed*50+k);log(b,(sx*hw,D*.5+.55,zz),(sx*hw,D+.3,zz),lr,0,1,seed*50+k+400)
            else:log(b,(sx*hw,-.32-.1*r.random(),zz),(sx*hw,D+.32,zz),lr,0,1,seed*50+k)
    plank(b,(0,D,Hw/2+.4),(W,.2,Hw),2,None,seed);
    # gable
    n=int(W/.21)
    for i in range(n):
        x=-hw+(i+.5)*W/n;h=(1-abs(x)/hw)*rise
        if h>.12:plank(b,(x,-.02+r.normal()*.008,top+h/2-.05),(W/n*.95,.06,h+.1),2,None,seed*77+i,.006);plank(b,(x,D,top+h/2),(W/n,.06,h),2,None,seed*78+i)
    plank(b,(0,-.05,top+.02),(W+.5,.22,.20),3,None,seed+3)
    z=top+rise*.42;window(b,g,(0,-.03,z),.72,.78,(3,5,8),np.eye(3),seed*9+1)
    for sx in(-1,1):window(b,g,(sx*wx,-.06,wz),ww,wh,(3,5,8),np.eye(3),seed*9+5+sx)
    for sx in(-1,1):window(b,g,(sx*(hw+.06),D*.5,wz),1.0,wh,(3,5,8),rotz(sx*np.pi/2),seed*9+15+sx)
    # door
    for i in range(5):plank(b,(-dw/2+.1+i*.205,-.03,.42+dh/2),(.198,.07,dh),9,None,seed+i+60)
    for zz in(.85,2.05):plank(b,(-.12,-.075,zz),(.72,.02,.07),7)
    for x in(-1,1):plank(b,(x*(dw/2+.07),-.05,.42+dh/2),(.16,.2,dh+.1),3,None,seed+x+70)
    plank(b,(0,-.05,.42+dh+.08),(dw+.44,.22,.17),3,None,seed+71);b.add(*tube([(.36,-.10,1.42),(.36,-.15,1.42),(.36,-.15,1.30)],.013,6),11)
    a=np.linspace(0,TAU,240);wr=.30+r.normal(size=240)*.03
    P=np.c_[np.cos(a)*.30,np.full(240,-.10),1.98+np.sin(a)*.30];D0=np.c_[np.cos(a)*r.normal(size=240)*1+r.normal(size=240)*.7,-abs(r.normal(size=240)),np.sin(a)*r.normal(size=240)+r.normal(size=240)*.7];Pn=np.repeat(P,9,0)+r.normal(size=(2160,3))*.012;V,F,A=needles(Pn,np.repeat(D0,9,0)+r.normal(size=(2160,3))*.6,None,.085,.010,seed);b.add(V,F,10,A)
    for q in range(9):V,F=ico(2);an=q/9*TAU;b.add(V*.026+np.array([math.cos(an)*.30,-.16,1.98+math.sin(an)*.30]),F,8)
    # roof
    ov=.55;for_=[(D+ov+.25,(D-ov+.25)/2)];sl=math.hypot(hw+.45,rise*(hw+.45)/hw);ang=math.atan2(rise,hw)
    for sx in(-1,1):
        nr=int(sl/.24)
        for i in range(nr):
            t=(i+.5)/nr;x=(hw+.45)*t;zt=top+rise-x*rise/hw+.06;w=0
            if t<.80 and i%2:continue
            y=-ov
            while y<D+.35:
                w=.13+.12*r.random()
                if t>.80 or y<-ov+.6:V,F=box((0,0,0),(.40,w*.94,.028));b.add(V@(roty(sx*ang)).T+np.array([sx*x,y+w/2,zt+.022*(i%2)+r.random()*.012]),F,6,r.random())
                y+=w
        V,F=box((0,0,0),(sl,D+ov+.35,.07));b.add(V@roty(sx*ang).T+np.array([sx*(hw+.45)/2,(D-ov+.35)/2,top+rise-(rise/hw)*(hw+.45)/2]),F,3,.3)
        V,F=box((0,0,0),(sl+.05,.06,.24));b.add(V@roty(sx*ang).T+np.array([sx*(hw+.45)/2,-ov-.02,top+rise-(rise/hw)*(hw+.45)/2-.02]),F,3,.7)
        roofsnow(sn,0,2*(hw+.45),D+ov+.3,rise*(hw+.45)/hw,0,snowth,seed*3+sx+2,.14,sx,top+rise*(1-(hw+.45)/hw)+.10,(D-ov+.3)/2)
        ze=top+rise-(hw+.45)*rise/hw;icicles(b,(sx*(hw+.55),-ov-.05,ze-.02),(sx*(hw+.55),D,ze-.02),70,13,seed+sx+4,.08,.62)
    # porch
    if porch:
        pw=W*.96;pz=.42;ph=top-.28
        for i in range(int(pw/.17)):plank(b,(-pw/2+(i+.5)*.17,-porch/2-.12,pz-.03),(.162,porch,.05),3,None,seed*5+i)
        px=[-pw/2+.09,-dw/2-.42,dw/2+.42,pw/2-.09]
        for x in px:log(b,(x,-porch,pz),(x,-porch,ph),.085,0,1,seed*9+int(x*10));plank(b,(x,-porch,ph-.1),(.30,.16,.12),3,None,int(x*9)+40)
        log(b,(-pw/2-.35,-porch,ph+.06),(pw/2+.35,-porch,ph+.06),.10,0,1,seed+88)
        for x0,x1 in((px[0],px[1]),(px[2],px[3])):
            for zz,rr in((pz+.88,.05),(pz+.20,.035)):log(b,(x0,-porch,zz),(x1,-porch,zz),rr,0,1,seed*3+int(zz*50+x0*7))
            for i in range(1,int((x1-x0)/.19)):x=x0+i*.19;log(b,(x,-porch,pz+.2),(x,-porch,pz+.88),.021,0,1,seed*4+i+int(x0*11),8)
            strip(sn,[(x0+.05,-porch,pz+.925),(x1-.05,-porch,pz+.925)],.13,.095,0,seed=seed+int(x0*3)+20)
        # shed roof over the porch
        d=porch+.55;h=.75;a=math.atan2(h,d);sl=math.hypot(h,d)
        for i in range(int((pw+.9)/.26)):plank(b,(-pw/2-.45+(i+.5)*.26,-d/2-.05,ph+.14+h/2),(.25,sl,.05),3,rotx(a),seed*6+i)
        nu,nv=170,60;U,Vv=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');x=(U-.5)*(pw+1.1);yy=-.02-Vv*(d+.14);zz=ph+.18+h*(1-np.clip(-yy/d,0,1.1));e=np.sqrt(np.clip(1-(1-np.clip(np.minimum(U,1-U)*(pw+1.1)/.2,0,1))**2,0,1))*np.sqrt(np.clip(1-(1-np.clip((1-Vv)*d/.22,0,1))**2,0,1));t=snowth*.92*(1+(fbm2(x*.9+seed,yy*.9,4,seed+31)-.5)*.8)*e;ly=np.clip((-yy-d+.12)/.2,0,1);dr=ly**2*(.08+.25*np.clip(fbm2(x*2+seed*3,x*0,3,seed+32)-.35,0,1));to=np.stack([x,yy-t*.18,zz+t-dr],-1).reshape(-1,3);bo=np.stack([x,yy,zz-.0-dr*1.1],-1).reshape(-1,3);G=grid(nu,nv);o=nu*nv;i=np.arange(o).reshape(nu,nv);E=[np.stack([q[:-1],q[1:],q[1:]+o,q[:-1]+o],-1) for q in(i[0],i[-1],i[:,0],i[:,-1])];sn.add(np.r_[to,bo],np.r_[G,G[:,::-1]+o,np.concatenate(E)],0)
        icicles(b,(-pw/2-.5,-d-.10,ph+.13),(pw/2+.5,-d-.10,ph+.13),85,13,seed+9,.07,.48)
        for i in range(2):plank(b,(0,-porch-.32-i*.30,.28-i*.15),(1.9,.32,.06),3,None,seed+90+i);strip(sn,[(-.9,-porch-.34-i*.3,.31-i*.15),(-.35,-porch-.34-i*.3,.31-i*.15)],.26,.08,0,seed=seed+i+40);strip(sn,[(.35,-porch-.34-i*.3,.31-i*.15),(.9,-porch-.34-i*.3,.31-i*.15)],.26,.08,0,seed=seed+i+42)
        # life on the porch: firewood, a bench, a broom, skis
        for q in range(46):
            rr=q//10;c=q%10;x=px[2]+.30+c*.165+(rr%2)*.07;log(b,(x,-.62,pz+.09+rr*.148),(x+r.normal()*.01,-.20,pz+.09+rr*.148),.072,0,1,seed*30+q,9)
        plank(b,(px[0]+.95,-.42,pz+.45),(1.5,.40,.06),2,None,seed+95);plank(b,(px[0]+.95,-.22,pz+.80),(1.5,.05,.30),2,rotx(.12),seed+96)
        for x in(px[0]+.32,px[0]+1.58):plank(b,(x,-.42,pz+.22),(.08,.36,.42),2,None,seed+97)
        for dx in(0,.13):P=[(px[1]-.10+dx,-porch-.16,.05),(px[1]-.04+dx,-porch-.08,1.2),(px[1]+.0+dx,-porch-.02,2.02),(px[1]+.0+dx,-porch-.10,2.14)];V,F=tube(P,.032,6);b.add(V,F,8 if dx else 11)
    # stone footing and chimney
    for q in range(int((W+1)/.34)):
        for face in(0,1,2):
            V,F=stone(seed*100+q*3+face,3,9,.8);sc=np.array([.20+.07*r.random(),.15,.22]);V=V*sc
            if face==0:V+=np.array([-hw-.2+q*.34,.0,.20])
            else:
                yy=q*.36
                if yy>D:continue
                V=V[:,[1,0,2]]+np.array([(face*2-3)*(hw),yy,.20])
            b.add(V,F,4,r.random())
    if chim:
        cx=hw*.52;cy=D*.62;zz=top+rise*.25;ct=top+rise+1.05
        while zz<ct:
            for q in range(10):
                a=(q+.5*(int(zz*9)%2))/10*4;f=int(a)%4;t=a%1-.5;w2=.46;p=[(t*w2*2,-w2),(w2,t*w2*2),(-t*w2*2,w2),(-w2,-t*w2*2)][f];V,F=stone(seed*200+q+int(zz*70),3,9,.62);b.add(V*np.array([.23,.21,.17])+np.array([cx+p[0]*.86,cy+p[1]*.86,zz]),F,4,r.random())
            zz+=.165
        V,F=box((cx,cy,ct-.15),(.75,.75,.4));b.add(V,F,7);V,F=box((cx,cy,ct+.07),(1.15,1.15,.13));b.add(V,F,4,.4)
        for q in range(4):an=q/4*TAU+.78;blob(sn,(cx+math.cos(an)*.42,cy+math.sin(an)*.42,ct+.12),.30,.21,0,seed+q)
    ob=b.obj(name,[MAT[k] for k in M]+[MAT['ice']],True);so=sn.obj(name+'_snow',[MAT['snowt']],True);go=g.obj(name+'_glow',[MAT['glow']],False);go.lightgroup=glow
    e=bpy.data.objects.new(name+'_e',None);bpy.context.scene.collection.objects.link(e)
    for q in(ob,so,go):q.parent=e
    L=[]
    for c,w,h,rt in[((-wx,-.10,wz),ww,wh,0),((wx,-.10,wz),ww,wh,0),((0,-.10,top+rise*.42),.7,.75,0),((-hw-.12,D*.5,wz),1,wh,-np.pi/2),((hw+.12,D*.5,wz),1,wh,np.pi/2)]:
        o=light('AREA',c,(1.,.56,.235),lit*w*h,group=glow,rot=(math.radians(90),0,rt),sx=w*.92,sy=h*.92);o.data.spread=math.radians(150);o.parent=e;o.visible_camera=False;L.append(o)
    return e
def glowmat():
    m,t,o=nodes('glow');e=N(t,'Emission');P=pos(t,True);n=noise(t,1.7,3,.5,P);n2=noise(t,7,4,.6,P);c=ramp(t,math_(t,'ADD',math_(t,'MULTIPLY',n,.75),math_(t,'MULTIPLY',n2,.25)),[(.25,(.55,.17,.035)),(.5,(1.,.46,.13)),(.72,(1.,.74,.34))]);t.links.new(c,e.inputs[0]);e.inputs[1].default_value=3.4;t.links.new(e.outputs[0],o.inputs[0]);emit('flame',(1.,.56,.17),46.)
def lantern(name,grp,W=70,scale=1.):
    b=B();f=B();s=scale;
    for x in(-1,1):
        for y in(-1,1):b.add(*box((x*.085*s,y*.085*s,0),(.014*s,.014*s,.26*s)),0)
    for z in(-.13,.13):
        for q in((1,0),(0,1)):
            for k in(-1,1):b.add(*box((q[1]*k*.085*s,q[0]*k*.085*s,z*s),((.18 if q[0] else .016)*s,(.18 if q[1] else .016)*s,.016*s)),0)
    b.add(*box((0,0,-.145*s),(.20*s,.20*s,.02*s)),0);b.add(*tube([(0,0,.135*s),(0,0,.17*s),(0,0,.245*s),(0,0,.26*s)],np.array([.155,.125,.035,.02])*s,4,tw=0),0);b.add(*tube([(0,0,.25*s),(0,0,.33*s)],.008*s,6),0);b.add(*tube([(0,0,-.13*s),(0,0,-.055*s)],.022*s,8),2)
    k=np.linspace(0,1,9);f.add(*tube(np.c_[k*0,k*0,(-.05+k*.085)*s],np.sin(np.pi*np.clip(k*.93+.05,0,1))**.8*.0135*s+.001,8),0);blob(b,(0,0,.205*s),.115*s,.085*s,1,3,16,6)
    o=b.obj(name,[MAT['iron'],MAT['snowt'],MAT['white']]);fo=f.obj(name+'_f',[MAT['flame']]);fo.lightgroup=grp;fo.parent=o;l=light('POINT',(0,0,-.01*s),(1.,.545,.215),W,.022*s,grp);l.parent=o;l.visible_camera=False;return o
def post(p,rot,grp,W=70,h=2.55,seed=1):
    """timber lamp post with a hanging lantern; returns the lantern's place"""
    b=B();log(b,(0,0,-.5),(0,0,h),.085,0,1,seed,14);log(b,(-.12,0,h-.22),(.78,0,h-.10),.052,0,1,seed+1,10);log(b,(.02,0,h-.78),(.46,0,h-.17),.036,0,1,seed+2,9);b.add(*tube([(.66,0,h-.16),(.66,0,h-.26)],.008,6),2);blob(b,(0,0,h-.01),.15,.17,3,seed);strip(b,[(-.08,0,h-.17),(.74,0,h-.06)],.12,.10,3,seed=seed)
    for q in range(6):
        a=q/6*TAU;V,F=stone(seed*10+q,3,9,.7);b.add(V*np.array([.17,.15,.14])+np.array([math.cos(a)*.21,math.sin(a)*.21,.02]),F,4,.5)
    for q in range(5):a=q/5*TAU+.4;blob(b,(math.cos(a)*.28,math.sin(a)*.28,.02),.20,.15,3,seed+q+3)
    o=b.obj('post',[MAT['oldwood'],MAT['endgrain'],MAT['iron'],MAT['snowt'],MAT['stone']]);o.location=p;o.rotation_euler=(0,0,rot);l=lantern('lan',grp,W);l.parent=o;l.location=(.66,0,h-.58);return np.array(p)+rotz(rot)@np.array([.66,0,h-.58])
def fence(P,ground,seed=1,h=.95):
    b=B();r=np.random.default_rng(seed);P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(L[-1]/1.9)+1;t=np.linspace(0,L[-1],n);X=np.interp(t,L,P[:,0]);Y=np.interp(t,L,P[:,1]);Z=ground(X,Y)
    for i in range(n):log(b,(X[i],Y[i],Z[i]-.4),(X[i]+r.normal()*.04,Y[i]+r.normal()*.04,Z[i]+h+.08),.062,0,1,seed*20+i,11);blob(b,(X[i],Y[i],Z[i]+h+.06),.105,.12+.05*r.random(),2,seed+i,16,7);blob(b,(X[i],Y[i],Z[i]-.04),.26,.17,2,seed+i+50)
    for i in range(n-1):
        for z in(.36,.76):
            a=np.array([X[i],Y[i],Z[i]+z*h+r.normal()*.03]);c=np.array([X[i+1],Y[i+1],Z[i+1]+z*h+r.normal()*.03]);d=(c-a)/np.linalg.norm(c-a);log(b,a-d*.16,c+d*.16,.044,0,1,seed*33+i*2+int(z*9),10);strip(b,[a+np.array([0,0,.036]),(a+c)/2+np.array([0,0,.034]),c+np.array([0,0,.036])],.10,.085,2,seed=seed+i*3+int(z*7))
    return b.obj('fence',[MAT['oldwood'],MAT['endgrain'],MAT['snowt']])
def woodpile(p,rot,w=2.6,rows=6,seed=5):
    b=B();r=np.random.default_rng(seed);k=0
    for q in range(rows):
        for i in range(int(w/.185)-(q%2)):k+=1;x=-w/2+(i+.5+(q%2)*.5)*.185;log(b,(x,-.24+r.normal()*.03,.10+q*.162),(x,.24+r.normal()*.03,.10+q*.162),.085*(.85+.25*r.random()),0,1,seed*60+k,11)
    for x in(-w/2-.08,w/2+.08):log(b,(x,0,-.3),(x,0,rows*.17+.2),.05,0,1,seed+int(x*9),9)
    n=int(w/.03);U,Vv=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,26),indexing='ij');x=(U-.5)*(w+.28);y=(Vv-.5)*.78;e=np.sqrt(np.clip(1-(1-np.clip(np.minimum(U,1-U)*w/.2,0,1))**2,0,1))*np.sqrt(np.clip(1-(1-np.clip(np.minimum(Vv,1-Vv)*.78/.2,0,1))**2,0,1));t=.34*(1+(fbm2(x*1.6+seed,y*1.6,4,seed)-.5)*.9)*e;z=rows*.162+.05-.10*(np.abs(y)/.39)**3;i=np.arange(n*26).reshape(n,26);G=grid(n,26);o=n*26;E=[np.stack([q[:-1],q[1:],q[1:]+o,q[:-1]+o],-1) for q in(i[0],i[-1],i[:,0],i[:,-1])];b.add(np.r_[np.stack([x,y,z+t],-1).reshape(-1,3),np.stack([x,y,z-.02],-1).reshape(-1,3)],np.r_[G,G[:,::-1]+o,np.concatenate(E)],2)
    ob=b.obj('pile',[MAT['bark'],MAT['endgrain'],MAT['snowt']]);ob.location=p;ob.rotation_euler=(0,0,rot);return ob
def wall(P,ground,h=.75,seed=2,th=.42):
    b=B();r=np.random.default_rng(seed);P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];z=0;row=0
    while z<h:
        t=(row%2)*.17
        while t<L[-1]:
            w=.30+.22*r.random()
            for sd in(-1,1):
                x=np.interp(t+w/2,L,P[:,0]);y=np.interp(t+w/2,L,P[:,1]);x2=np.interp(t+w/2+.1,L,P[:,0]);y2=np.interp(t+w/2+.1,L,P[:,1]);a=math.atan2(y2-y,x2-x+1e-9);V,F=stone(seed*300+row*50+int(t*9)+sd,3,10,.7);hh=.115+.04*r.random();V=(V*np.array([w*.58,th*.36,hh]))@rotz(a+r.normal()*.05).T;b.add(V+np.array([x-math.sin(a)*sd*th*.24,y+math.cos(a)*sd*th*.24,float(ground(np.array([x]),np.array([y]))[0])+z+.05]),F,0,r.random())
            t+=w
        z+=.165;row+=1
    n=int(L[-1]/.25)+2;t=np.linspace(0,L[-1],n);X=np.interp(t,L,P[:,0]);Y=np.interp(t,L,P[:,1]);strip(b,np.c_[X,Y,ground(X,Y)+z-.02],th*1.25,.24,1,13,seed,.4);return b.obj('wall',[MAT['stone'],MAT['snowt']])
def rocks(ps,seed=4):
    b=B()
    for i,(x,y,z,s) in enumerate(ps):V,F=stone(seed+i,4,12,.7);b.add(V*s+np.array([x,y,z]),F,0,.4);blob(b,(x,y,z+s*.56),s*.80,s*.30,1,seed+i,30,9)
    return b.obj('rocks',[MAT['stone'],MAT['snowt']])
def polar(ground,cam,look,half,r0,r1,na,nr,mat,hole=None):
    """ground that is as fine as the picture: rings around the camera"""
    a=look+np.linspace(-half,half,na);R=np.exp(np.linspace(math.log(r0),math.log(r1),nr));A,RR=np.meshgrid(a,R,indexing='ij');X=cam[0]+np.sin(A)*RR;Y=cam[1]+np.cos(A)*RR;Z=ground(X,Y);V=np.stack([X,Y,Z],-1).reshape(-1,3);return mesh('ground',V,grid(na,nr)[:,::-1],mat)
def farfir(seed):
    r=np.random.default_rng(seed);b=B();H=1.;b.add(*tube([(0,0,0),(0,0,.9)],[.014,.003],5),0)
    for k in range(17):
        u=k/17;z=.07+.90*u;l=.21*(1-u)**.85+.012;n=9
        for i in range(n):
            a=i/n*TAU+k*.7+r.normal()*.15;d=np.array([math.cos(a),math.sin(a),0]);s=np.array([-d[1],d[0],0]);ll=l*(.75+.5*r.random());w=ll*.42;p=np.array([0,0,z]);e=p+d*ll-np.array([0,0,ll*.42]);m=p+d*ll*.6-np.array([0,0,ll*.17]);V=np.array([p,m-s*w*.5,e,m+s*w*.5,m+np.array([0,0,-.012])]);b.add(V,np.array([[0,1,4,3],[1,2,3,4]]),1,0)
            if r.random()<.8:q=np.array([0,0,.010]);V=np.array([p+q*.5,m-s*w*.40+q*.3,p+(e-p)*.93+q*.4,m+s*w*.40+q*.3,m+q*2.]);b.add(V,np.array([[0,4,1,1],[1,4,2,2],[2,4,3,3],[3,4,0,0]]),2)
    return b.obj('ff%d'%seed,[MAT['bark'],MAT['needle'],MAT['snowt']],False,False)
def mountains(cam,seed=3,near=260,far=5200,half=1.0,look=0.,amp=1250,valley=None,na=1100,nr=620,trees=2600,treeH=(13,21),base=0,sharp=1.7):
    a=look+np.linspace(-half,half,na);R=np.exp(np.linspace(math.log(near),math.log(far),nr));A,RR=np.meshgrid(a,R,indexing='ij');X=cam[0]+np.sin(A)*RR;Y=cam[1]+np.cos(A)*RR
    def h(x,y):
        d=np.hypot(x-cam[0],y-cam[1]);w=fbm2(x/900+seed,y/900,3,seed)*300;s=0;am=.5;q=1/1500;o=0
        for i in range(8):n=1-np.abs(vn2((x+w)*q*2**i+seed*3.7+i*7,(y-w)*q*2**i+i*3,seed+i)*2-1);s=s+am*n**sharp*(1 if i==0 else np.clip(o*1.35,0,1));o=n;am*=.52
        v=ss(near*.9,far*.45,d) if valley is None else valley(x,y,d);return base+amp*s*v+v*30*fbm2(x/60,y/60,4,seed+20)
    Z=h(X,Y);mesh('mount',np.stack([X,Y,Z],-1).reshape(-1,3),grid(na,nr)[:,::-1],MAT['mount'])
    r=np.random.default_rng(seed+1);fx=[farfir(i) for i in range(5)];n=0;tries=0
    aa=look+(r.random(trees*9)*2-1)*half*.98;rr=np.exp(math.log(near*1.0)+(math.log(min(far,2300))-math.log(near))*r.random(trees*9)**.8);x=cam[0]+np.sin(aa)*rr;y=cam[1]+np.cos(aa)*rr;z=h(x,y);e=6.;sl=np.hypot(h(x+e,y)-z,h(x,y+e)-z)/e;ok=(sl<1.05)&(z<base+amp*.46)&(fbm2(x/130,y/130,3,seed+33)>.40)
    for i in np.where(ok)[0][:trees]:
        o=bpy.data.objects.new('ft',fx[i%5].data);q=treeH[0]+(treeH[1]-treeH[0])*r.random();o.matrix_world=Matrix.Translation((x[i],y[i],z[i]-.4))@Matrix.Rotation(r.random()*6.3,4,'Z')@Matrix.Scale(q,4);bpy.context.scene.collection.objects.link(o)
    return h
def mountmat():
    m,t,o=nodes('mount');p=princ(t,o,Roughness=.85,Specular_IOR_Level=.2);P=pos(t);g=N(t,'NewGeometry');s=N(t,'SeparateXYZ');t.links.new(g.outputs['Normal'],s.inputs[0]);n=noise(t,.022,9,.68,P);k=math_(t,'ADD',s.outputs[2],math_(t,'MULTIPLY',math_(t,'SUBTRACT',n,.5),.75));f=ramp(t,k,[(.60,(0,0,0)),(.74,(1,1,1))]);rk=ramp(t,noise(t,.06,8,.7,P),[(.3,(.035,.037,.045)),(.7,(.15,.15,.16))]);t.links.new(mixc(t,f,rk,(.80,.86,.94)),p.inputs['Base Color']);t.links.new(bump(t,noise(t,.09,8,.7,P),.6,3.),p.inputs['Normal'])
def prints(P,step=.62,w=.16,seed=0,size=.15):
    """footprints along a line of points → arrays (x,y,angle,size)"""
    r=np.random.default_rng(seed);P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.arange(.2,L[-1],step);X=np.interp(t,L,P[:,0]);Y=np.interp(t,L,P[:,1]);dx=np.interp(t+.1,L,P[:,0])-X;dy=np.interp(t+.1,L,P[:,1])-Y;a=np.arctan2(dx,dy);s=np.where(np.arange(len(t))%2,1,-1)*w+r.normal(size=len(t))*.03;return np.c_[X+np.cos(a)*s,Y-np.sin(a)*s,a+r.normal(size=len(t))*.09,size*(.92+.16*r.random(len(t)))]
def stamp(Z,X,Y,pr,depth=.075):
    """press footprints into heights (arrays), with a little rim pushed up"""
    if len(pr)==0:return Z
    from scipy.spatial import cKDTree
    T=cKDTree(pr[:,:2]);q=np.c_[X.ravel(),Y.ravel()];d,i=T.query(q,k=2,distance_upper_bound=.42,workers=2);z=np.zeros(len(q))
    for c in range(2):
        ok=np.isfinite(d[:,c]);p=pr[i[ok,c]];x=q[ok,0]-p[:,0];y=q[ok,1]-p[:,1];ca=np.cos(p[:,2]);sa=np.sin(p[:,2]);u=(x*ca-y*sa)/(p[:,3]*.47);v=(x*sa+y*ca)/p[:,3];e=np.hypot(u*(1+.18*v),v);nz=(fbm2(q[ok,0]*16,q[ok,1]*16,2,3)-.5)*.35;e=e+nz*.4;z[ok]+=-depth*(1-ss(.72,1.04,e))*(1-.15*np.clip(v,-1,1))+depth*.30*np.exp(-((e-1.28)/.24)**2)
    return Z+z.reshape(Z.shape)
def snowman(p,rot=0,s=1.,seed=1):
    b=B();z=0
    for i,r in enumerate((.52,.37,.27)):
        V,F=ico(5);n=(fbm3(V*2.3+seed+i,4,seed+i)-.5)[:,None];n2=(fbm3(V*9+seed+i,3,seed+i+5)-.5)[:,None];V=V*(1+n*.13+n2*.03)*r*np.array([1,1,.92]);z+=r*(.86 if i==0 else .72);b.add(V+np.array([.015*i,0,z]),F,0);z+=r*.72;
        if i==1:zb=z-r*.72
        if i==2:zh=z-r*.72
    st=ico(2)
    for x in(-.09,.09):b.add(st[0]*.032+np.array([x,-.255,zh+.06]),st[1],1)
    for k in range(7):a=(k-3)*.26;b.add(st[0]*.018+np.array([math.sin(a)*.12,-.245+abs(a)*.02,zh-.10+a*a*.055]),st[1],1)
    for k in range(3):b.add(st[0]*.028+np.array([0,-.355+abs(k-1)*.02,zb-.12+k*.12]),st[1],1)
    b.add(*tube([(0,-.25,zh+.01),(0,-.36,zh-.01),(0,-.47,zh-.02),(.01,-.55,zh-.035)],[.034,.028,.016,.003],9),2)
    for sx in(-1,1):b.add(*tube([(sx*.30,0,zb+.08),(sx*.55,-.05,zb+.20),(sx*.80,-.05,zb+.42)],[.02,.015,.009],6),3);b.add(*tube([(sx*.62,-.05,zb+.26),(sx*.80,-.12,zb+.27)],[.010,.004],5),3);b.add(*tube([(sx*.66,-.05,zb+.29),(sx*.68,-.02,zb+.48)],[.010,.004],5),3)
    a=np.linspace(0,TAU,40);b.add(*tube(np.c_[np.cos(a)*.215,np.sin(a)*.215,zh-.20+.02*np.sin(a*2)],.062,9,False),4);b.add(*tube([(.10,-.24,zh-.22),(.13,-.36,zh-.42),(.14,-.37,zh-.62)],[.055,.062,.05],8),4)
    b.add(*tube([(0,0,zh+.19),(0,0,zh+.205)],[.34,.335],28),5);b.add(*tube([(0,0,zh+.20),(0,0,zh+.32),(0,0,zh+.56),(0,0,zh+.565)],[.20,.195,.215,.15],28),5);b.add(*tube([(0,0,zh+.21),(0,0,zh+.275)],[.206,.204],28),4);blob(b,(0,0,zh+.555),.19,.09,0,seed,24,7)
    o=b.obj('snowman',[MAT['snowt'],MAT['iron'],MAT['carrot'],MAT['bark'],MAT['red'],MAT['iron']]);o.location=p;o.rotation_euler=(0,0,rot);o.scale=(s,s,s);return o
def sled(p,rot=0,tilt=0.,seed=2):
    b=B()
    for i in range(5):
        x=-.24+i*.12;y=np.linspace(-.65,.62,20);P=[(x,q,.20) for q in y]
        V,F=box((x,0,.20),(.108,1.3,.018));b.add(V,F,0,i*.17)
        a=np.linspace(0,4.2,14);R=.16;Vs=[];
        for q in a:Vs+=[(x-.054,.65+math.sin(q)*R,.20+R-math.cos(q)*R),(x+.054,.65+math.sin(q)*R,.20+R-math.cos(q)*R)]
        i0=np.arange(13)*2;b.add(np.array(Vs),np.stack([i0,i0+1,i0+3,i0+2],-1),0,i*.17)
    for y in(-.5,0,.5):b.add(*box((0,y,.165),(.62,.07,.05)),0,.8)
    for x in(-.25,.25):b.add(*tube([(x,-.7,.03),(x,.5,.03),(x,.68,.08),(x,.76,.18)],.018,7),1);[b.add(*box((x,y,.09),(.03,.05,.13)),0,.6) for y in(-.5,0,.5)]
    n=30;U,Vv=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,26),indexing='ij');e=np.sqrt(np.clip(1-(1-np.clip(np.minimum(U,1-U)/.12,0,1))**2,0,1))*np.sqrt(np.clip(1-(1-np.clip(np.minimum(Vv,1-Vv)/.22,0,1))**2,0,1));b.add(np.stack([(Vv-.5)*.56,(U-.5)*1.15,.205+.12*e*(1+(fbm2(U*6,Vv*3,3,seed)-.5))],-1).reshape(-1,3),grid(60,26)[:,::-1],2)
    o=b.obj('sled',[MAT['plank'],MAT['iron'],MAT['snowt']]);o.location=p;o.rotation_euler=(tilt,0,rot);return o
_m0=materials
def materials():
    _m0();m,t,o=nodes('carrot');p=princ(t,o,Roughness=.6);p.inputs['Base Color'].default_value=(.75,.19,.02,1)
def extramats():
    m,t,o=nodes('brook');P=pos(t);p=princ(t,o,Specular_IOR_Level=.6);n=noise(t,.55,6,.6,P);cr=N(t,'TexVoronoi',feature='DISTANCE_TO_EDGE');cr.inputs['Scale'].default_value=.95;nv=N(t,'VectorMath',operation='ADD');t.links.new(P,nv.inputs[0]);nn=N(t,'TexNoise');nn.inputs['Scale'].default_value=1.6;nn.inputs['Detail'].default_value=5;sc=N(t,'VectorMath',operation='SCALE');t.links.new(nn.outputs[1],sc.inputs[0]);sc.inputs['Scale'].default_value=.9;t.links.new(sc.outputs[0],nv.inputs[1]);t.links.new(nv.outputs[0],cr.inputs['Vector']);ck=ramp(t,cr.outputs[0],[(0,(1,1,1)),(.022,(0,0,0))]);sn=ramp(t,n,[(.52,(0,0,0)),(.60,(1,1,1))]);c=mixc(t,ramp(t,noise(t,1.3,6,.6,P),[(.3,(.012,.045,.065)),(.7,(.05,.13,.16))]),None if 0 else 0,0) if False else ramp(t,noise(t,1.3,6,.6,P),[(.3,(.012,.045,.065)),(.7,(.05,.13,.16))]);c=mixc(t,ck,c,(.42,.60,.66));c=mixc(t,sn,c,(.80,.87,.94));t.links.new(c,p.inputs['Base Color']);t.links.new(math_(t,'ADD',math_(t,'MULTIPLY',sn,.5),math_(t,'ADD',.07,math_(t,'MULTIPLY',ck,.3))),p.inputs['Roughness']);t.links.new(bump(t,math_(t,'ADD',noise(t,9,4,.5,P),math_(t,'MULTIPLY',sn,2.)),.12,.03),p.inputs['Normal'])
    m,t,o=nodes('icefall');P=pos(t);p=princ(t,o,Roughness=.16,Specular_IOR_Level=.6,Subsurface_Weight=.0);g=N(t,'NewGeometry');t.links.new(ramp(t,noise(t,2.5,6,.6,P),[(.3,(.16,.36,.46)),(.55,(.42,.66,.76)),(.78,(.78,.90,.95))]),p.inputs['Base Color']);t.links.new(bump(t,noise(t,14,5,.6,P),.5,.03),p.inputs['Normal'])
    m,t,o=nodes('stained');e=N(t,'Emission');P=pos(t,True,(1,1,1));v=N(t,'TexVoronoi');v.inputs['Scale'].default_value=5.5;t.links.new(P,v.inputs['Vector']);h=N(t,'SeparateColor');t.links.new(v.outputs['Color'],h.inputs[0]);c=ramp(t,h.outputs[0],[(0,(.9,.10,.04)),(.22,(1.,.45,.06)),(.42,(1.,.74,.22)),(.60,(.10,.32,.85)),(.78,(.12,.62,.30)),(.95,(.75,.12,.45))]);ed=N(t,'TexVoronoi',feature='DISTANCE_TO_EDGE');ed.inputs['Scale'].default_value=5.5;t.links.new(P,ed.inputs['Vector']);k=ramp(t,ed.outputs[0],[(.02,(0,0,0)),(.05,(1,1,1))]);t.links.new(mixc(t,k,(0,0,0),c),e.inputs[0]);e.inputs[1].default_value=3.;t.links.new(e.outputs[0],o.inputs[0])
    m,t,o=nodes('paint');P=pos(t,True,(1,1,1));p=princ(t,o,Roughness=.75);n=noise(t,6,7,.65,P);b,f=snowcap(t,ramp(t,n,[(.3,(.34,.30,.25)),(.6,(.60,.56,.49))]),None,.2,5);t.links.new(b,p.inputs['Base Color']);t.links.new(bump(t,n,.4,.01),p.inputs['Normal'])
    emit('bulb',(1.,.60,.22),30.);emit('bulbr',(1.,.13,.07),22.);emit('bulbb',(.22,.50,1.),24.);emit('bulbg',(.20,.95,.38),17.);emit('star',(1.,.76,.34),26.);emit('far',(1.,.55,.20),60.)
    for k in('bulb','bulbr','bulbb','bulbg','star','far','stained'):
        try:MAT[k].cycles.emission_sampling='NONE'
        except Exception as e:print(e)
def archbridge(p0,p1,wid=2.3,rise=.85,zi=-1.2,rad=1.75,seed=3):
    """stone arch from p0 to p1; returns deck height function along it"""
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);u=(p1-p0)/L;v=np.array([-u[1],u[0]]);b=B();r=np.random.default_rng(seed);mid=L/2
    deck=lambda s:rise*np.sin(np.pi*np.clip(s/L,0,1))**1.15
    def put(V,F,s,w,z,mi=0):Q=np.c_[p0[0]+u[0]*(s+V[:,0])+v[0]*(w+V[:,1]),p0[1]+u[1]*(s+V[:,0])+v[1]*(w+V[:,1]),z+V[:,2]];b.add(Q,F,mi,r.random())
    for sd in(-1,1):
        w=sd*wid/2
        for i in range(17):  # the arch itself
            a=math.pi*(i+.5)/17;V,F=stone(seed*400+i+sd*50,3,9,.95);V=V*np.array([.25,.24,.19]);V=V@roty(-(a-math.pi/2)).T;put(V,F,mid-math.cos(a)*(rad+.20),w,zi+math.sin(a)*(rad+.20))
        z=zi-.5
        while z<rise+.05:
            s=-.5+((int(z*50)//8)%2)*.17
            while s<L+.5:
                q=.32+.16*r.random();c=s+q/2;top=float(deck(np.array(c)))
                if math.hypot(c-mid,max(0,z-zi))>rad+.36 and z<top+.02:V,F=stone(seed*500+int(s*13)+int(z*31)+sd*7,3,10,.85);put(V*np.array([q*.56,.21,.115]),F,c,w,z)
                s+=q
            z+=.175
        for k in range(2):  # parapet
            s=-.35+k*.2
            while s<L+.35:
                q=.40+.18*r.random();c=s+q/2;V,F=stone(seed*600+int(s*17)+k*9+sd*3,3,10,.85);put(V*np.array([q*.56,.20,.125]),F,c,w,float(deck(np.array(c)))+.20+k*.19);s+=q
        t=np.linspace(-.4,L+.4,40);P=np.stack([p0[0]+u[0]*t+v[0]*w,p0[1]+u[1]*t+v[1]*w,deck(t)+.49],1);strip(b,P,.46,.25,1,13,seed+sd,.4)
    # vault underside and deck
    a=np.linspace(0,np.pi,30);W2=np.linspace(-wid/2,wid/2,6);V=[];
    for q in a:
        for w in W2:s=mid-math.cos(q)*rad;V.append([p0[0]+u[0]*s+v[0]*w,p0[1]+u[1]*s+v[1]*w,zi+math.sin(q)*rad])
    b.add(np.array(V),grid(30,6),0,.3)
    t=np.linspace(-.8,L+.8,190);W2=np.linspace(-wid/2+.12,wid/2-.12,56);T,WW=np.meshgrid(t,W2,indexing='ij');X=p0[0]+u[0]*T+v[0]*WW;Y=p0[1]+u[1]*T+v[1]*WW;Z=deck(T)+.10+.13*np.clip(np.abs(WW)/(wid/2)-.45,0,1)**1.3*2+(fbm2(X*2.2,Y*2.2,4,seed)-.5)*.07;c0=np.stack([p0+u*q for q in np.linspace(-.6,L+.6,9)]);pr=np.concatenate([prints(c0+v*.05,.58,.13,1),prints(c0-v*.28,.6,.12,2)]);Z=stamp(Z,X,Y,pr,.06);b.add(np.stack([X,Y,Z],-1).reshape(-1,3),grid(190,56),2)
    b.obj('bridge',[MAT['stone'],MAT['snowt'],MAT['snow']]);return dict(p0=p0,u=u,v=v,L=L,w=wid,deck=deck)
def icefall(p,w,h,seed=1,ang=0.):
    b=B();r=np.random.default_rng(seed);R=rotz(ang)
    for i in range(150):
        x=(r.random()-.5)*w;d=r.random()*.5;ph=r.random()*9;top=h*(.82+.22*r.random())*(1-.25*(abs(x)/w*2)**2);l=top*(1. if r.random()<.62 else .25+.5*r.random());k=np.linspace(0,1,16);P=np.c_[x+np.sin(k*5+ph)*.05,-d*(k**.7)*1.1-.03*np.sin(k*17+ph),top-k*l];q=P[:,2]<.02;P[q,2]=.02;rad=(.045+.13*r.random()**2)*(1+.35*np.sin(k*21+ph)*.4)*np.where(l>=top*.98,1,(1-k)**.6)+.006;V,F=tube(P,rad,9);b.add(V@R.T+np.asarray(p),F,0)
    for i in range(46):V,F=stone(seed*9+i,3,4,.8,.02);b.add((V*(.16+.26*r.random())*np.array([1,1,.62])+np.array([(r.random()-.5)*w*1.15,-.45-r.random()*.55,.08]))@R.T+np.asarray(p),F,0)
    return b.obj('icefall',[MAT['icefall']])
def bigrocks(L,seed=9):
    b=B()
    for i,(x,y,z,sx,sy,sz) in enumerate(L):
        V,F=stone(seed+i*3,6,16,1.,.05);V=V*(1+(fbm3(V*4+i,5,seed+i)-.5)[:,None]*.16);V=V*np.array([sx,sy,sz])+np.array([x,y,z]);b.add(V,F,0,.2)
        # snow drapes over whatever faces up
        N0=V-np.array([x,y,z]);m=72;q=28;A,RR=np.meshgrid(np.arange(m)/m*TAU,np.linspace(0,1,q),indexing='xy');from scipy.spatial import cKDTree
        k=RR*(.92+.30*(fbm2(np.cos(A)*1.7+i,np.sin(A)*1.7+i,3,seed)-.5));px=np.cos(A)*k*sx*.92;py=np.sin(A)*k*sy*.92;top=N0[N0[:,2]>-.1*sz];T=cKDTree(top[:,:2]);d,j=T.query(np.c_[px.ravel(),py.ravel()],k=6);pz=(top[j,2]*(1/(d+.03))).sum(1)/(1/(d+.03)).sum(1);pz=pz.reshape(px.shape);th=.42*min(1.,sz*.5)*np.sqrt(np.clip(1-RR**4,0,1))*(.8+.5*fbm2(px*1.3,py*1.3,3,seed+i));g=np.stack([px+x,py+y,pz+z+th-.05],-1).reshape(-1,3);ii=np.arange(q*m).reshape(q,m);jj=np.roll(ii,-1,1);b.add(g,np.stack([ii[:-1],ii[1:],jj[1:],jj[:-1]],-1).reshape(-1,4),1)
    return b.obj('bigrocks',[MAT['stone'],MAT['snowt']])
def sunstone(p,rot=0,h=2.7,seed=4,grp='fire',sign=False):
    """a weathered standing slab, with a sun cut into its face"""
    b=B();r=np.random.default_rng(seed);V,F=ico(7 if sign else 5);V=V.copy();q=np.sign(V)*np.abs(V)**.42;q/=np.max(np.abs(q)**5,axis=1)[:,None]**0;m=(np.abs(q)**5).sum(1)**.2;q=q/m[:,None]
    w=h*.235;t=h*.105;z=(q[:,2]+1)/2;tp=1-.30*z**1.6;X=q[:,0]*w*tp+.05*h*np.sin(z*2.1+seed)*.5;Y=q[:,1]*t*(1-.22*z);Z=z*h*(1+.055*q[:,0]*np.sin(seed*2.3)*1.6*ss(.8,1.,z))
    P=np.stack([X,Y,Z],1);nn=(fbm3(P*1.5/h*2.7+seed*3,5,seed)-.5)[:,None];n2=(fbm3(P*7+seed,5,seed+4)-.5)[:,None];n3=(fbm3(P*np.array([22,22,14])+seed,4,seed+8)-.5)[:,None];N_=np.stack([q[:,0]/w,q[:,1]/t*1.2,(q[:,2])/h*.6],1);N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-9;P=P+N_*(nn*.16*h/2.7+n2*.05+n3*.018)
    for k in range(5):  # broken corners
        d=np.array([r.choice([-1,1])*(.6+r.random()*.5),r.normal()*.5,(.4+r.random())]);d/=np.linalg.norm(d);g=P@d;c=np.quantile(g,.975-.012*k);P-=np.outer(np.maximum(g-c,0)*.85,d)
    P[:,2]-=.25;b.add(P,F,0,.1);strip(b,[(-w*.52,0,h*.965-.25),(0,0,h*.985-.25),(w*.52,0,h*.965-.25)],t*1.75,.20,1,11,seed,.5)
    for k in range(9):a=k/9*TAU;blob(b,(math.cos(a)*w*1.05,math.sin(a)*t*1.5,-.10),.34,.24,1,seed+k,18,7)
    o=b.obj('sunstone',[MAT['stone'],MAT['snowt']]);o.location=p;o.rotation_euler=(0,0,rot)
    if sign:
        g=B();c=h*.56-.25;R=h*.085;front=P[(np.abs(P[:,1])<t*3)&(P[:,1]<0)];from scipy.spatial import cKDTree;T=cKDTree(front[:,[0,2]])
        def on(x,z):x=np.asarray(x,float);z=np.asarray(z,float);d,i=T.query(np.c_[x,z],k=5);return np.c_[x,front[i,1].min(1)-.004,z]
        a=np.linspace(0,np.pi,40);g.add(*tube(on(np.cos(a)*R,c+np.sin(a)*R),.012*h/2.7,6),0)
        for k in range(7):a=np.pi*(k+.0)/6;a=.16+k/6*(np.pi-.32);l0=R*1.38;l1=R*(2.25 if k%2 else 1.85);q=np.linspace(l0,l1,14);g.add(*tube(on(np.cos(a)*q,c+np.sin(a)*q),.0125*h/2.7,6),0)
        q=np.linspace(-R*1.9,R*1.9,50);g.add(*tube(on(q,c-R*.30+q*0),.0125*h/2.7,6),0);q=np.linspace(-R*1.2,R*1.2,40);g.add(*tube(on(q,c-R*.72+np.sin(q/R*5)*R*.09),.011*h/2.7,6),0)
        go=g.obj('sign',[MAT['glyph']]);go.parent=o;go.lightgroup=grp
    return o
def firepit(p,grp,W=420,seed=6,s=1.):
    b=B();r=np.random.default_rng(seed);p=np.asarray(p,float)
    for i in range(15):a=i/15*TAU;V,F=stone(seed*9+i,3,10,.72);k=.20+.08*r.random();b.add(V*k*s+np.array([math.cos(a)*.78*s,math.sin(a)*.78*s,.08]),F,0,r.random());
    for i in range(15):
        if r.random()<.55:a=i/15*TAU;blob(b,(math.cos(a)*.80*s,math.sin(a)*.80*s,.19*s),.15*s,.08*s,1,seed+i,14,6)
    for i in range(9):a=i/9*TAU+.2;log(b,(math.cos(a)*.58*s,math.sin(a)*.58*s,.05),(-math.cos(a)*.07*s,-math.sin(a)*.07*s,.80*s),.055*s,2,3,seed+i,10)
    o=b.obj('pit',[MAT['stone'],MAT['snowt'],MAT['bark'],MAT['endgrain']]);o.location=p
    f=B()
    for i in range(16):a=r.random()*TAU;q=r.random()**.7*.36*s;h=(.42+.55*r.random())*s*(1-q/(.6*s));k=np.linspace(0,1,9);f.add(*tube(np.c_[math.cos(a)*q*(1-k*.7)+np.sin(k*6+i)*.03,math.sin(a)*q*(1-k*.7)+np.cos(k*5+i)*.03,.12+k*h],np.sin(np.pi*np.clip(k*.92+.06,0,1))**.8*.055*s+.002,8),0)
    fo=f.obj('fire',[MAT['fire']]);fo.location=p;fo.lightgroup=grp
    for z,w,sz in((.42,.55,.20),(.95,.45,.16)):l=light('POINT',p+np.array([0,0,z*s]),(1.,.47,.15),W*w,sz*s,grp);l.visible_camera=False
def chapel(p,rot,grp='chapel',seed=8,lit=10.):
    b=B();sn=B();g=B();r=np.random.default_rng(seed);W,D,H,rise=6.6,10.5,4.0,4.0;hw=W/2;M=['paint','oldwood','snowt','shingle','stone','iron','door','gold'];tw=1.65;TH=9.2
    def siding(c,s,ax,mi=0,top=None):
        n=int(s/.21)
        for i in range(n):
            q=-s/2+(i+.5)*s/n;h=c[3] if top is None else top(q)
            if h<.05:continue
            plank(b,(c[0]+(q if ax=='x' else 0),c[1]+(q if ax=='y' else 0),c[2]+h/2),((s/n*.97,.05,h) if ax=='x' else (.05,s/n*.97,h)),mi,None,seed*90+i+int(c[0]*7)+int(c[1]*3),.003)
    siding((0,0,.5,H),W,'x',top=lambda q:H+(1-abs(q)/hw)*rise);siding((-hw,D/2,.5,H),D,'y');siding((hw,D/2,.5,H),D,'y')
    for sx in(-1,1):
        for y in(0,D):plank(b,(sx*hw,y,.5+H/2),(.24,.24,H),1,None,seed)
    # tower stands proud of the front
    ty=-1.5
    siding((0,ty-tw,.5,TH),tw*2,'x',top=lambda q:TH if not(abs(q)<.52) else TH);siding((-tw,ty,.5,TH),tw*2,'y');siding((tw,ty,.5,TH),tw*2,'y')
    for sx in(-1,1):
        for y in(ty-tw,ty+tw):plank(b,(sx*tw,y,.5+TH/2),(.2,.2,TH),1,None,seed+3)
    for z in(3.9,6.6,TH+.5):plank(b,(0,ty,z),(tw*2+.36,tw*2+.36,.16),1,None,seed+int(z));[strip(sn,[(-tw-.1,ty-tw-.12,z+.08),(tw+.1,ty-tw-.12,z+.08)],.20,.12,0,seed=int(z*9)) for _ in(0,)]
    def arch(c,w,h,mat,fr=1,ry=0,grp=g):
        R=rotz(ry);a=np.linspace(0,np.pi,14);P=np.r_[[(-w/2,0)],np.c_[-np.cos(a)*w/2,h-w/2+np.sin(a)*w/2],[(w/2,0)]];V=np.c_[P[:,0],np.full(len(P),-.03),P[:,1]];cc=np.array([[0,-.03,h*.4]]);V=np.r_[V,cc]@R.T+np.asarray(c);n=len(P);F=np.array([[i,i+1,n,n] for i in range(n-1)]+[[n-1,0,n,n]]);(grp.add(V,F,0) if mat is None else b.add(V,F,mat,.5));q=np.c_[P[:,0]*1.07,np.full(n,-.06),P[:,1]*1.0]@R.T+np.asarray(c);b.add(*tube(q,.055,6),1,.3)
        for x in(0,):b.add(*tube((np.array([(x,-.05,0),(x,-.05,h)])@R.T+np.asarray(c)),.022,5),1,.3)
    arch((0,ty-tw-.03,.5),1.35,2.6,6);[plank(b,(x*.17,ty-tw-.08,1.45),(.155,.05,1.9),6,None,seed+x+30) for x in(-3,-2,-1,0,1,2,3)]
    arch((0,ty-tw-.03,4.45),.95,1.75,None);
    for sx in(-1,1):
        arch((sx*(tw+.02),ty,4.45),.8,1.6,None,ry=sx*np.pi/2)
        for y in(2.0,4.7,7.4):arch((sx*(hw+.03),y,1.7),1.0,2.5,None,ry=sx*np.pi/2)
        arch((sx*2.45,-.05,1.7),.85,2.1,None)
    # belfry openings and bell
    for ry_,cx_,cy_ in((0,0,ty-tw-.03),(np.pi/2,tw+.03,ty),(-np.pi/2,-tw-.03,ty)):arch((cx_,cy_,7.2),1.1,1.7,5,ry=ry_)
    # spire
    zs=np.linspace(0,1,40);n=8;V=[];SH=6.2;z0=.5+TH+.05
    for q in zs:
        rr=(tw+.32)*(1-q)**1.08+.03
        a=np.arange(n)/n*TAU+TAU/16;k=1/np.cos((a-TAU/16)%(TAU/8)*0+TAU/16);V.append(np.c_[np.cos(a)*rr*1.08,ty+np.sin(a)*rr*1.08,np.full(n,z0+q*SH)])
    V=np.concatenate(V);i=np.arange(40*n).reshape(40,n);j=np.roll(i,-1,1);b.add(V,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),3,.4)
    m=72;zs=np.linspace(0,1,150);A,Z=np.meshgrid(np.arange(m)/m*TAU,zs,indexing='xy');rr=((tw+.32)*(1-Z)**1.08+.03)*1.08;oc=np.cos(TAU/16)/np.cos((A)%(TAU/8)-TAU/16);cov=ss(.24,.40,fbm2(np.cos(A)*2.2+Z*4,np.sin(A)*2.2+Z*5,4,seed)+.10*np.cos(A+.6));R2=rr*oc+(-.03+.19*cov)*np.minimum(1,(1-Z)*9);V=np.stack([np.cos(A)*R2,ty+np.sin(A)*R2,z0+Z*SH+.05*cov],-1).reshape(-1,3);i=np.arange(150*m).reshape(150,m);j=np.roll(i,-1,1);sn.add(V,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),0)
    b.add(*tube([(0,ty,z0+SH-.1),(0,ty,z0+SH+1.25)],.035,8),7);b.add(*tube([(-.32,ty,z0+SH+.85),(.32,ty,z0+SH+.85)],.03,8),7);V,F=ico(3);b.add(V*.13+np.array([0,ty,z0+SH+.18]),F,7)
    ang=math.atan2(rise,hw);sl=math.hypot(hw+.4,rise*(hw+.4)/hw)
    for sx in(-1,1):
        V,F=box((0,0,0),(sl,D+.7,.08));b.add(V@roty(sx*ang).T+np.array([sx*(hw+.4)/2,D/2-.05,.5+H+rise-(rise/hw)*(hw+.4)/2]),F,1,.3);roofsnow(sn,0,2*(hw+.4),D+.6,rise*(hw+.4)/hw,0,.40,seed+sx+3,.14,sx,.5+H+rise*(1-(hw+.4)/hw)+.05,D/2-.05,170,90)
    for q in range(60):V,F=stone(seed*77+q,3,9,.8);t=q/60*(W+2*D);x,y=(-hw-.1,D-t) if t<D else (-hw+(t-D),-.08) if t<D+W else (hw+.1,t-D-W);b.add(V*np.array([.27,.24,.27])+np.array([x,y,.25]),F,4,r.random())
    for i in range(3):V,F=box((0,ty-tw-.45-i*.36,.40-i*.14),(2.3+i*.3,.42,.15));b.add(V,F,4,.4);strip(sn,[(-1.1,ty-tw-.47-i*.36,.47-i*.14),(-.45,ty-tw-.47-i*.36,.47-i*.14)],.3,.09,0,seed=i+70);strip(sn,[(.45,ty-tw-.47-i*.36,.47-i*.14),(1.1,ty-tw-.47-i*.36,.47-i*.14)],.3,.09,0,seed=i+75)
    ob=b.obj('chapel',[MAT[k] for k in M]);so=sn.obj('chapel_s',[MAT['snowt']]);go=g.obj('chapel_g',[MAT['stained']],False);go.lightgroup=grp;e=bpy.data.objects.new('chapel_e',None);bpy.context.scene.collection.objects.link(e);e.location=p;e.rotation_euler=(0,0,rot)
    for q in(ob,so,go):q.parent=e
    for c,w,h,rt,col in [((0,ty-tw-.12,5.3),.9,1.5,0,(1.,.60,.28))]+[((sx*2.45,-.14,2.7),.8,1.9,0,(1.,.58,.27)) for sx in(-1,1)]+[((sx*(hw+.12),y,2.9),.95,2.2,sx*np.pi/2,(1.,.52,.30)) for sx in(-1,1) for y in(2.0,4.7,7.4)]:
        l=light('AREA',c,col,lit*w*h,group=grp,rot=(math.radians(90),0,rt),sx=w,sy=h);l.data.spread=math.radians(150);l.parent=e;l.visible_camera=False
    return e
def greattree(s,x,y,k,sc,grp='tree',seed=11,n=420):
    s.tree(x,y,k,.4,sc);H=s.FH[k]*sc;z0=float(s.ground(np.array([x]),np.array([y]))[0]);r=np.random.default_rng(seed);Bs=[B() for _ in range(4)];V,F=ico(1);bl=B();Vb,Fb=ico(3)
    for i in range(n):
        u=((i+.5)/n)**.62;u=1-u;a=i*2.399963+r.normal()*.1;z=H*(.07+.90*u);R=H*.225*((1-u)**.82)*(.90+.14*r.random())+.12;p=np.array([x+math.cos(a)*R,y+math.sin(a)*R,z0+z-R*.17]);Bs[0 if i%5<2 else (i%5)-1].add(V*.040+p,F,0)
        if i%4==0:a2=a+.5;bl.add(Vb*(.085+.03*r.random())+np.array([x+math.cos(a2)*R*.97,y+math.sin(a2)*R*.97,z0+z-R*.17-.10]),Fb,0 if i%8 else 1)
    for q,m in zip(Bs,('bulb','bulbr','bulbb','bulbg')):o=q.obj('bulbs',[MAT[m]]);o.lightgroup=grp
    bl.obj('baubles',[MAT['redgloss'],MAT['gold']])
    st=B();c=np.array([x,y,z0+H*1.0+.35]);P=[]
    for i in range(10):a=i/10*TAU+math.pi/2;q=.62 if i%2==0 else .25;P.append([math.cos(a)*q,0,math.sin(a)*q])
    P=np.array(P);VV=np.r_[P,[[0,-.13,0]],[[0,.13,0]]]+c;F2=[[i,(i+1)%10,10,10] for i in range(10)]+[[(i+1)%10,i,11,11] for i in range(10)];st.add(VV,np.array(F2),0);o=st.obj('star',[MAT['star']],False);o.lightgroup=grp;l=light('POINT',c-np.array([0,.4,0]),(1,.72,.34),60,.25,grp);l.visible_camera=False
    for i in range(18):
        u=(i+.5)/18;a=i*2.4;z=H*(.06+.85*u);R=H*.225*((1-u)**.82)+.55;l=light('POINT',(x+math.cos(a)*R,y+math.sin(a)*R,z0+z),(1.,.60,.27) if i%3 else (1.,.42,.22),20*(1.25-u),.22,grp);l.visible_camera=False
def garland(P0,P1,sag,grp,n=9,seed=1,W=4.5):
    b=B();f=B();P0=np.array(P0,float);P1=np.array(P1,float);t=np.linspace(0,1,60);P=P0+np.outer(t,P1-P0);P[:,2]-=sag*4*t*(1-t);b.add(*tube(P,.012,5),0);strip(b,P+np.array([0,0,.008]),.035,.03,1,7,seed,.6)
    for i in range(n):
        q=(i+.5)/n;p=P0+(P1-P0)*q;p[2]-=sag*4*q*(1-q)+.24;b.add(*tube([p+np.array([0,0,.24]),p+np.array([0,0,.12])],.006,5),0)
        k=np.linspace(0,1,9);V,F=tube(np.c_[p[0]+k*0,p[1]+k*0,p[2]-.12+k*.24],np.sin(np.pi*np.clip(k*.9+.05,0,1))**.55*.105,12);f.add(V,F,0);b.add(*tube([p+np.array([0,0,.115]),p+np.array([0,0,.135])],.055,10),0);blob(b,p+np.array([0,0,.132]),.06,.045,1,seed+i,12,5);l=light('POINT',p-np.array([0,0,.17]),(1.,.52,.20),W,.09,grp);l.visible_camera=False
    b.obj('garl',[MAT['iron'],MAT['snowt']]);o=f.obj('paperlan',[MAT['paper']]);o.lightgroup=grp
_m1=materials
def materials():
    _m1();extramats();m,t,o=nodes('redgloss');p=princ(t,o,Roughness=.12,Metallic=.5);p.inputs['Base Color'].default_value=(.55,.02,.015,1);emit('paper',(1.,.40,.11),2.6);emit('fire',(1.,.40,.085),34.);emit('glyph',(1.,.50,.13),9.)
    for k in('fire','paper','flame','glow','glyph'):
        if k in MAT:MAT[k].cycles.emission_sampling='NONE'
