import pyra as P, numpy as np, itertools, json
TIP=[i for i in range(36) if any(P.layer_of(i,v)==0 for v in 'ULRB')]
NONTIP=[i for i in range(36) if i not in TIP]
UBLOCK=[i for i in NONTIP if P.layer_of(i,'U')<=1]
REST=[i for i in NONTIP if i not in UBLOCK]
# U-edge stickers vs U-axial stickers inside the block: axial = the 3 stickers with same colour as their face in a solved state and in middle of row1
def key(s): return s[NONTIP].tobytes()
def solved_nt(s): return all(P.color(s,i)==P.HOME[i] for i in NONTIP)
def bfs(gens, maxd=10):
    moves=[(v,2,c) for v in gens for c in (1,2)]
    perms={}
    for m in moves:
        p=np.arange(36)
        for _ in range(m[2]): p=p[P.perm(m[0],2)]
        perms[m]=p
    start=P.SOLVED.copy(); seen={key(start):None}; frontier=[start]
    par={}
    for d in range(maxd):
        nf=[]
        for s in frontier:
            for m,p in perms.items():
                t=s[p]; k=key(t)
                if k in seen: continue
                seen[k]=(key(s),m); nf.append(t)
        frontier=nf
    return seen
def is_ll(s):
    # REST solved by colour and U-axial aligned after some U turn
    for k in range(3):
        t=P.apply(s,'U'*k)
        if all(P.color(t,i)==P.HOME[i] for i in REST):
            return True
    return False
def path(seen,k):
    # seen maps state-> (parent, move applied to parent) built from solved; solution = inverse moves reversed
    mv=[]
    while seen[k] is not None:
        pk,m=seen[k]; mv.append(m); k=pk
    # mv: moves from state back... seen built forward from solved: state = solved * m1 * m2 ... ; mv list is [mk..m1]
    # solution: apply inverses of mk..m1 in order
    out=[]
    for v,d,c in mv:
        out.append(v+("'" if (3-c)%3==2 else ''))
    return ' '.join(out)
if __name__=='__main__':
    for gens in ('RLU','RLUB'):
        seen=bfs(gens, 9 if gens=='RLU' else 8)
        print(gens,'states',len(seen))
        # enumerate LL states: any state in seen with is_ll; group by U-edge pattern up to whole-puzzle rotation about U is hard -> group by sorted colour pattern of UBLOCK modulo U turns
        cases={}
        for k in seen:
            s=np.zeros(36,int); s[NONTIP]=np.frombuffer(k,dtype=P.SOLVED.dtype)
            s[TIP]=np.array(TIP)
            if not is_ll(s) or solved_nt(s): continue
            cases.setdefault(k,s)
        print('ll states',len(cases))
        json.dump({'gens':gens},open('/dev/null','w'))
        break
