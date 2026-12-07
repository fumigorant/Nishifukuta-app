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
"""OpenStreetMap の本物の道を、たて・よこの格子の道に直す"""
import json, math, numpy as np
from collections import defaultdict
OS=OSMDIR
O=(35.1137759,136.8056304)            # 西福田交差点
KX=111320*math.cos(math.radians(O[0])); KY=110950
S=4.4                                  # 1マス = 4.4m
W,H=440,200; JX,JY=270.5,111.5          # 交差点のマス
TH=math.radians(3.5); CT,ST=math.cos(TH),math.sin(TH)
def rot(la,lo):
    x=(lo-O[1])*KX; y=(O[0]-la)*KY
    return (x*CT+y*ST, -x*ST+y*CT)
roads=json.load(open(OS+'w_roads.json'))['elements']
MAJOR={'東海通','港中川線','境政成新田蟹江線','鳥ヶ地名古屋線'}
STRAIGHT={'東海通','港中川線'}   # まっすぐに直した大通り
# ---- 大通りをまっすぐにするための、なめらかなゆがみ ----
def polyfun(pts, by):     # by=0: y=f(x), by=1: x=f(y)
    pts=sorted(pts,key=lambda p:p[by]); a=np.array([p[by] for p in pts]); b=np.array([p[1-by] for p in pts])
    return lambda v: float(np.interp(v,a,b))
tk=[rot(p['lat'],p['lon']) for e in roads if e['tags'].get('name')=='東海通' and e['tags'].get('ref') in ('70','70;227') for p in e['geometry']]
nn=[rot(p['lat'],p['lon']) for e in roads if e['tags'].get('name')=='港中川線' for p in e['geometry']]
yT=polyfun(tk,0); xN=polyfun(nn,1)
def wgt(d,R): return 0.5*(1+math.cos(math.pi*min(1,abs(d)/R)))
def warp(x,y):
    y2=y-wgt(y-yT(x),170)*yT(x)
    x2=x-wgt(x-xN(y),150)*xN(y)
    return x2,y2
def tilep(la,lo):
    x,y=warp(*rot(la,lo)); return (JX+x/S, JY+y/S)
# ---- 線を簡単にする（交差点は残す） ----
def rdp(P,keep,eps):
    if len(P)<3:return list(range(len(P)))
    out=[0]; 
    def rec(i,j):
        a,b=np.array(P[i]),np.array(P[j]);best,bi=-1,-1
        for k in range(i+1,j):
            p=np.array(P[k]);
            if k in keep: best,bi=1e9,k;break
            u,v=b-a,p-a;nb=float(np.hypot(*u));d=abs(u[0]*v[1]-u[1]*v[0])/nb if nb>0 else float(np.hypot(*v))
            if d>best:best,bi=d,k
        if best>eps: rec(i,bi); out.append(bi); rec(bi,j)
    rec(0,len(P)-1); out.append(len(P)-1); return sorted(set(out))
