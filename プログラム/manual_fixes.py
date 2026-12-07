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
# ユーザーからの指摘などで直す所（simplify のあとに使う）
import json,sys
from comps import comps
p='grid_final.json'
G=json.load(open(p))
FIX={('v',86,149,197):['v',86,154,197],   # 88,149〜88,155 は本物ではつながっていない
     ('v',100,0,169):['v',100,0,155]}     # x=100 の道は y=154 の道で終わり（南へはのびない）
G['MIN']=[FIX.get(tuple(b),b) for b in G['MIN']]
# ゲームのために足す建物（本物にはない。ユーザーの指示）。5つ目の「種類」に「本物にはない」と書いておく
#   大きな家: 「(10,78),(20,78)の上あたりに大きめの家建てて入れるようにして。実際にはないが」→ y=78 の道の北、x=10〜19 に置く
GAME_PLACE=[['bighouse',15,74,'大きな家','家（本物にはない）']]
G['PLACE']=[r for r in G['PLACE'] if not (len(r)>4 and '本物にはない' in r[4])]+GAME_PLACE
lab,n,s=comps(G);print('components',n)
json.dump(G,open(p,'w'),ensure_ascii=False)
