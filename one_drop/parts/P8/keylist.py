"""which moments get a key picture.   python3 keylist.py  → the plan"""
from path import *
def walk(a,b,step,gap):
    """frame numbers from a to b: the picture grows or shrinks by at most `step` (share) from one to the next, and at most `gap` frames pass"""
    o=[a];l=lh(a/24);
    for n in range(a+1,b+1):
        if n<b and (abs(lh((n+1)/24)-l)>step or n+1-o[-1]>gap):o.append(n);l=lh(n/24)
    return (o if b-o[-1]>4 or len(o)<2 else o[:-1])+[b] if o[-1]!=b else o
STEP=float(__import__('os').environ.get('STEP8','.11'))
EYE=walk(5444,5664,STEP,10);CLOSE=walk(5664,5774,STEP*.9,10);WHOLE=walk(5774,5932,STEP*1.1,14)[1:];FLOWER=walk(5924,6074,STEP*1.1,12);FCLOSE=walk(6074,6180,STEP*.9,9)[1:]+[6190,6200,6211]
DROP=list(range(6070,6186,2));FLY=list(range(5928,6041));BACK=walk(5584,5664,.10,12)+walk(5664,5932,.10,12)[1:]+walk(5932,6211,.10,16)[1:]
if __name__=='__main__':
    for k in('EYE','CLOSE','WHOLE','FLOWER','FCLOSE','DROP','FLY','BACK'):q=globals()[k];print(k,len(q),q if len(q)<60 else (q[0],q[-1]))
