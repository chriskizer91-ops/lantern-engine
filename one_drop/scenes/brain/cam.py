"""where the camera stands. all lengths in micrometres (µm), in the axes of the fly map"""
from scene import *
ZF=165.;FOV=52.;HUB=swc(MAIN)[584,:3].astype(float)
_c=view(HUB,19,288-2,ZF,FOV);AIM=HUB+_c.R[0]*7.+_c.R[1]*2.4;CAM=Cam(AIM-_c.R[2]*ZF,AIM,_c.R[1],FOV);AP=CAM.f*15.      # 15 µm: half the width of the lens opening
