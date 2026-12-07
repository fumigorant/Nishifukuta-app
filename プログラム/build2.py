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
import json, math, numpy as np, sys
from build import *
from PIL import Image, ImageDraw
OUT=DATA+os.sep
q6=json.load(open(OS+'w_land.json'))['elements']; q7=json.load(open(OS+'q7.json'))['elements']
blds=list({e['id']:e for i in range(1,7) for e in json.load(open(OS+f'b{i}.json'))['elements']}.values())
# ---- 道 ----
ways=[]
for e in roads:
    t=e['tags'];hw=t['highway']
    if hw in('service','track'):continue
    w=5 if t.get('name') in MAJOR else 2
    ways.append(([tilep(p['lat'],p['lon']) for p in e['geometry']],[key(p) for p in e['geometry']],w,t.get('name','')))
nodes,edges=build(ways); row,col=solve(nodes,edges)
L=[l for l in (clipline(l,W,H) for l in lines_from(nodes,edges,row,col)) if l]
# ---- 川（戸田川）: はば6 ----
rv=[([tilep(p['lat'],p['lon']) for p in e['geometry']],[key(p) for p in e['geometry']],6 if e['tags']['name']=='戸田川' else 4,e['tags']['name']) for e in q6 if e.get('tags',{}).get('waterway')=='river' and e['tags'].get('name') in('戸田川','福田川') and 'geometry' in e]
rn,re_=build(rv,eps=1.2,diag_step=4,toff=3,fine=3); rr,rc=solve(rn,re_,merge=2,T=3.5)
RIV=[]
for o,p,s,e,w,n in (l for l in (clipline(l,W,H) for l in lines_from(rn,re_,rr,rc)) if l):
    RIV.append([s,p,e-s+1,w] if o=='h' else [p,s,w,e-s+1])
# ---- 水路（stream）: はば2、長いものだけ ----
def inbox(P): return any(0<=x<W and 0<=y<H for x,y in P)
cw=[]
for e in q6:
    t=e.get('tags',{})
    if t.get('waterway')!='stream' or 'geometry' not in e:continue
    P=[tilep(p['lat'],p['lon']) for p in e['geometry']]
    if not inbox(P):continue
    if sum(math.dist(a,b) for a,b in zip(P,P[1:]))<10:continue
    cw.append((P,[key(p) for p in e['geometry']],2,''))
cn,ce=build(cw,eps=1.2,diag_step=8); cr,cc=solve(cn,ce,merge=2,T=2.5)
roadmask=np.zeros((H,W),bool)
for o,p,s,e,w,n in L:
    if o=='h':roadmask[p:p+w,s:e+1]=True
    else:roadmask[s:e+1,p:p+w]=True
near=np.zeros((H,W),bool)
from scipy import ndimage
near=ndimage.binary_dilation(roadmask,iterations=2)
CAN=[]
for o,p,s,e,w,n in (l for l in (clipline(l,W,H) for l in lines_from(cn,ce,cr,cc)) if l):
    r=[s,p,e-s+1,w] if o=='h' else [p,s,w,e-s+1]
    x,y,ww,hh=r;sub=near[y:y+hh,x:x+ww]
    if sub.size and sub.mean()>0.6:continue        # 道にそって走る水路は省く
    if max(ww,hh)<6:continue
    CAN.append(r)
# ---- 面: 公園・田畑・池・林・建物 ----
SS=4
def canvas(): im=Image.new('L',(W*SS,H*SS),0); return im,ImageDraw.Draw(im)
def poly_tiles(geom): return [((x)*SS,(y)*SS) for x,y in (tilep(p['lat'],p['lon']) for p in geom)]
def rings_of(e):
    if e['type']=='way' and 'geometry' in e: return [('outer',e['geometry'])]
    if e['type']=='relation':
        # 外側の線をつなげて輪にする
        segs={'outer':[],'inner':[]}
        for m in e.get('members',[]):
            if m.get('type')=='way' and 'geometry' in m: segs.setdefault(m.get('role') or 'outer',[]).append([(p['lat'],p['lon']) for p in m['geometry']])
        out=[]
        for role in ('outer','inner'):
            pool=[s for s in segs.get(role,[])]
            while pool:
                ring=pool.pop(0)
                changed=True
                while changed and ring[0]!=ring[-1]:
                    changed=False
                    for i,s in enumerate(pool):
                        if s[0]==ring[-1]: ring+=s[1:];pool.pop(i);changed=True;break
                        if s[-1]==ring[-1]: ring+=s[::-1][1:];pool.pop(i);changed=True;break
                        if s[-1]==ring[0]: ring=s+ring[1:];pool.pop(i);changed=True;break
                        if s[0]==ring[0]: ring=s[::-1]+ring[1:];pool.pop(i);changed=True;break
                out.append((role,[{'lat':a,'lon':b} for a,b in ring]))
        return out
    return []
