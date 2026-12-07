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
# 元データ（OpenStreetMap）から、マップのデータを最初から全部作り直す
#   python run_all.py          → マップデータ/grid_final.json まで作る
#   python run_all.py --html   → さらに index.html（マップ本体）に書きこむ
import subprocess
steps=['build2.py','west.py','north.py','water3.py','simplify.py','finalize.py','manual_fixes.py']
if '--html' in sys.argv:steps.append('update_html.py')
for f in steps:
    print('==',f,flush=True)
    subprocess.run([sys.executable,os.path.join(HERE,f)],check=True)
print('できました:',os.path.join(DATA,'grid_final.json'))
