import json, numpy as np
from scipy import ndimage
def comps(G):
    W,H=G['W'],G['H'];r=np.zeros((H,W),bool)
    for o,p,s,e,*_ in G['MAJ']:
        if o=='h':r[p:p+5,s:e+1]=True
        else:r[s:e+1,p:p+5]=True
    for o,p,s,e in G['MIN']:
        if o=='h':r[p:p+2,s:e+1]=True
        else:r[s:e+1,p:p+2]=True
    lab,n=ndimage.label(r)
    sizes=ndimage.sum(r,lab,range(1,n+1))
    return lab,n,sizes
if __name__=='__main__':
    G=json.load(open('nf_grid2.json'))
    lab,n,sizes=comps(G)
    big=int(np.argmax(sizes))+1
    print(n,sizes)
    for k in range(1,n+1):
        if k==big:continue
        ys,xs=np.nonzero(lab==k);print('comp',k,'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
        for m in G['MIN']:
            o,p,s,e=m
            x0,y0=(s,p) if o=='h' else (p,s)
            if lab[y0,x0]==k:print('   ',m)
