from pyra_ll import *
import pyra as P, numpy as np, json
EDGE={}  # vertex -> [(sticker on face1), (sticker on face2)]
AX=[]
for i in NONTIP:
    f=P.ST[i][0]
    if f=='D' or P.layer_of(i,'U')!=1: continue
    c=P.CEN[i]; others=[v for v in P.FACE_V[f] if v!='U']
    d=[np.linalg.norm(c-P.V[v]) for v in others]
    if abs(d[0]-d[1])<1e-6: AX.append(i)
    else: EDGE.setdefault(others[int(np.argmin(d))],[]).append(i)
assert len(AX)==3 and all(len(v)==2 for v in EDGE.values()), (AX,EDGE)
ORDER=['L','B','R']  # positions around U going clockwise seen from above? determined below
def piece_at(t,v):
    a,b=EDGE[v]
    return (P.color(t,a),P.color(t,b))
HOMEP={v:(P.HOME[EDGE[v][0]],P.HOME[EDGE[v][1]]) for v in EDGE}
def describe(s):
    for k in range(3):
        t=P.apply(s,'U'*k)
        if all(P.color(t,i)==P.HOME[i] for i in AX): break
    perm={};flips=0
    for v in EDGE:
        c=piece_at(t,v)
        src=[w for w in EDGE if set(HOMEP[w])==set(c)][0]
        perm[v]=src
        if c!=HOMEP[src]: flips+=1
    moved=[v for v in perm if perm[v]!=v]
    if not moved: ptype='none'
    else:
        # direction: piece from L goes to position perm^-1 ... classify by whether U move would fix: compare with U-cycle
        u=P.apply(P.SOLVED,'U')
        upos={}
        for v in EDGE:
            c=piece_at(u,v); upos[v]=[w for w in EDGE if set(HOMEP[w])==set(c)][0]
        ptype='u' if perm==upos else 'u2'
    return ptype,flips,k
seen=bfs('RLU',9)
best={}
for k in seen:
    s=np.zeros(36,int); s[NONTIP]=np.frombuffer(k,dtype=P.SOLVED.dtype); s[TIP]=np.array(TIP)
    if not is_ll(s) or solved_nt(s): continue
    d=describe(s)
    key=(d[0],d[1])
    alg=path(seen,k)
    # sanity: alg solves s
    t=P.apply(s,alg); assert solved_nt(t), alg
    n=len(alg.split())
    if key not in best or n<best[key][0] or (n==best[key][0] and d[2]==0 and best[key][2]!=0):
        best[key]=(n,alg,d[2])
for k,v in sorted(best.items()): print(k,v)
json.dump({f'{k[0]}|{k[1]}':v[1] for k,v in best.items()},open('pyra_ll.json','w'),ensure_ascii=False)