def build(ways, eps=1.0, diag_step=10, angH=30, angV=60, toff=2.6, fine=0):
    """ways: [(pts_tile, keys, width, name)] -> nodes, edges"""
    cnt=defaultdict(int)
    for P,K,w,n in ways:
        for k in set(K):cnt[k]+=1
    nodes={}; edges=[]; uid=[0]
    def node(k,p):
        if k not in nodes: nodes[k]={'p':p,'maj':False}
        return k
    for P,K,w,n in ways:
        keep={i for i,k in enumerate(K) if cnt[k]>1}|{0,len(P)-1}
        idx=rdp(P,keep,eps)
        for a,b in zip(idx,idx[1:]):
            pa,pb=P[a],P[b]; ka,kb=node(K[a],pa),node(K[b],pb)
            if w==5: nodes[ka]['maj']=nodes[kb]['maj']=True
            dx,dy=pb[0]-pa[0],pb[1]-pa[1]; L=math.hypot(dx,dy)
            if L<0.3: edges.append((ka,kb,'=',w,n)); continue
            ang=math.degrees(math.atan2(abs(dy),abs(dx)))
            if w==5 and n in STRAIGHT and ang<=angH: edges.append((ka,kb,'h',w,n)); continue
            if w==5 and n in STRAIGHT and ang>=angV: edges.append((ka,kb,'v',w,n)); continue
            if ang<=angH and abs(dy)<=toff: edges.append((ka,kb,'h',w,n)); continue
            if ang>=angV and abs(dx)<=toff: edges.append((ka,kb,'v',w,n)); continue
            if angH<ang<angV: st=max(1,round(L/diag_step),math.ceil(min(abs(dx),abs(dy))/fine) if fine else 1)
            else: st=max(1,math.ceil(min(abs(dx),abs(dy))/toff))
            vfirst=ang>=45; prev=ka; pp=pa
            for t in range(1,st+1):
                q=(pa[0]+dx*t/st, pa[1]+dy*t/st)
                if t==st: kq=kb
                else: uid[0]+=1; kq=('c',uid[0]); nodes[kq]={'p':q,'maj':False}
                uid[0]+=1; kc=('c',uid[0])
                if vfirst:
                    nodes[kc]={'p':(pp[0],q[1]),'maj':False}; edges.append((prev,kc,'v',w,n)); edges.append((kc,kq,'h',w,n))
                else:
                    nodes[kc]={'p':(q[0],pp[1]),'maj':False}; edges.append((prev,kc,'h',w,n)); edges.append((kc,kq,'v',w,n))
                prev,pp=kq,q
    return nodes,edges
class UF:
    def __init__(s):s.p={}
    def f(s,a):
        s.p.setdefault(a,a)
        while s.p[a]!=a: s.p[a]=s.p[s.p[a]]; a=s.p[a]
        return a
    def u(s,a,b): s.p[s.f(a)]=s.f(b)
class SUF:
    """広がりを見張るまとめ役: 元の位置の最小・最大を覚える"""
    def __init__(s,val):s.p={};s.lo={};s.hi={};s.val=val
    def f(s,a):
        if a not in s.p: s.p[a]=a; s.lo[a]=s.hi[a]=s.val(a)
        while s.p[a]!=a: s.p[a]=s.p[s.p[a]]; a=s.p[a]
        return a
    def spread(s,a,b):
        ra,rb=s.f(a),s.f(b); return max(s.hi[ra],s.hi[rb])-min(s.lo[ra],s.lo[rb])
    def u(s,a,b):
        ra,rb=s.f(a),s.f(b)
        if ra==rb:return
        s.p[ra]=rb; s.lo[rb]=min(s.lo[ra],s.lo[rb]); s.hi[rb]=max(s.hi[ra],s.hi[rb])
