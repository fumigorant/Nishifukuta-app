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
# 境政成新田蟹江線(x=30..34, 中心32)より西は実際の道を使わず、32の道に垂直な横道だけで作り直す。東海通は西端までまっすぐ。
import json,sys
from comps import comps
G=json.load(open('grid.json'))
XM=30          # 大通り(5マス)の左端。北側 y<110
XS=31          # 東海通より南は ふつうの道(2マス) x=31..32 をまっすぐ下まで
TY=110         # 東海通 y=110..114
# 大通り: 東海通の階段をやめて1本の直線に
MAJ=[b for b in G['MAJ'] if not (b[4]=='東海通')]
MAJ.insert(0,['h',TY,0,G['W']-1,'東海通'])
# ふつうの道
MIN=[]
for o,p,s,e in G['MIN']:
    if o=='v':
        if p<XM: continue                                   # 西側の縦道は消す
        if p in (31,33) and s>=TY-1: continue               # 南の32の道(ずれ)は作り直す
        MIN.append([o,p,s,e]);continue
    lim=XM if p<TY else XS
    if e<lim+1: continue                                    # 西側だけの横道は消す
    if p>TY+4 and s<=lim+6: s=lim                           # 南: 新しい縦道につなぐ
    s=max(s,lim)
    MIN.append([o,p,s,e])
MIN.append(['v',XS,TY+5,G['H']-1])
# 西側の横道（32の道に垂直）。東側の道と一直線になる所はそろえる
north=[10,23,37,51,64,78,94]
south=[131,152,170,187]
for y in north: MIN.append(['h',y,0,XM])
for y in south: MIN.append(['h',y,0,XS])
G2=dict(G);G2['MAJ']=MAJ;G2['MIN']=MIN
lab,n,sizes=comps(G2)
print('components',n,'MAJ',len(MAJ),'MIN',len(MIN))
json.dump(G2,open('grid_w.json','w'),ensure_ascii=False)
