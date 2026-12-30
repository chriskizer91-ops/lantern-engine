import sys,os,time
HH='/tmp/claude-0/s/937269759220/scratchpad/hollow';O='/tmp/claude-0/s/937269759220/scratchpad/quality';os.environ['HOLLOW']=os.path.realpath('/home/user/chriskizer91-ops/digital-studio-/terror/places/ready/hollow');os.environ['OUT']=O+'/out';sys.path.insert(0,HH+'/films/bitcrushed_terror')
exec(open(HH+'/base.py').read())
for l in open(HH+'/scripts/try1.py').read().split('\n'):
    if l.startswith(('S1=','def fw','def rt','def crouch','def key','def small','from','import')) or 'Pose_=' in l:exec(l)
