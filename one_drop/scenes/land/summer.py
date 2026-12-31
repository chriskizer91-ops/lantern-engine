"""find the clearest summer Sentinel-2 days over the Smokies (AWS open data, sentinel-cogs)"""
import re,sys,json,requests;from concurrent.futures import ThreadPoolExecutor
S=requests.Session();S.headers['User-Agent']='film-stills-script';B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def go(t):
    o=[]
    for y in range(2018,2027):
        for m in(6,7,8):
            x=S.get(B,params={'list-type':2,'prefix':f'sentinel-s2-l2a-cogs/{t}/{y}/{m}/','delimiter':'/'},timeout=60).text;o+=[(y,m,n) for n in sorted(set(re.findall(r'(S2[ABC]_[0-9A-Z]+_[0-9]+_[0-9]_L2A)/<',x)))]
    def j(a):
        try:p=S.get(f'{B}sentinel-s2-l2a-cogs/{t}/{a[0]}/{a[1]}/{a[2]}/{a[2]}.json',timeout=60).json()['properties'];return p.get('eo:cloud_cover',99),p.get('s2:nodata_pixel_percentage',0),a[2]
        except Exception as e:return 999,0,a[2]+str(e)[:40]
    with ThreadPoolExecutor(12) as P:r=sorted(P.map(j,o))
    print(t,len(r));[print('  ',q) for q in r[:14]]
for t in sys.argv[1:]:go(t)
