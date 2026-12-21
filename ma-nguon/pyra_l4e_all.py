import pyra as P, pyra2 as P2, numpy as np, json, collections
from pyra_ll import TIP, NONTIP
from pyra_l4e import AXI, EDG
from pyra_img import orients
NT=np.array(NONTIP)
def key(s): return s[NT].tobytes()
def bfs(gens, maxd):
    moves=[t+s for t in gens for s in ('',"'")]
    perms={m:P2.token_perm(m) for m in moves}
    seen={key(P.SOLVED):None}; frontier=[P.SOLVED.copy()]
    for d in range(maxd):
        nf=[]
        for s in frontier:
            ks=key(s)
            for m,p in perms.items():
                t=s[p]; k=key(t)
                if k in seen: continue
                seen[k]=(ks,m); nf.append(t)
        frontier=nf
        if not nf: break
    return seen
def path(seen,k):
    mv=[]
    while seen[k] is not None:
        pk,m=seen[k]; mv.append(m); k=pk
    return ' '.join(P2.inv_tok(m) for m in mv)   # mv = [last..first]; solution = inverses in that order
V=[('B','L'),('B','R')]   # the solved 'V' on the bottom, around the back vertex
def ok_axials(t): return all(P.color(t,i)==P.HOME[i] for i in AXI)
def solved_edges(t): return {e for e,ids in EDG.items() if all(P.color(t,i)==P.HOME[i] for i in ids)}
def canon(s):
    """all orientations where axials solved and V solved -> canonical key"""
    ks=[]
    for o in orients:
        t=s[o]
        if ok_axials(t) and set(V)<=solved_edges(t): ks.append((t[NT].tobytes(),o))
    return min(ks) if ks else None
if __name__=='__main__':
    import time; t0=time.time()
    seenA=bfs('RLU',12); print('RLU',len(seenA),round(time.time()-t0))
    seenB=bfs('RLUB',9); print('RLUB',len(seenB),round(time.time()-t0))
    classes={}
    for seen in (seenA,seenB):
        for k in seen:
            s=np.zeros(36,int); s[NT]=np.frombuffer(k,dtype=P.SOLVED.dtype); s[TIP]=np.array(TIP)
            c=canon(s)
            if c is None: continue
            alg=path(seen,k)
            n=len(alg.split())
            prev=classes.get(c[0])
            # prefer R L U only, then shorter
            score=(('B' in alg.replace("'",'')), n)
            if prev is None or score<prev[0]: classes[c[0]]=(score,alg,k)
    solved=P.SOLVED[NT].tobytes()
    classes.pop(solved,None)
    print('L4E classes',len(classes))
    json.dump({k.hex():v[1] for k,v in classes.items()},open('pyra_l4e.json','w'))
