# Redraws a small picture four times larger with Real-ESRGAN on the processor (pip install ncnn; the two model files lie in the wheel realesrgan-ncnn-py on PyPI, folder models/). Used by build.py
import ncnn,numpy as np,os
HERE=os.environ.get('MODELS',os.path.dirname(os.path.abspath(__file__))+'/models')
nets={}
def net(m):
    if m not in nets:
        n=ncnn.Net();n.opt.num_threads=2;n.opt.use_vulkan_compute=False;n.opt.use_fp16_arithmetic=False;n.opt.use_fp16_storage=False;n.opt.use_fp16_packed=False;n.opt.use_bf16_storage=False;n.load_param(f'{HERE}/{m}.param');n.load_model(f'{HERE}/{m}.bin');nets[m]=n
    return nets[m]
def up(a,m,pad=12):
    # a HxWx3 float 0..1 -> 4x
    a=np.pad(a,((pad,pad),(pad,pad),(0,0)),'reflect').astype(np.float32)
    M=ncnn.Mat(a.shape[1],a.shape[0],3)
    for c in range(3): np.asarray(M.channel(c))[:]=a[...,c]
    ex=net(m).create_extractor();ex.input('data',M);r,o=ex.extract('output');o=np.array(o).transpose(1,2,0)
    return np.clip(o[pad*4:-pad*4,pad*4:-pad*4],0,1)
