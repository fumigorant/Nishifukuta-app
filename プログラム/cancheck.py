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
import json,sys
exec(open(os.path.join(HERE,'build.py')).read().split('# ---- 線を簡単にする')[0])
import numpy as np
from scipy.spatial import cKDTree
q6=json.load(open(OS+'w_land.json'))['elements']
rk=json.load(open(OSMDIR+'rk_all.json'))['elements']
els={e['id']:e for e in q6+rk if e.get('geometry') and e['type']=='way'}
def samples(e):
    P=np.array([tilep(p['lat'],p['lon']) for p in e['geometry']]);out=[]
    for a,b in zip(P,P[1:]):
        n=max(1,int(float(np.hypot(*(b-a)))*2))
        for k in range(n): out.append(a+(b-a)*k/n)
    out.append(P[-1]);return np.array(out)
op=[];tu=[]
for e in els.values():
    t=e.get('tags',{})
    if t.get('waterway') in('stream','river','canal','drain'):
        SM=samples(e);(tu if t.get("tunnel") in("yes","culvert") else op).append(SM)
op=np.vstack(op);tu=np.vstack(tu)
To,Tt=cKDTree(op),cKDTree(tu)
if __name__=='__main__':
    G=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'grid_w2.json'))
    for c in G['CAN']:
        x,y,w,h=c;cells=np.array([(xx+.5,yy+.5) for xx in range(x,x+w) for yy in range(y,y+h)])
        do,_=To.query(cells);dt,_=Tt.query(cells)
        fo=(do<=2.5).mean();ft=((dt<=2.5)&(dt<do)).mean()
        print(c,'open%',round(fo*100),'tunnel%',round(ft*100),'FLAG' if fo<0.5 else '')
