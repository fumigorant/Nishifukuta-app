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
# 細かい道を「ほぼ格子」にする。がたがたは川ぞいだけ。水路・池はなし。
import json,sys
import numpy as np
from scipy import ndimage
from comps import comps
G=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'grid_w3.json'));W,H=G['W'],G['H']
RV=np.zeros((H,W),bool)
for x,y,w,h in G['RIV']:RV[y:y+h,x:x+w]=1
RN=ndimage.binary_dilation(RV,iterations=3)
MAJ=G['MAJ']
def cells(o,p,a,b,w=2):
    return (slice(p,p+w),slice(a,b+1)) if o=='h' else (slice(a,b+1),slice(p,p+w))
segs=[]
for o,p,a,b in G['MIN']:
    m=np.zeros((H,W),bool);m[cells(o,p,a,b)]=1
    fixed=RN[m].mean()>=0.5
    segs.append(dict(o=o,p=p,a=a,b=b,fixed=bool(fixed),dead=False))
n=len(segs)
# --- つながり（元の形で）: 線の端 と 直交する線 ---
def touch_end(S,T,end):
    """S の端(end=0:a側,1:b側) に T(直交) がふれるか"""
    e=S['a'] if end==0 else S['b']
    # T の帯が S の端近く（端から±2）を横切り、S の幅にかかる
    if not (T['a']<=S['p']+2 and T['b']>=S['p']-1): return False
    return (T['p']+1>=e-2 and T['p']<=e+2)
def touch_maj_end(S,M,end):
    o,p,a,b,nm=M
    if o==S['o']: return False
    e=S['a'] if end==0 else S['b']
    if not (a<=S['p']+2 and b>=S['p']-1): return False
    return p+4>=e-2 and p<=e+2
class UF:
    def __init__(s,n):s.p=list(range(n))
    def f(s,i):
        while s.p[i]!=i:s.p[i]=s.p[s.p[i]];i=s.p[i]
        return i
    def u(s,a,b):s.p[s.f(a)]=s.f(b)
def chains(ids):
    uf=UF(n)
    for i in ids:
        A=segs[i]
        for j in ids:
            if j<=i:continue
            B=segs[j]
            if A['o']!=B['o']:continue
            dy=abs(A['p']-B['p'])
            if dy>6:continue
            ov=min(A['b'],B['b'])-max(A['a'],B['a'])
            if dy<=3 and ov>=-3: uf.u(i,j)
            elif -3<=ov<=3: uf.u(i,j)
    grp={}
    for i in ids: grp.setdefault(uf.f(i),[]).append(i)
    return list(grp.values())
movable=[i for i,S in enumerate(segs) if not S['fixed']]
def build_chains(excl=set()):
    ch=chains([i for i in movable if i not in excl])
    cid={}
    for k,c in enumerate(ch):
        for i in c: cid[i]=k
    return ch,cid
ch,cid=build_chains()
# --- 段差（ジグザグをつなぐ短い線）を消す ---
jogs=set()
for i,S in enumerate(segs):
    if S['fixed'] or S['b']-S['a']+1>9:continue
    if len(ch[cid[i]])>1:continue          # ほかの線とつながる長い道の一部なら残す
    ends=[]
    for end in (0,1):
        c=[cid[j] for j,T in enumerate(segs) if j in cid and T['o']!=S['o'] and touch_end(S,T,end)]
        ends.append(set(c))
    if ends[0]&ends[1]: jogs.add(i)
ch,cid=build_chains(jogs)
for i in jogs: segs[i]['dead']=True
# --- 各くさりを1本のまっすぐな線に ---
lines=[]
for c in ch:
    L=np.array([segs[i]['b']-segs[i]['a']+1 for i in c],float);P=np.array([segs[i]['p'] for i in c])
    o=np.argsort(P);cum=np.cumsum(L[o]);pos=int(P[o][np.searchsorted(cum,cum[-1]/2)])
    lines.append(dict(o=segs[c[0]]['o'],p=pos,mem=c,a=min(segs[i]['a'] for i in c),b=max(segs[i]['b'] for i in c),fixed=False))
