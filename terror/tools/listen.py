"""what is in a new song?   python3 tools/listen.py song.mp3 [--bpm 147] [--meter 4]
   writes out/<song>/heard.json (beats, bars, drum hits, every plucked note, every bass slam), song.wav, and "what I heard.png": look at that picture first"""
import sys,os,json,argparse,subprocess;R=os.path.dirname(os.path.abspath(__file__))+'/..';sys.path.insert(0,R+'/engine')
p=argparse.ArgumentParser();p.add_argument('song');p.add_argument('--bpm',type=float);p.add_argument('--meter',type=int);a=p.parse_args()
import song,ears
o=f'{R}/out/{os.path.splitext(os.path.basename(a.song))[0]}';os.makedirs(o,exist_ok=True);M,X=song.listen(a.song,meter=a.meter,bpm=a.bpm);M['ears']=ears.more(a.song);json.dump(M,open(o+'/heard.json','w'));song.picture(M,X,o+'/what I heard.png')
subprocess.run(['ffmpeg','-y','-v','error','-i',a.song,'-ar','48000',o+'/song.wav'],check=True);print('see',os.path.realpath(o))
