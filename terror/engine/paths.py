"""where everything lives, wherever this folder is put"""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READY=os.environ.get('LANTERN_PLACES',os.path.join(ROOT,'places','ready'));PACKED=os.path.join(ROOT,'places','packed');DATA=os.path.join(ROOT,'data');BUILD=os.path.join(ROOT,'build');FONTS=os.path.join(DATA,'fonts');OUT=os.path.join(ROOT,'out')
OW,OH=(int(x) for x in os.environ.get('LANTERN_SIZE','1920x1080').split('x'))
