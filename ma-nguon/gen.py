from f2l import *
from render import *
from algs import *
from check import ll_only
import json
cands=[]
for l in F2L_CANDIDATES.strip().splitlines():
    l=' '.join(l.split())
    if l and l not in cands: cands.append(l)
byk={}
for a in cands:
    s=case_of(a)
    if valid(s) and key(s)!=key(SOLVED):
        assert ll_only(apply(s,a))
        byk.setdefault(key(s),[]).append(a)
assert len(byk)==41, len(byk)
def cat(s):
    c=STICK[locate(s,CS[0])]; e=STICK[locate(s,ES[0])]
    cu=c[0][1]==1; eu=e[0][1]==1
    if cu and eu:
        return 0 if c[1]==(0,1,0) else 1
    if not cu and eu: return 2
    if cu and not eu: return 3
    return 4
F2L_CATS=['Góc và cạnh ở tầng trên, mặt trắng của góc hướng lên','Góc và cạnh ở tầng trên, mặt trắng của góc hướng sang bên','Góc đã nằm trong khe, cạnh ở tầng trên','Cạnh đã nằm trong khe, góc ở tầng trên','Cả góc và cạnh đều nằm trong khe']
items=[]
for k,algs in byk.items():
    algs=sorted(algs,key=lambda a:(ntok(a),cands.index(a)))
    best=algs[0]; s=case_of(best)
    def core(a):
        t=a.split()
        while t and t[0][0]=='U': t=t[1:]
        while t and t[-1][0]=='U': t=t[:-1]
        return ' '.join(t)
    alt=next((a for a in algs[1:] if core(a)!=core(best) and ntok(a)<=ntok(best)+3),None)
    items.append(dict(cat=cat(s),alg=best,alt=alt,n=ntok(best),svg=iso_svg(s,140)))
order=[1,0,2,3,4]
items.sort(key=lambda d:(order.index(d['cat']),d['n'],d['alg']))
f2l=[]
for i,d in enumerate(items,1):
    f2l.append(dict(id=f'F2L {i}',grp=F2L_CATS[d['cat']],alg=d['alg'],alt=d['alt'],svg=d['svg']))
grp_of={n:g for g,l in OLL_GROUPS.items() for n in l}
oll=[]
for g,l in OLL_GROUPS.items():
    for n in l:
        s=case_of(OLL[n])
        oll.append(dict(id=f'OLL {n}',grp=g,alg=OLL[n],svg=top_svg(s,'oll',None,140),two=21<=n<=27 or n in (33,44,45,51,1,2,3,4,17,18,19,20,43,47,48,49,50,53,54,55,56,57,28,5,6,7,8,9,10,11,12,13,14,15,16,29,30,31,32,34,35,36,37,38,39,40,41,42,46,52) and False))
two_oll={21,22,23,24,25,26,27,45,44,2}
for o in oll: o['two']=int(o['id'].split()[1]) in two_oll
PLLG={'Góc':'Chỉ đổi góc','Cạnh':'Chỉ đổi cạnh','Kề':'Đổi hai góc kề + cạnh','G':'Nhóm G (chu trình 3 góc, 3 cạnh)','Chéo':'Đổi hai góc chéo + cạnh'}
pll=[]
for name,g,alg in PLL:
    s=case_of(alg)
    pll.append(dict(id=f'{name}-perm',grp=PLLG[g],alg=alg,svg=top_svg(s,'pll',pll_arrows(s),140),two=name in ('T','Y','Ua','Ub','H','Z')))
json.dump(dict(f2l=f2l,oll=oll,pll=pll),open('data.json','w'),ensure_ascii=False)
print(len(f2l),len(oll),len(pll))
for d in f2l: print(d['id'],d['grp'][:20],'|',d['alg'],'|',d['alt'])
