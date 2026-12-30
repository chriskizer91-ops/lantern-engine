"""keeps Honeysuckle Hollow open. put jobs/NAME.py there; it is run in here, output goes to jobs/NAME.log"""
import sys,os
HH='/tmp/claude-0/s/937269759220/scratchpad/hollow';os.environ['HOLLOW']=os.path.realpath('/home/user/chriskizer91-ops/digital-studio-/terror/places/ready/hollow');os.environ['OUT']=HH+'/out';sys.path.insert(0,HH+'/films/bitcrushed_terror')
def _serve(G):
    import os,time,traceback,io,contextlib,glob
    exec(open(HH+'/base.py').read(),G);print('ready',flush=True)
    while True:
        for f_ in sorted(glob.glob(HH+'/jobs/*.py')):
            b_=io.StringIO();t_=time.time()
            with contextlib.redirect_stdout(b_),contextlib.redirect_stderr(b_):
                try:exec(compile(open(f_).read(),f_,'exec'),G)
                except BaseException:traceback.print_exc()
            open(f_[:-3]+'.log','w').write(b_.getvalue()+f'[{time.time()-t_:.1f}s]\n');os.rename(f_,f_+'.done')
        time.sleep(.15)
_serve(globals())
