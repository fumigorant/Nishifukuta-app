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
# 水路を本物に合わせて直す（地下の水路は描かない／道の南にそう水路を正しい側へ／道の下で水路をつなげて橋にする）
# と、六軒家まわりの本物のお店・ガソリンスタンド・バス停などを目じるしに加える
import json,sys
import numpy as np
from cancheck import To,Tt     # 本物の水路（地上 / 地下）
G=json.load(open('grid_w2.json'));W,H=G['W'],G['H']
def roadmask(G):
    r=np.zeros((H,W),bool)
    for o,p,s,e in G['MIN']:
        if o=='h':r[p:p+2,s:e+1]=1
        else:r[s:e+1,p:p+2]=1
    for o,p,s,e,n in G['MAJ']:
        if o=='h':r[p:p+5,s:e+1]=1
        else:r[s:e+1,p:p+5]=1
    return r
R=roadmask(G)
# 1) 地下を通る水路（本物は暗きょ）を消す
def under(c):
    x,y,w,h=c;cells=np.array([(xx+.5,yy+.5) for xx in range(x,x+w) for yy in range(y,y+h)])
    do,_=To.query(cells);return (do<=2.5).mean()<0.4
CAN=[c for c in G['CAN'] if not under(c)]
print('removed underground:',[c for c in G['CAN'] if under(c)])
# 2) 六軒家: 道の北にずれていた水路をやめ、道のすぐ南に（本物どおり）
CAN=[c for c in CAN if c not in ([58,145,24,2],[102,145,29,2])]
bands=[b for b in G['MIN'] if b[0]=='h' and ((b[1]==152 and b[3]<=46) or (b[1]==149 and 45<=b[2] and b[3]<=82) or (b[1]==145 and b[2]==81))]
print('road bands along channel:',bands)
rows={}
for x in range(0,129):
    rb=[b[1]+1 for b in bands if b[2]<=x<=b[3]]
    rows[x]=(max(rb)+1 if rb else 147)
cols=[]
prev=None
for x in range(0,129):
    t=rows[x];lo,hi=t,t+1
    if prev and not (lo<=prev[1] and prev[0]<=hi): lo,hi=min(lo,prev[0]),max(hi,prev[1])
    cols.append([x,lo,1,hi-lo+1]);prev=(rows[x],rows[x]+1)
# 同じ高さの列をまとめる
W3=[]
for c in cols:
    if W3 and W3[-1][1]==c[1] and W3[-1][3]==c[3] and W3[-1][0]+W3[-1][2]==c[0]: W3[-1][2]+=1
    else: W3.append(list(c))
print('W3:',W3)
CAN+=W3
# 3) 北と南の水路を道の下でつなぐ（東海通の河合小橋あたり・福田川の西の水路・鳥ヶ地名古屋線の下）
CAN=[c for c in CAN if c!=[58,113,2,38]]
CAN+=[[58,111,2,41],[54,109,2,4],[54,111,6,2],   # 東海通の下（北 x54 → 南 x58）
      [133,109,2,5],                             # 東海通の下（x133）
      [51,23,5,2]]                               # 鳥ヶ地名古屋線の下
# 4) ほかの場所も: 水路が道で切れて、向こう側に続きがあれば道の下でつなぐ
wat=np.zeros((H,W),bool)
for x,y,w,h in G['RIV']+CAN: wat[y:y+h,x:x+w]=1
add=[]
for x,y,w,h in list(CAN):
    if h>w:   # たて
        for dirn,yy in ((-1,y-1),(1,y+h)):
            k=0;ys=yy
            while 0<=ys<H and R[ys,x:x+w].all() and k<7: ys+=dirn;k+=1
            if 0<k<7 and 0<=ys<H and wat[ys,x:x+w].any():
                a,b=sorted((yy,ys-dirn));add.append([x,a,w,b-a+1])
    else:
        for dirn,xx in ((-1,x-1),(1,x+w)):
            k=0;xs=xx
            while 0<=xs<W and R[y:y+h,xs].all() and k<7: xs+=dirn;k+=1
            if 0<k<7 and 0<=xs<W and wat[y:y+h,xs].any():
                a,b=sorted((xx,xs-dirn));add.append([a,y,b-a+1,h])
print('under-road joins:',add)
CAN+=add
G['CAN']=CAN
# 5) 本物の目じるしを追加（場所は OpenStreetMap）
G['PLACE']+= [['store',84,118,'服部家具センター','家具店'],
              ['shop',84,100,'なかむら','食べ物屋'],
              ['shop',95,119,'フジヤ','飲み屋'],
              ['gas',22,118,'三井石油','ガソリンスタンド'],
              ['bus',76,109,'河合小橋','バス停'],
              ['hoiku',183,189,'名古屋市南陽第三保育園','保育園']]
json.dump(G,open('grid_w3.json','w'),ensure_ascii=False)
