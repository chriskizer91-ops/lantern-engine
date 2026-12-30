"""python3 flashat.py DIR a b    is it safe to look at between second a and b? drawn pictures, no film needed"""
import sys,subprocess,os
d,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);f0=round(a*24)
for k in range(3):subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number',str(f0+k*5),'-i',d+'/f%05d.'+('png' if os.path.exists(f'{d}/f{f0:05d}.png') else 'jpg'),'-frames:v',str(round((b-a)*24)),'-vf','fps=30,scale=640:360','-c:v','libx264','-crf','18','out/_f.mp4'],check=True);print(subprocess.run(['python3',os.path.dirname(os.path.abspath(__file__))+'/../../../tools/flash.py','out/_f.mp4'],capture_output=True,text=True).stdout.split('\n')[0][-60:])
