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
# simplify.py のあと: 水路・池・駐車場をなくし、目じるしの一覧をつけて grid_final.json を作る
import json
import numpy as np
G=json.load(open('grid_s.json'))
s=G['LANDR'];a=[]
for k in range(0,len(s),2): a+=[int(s[k+1])]*int(s[k],36)
a=np.array(a,np.uint8)
a[(a==5)|(a==7)]=0          # 5=池, 7=駐車場 → なし（川は福田川と戸田川だけ。駐車場は名前のある建物の絵の中だけ）
out=[];i=0
while i<len(a):
    j=i
    while j<len(a) and a[j]==a[i] and j-i<35:j+=1
    out.append('0123456789abcdefghijklmnopqrstuvwxyz'[j-i]+str(a[i]));i=j
G['LANDR']=''.join(out)
G['CAN']=[]                                              # 水路はなし
G['PLACE']=json.load(open('grid_w3.json'))['PLACE']      # 目じるし（water3.py で六軒家のお店などを足したもの）
G['MIN']=[b for b in G['MIN'] if b[3]-b[2]>6]            # 短すぎる切れはしの道は消す
json.dump(G,open('grid_final.json','w'),ensure_ascii=False)
print('MIN',len(G['MIN']),'MAJ',len(G['MAJ']),'RIV',len(G['RIV']),'PLACE',len(G['PLACE']))
