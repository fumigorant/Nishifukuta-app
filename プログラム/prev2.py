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
import json,numpy as np
from PIL import Image, ImageDraw
G=json.load(open('grid.json'));W,H=G['W'],G['H'];cls=np.load('cls.npy')
pal={0:(225,220,200),1:(205,226,160),2:(196,120,96),3:(150,150,160),4:(140,196,111),5:(120,180,235),6:(60,120,60)}
img=np.zeros((H,W,3),np.uint8)
for k,c in pal.items():img[cls==k]=c
for x,y,w,h in G['CAN']:img[y:y+h,x:x+w]=(74,146,220)
for x,y,w,h in G['RIV']:img[y:y+h,x:x+w]=(50,110,200)
for o,p,s,e in G['MIN']:
    if o=='h':img[p:p+2,s:e+1]=(255,255,255)
    else:img[s:e+1,p:p+2]=(255,255,255)
for o,p,s,e,n in G['MAJ']:
    if o=='h':img[p:p+5,s:e+1]=(242,181,68)
    else:img[s:e+1,p:p+5]=(242,181,68)
Z=2;im=Image.fromarray(img).resize((W*Z,H*Z),Image.NEAREST);d=ImageDraw.Draw(im)
for t,x,y,n in G['PLACE']:d.ellipse([x*Z-4,y*Z-4,x*Z+4,y*Z+4],fill=(220,0,0));d.text((x*Z+5,y*Z-6),t,fill=(0,0,0))
im.save('prev2.png')
