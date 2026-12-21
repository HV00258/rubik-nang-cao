import pyra as P, pyra2 as P2, numpy as np, json, re
from pyra_ll import TIP, NONTIP
from pyra_l4e import AXI, EDG
from pyra_img import orients
from pyra_l4e_all import V, ok_axials, solved_edges, NT
import pyra_draw as PD
TIPV={v:[i for i in TIP if P.layer_of(i,v)==0] for v in 'ULRB'}
data=json.load(open('pyra_l4e.json'))
def vmap(o):
    m={}
    for v in 'ULRB':
        src=set(int(o[i]) for i in TIPV[v])
        w=[u for u in 'ULRB' if set(TIPV[u])==src][0]
        m[w]=v   # letter w in s-frame -> v in t-frame
    return m
def translate(alg,m): return ' '.join(m[t[0]]+t[1:] for t in alg.split())
def solved_nt(t): return all(P.color(t,i)==P.HOME[i] for i in NONTIP)
cards=[]
for hexk,alg in data.items():
    s=P2.apply(P.SOLVED.copy(),P2.invert(alg))
    best=None
    for o in orients:
        t=s[o]
        if not(ok_axials(t) and set(V)<=solved_edges(t)): continue
        a2=translate(alg,vmap(o))
        if solved_nt(P2.apply(t,a2)): best=(t,a2); break
    assert best, alg
    t,a2=best
    # describe front-bottom edge LR and flips
    se=solved_edges(t)
    lr=[i for i in EDG[('L','R')]]
    homes={P.ST[t[i]][0] for i in lr}
    if ('L','R') in se: g='Cạnh đáy trước đã đúng'
    elif homes=={P.HOME[i] for i in lr}: g='Cạnh đáy trước đúng chỗ nhưng bị lật'
    else: g='Cạnh đáy trước đang nằm ở chỗ khác'
    nbad=6-len(se)
    cards.append(dict(alg=a2,grp=g,n=len(a2.split()),nbad=nbad,t=t))
order=['Cạnh đáy trước đã đúng','Cạnh đáy trước đúng chỗ nhưng bị lật','Cạnh đáy trước đang nằm ở chỗ khác']
cards.sort(key=lambda c:(order.index(c['grp']),c['n'],c['alg']))
img={"R L R' L'","L R' L' R"}
out=[]; cnt={}
for c in cards:
    cnt[c['grp']]=cnt.get(c['grp'],0)+1
    svg=P.top_svg(c['t'],140,gray_fn=lambda i:i in TIP)
    out.append(dict(id=f'L4E {len(out)+1}',grp=c['grp'],alg=c['alg'],svg=svg,note=f'{c["nbad"]} cạnh sai.'))
print(cnt, 'max len', max(c['n'] for c in cards))
print([ (o['id'],o['alg']) for o in out[:12]])
json.dump(out,open('data_l4e.json','w'),ensure_ascii=False)
# check image algs: which class / is our alg as short?
from pyra_l4e_all import canon
for a in img:
    s=P2.apply(P.SOLVED.copy(),P2.invert(a)); c=canon(s)
    print(a,'class found:', c is not None and c[0].hex() in data, 'our alg:', data.get(c[0].hex()) if c else None)
