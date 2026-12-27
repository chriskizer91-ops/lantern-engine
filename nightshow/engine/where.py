"""where everything lives, wherever this folder is put"""
import os
E_=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(E_)
BUILD=os.environ.get('NIGHTSHOW_BUILD',ROOT+'/build')+'/';OUT=os.environ.get('NIGHTSHOW_OUT',ROOT+'/out')+'/';FONTS=E_+'/fonts/';LOOK=OUT+'look/'