def raster(elems):
    im,dr=canvas()
    for e in elems:
        for role,g in rings_of(e):
            if len(g)<3:continue
            dr.polygon(poly_tiles(g),fill=255 if role=='outer' else 0)
    return np.array(im).reshape(H,SS,W,SS).mean(axis=(1,3))/255
tg=lambda e:e.get('tags',{})
park=raster([e for e in q7 if tg(e).get('leisure')=='park']+[e for e in q6 if tg(e).get('leisure') in('park','garden','playground')])>=0.5
farm=raster([e for e in q6 if tg(e).get('landuse') in('farmland','meadow','orchard','greenhouse_horticulture')])>=0.5
water=raster([e for e in q6+q7 if tg(e).get('natural')=='water' and tg(e).get('water')!='river'])>=0.5
wood=raster([e for e in q6 if tg(e).get('natural') in('wood','scrub')])>=0.5
lot=raster([e for e in q6 if tg(e).get('amenity')=='parking'])>=0.5
def area_m2(g):
    P=[rot(p['lat'],p['lon']) for p in g];a=0
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):a+=x0*y1-x1*y0
    return abs(a)/2
small=[e for e in blds if area_m2(e['geometry'])<350]; big=[e for e in blds if area_m2(e['geometry'])>=350]
bs=raster(small); bb=raster(big)>=0.5
house=bs>=0.25
# 番号: 0なし 1田畑 2家 3大きな建物 4公園 5池 6林 7駐車場
cls=np.zeros((H,W),np.uint8)
cls[farm]=1; cls[wood]=6; cls[park]=4; cls[lot]=7; cls[house]=2; cls[bb]=3; cls[water]=5
# 川の帯の中の池は川にまかせる
def rle(a):
    s=a.flatten();out=[];i=0
    while i<len(s):
        j=i
        while j<len(s) and s[j]==s[i] and j-i<35:j+=1
        out.append('0123456789abcdefghijklmnopqrstuvwxyz'[j-i]+str(s[i]));i=j
    return ''.join(out)
# ---- 名前と目じるし ----
q1=json.load(open(OS+'q1.json'))['elements']+json.load(open(OS+'q8.json'))['elements']
names=[]
for e in q1:
    t=e['tags']
    if t.get('place') in('neighbourhood','quarter'):
        la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon'])
        x,y=tilep(la,lo)
        if 0<=x<W and 0<=y<H:names.append({'n':t['name'],'x':round(x),'y':round(y)})
names+=[{'n':'東海通','x':round(JX)+40,'y':round(JY)},{'n':'港中川線','x':round(JX)+9,'y':40},{'n':'福田川','x':round(JX-128),'y':30}]
q3=json.load(open(OS+'q3.json'))['elements']; q5={e['id']:e for e in json.load(open(OS+'q5.json'))['elements']}
def center(e):
    if e['type']=='way' and e['id'] in q5:
        P=[tilep(p['lat'],p['lon']) for p in q5[e['id']]['geometry']];return (sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P))
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon'])
    return tilep(la,lo)
want=[('市立西福田小学校','school','西福田小学校'),('西福田幼稚園','kinder','西福田幼稚園'),('浄恩寺','temple','浄恩寺'),('了誓寺','temple','了誓寺'),('熱田社','shrine','熱田社'),
      ('名古屋福田郵便局','post','名古屋福田郵便局'),('名古屋市消防局港消防署南陽出張所','fire','港消防署 南陽出張所'),('名古屋市とだがわこどもランド','kodomo','とだがわこどもランド'),('フラワーセンター','nogyo','農業文化園')]
PLACE=[]
for e in q3:
    t=e.get('tags',{});n=t.get('name','')
    for src,typ,label in want:
        if n==src:
            x,y=center(e)
            if 0<=x<W and 0<=y<H:PLACE.append([typ,round(x),round(y),label])
    if t.get('shop')=='convenience' or (n=='神明社' and t.get('amenity')=='place_of_worship'):
        x,y=center(e)
        if 2<=x<W-2 and 2<=y<H-2:PLACE.append(['conbini' if t.get('shop') else 'shrine',round(x),round(y),t.get('brand') or n or 'コンビニ'])
MAJ=[[o,p,s,e,n] for o,p,s,e,w,n in L if w==5]; MIN=[[o,p,s,e] for o,p,s,e,w,n in L if w!=5]
json.dump({'W':W,'H':H,'MAJ':MAJ,'MIN':MIN,'RIV':RIV,'CAN':CAN,'LANDR':rle(cls),'NAMES':names,'PLACE':PLACE},open(OUT+'grid.json','w'),ensure_ascii=False)
json.dump({'lines':L,'river':RIV,'canal':CAN},open(OUT+'roads.json','w'),ensure_ascii=False)
np.save(OUT+'cls.npy',cls)
print('roads',len(L),'river',len(RIV),'canal',len(CAN),'place',PLACE,'names',names)
print('cls counts',np.bincount(cls.flatten(),minlength=7))
