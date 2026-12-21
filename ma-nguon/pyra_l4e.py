import pyra as P, pyra2 as P2, numpy as np
from pyra_img import IMG, orients
from pyra_ll import TIP, NONTIP
AXI=[]; EDG={}
for i in NONTIP:
    f=P.ST[i][0]; c=P.CEN[i]; vs=P.FACE_V[f]
    for v in vs:
        if P.layer_of(i,v)==1:
            o=[w for w in vs if w!=v]
            d=[np.linalg.norm(c-P.V[w]) for w in o]
            if abs(d[0]-d[1])<1e-6: AXI.append(i)
for i in NONTIP:
    if i in AXI: continue
    f=P.ST[i][0]; vs=P.FACE_V[f]; c=P.CEN[i]
    # edge = the two vertices it lies between: the two nearest vertices of its face
    d=sorted(vs,key=lambda w: np.linalg.norm(c-P.V[w]))[:2]
    EDG.setdefault(tuple(sorted(d)),[]).append(i)
assert len(AXI)==12 and len(EDG)==6 and all(len(v)==2 for v in EDG.values()), (len(AXI),len(EDG))
def l4e(s):
    best=None
    for o in orients:
        t=s[o]
        if any(P.color(t,i)!=P.HOME[i] for i in AXI): continue
        ok=[e for e,ids in EDG.items() if all(P.color(t,i)==P.HOME[i] for i in ids)]
        if best is None or len(ok)>len(best[0]): best=(ok,t)
    return best
if __name__=='__main__':
    for a in IMG:
        s=P2.apply(P.SOLVED.copy(),P2.invert(a)); b=l4e(s)
        print(a,'| centres ok' if b else '| centres moved', 'solved edges:', b[0] if b else None)
