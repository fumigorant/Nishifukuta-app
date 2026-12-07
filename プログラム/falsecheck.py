import os,sys,builtins
# --- フォルダの場所（このファイルの1つ上が「西福田ゲーム」フォルダ）---
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
OSMDIR=os.path.join(ROOT,'元データ_OpenStreetMap')+os.sep;DATA=os.path.join(ROOT,'マップデータ')
os.makedirs(DATA,exist_ok=True);os.chdir(DATA)
if HERE not in sys.path:sys.path.insert(0,HERE)
# Windows でも日本語の JSON を読み書きできるように、文字コードは UTF-8 にそろえる
if not getattr(builtins,'_nf_utf8',False):
    _open=builtins.open
    def _uopen(f,mode='r',*a,**k):
        if 'b' not in mode and not a and 'encoding' not in k:k['encoding']='utf-8'
        return _open(f,mode,*a,**k)
    builtins.open=_uopen;builtins._nf_utf8=True
# ---
# 格子の道のうち、本物の道から遠い（＝本物にない）部分をさがす
import json,sys
exec(open(os.path.join(HERE,'build.py')).read().split('# ---- 線を簡単にする')[0])
import numpy as np
from scipy.spatial import cKDTree
rk=json.load(open(OSMDIR+'rk_all.json'))['elements']
els={e['id']:e for e in roads+rk if e.get('geometry') and e['type']=='way' and e.get('tags',{}).get('highway') in ('primary','secondary','tertiary','unclassified','residential','living_street','primary_link','secondary_link','tertiary_link')}
pts=[]
for e in els.values():
    P=np.array([tilep(p['lat'],p['lon']) for p in e['geometry']])
    for a,b in zip(P,P[1:]):
        n=max(1,int(float(np.hypot(*(b-a)))*2))
        for k in range(n): pts.append(a+(b-a)*k/n)
T=cKDTree(np.array(pts))
G=json.load(open(sys.argv[1]))
X0,X1,Y0,Y1=[int(v) for v in sys.argv[2:6]] if len(sys.argv)>5 else (0,440,0,200)
for k,(o,p,a,b) in enumerate(G['MIN']):
    xs=[];run=[]
    for q in range(a,b+1):
        c=(q+0.5,p+1.0) if o=='h' else (p+1.0,q+0.5)
        if not(X0<=c[0]<X1 and Y0<=c[1]<Y1):run=[];continue
        d,_=T.query(c)
        if d>4.0: run.append(q)
        else:
            if len(run)>=4: xs.append((run[0],run[-1]))
            run=[]
    if len(run)>=4: xs.append((run[0],run[-1]))
    if xs: print(k,[o,p,a,b],'far from real roads at',xs)
