"""the finished film from the frames in final/.   python3 joinfilm.py [workers]      → final/one_drop.mp4 (with the card), final/one_drop_no_card.mp4, final/one_drop_phone.mp4
the app he uses takes files up to 400 MB: with -crf 19 the film has about 370. the picture is packed in pieces of 480 frames, several at a time, joined without packing again; a piece that is there is kept (delete final/pack to begin again)"""
import os,sys,subprocess;os.environ['FILM']='final'
import film;from concurrent.futures import ThreadPoolExecutor
D=film.R+'/pack/';os.makedirs(D,exist_ok=True);V=['-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-crf','19','-preset','slow','-tune','grain','-pix_fmt','yuv420p','-g','48','-x264-params','open-gop=0']
def one(a,b,ending=False):
    f=D+('ending' if ending else f'{a:05d}')+'.mp4'
    if os.path.exists(f):return f
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-threads','2','-f','rawvideo','-pix_fmt','bgr24','-s',f'{film.W}x{film.H}','-r',str(film.FPS),'-i','-',*V,'-threads','2','-f','mp4',f+'.part'],stdin=subprocess.PIPE)
    if ending:
        for i,g in enumerate(film.ending(film.frame(film.N-1))):p.stdin.write(film.grainy(g,film.N+i).tobytes())
    else:
        for n in range(a,b):p.stdin.write(film.grainy(film.frame(n),n).tobytes())
    p.stdin.close()
    if p.wait():sys.exit('packing failed '+f)
    os.replace(f+'.part',f);print(f,flush=True);return f
def mux(P,out,length,fade):
    open(D+'list.txt','w').write(''.join(f"file '{f}'\n" for f in P));subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',D+'list.txt','-i',film.SONG,'-map','0:v','-map','1:a','-c:v','copy','-af','apad','-c:a','aac','-b:a','320k','-t',f'{length:.3f}','-movflags','+faststart',out],check=True);print(out,os.path.getsize(out)//2**20,'MB',flush=True)
if __name__=='__main__':
    miss=[(p,n) for p in film.PARTS for n in film.span(p) if not film.have(p,n)]
    if miss:sys.exit(f'{len(miss)} frames are missing, the first {miss[:3]}')
    A=list(range(0,film.N,480))
    if A[-1]+48>film.N:A.pop()
    B=A[1:]+[film.N]
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 3) as E:P=list(E.map(lambda q:one(*q),[(a,b) for a,b in zip(A,B)]+[(0,0,True)]))
    o=film.R+'/one_drop';mux(P,o+'.mp4',film.N/film.FPS+12.4,1);mux(P[:-1],o+'_no_card.mp4',film.N/film.FPS,0)
    if not os.path.exists(o+"_phone.mp4"):subprocess.run(['ffmpeg','-y','-v','error','-i',o+'.mp4','-vf','scale=1280:536:flags=lanczos+accurate_rnd+full_chroma_int','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',o+'_phone.mp4'],check=True);print(o+'_phone.mp4',os.path.getsize(o+'_phone.mp4')//2**20,'MB')
