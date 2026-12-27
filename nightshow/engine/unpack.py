"""the truck (from Hollow Creek) travels packed: this opens it"""
import lzma,os,shutil;from where import *
os.makedirs(BUILD,exist_ok=True);D=E_+'/truck/'
for f in os.listdir(D):
    if f.endswith('.xz'):open(BUILD+f[:-3],'wb').write(lzma.open(D+f).read())
    else:shutil.copy(D+f,BUILD+f)