for i,S in enumerate(segs):
    if S['fixed']: lines.append(dict(o=S['o'],p=S['p'],mem=[i],a=S['a'],b=S['b'],fixed=True))
lid={}
for k,L in enumerate(lines):
    for i in L['mem']: lid[i]=k
# --- 端を、つながっていた相手の新しい位置まで のばす／ちぢめる ---
alive=[i for i,S in enumerate(segs) if not S['dead']]
for k,L in enumerate(lines):
    for end in (0,1):
        mi=min(L['mem'],key=lambda i:segs[i]['a']) if end==0 else max(L['mem'],key=lambda i:segs[i]['b'])
        S=segs[mi];orig=S['a'] if end==0 else S['b']
        cand=[]
        for j in alive:
            T=segs[j]
            if T['o']==S['o'] or not touch_end(S,T,end):continue
            q=lines[lid[j]]['p'];cand.append(q if end==0 else q+1)
        for M in MAJ:
            if touch_maj_end(S,M,end): cand.append(M[1] if end==0 else M[1]+4)
        if cand:
            v=min(cand,key=lambda v:abs(v-orig))
            if end==0:L['a']=v
            else:L['b']=v
out=[]
for L in lines:
    if L['b']-L['a']<1:continue
    out.append([L['o'],L['p'],max(0,L['a']),min(L['b'],(W if L['o']=='h' else H)-1)])
G2=dict(G);G2['MIN']=out;G2['CAN']=[]
lab,nc,sizes=comps(G2);big=int(np.argmax(sizes))+1
print('lines',len(out),'jogs',len(jogs),'chains',len(ch),'fixed',sum(1 for L in lines if L['fixed']),'components',nc)
json.dump(G2,open('grid_s0.json','w'),ensure_ascii=False)
# ===== 仕上げ =====
def clean(MIN):
    changed=True
    while changed:
        changed=False
        # a) すぐとなりに平行な道があれば1本に
        MIN.sort(key=lambda b:-(b[3]-b[2]))
        for i in range(len(MIN)):
            if MIN[i] is None:continue
            for j in range(i+1,len(MIN)):
                if MIN[j] is None or MIN[j][0]!=MIN[i][0]:continue
                A,B=MIN[i],MIN[j]
                if abs(A[1]-B[1])<=3 and min(A[3],B[3])-max(A[2],B[2])>=0:
                    MIN[i]=[A[0],A[1],min(A[2],B[2]),max(A[3],B[3])];MIN[j]=None;changed=True
        MIN[:]=[b for b in MIN if b]
        # b) 大通りのすぐ横を平行に走る細い道は消す
        keep=[]
        for b in MIN:
            o,p,a,e=b;drop=False
            for M in MAJ:
                if M[0]!=o:continue
                if -6<=p-M[1]<=8:
                    ov=min(e,M[3])-max(a,M[2])
                    if ov>0.5*(e-a+1):drop=True
            if drop:changed=True
            else:keep.append(b)
        MIN[:]=keep
        # c) どこにもつながらない短い行き止まりは消す
        G3=dict(G);G3['MIN']=MIN;G3['CAN']=[]
        R=np.zeros((H,W),int)
        for o,p,a,e,*_ in MAJ:R[cells(o,p,a,e,5)]+=1
        for o,p,a,e in MIN:R[cells(o,p,a,e)]+=1
        keep=[]
        for b in MIN:
            o,p,a,e=b
            def endfree(v):
                # 端の先 1マスに、ほかの道があるか
                if o=='h':
                    xs=[v-1] if v==a else [v+1]
                    if not(0<=xs[0]<W):return True
                    return not (R[p:p+2,xs[0]]>0).any() and not ((R[p-1,a:e+1]>0)[v-a] if p-1>=0 else False) and not ((R[p+2,a:e+1]>0)[v-a] if p+2<H else False)
                else:
                    ys=[v-1] if v==a else [v+1]
                    if not(0<=ys[0]<H):return True
                    return not (R[ys[0],p:p+2]>0).any()
            L=e-a+1
            # 途中でほかの道と交わっているか
            m=np.zeros((H,W),bool);m[cells(o,p,a,e)]=1
            dil=ndimage.binary_dilation(m)&~m
            touches=(R[dil]>0).sum()
            if L<=6 and touches<=2:changed=True;continue
            keep.append(b)
        MIN[:]=keep
    return MIN
