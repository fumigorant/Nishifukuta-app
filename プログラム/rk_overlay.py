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
from PIL import Image,ImageDraw
E=json.load(open(OSMDIR+'rk_all.json'))['elements']
G=json.load(open('grid_w2.json'))
X0,Y0,X1,Y1=20,90,165,200;Z=8
im=Image.new('RGB',((X1-X0)*Z,(Y1-Y0)*Z),(240,236,225));d=ImageDraw.Draw(im)
T=lambda p:((tilep(p['lat'],p['lon'])[0]-X0)*Z,(tilep(p['lat'],p['lon'])[1]-Y0)*Z)
# grid roads faint
for o,p,s,e in G['MIN']:
    r=[s,p,e+1,p+2] if o=='h' else [p,s,p+2,e+1]
    d.rectangle([(r[0]-X0)*Z,(r[1]-Y0)*Z,(r[2]-X0)*Z-1,(r[3]-Y0)*Z-1],fill=(225,225,225))
for o,p,s,e,n in G['MAJ']:
    r=[s,p,e+1,p+5] if o=='h' else [p,s,p+5,e+1]
    d.rectangle([(r[0]-X0)*Z,(r[1]-Y0)*Z,(r[2]-X0)*Z-1,(r[3]-Y0)*Z-1],fill=(250,220,170))
for x,y,w,h in G['CAN']+G['RIV']:
    d.rectangle([(x-X0)*Z,(y-Y0)*Z,(x+w-X0)*Z-1,(y+h-Y0)*Z-1],fill=(190,215,245))
for e in E:
    t=e.get('tags',{});g=e.get('geometry')
    if t.get('natural')=='water' and g: d.polygon([T(p) for p in g],fill=(120,170,230))
for e in E:
    t=e.get('tags',{});g=e.get('geometry')
    if not g: continue
    P=[T(p) for p in g]
    if 'waterway' in t:
        tun=t.get('tunnel') in('yes','culvert')
        col=(150,150,150) if tun else ((0,90,220) if t['waterway'] in('stream','river') else (60,170,255))
        d.line(P,fill=col,width=3 if not tun else 2)
    elif 'highway' in t:
        hw=t['highway']
        col=(220,0,0) if t.get('bridge') else ((40,40,40) if hw in('primary','secondary','tertiary','unclassified','residential') else (140,100,60))
        d.line(P,fill=col,width=5 if t.get('bridge') else 2)
for e in E:
    t=e.get('tags',{})
    if 'lat' in e and t.get('name'):
        x,y=T(e);d.ellipse([x-5,y-5,x+5,y+5],fill=(200,0,150))
im.save('rk_overlay.png');print(im.size)
