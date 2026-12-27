"""draws the shots of this folder from the command line, the same words as page.js (see lib/paintcli.py)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
def draw(w,sh,s,W,H,n,lit=None):
    """one finished picture (bytes) of shot sh at second s"""
    from tset import smear,film,shotz
    ca,cb,moved=sh.scene(w,s,getattr(sh,'shut',1/48));w.commit();cm=ca
    x,z=shotz(w,cm,W,H,n,lit or ((W//2,H//2) if W>700 else (W,H)));x=smear(x,z,ca,cb,moved) if sh.blur else x
    return film(sh.after(w,x,z,s) if hasattr(sh,'after') else x,sh.exat(s) if hasattr(sh,'exat') else sh.ex,**sh.look)
def main(id):
    import paintcli as P
    from tset import tload,Ship
    import shots
    todo=list(P.frames(id))
    if not todo:print(id,'nothing to draw');return
    import time;t=time.time();sh=shots.SHOTS[id]();w=sh.world();print(id,'ready',round(time.time()-t),flush=True)
    for k,s,f in todo:
        t=time.time();P.save(f,draw(w,sh,s,P.W,P.H,P.N));print(id,k,f'{s:.2f}',f'{time.time()-t:.1f}s',flush=True)
