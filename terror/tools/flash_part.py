"""flash check of a few seconds after changing the editing table, without joining the film:   OUT=pictures python3 tools/flash_part.py 71.5-76 90-95"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../films/'+os.environ.get('FILM','bitcrushed_terror'),HERE]
from film import *
from edit import Edit
import flash,tempfile
for q in sys.argv[1:]:
    a,b=map(float,q.split('-'));o=tempfile.mktemp('.mp4');E=Edit(*SIZE);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','256x144','-r','30','-i','-','-c:v','libx264','-crf','6',o],stdin=subprocess.PIPE)
    for i in range(math.ceil(a*FPS),math.ceil(b*FPS)):S=[S for S in SHOTS if S.a*FPS-1e-6<=i<S.b*FPS-1e-6];im=cv2.cvtColor(cv2.imread(f'{OUT}/{S[0].name}/{i:05d}.jpg'),cv2.COLOR_BGR2RGB) if S else np.zeros((SIZE[1],SIZE[0],3),np.uint8);p.stdin.write(cv2.resize(table(E,im,i/FPS),(256,144),interpolation=cv2.INTER_AREA).tobytes())
    p.stdin.close();p.wait();C=flash.check(o);os.remove(o);print(q,'light',int(C[0].max()),'red',int(C[1].max()),'  (3 is the limit)')
