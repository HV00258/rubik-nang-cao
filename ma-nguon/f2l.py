from sim import *
from algs import F2L_CANDIDATES
from check import ll_only
CORNER=(1,-1,1); EDGE=(1,0,1)
CS=[sid(CORNER,n) for n in [(0,-1,0),(0,0,1),(1,0,0)]]  # D,F,R stickers
ES=[sid(EDGE,n) for n in [(0,0,1),(1,0,0)]]
def valid(s):
    for i,(p,n) in enumerate(STICK):
        if p[1]<1 and s[i]!=i:
            # allowed if this slot holds sticker of FR pair or position is FR pair position
            if p in (CORNER,EDGE): continue
            return False
    return True
def locate(s, home):
    return int(np.where(s==home)[0][0])
def key1(s):
    return (locate(s,CS[0]),locate(s,CS[1]),locate(s,ES[0]),locate(s,ES[1]))
def key(s):
    return min(key1(apply(s,'U'*k)) for k in range(4))
def ntok(a): return len(parse(a))
if __name__=='__main__':
    cases={}
    for a in [l.strip() for l in F2L_CANDIDATES.strip().splitlines() if l.strip()]:
        s=case_of(a)
        if not valid(s): print('INVALID',a); continue
        k=key(s)
        if k==key(SOLVED): print('SOLVEDCASE',a); continue
        cases.setdefault(k,[]).append(a)
    print('covered',len(cases))
