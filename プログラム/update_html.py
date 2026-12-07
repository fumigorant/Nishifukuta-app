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
# grid_final.json の中身（道・川・土地・目じるし）を、マップの HTML に書きこむ
#   python update_html.py              → いちばん上のフォルダの index.html を書きかえ（前のものは .bak に保存）
#                                        （index.html がなければ nishifukuda-map.html）
#   python update_html.py ほかの.html  → そのファイルを書きかえ
import json,shutil
html=sys.argv[1] if len(sys.argv)>1 else next((os.path.join(ROOT,f) for f in('index.html','nishifukuda-map.html') if os.path.exists(os.path.join(ROOT,f))),os.path.join(ROOT,'index.html'))
G=json.load(open('grid_final.json'))
J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
order=['school','kinder','hoiku','temple','shrine','store','gas','shop','bus','conbini','post','fire','kodomo','nogyo','bighouse']  # bighouse（本物にはない家）は最後に置く
PLACE=sorted(G['PLACE'],key=lambda r:(order.index(r[0]),r[1]))
s=open(html).read();L=s.split('\n');c=0
for i,l in enumerate(L):
    if l.startswith('const MAJ='):L[i]='const MAJ='+J(G['MAJ'])+';';c+=1
    elif l.startswith('const MIN='):L[i]='const MIN='+J(G['MIN'])+';';c+=1
    elif l.startswith('const RIV='):L[i]=f"const RIV={J(G['RIV'])},CAN={J(G['CAN'])},POND=[],PARKS=[],HWY=[];";c+=1
    elif l.startswith('const LANDR='):L[i]=f"const LANDR='{G['LANDR']}';";c+=1
    elif l.startswith('const PLACE='):L[i]='const PLACE='+J(PLACE)+';';c+=1
assert c==5,'HTML の中に書きかえる行が見つかりません: %d/5'%c
new='\n'.join(L)
if new!=s:
    shutil.copyfile(html,html+'.bak');open(html,'w').write(new);print('書きかえました:',html,'（前のものは .bak）')
else:print('変更なし:',html)
