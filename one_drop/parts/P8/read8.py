"""reads the pictures full.py writes"""
import numpy as np,OpenEXR
def read(f):
    """→ dict: I light (premultiplied), A cover, Z behind the middle plane (mm), X thing, at corner x, y, w, h of the whole picture"""
    F=OpenEXR.File(f,separate_channels=True);c=F.channels();g=lambda k:c[k].pixels.astype(np.float32);o=dict(I=np.stack([g('R'),g('G'),g('B')],-1),A=g('A'),at=tuple(int(v) for v in str(F.header()['corner']).split(',')))
    if 'Z' in c:o.update(Z=g('Z'),X=np.round(g('X')).astype(np.uint8))
    for k in c:
        if k not in('R','G','B','A','Z','X'):o[k]=g(k)
    return o
