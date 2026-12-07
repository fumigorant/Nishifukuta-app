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
# 本物の道（OpenStreetMap）を、いまのマップ（grid_final.json）に重ねた画像を作る
#   python real_overlay.py            → マップデータ/real_overlay.png（全体）と real_overlay_rokkenya.png（六軒家まわり）
#   灰色の帯 = マップのふつうの道、橙の帯 = 大通り、水色 = 川、黒い線 = 本物の道、赤い太線 = 本物の橋、桃色の点 = 名前のある場所
import json,sys
exec(open(os.path.join(HERE,'build.py')).read().split('# ---- 線を簡単にする')[0])
from PIL import Image,ImageDraw
G=json.load(open('grid_final.json'))
roads=json.load(open(OSMDIR+'w_roads.json'))['elements']
rk=json.load(open(OSMDIR+'rk_all.json'))['elements']
land=json.load(open(OSMDIR+'w_land.json'))['elements']
seen=set();ways=[]
for e in roads+rk:
    if e.get('type')=='way' and 'highway' in e.get('tags',{}) and e.get('geometry') and e['id'] not in seen:
        seen.add(e['id']);ways.append(e)
rivers=[e for e in land+rk if e.get('geometry') and e.get('tags',{}).get('waterway')=='river']
def draw(X0,Y0,X1,Y1,Z,out,names):
    im=Image.new('RGB',((X1-X0)*Z,(Y1-Y0)*Z),(240,236,225));d=ImageDraw.Draw(im)
    T=lambda p:((tilep(p['lat'],p['lon'])[0]-X0)*Z,(tilep(p['lat'],p['lon'])[1]-Y0)*Z)
    box=lambda x0,y0,x1,y1,c:d.rectangle([(x0-X0)*Z,(y0-Y0)*Z,(x1-X0)*Z-1,(y1-Y0)*Z-1],fill=c)
    for x,y,w,h in G['RIV']:box(x,y,x+w,y+h,(170,205,245))
    for o,p,s,e in G['MIN']:
        if o=='h':box(s,p,e+1,p+2,(205,205,205))
        else:box(p,s,p+2,e+1,(205,205,205))
    for o,p,s,e,n in G['MAJ']:
        if o=='h':box(s,p,e+1,p+5,(250,215,160))
        else:box(p,s,p+5,e+1,(250,215,160))
    for e in rivers:d.line([T(p) for p in e['geometry']],fill=(0,90,220),width=max(1,Z//2))
    for e in ways:
        t=e['tags'];hw=t['highway']
        if hw in('footway','path','steps','cycleway','pedestrian'):continue
        P=[T(p) for p in e['geometry']]
        if t.get('bridge'):d.line(P,fill=(220,0,0),width=max(3,Z))
        else:d.line(P,fill=(40,40,40) if hw!='service' else (130,100,70),width=max(1,Z//3))
    if names:
        for n in G['NAMES']:
            x,y=(n['x']-X0)*Z,(n['y']-Y0)*Z;d.ellipse([x-4,y-4,x+4,y+4],fill=(200,0,150))
        for t,x,y,*_ in [r for r in G['PLACE'] if not (len(r)>4 and '本物にはない' in r[4])]:  # 本物にはない建物は描かない
            x,y=(x-X0)*Z,(y-Y0)*Z;d.rectangle([x-3,y-3,x+3,y+3],outline=(200,0,150),width=2)
    # 20マスごとの目もり
    for gx in range((X0//20+1)*20,X1,20):d.line([((gx-X0)*Z,0),((gx-X0)*Z,4*Z//2)],fill=(0,0,0),width=1)
    for gy in range((Y0//20+1)*20,Y1,20):d.line([(0,(gy-Y0)*Z),(4*Z//2,(gy-Y0)*Z)],fill=(0,0,0),width=1)
    im.save(out);print(out,im.size)
draw(0,0,G['W'],G['H'],3,'real_overlay.png',True)
draw(20,90,165,200,8,'real_overlay_rokkenya.png',True)
