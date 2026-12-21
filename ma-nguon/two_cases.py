from two import *
from rendern import top_svg
import json, itertools
Uw=[i for i,(p,n) in enumerate(C.ST) if p[1]==1]
def ll_states():
    # all states with D layer solved: enumerate by applying random? do it combinatorially: permute U-layer pieces and twist
    upos=[p for p in POS if p[1]==1]
    res=[]
    for perm in itertools.permutations(range(4)):
        for tw in itertools.product(range(3),repeat=3):
            tw=list(tw)+[(-sum(tw))%3]
            s=C.solved.copy()
            for k,p in enumerate(upos):
                src=upos[perm[k]]
                ss=SL[src]; ds=SL[p]
                for j in range(3):
                    s[ds[(j+tw[k])%3]]=ss[j]
            if DEPTH[to_coord(s)]>=0: res.append(s)
    return res
L=ll_states(); print('LL states',len(L))
def cls_key(s):
    ks=[]
    for a in range(4):
        for b in range(4):
            t=C.apply(C.apply(C.apply(C.solved.copy(),'U'*b) if False else s,'U'*a),'')
            # s ∘ U^b at end: relabel via applying U^b to solved then composing: t[i]=s[...]; use post-AUF = colour rotation
            ks.append(None)
    return None
# post-AUF equivalence: state s is "solved up to AUF" if apply(s, U^b) == solved for some b -> treat class under s -> U^a·s and s·U^b
def compose(s,alg):  # state after applying alg to state s
    return C.apply(s,alg)
def relabel(s,b):
    # s·U^b : apply U^b to the home labels: s'[i] = u[s[i]] where u = U^b permutation of solved
    u=C.apply(C.solved.copy(),'U'*b)
    inv=np.argsort(u)
    return inv[s]
classes={}
for s in L:
    best=None
    for a in range(4):
        t0=C.apply(s,'U'*a)
        for b in range(4):
            t=relabel(t0,b)
            k=t.tobytes()
            if best is None or k<best: best=k
    classes.setdefault(best,[]).append(s)
print('classes',len(classes))
cases=[]
for k,members in classes.items():
    cand=[]
    for s in members:
        for b in range(4):
            sol=solve_state(s) if b==0 else None
        d=DEPTH[to_coord(s)]
        cand.append((d,s))
    d,s=min(cand,key=lambda x:x[0])
    if d==0: continue
    # allow finishing with AUF: try s, and among post-AUF targets choose shortest
    best=None
    for b in range(4):
        t=relabel(s,b)  # solving t to solved == solving s to U^b-solved
        sol=solve_state(t); n=len(sol.split()) if sol else 0
        if best is None or n<best[0]: best=(n,sol,b)
    n,sol,b=best
    if b: sol=(sol+' '+{1:"U'",2:'U2',3:'U'}[b]).strip() if False else sol
    # verify: applying sol to s gives solved up to U turn
    t=C.apply(s,sol)
    assert any((relabel(t,bb)==C.solved).all() or (C.apply(t,'U'*bb)==C.solved).all() for bb in range(4)), sol
    # orientation class for grouping
    ori=tuple(sorted(int(C.color(s,i)=='U') for i in range(C.n) if C.ST[i][0][1]==1 and C.ST[i][1]==(0,1,0)))
    nU=sum(int(C.color(s,i)=='U') for i in range(C.n) if C.ST[i][0][1]==1 and C.ST[i][1]==(0,1,0))
    cases.append(dict(s=s,alg=sol,n=n,nU=nU,auf=b))
print(len(cases))
for c in sorted(cases,key=lambda c:(c['nU'],c['n'])): print(c['nU'],c['n'],c['auf'],c['alg'])
