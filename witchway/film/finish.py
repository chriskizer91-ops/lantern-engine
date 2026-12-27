"""pictures + sound -> the film.   python3 film/finish.py out/film [--phone]
   the footsteps are taken from where her boots really touch the ground in the walk"""
import sys,os,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','engine')]
import film,music,witch
C=film.CUT; FPS=film.FPS
def steps():
    """(film time, loudness, left..right) of every footfall, from the rig itself"""
    class Q: pass
    R=witch.record(film.TAKES); ids=witch.bones(); o=[]
    for shot,name,off,g in((1,'boots',.10,.62),(2,'gate',0.,.48),(3,'west',0.,.36),(4,'pass',0.,.20),(11,'arrive',0.,.32),(16,'away',0.,.42)):
        J=R[name][0].reshape(-1,79,3,4)
        for k,side in enumerate('LR'):
            y=J[:,ids['ft'+side],1,3]; p=J[:,ids['ft'+side],:,3]; lo=y.min(); v=np.r_[0,np.linalg.norm(np.diff(p[:,[0,2]],axis=0),axis=1)]*FPS
            for i in range(2,len(v)):   # the moment a moving foot comes to rest
                if v[i]<.25<=v[i-1] and v[max(i-6,0):i].max()>.6:
                    t=C[shot]+i/FPS-off
                    if C[shot]-.05<t<(C[18] if shot==16 else C[shot+1])-.03: o.append((t,g*(.9+.2*((i*7)%5)/5),.42+.16*k))
    o=[q for q in sorted(o) if q[0]<C[16]+2.5 or C[16]+5.25<q[0]<C[16]+8.8]; return [q for i,q in enumerate(o) if i==0 or q[0]-o[i-1][0]>.28]
SILENT={'step','anvil'}   # Christopher, December 2026: no footsteps and no hammer in this film
def cues():
    a=[(t,'step',g,p) for t,g,p in steps()]
    a+=[(0.,'wind',.11,9.5),(0.,'crickets',.034,18.),(8.5,'wind',.055,18.),(24.,'crickets',.030,16.),(39.,'fire',.21,15.2),(53.8,'wind',.085,16.5),(54.,'crickets',.032,15.),
        (39.04,'anvil',.23,None),(40.55,'anvil',.08,None),(24.9,'chime',.060,[1864.7,2349.3,2793.8]),(35.2,'chime',.085,[1396.9,1864.7,2349.3,2793.8]),(48.75,'chime',.085,[1174.7,1396.9,1864.7,2349.3,2793.8]),(62.5,'chime',.060,[932.3,1174.7,1396.9,1864.7])]
    return [(t,k,0. if k in SILENT else g,e) for t,k,g,e in a]   # silent, not left out: the fire's crackle is drawn by chance after them and would change
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True)
if __name__=='__main__':
    d=sys.argv[1]; n=int(np.ceil(C[-1]*FPS-1e-6)); miss=[i for i in range(n) if not os.path.exists(f'{d}/{i:05d}.jpg')]
    if '--sound' in sys.argv:   # only the sound is new: the pictures in film.mp4 and phone.mp4 stay as they are, bit for bit
        music.build(cues(),d+'/sound.wav')
        for f,b in(('film','256k'),('phone','160k')):
            if os.path.exists(f'{d}/{f}.mp4'): run('-i',f'{d}/{f}.mp4','-i',d+'/sound.wav','-map','0:v','-map','1:a','-map_metadata','0','-c:v','copy','-c:a','aac','-b:a',b,'-metadata','comment=NOIZY STUDIO PRODUCTIONS','-movflags','+faststart','-t',f'{n/FPS:.4f}',f'{d}/{f}.new.mp4'); os.replace(f'{d}/{f}.new.mp4',f'{d}/{f}.mp4'); print(f,'has its new sound',flush=True)
        sys.exit()
    if miss: sys.exit(f'{len(miss)} pictures are still missing, the first is {miss[0]} ({miss[0]/FPS:.2f} s)')
    music.build(cues(),d+'/sound.wav'); print('sound done',flush=True); T=f'{n/FPS:.4f}'; pic=['-framerate',FPS,'-i',f'{d}/%05d.jpg','-i',d+'/sound.wav']; tag=['-metadata','title=Follow Me Down: Witch Way','-metadata','artist=noiz','-metadata','comment=NOIZY STUDIO PRODUCTIONS','-movflags','+faststart','-t',T]
    x=['-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']; conv='scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709'
    run(*pic,'-vf',f'{conv},pad=1920:1080:0:(oh-ih)/2:black',*x,'-preset','slow','-crf','17','-tune','film','-c:a','aac','-b:a','256k',*tag,d+'/film.mp4'); print('film',round(os.path.getsize(d+'/film.mp4')/1e6,1),'MB',flush=True)
    if '--phone' in sys.argv: run(*pic,'-vf',f'{conv},scale=1280:544:flags=lanczos,pad=1280:720:0:(oh-ih)/2:black',*x,'-preset','slow','-crf','22','-profile:v','high','-level','4.0','-c:a','aac','-b:a','160k',*tag,d+'/phone.mp4'); print('phone',round(os.path.getsize(d+'/phone.mp4')/1e6,1),'MB',flush=True)
