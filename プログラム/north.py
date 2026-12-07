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
# 鳥ヶ地名古屋線（北の大通り）を y=22..26 の直線にする。西は32の道、東は港中川線まで。
import json,sys
import numpy as np
from comps import comps
G=json.load(open('grid_w.json'))
Y,X0,X1=22,30,272
MAJ=[b for b in G['MAJ'] if b[4]!='鳥ヶ地名古屋線']+[['h',Y,X0,X1,'鳥ヶ地名古屋線']]
MIN=[]
for b in G['MIN']:
    o,p,s,e=b
    if o=='h' and Y-4<=p<=Y+6 and e>=X0 and s<=X1 and not (e<=X0):   # 大通りに重なる・くっつく横道
        if s<X0: MIN.append(['h',p,s,X0])
        if e>X1: MIN.append(['h',p,X1,e])
        continue
    MIN.append(b)
G2=dict(G,MAJ=MAJ,MIN=MIN)
def idx(G2):
    lab,n,sizes=comps(G2);big=int(np.argmax(sizes))+1;return lab,n,big
lab,n,big=idx(G2);print('before fix comps',n)
# つながらなくなった道: 縦道を大通りまでのばす
for it in range(3):
    lab,n,big=idx(G2)
    if n==1:break
    for b in G2['MIN']:
        o,p,s,e=b
        if o!='v' or not (X0<=p<=X1): continue
        if lab[s,p]!=big and lab[s,p]>0:
            if e<Y: b[3]=Y
            elif s>Y+4: b[2]=Y+4
lab,n,big=idx(G2);print('after extend comps',n)
if n>1:
    keep=[]
    for b in G2['MIN']:
        o,p,s,e=b;y0,x0=(p,s) if o=='h' else (s,p)
        if lab[y0,x0]==big: keep.append(b)
        else: print('drop',b)
    G2['MIN']=keep
    lab,n,big=idx(G2);print('final comps',n)
print('MAJ',len(G2['MAJ']),'MIN',len(G2['MIN']))
json.dump(G2,open('grid_w2.json','w'),ensure_ascii=False)
