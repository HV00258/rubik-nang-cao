import pyra as P, pyra2 as P2, numpy as np, itertools
from pyra_ll import TIP, NONTIP, REST
from pyra_cases import AX, EDGE, HOMEP, piece_at
IMG=["R L R' L'","L R' L' R","L U [U] R' L R","R' U' [U'] L R' L'","R' L' Dw' R'","R Dw L R","L R L U B","R' L' R' U' B'"]
ROTS=['']
# all 12 whole-puzzle orientations
gen=set(); frontier=['']
seen={P.SOLVED.tobytes():''}
import collections
q=collections.deque([P.SOLVED.copy()])
orients=[P.SOLVED.copy()]
while q:
    s=q.popleft()
    for t in ('[U]','[L]'):
        u=P2.apply(s,t)
        if u.tobytes() not in seen: seen[u.tobytes()]=1; q.append(u); orients.append(u)
print('orientations',len(orients))
def describe(s):
    """normalise whole rotation so bottom/REST solved; align U block; return (ptype,flips,k) or None"""
    for o in orients:
        # apply rotation o to state: state composed -> relabel positions: s∘o means s[o]
        t0=s[o]
        for k in range(3):
            t=P.apply(t0,'U'*k)
            if all(P.color(t,i)==P.HOME[i] for i in REST) and all(P.color(t,i)==P.HOME[i] for i in AX):
                perm={};fl=0
                for v in EDGE:
                    c=piece_at(t,v); src=[w for w in EDGE if set(HOMEP[w])==set(c)][0]; perm[v]=src
                    if c!=HOMEP[src]: fl+=1
                return perm,fl,k
    return None
for sign in (+1,-1):
    P2.ROT_SIGN=sign
    print('ROT_SIGN',sign)
    for a in IMG:
        s=P2.apply(P.SOLVED.copy(),P2.invert(a))
        d=describe(s)
        print('  ',a,'->',d if d is None else ({k:v for k,v in d[0].items()},d[1],'U'*d[2]))
