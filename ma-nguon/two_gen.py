import sys
sys.argv=['x']
exec(open('two_cases.py').read().split("print(len(cases))")[0])
from algs import OLL
from rendern import top_svg
import json
def opat(s):
    ks=[]
    for a in range(4):
        t=C.apply(s,'U'*a)
        ks.append(tuple(int(C.color(t,i)=='U') for i,(p,n) in enumerate(C.ST) if p[1]==1))
    return min(ks)
NAMES={21:'H',22:'Pi',23:'U',24:'T',25:'L',26:'Antisune',27:'Sune'}
pat2name={}
ollcards=[]
TWO_ALG={24:"R U R' U' R' F R F'",25:"F' R U R' U' R' F R"}
for k,nm in NAMES.items():
    a=TWO_ALG.get(k,OLL[k])
    assert 'r' not in a.replace('R','')
    s=C.apply(C.solved.copy(),C.invert(a))
    t=C.apply(s,a); assert (t==C.solved).all()
    pat2name[opat(s)]=nm
    ollcards.append(dict(id=f'OLL {nm}',grp='Ortega bước 2: OLL (lật mặt trên)',alg=a,svg=top_svg(C,s,'oll')))
cll=[]
order=['H','Pi','Sune','Antisune','U','T','L','PBL']
for c in cases:
    p=opat(c['s'])
    nm=pat2name.get(p,'Đã lật')
    c['name']=nm
cases.sort(key=lambda c:(order.index(c['name']) if c['name'] in order else 99,c['n'],c['alg']))
cnt={}
for c in cases:
    cnt[c['name']]=cnt.get(c['name'],0)+1
    s=c['s']; t=C.apply(s,c['alg'])
    ok=any((C.apply(t,'U'*b)==C.solved).all() for b in range(4)); assert ok
    cll.append(dict(id=f'CLL {c["name"]} {cnt[c["name"]]}',grp=f'CLL nhóm {c["name"]}' if c['name']!='Đã lật' else 'CLL: mặt trên đã vàng, chỉ đổi góc',alg=c['alg'],svg=top_svg(C,s,'full'),note=('Kết thúc cần xoay U để khớp màu.' if c['auf'] else None)))
# PBL
upos={'UFR':(1,1,1),'UFL':(-1,1,1),'UBR':(1,1,-1),'UBL':(-1,1,-1),'DFR':(1,-1,1),'DFL':(-1,-1,1),'DBR':(1,-1,-1)}
def swap(s,a,b):
    s=s.copy(); A=SL[upos[a]]; B=SL[upos[b]]
    sa=[s[i] for i in A]; sb=[s[i] for i in B]
    for k in range(3): s[A[k]]=sb[k]; s[B[k]]=sa[k]
    return s
TOP={'đã đúng':None,'kề':('UFL','UFR'),'chéo':('UFR','UBL')}
BOT={'đã đúng':None,'kề':('DFR','DBR'),'chéo':('DFL','DBR')}
def both_svg(s):
    a=top_svg(C,s,'full',size=110); b=top_svg(C,C.apply(s,'x2'),'full',size=110)
    import re
    ia=re.search(r'<svg[^>]*>(.*)</svg>',a,re.S).group(1); ib=re.search(r'<svg[^>]*>(.*)</svg>',b,re.S).group(1)
    return (f'<svg viewBox="0 0 336 184" width="200" height="110" role="img" aria-hidden="true"><g>{ia}</g><g transform="translate(168,0)">{ib}</g>'
            '<text x="84" y="182" text-anchor="middle" font-size="13" font-family="sans-serif" fill="currentColor">trên</text><text x="252" y="182" text-anchor="middle" font-size="13" font-family="sans-serif" fill="currentColor">dưới (lật x2)</text></svg>')
pbl=[]
for tn,tp in TOP.items():
    for bn,bp in BOT.items():
        if tp is None and bp is None: continue
        if tp is None: continue  # bottom-only: flip cube (x2) and use top-only alg
        s=C.solved.copy()
        if tp: s=swap(s,*tp)
        if bp: s=swap(s,*bp)
        best=None
        for a in range(4):
            sa=C.apply(s,'U'*a) if a else s
            for b in range(4):
                t=relabel(sa,b)
                if DEPTH[to_coord(t)]<0: continue
                sol=solve_state(t); n=len(sol.split())
                if best is None or n<best[0]: best=(n,sol,a,sa)
        n,sol,a,sa=best
        t=C.apply(sa,sol); assert any((C.apply(t,'U'*bb)==C.solved).all() for bb in range(4))
        pbl.append(dict(id=f'PBL trên {tn}, dưới {bn}',grp='Ortega bước 3: PBL (hoán vị hai tầng)',alg=sol,svg=both_svg(sa)))
print(cnt); print([ (p['id'],p['alg']) for p in pbl])
json.dump(dict(oll=ollcards,pbl=pbl,cll=cll),open('data_two.json','w'),ensure_ascii=False)