out=clean(out)
# d) 行き止まり: 地図の端が近ければ端まで、少し先に道があればそこまでのばす。だめなら短いしっぽは切る
def roadmask(MIN,skip=None):
    R=np.zeros((H,W),bool)
    for o,p,a,e,*_ in MAJ:R[cells(o,p,a,e,5)]=1
    for k,(o,p,a,e) in enumerate(MIN):
        if k!=skip:R[cells(o,p,a,e)]=1
    return R
def endinfo(R,o,p,a,e,end):
    v=a if end==0 else e;d=-1 if end==0 else 1
    blk=np.zeros((H,W),bool)
    if o=='h':blk[p:p+2,v:v+1]=1
    else:blk[v:v+1,p:p+2]=1
    return (R&ndimage.binary_dilation(blk)).any()
for it in range(6):
    ch=False
    for k in range(len(out)):
        if out[k] is None:continue
        o,p,a,e=out[k];R=roadmask([b if b else ['h',0,1,0] for b in out],k)
        LIM=W if o=='h' else H
        for end in (0,1):
            o,p,a,e=out[k]
            if endinfo(R,o,p,a,e,end):continue
            v=a if end==0 else e;d=-1 if end==0 else 1
            # 地図の端
            if (end==0 and a<=6) or (end==1 and e>=LIM-7):
                if end==0:out[k][2]=0
                else:out[k][3]=LIM-1
                ch=True;continue
            # 先に道（川はこえない）
            hit=None
            for t in range(1,17):
                q=v+d*t
                if not(0<=q<LIM):break
                sl=(slice(p,p+2),q) if o=='h' else (q,slice(p,p+2))
                if RV[sl].any():break
                if R[sl].any():hit=t;break
            if hit:
                if end==0:out[k][2]=v-hit+1
                else:out[k][3]=v+hit-1
                ch=True;continue
            # しっぽを切る: いちばん端の交わりまで
            m=np.zeros((H,W),bool)
            side=np.zeros(LIM,bool)
            for q in range(a,e+1):
                sl=(slice(max(0,p-1),p+3),slice(q,q+1)) if o=='h' else (slice(q,q+1),slice(max(0,p-1),p+3))
                side[q]=R[sl].any()
            qs=np.nonzero(side)[0]
            if len(qs)==0:out[k]=None;ch=True;break
            if end==0:
                na=int(qs.min())
                if na-a<=10 and na>a:out[k][2]=na;ch=True
            else:
                ne=int(qs.max())
                if e-ne<=10 and ne<e:out[k][3]=ne+1;ch=True
        if out[k] and out[k][3]-out[k][2]<4:out[k]=None;ch=True
    out=[b for b in out if b]
    if not ch:break
out=clean(out)
G2=dict(G);G2['MIN']=out;G2['CAN']=[]
lab,nc,sizes=comps(G2);big=int(np.argmax(sizes))+1
# 本線につながらない道は消す
keep=[]
for b in out:
    o,p,a,e=b;y,x=(p,a) if o=='h' else (a,p)
    if lab[y,x]==big:keep.append(b)
    else:print('drop island',b)
G2['MIN']=keep
lab,nc,sizes=comps(G2)
print('final lines',len(keep),'components',nc)
json.dump(G2,open('grid_s.json','w'),ensure_ascii=False)