def solve(nodes,edges,merge=2.6,T=2.6):
    R=SUF(lambda k:nodes[k]['p'][1]); C=SUF(lambda k:nodes[k]['p'][0])
    for k in list(nodes): R.f(k);C.f(k)
    uid=[0]; out=[]
    # 大通りを先に
    for a,b,o,w,n in sorted(edges,key=lambda e:-(e[3]==5 and e[4] in STRAIGHT)):
        if o=='=': R.u(a,b);C.u(a,b);out.append((a,b,o,w,n));continue
        U,V=(R,C) if o=='h' else (C,R)
        if (w==5 and n in STRAIGHT) or U.spread(a,b)<=T:
            U.u(a,b); out.append((a,b,o,w,n)); continue
        # 広がりすぎるときは、かどを入れて段にする
        pa,pb=nodes[a]['p'],nodes[b]['p']
        uid[0]+=1; c=('k',uid[0])
        nodes[c]={'p':(pb[0],pa[1]) if o=='h' else (pa[0],pb[1]),'maj':False}
        R.f(c);C.f(c)
        if o=='h':
            # a→c はよこ（a の高さ）、c→b はたて
            if R.spread(a,c)<=T: R.u(a,c)
            C.u(c,b); out.append((a,c,'h',w,n)); out.append((c,b,'v',w,n))
        else:
            if C.spread(a,c)<=T: C.u(a,c)
            R.u(c,b); out.append((a,c,'v',w,n)); out.append((c,b,'h',w,n))
    edges[:]=out
    def groups(U,ax):
        g=defaultdict(list)
        for k in nodes: g[U.f(k)].append(k)
        pos={}
        for r,ks in g.items():
            mj=[nodes[k]['p'][ax] for k in ks if nodes[k]['maj']]
            pos[r]=float(np.mean(mj)) if mj else float(np.mean([nodes[k]['p'][ax] for k in ks]))
        return g,pos
    for _ in range(4):
        changed=False
        for U,ax,oax in ((R,1,0),(C,0,1)):
            g,pos=groups(U,ax); ext={}
            for r,ks in g.items():
                vs=[nodes[k]['p'][oax] for k in ks]; ext[r]=(min(vs),max(vs))
            rs=sorted(pos,key=lambda r:pos[r])
            for i in range(len(rs)):
                for j in range(i+1,len(rs)):
                    a,b=rs[i],rs[j]
                    if pos[b]-pos[a]>merge:break
                    if U.f(a)==U.f(b):continue
                    if ext[a][0]<=ext[b][1]+3 and ext[b][0]<=ext[a][1]+3 and U.spread(a,b)<=T+1:
                        U.u(a,b);changed=True
        if not changed:break
    gR,pR=groups(R,1); gC,pC=groups(C,0)
    row={k:pR[R.f(k)] for k in nodes}; col={k:pC[C.f(k)] for k in nodes}
    return row,col
def lines_from(nodes,edges,row,col):
    """[o,p,s,e,w,name] の帯にする"""
    out=[]
    # 交差点ごとの、たて・よこの最大の幅
    hw=defaultdict(int); vw=defaultdict(int)
    for a,b,o,w,n in edges:
        for k in (a,b):
            if o=='h':hw[k]=max(hw[k],w)
            if o=='v':vw[k]=max(vw[k],w)
    for a,b,o,w,n in edges:
        if o=='=':continue
        if o=='h':
            c=round(row[a]); p=c-(w//2)
            xa,xb=round(col[a]),round(col[b])
            if xa>xb: a,b,xa,xb=b,a,xb,xa
            s=xa-(vw[a]//2 if vw[a] else 1); e=xb+((vw[b]-1)//2 if vw[b] else 0)
            out.append(['h',p,s,e,w,n])
        else:
            c=round(col[a]); p=c-(w//2)
            ya,yb=round(row[a]),round(row[b])
            if ya>yb: a,b,ya,yb=b,a,yb,ya
            s=ya-(hw[a]//2 if hw[a] else 1); e=yb+((hw[b]-1)//2 if hw[b] else 0)
            out.append(['v',p,s,e,w,n])
    return out
def clipline(l,Wd,Hd):
    o,p,s,e,w,n=l; lim=Wd if o=='h' else Hd; lp=Hd if o=='h' else Wd
    s,e=max(0,s),min(lim-1,e)
    if e<s or p+w<=0 or p>=lp:return None
    p=max(0,min(lp-w,p)); return [o,p,s,e,w,n]
def key(p): return (round(p['lat'],7),round(p['lon'],7))
if __name__=='__main__':
    ways=[]
    for e in roads:
        t=e['tags'];hw=t['highway']
        if hw in('service','track'):continue
        w=5 if t.get('name') in MAJOR else 2
        P=[tilep(p['lat'],p['lon']) for p in e['geometry']];K=[key(p) for p in e['geometry']]
        ways.append((P,K,w,t.get('name','')))
    nodes,edges=build(ways)
    row,col=solve(nodes,edges)
    L=[clipline(l,W,H) for l in lines_from(nodes,edges,row,col)]
    L=[l for l in L if l]
    json.dump({'lines':L},open('roads.json','w'),ensure_ascii=False)
    print(len(nodes),len(edges),len(L))
