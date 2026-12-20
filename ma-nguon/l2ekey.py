from l2e import *
def read(C,s,pos):
    m=C.N-1; out=[]
    z= m if pos=='UF' else -m
    n2=(0,0,1) if pos=='UF' else (0,0,-1)
    xs=range(-m+2,m-1,2)
    for nn in [(0,1,0),n2]:
        for x in xs: out.append(C.color(s,C.IDX[((x,m,z),nn)]))
    return out
def key(C,s):
    s=norm(C,s); ks=[]
    for t in (s, C.apply(s,'y2')):
        seq=read(C,t,'UF')+read(C,t,'UB')
        mp={}; ks.append(tuple(mp.setdefault(c,len(mp)) for c in seq))
    return min(ks)
if __name__=='__main__':
    import sys
    for N in (4,5):
        C=Cube(N)
        algs=["Rw' U' R' U R' F R F' Rw","Rw' Lw U' R' U R' F R F' Rw Lw'","Rw2 F2 U2 Rw2 U2 F2 Rw2","Lw U' R' U R' F R F' Lw'",
        "Rw U2 Rw2 U2 Rw' U2 Rw U2 Rw' U2 Rw2 U2 Rw","Rw' U2 Rw2 U2 Rw U2 Rw' U2 Rw U2 Rw2 U2 Rw'","Rw' U2 Rw' U2 B2 Rw' B2 Rw' F2 Lw2 F2 Rw U2 Rw2",
        "Lw' U2 Lw' U2 F2 Lw' F2 Rw U2 Rw' U2 Lw2","Lw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Lw2 U2 F2 Lw' F2","Rw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Rw2 U2 F2 Rw F2",
        "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 Rw' U2 Rw U2 Rw' U2 Rw'","Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 3Rw' U2 Rw U2 Rw' U2 Rw'",
        "Rw' U' R' U R' F R F' Rw y2","Lw U' R' U R' F R F' Lw' "]
        ks={}
        for a in algs:
            s=C.case_of(a); r=report(C,s); up=[pname(C,k) for k in unpaired_pos(C,s)]
            k=key(C,s)
            print(N,r['unpaired'],up,r['centers_bad'],'K',k,'|',a)
