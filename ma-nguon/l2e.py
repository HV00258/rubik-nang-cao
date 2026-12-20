from anal import *
def unpaired_pos(C,s):
    s=norm(C,s); res=[]
    for key,ids in edge_groups(C).items():
        sides={}
        for i in ids: sides.setdefault(C.ST[i][1],set()).add(C.color(s,i))
        if any(len(v)>1 for v in sides.values()): res.append(key)
    return res
NAME={((1,'y'),):None}
def pname(C,key):
    m=C.N-1; d={0:{m:'R',-m:'L'},1:{m:'U',-m:'D'},2:{m:'F',-m:'B'}}
    return ''.join(d[k][v] for k,v in key)
if __name__=='__main__':
    C4=Cube(4);C5=Cube(5)
    from anal import __name__ as _
    import anal
    algs5=["Rw' U' R' U R' F R F' Rw","Rw' Lw U' R' U R' F R F' Rw Lw'","3Lw U' R' U R' F R F' Rw'","Rw2 F2 U2 Rw2 U2 F2 Rw2","M' U' R' U R' F R F' M",
    "Rw U2 Rw U2 Rw' U2 Rw U2 Lw' U2 Rw U2 Rw' U2 x' Rw' U2 Rw' U2 M'","Lw U' R' U R' F R F' Lw'","Rw2 B2 Rw' U2 Rw' U2 x' U2 Rw' U2 Rw U2 Rw' U2 Rw2",
    "Rw U2 Rw2 U2 Rw' U2 Rw U2 Rw' U2 Rw2 U2 Rw","Rw' U2 Rw2 U2 Rw U2 Rw' U2 Rw U2 Rw2 U2 Rw'","Rw' U2 Rw' U2 B2 Rw' B2 Rw' F2 Lw2 F2 Rw U2 Rw2",
    "Lw' U2 Lw' U2 F2 Lw' F2 Rw U2 Rw' U2 Lw2","Lw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Lw2 U2 F2 Lw' F2","Rw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Rw2 U2 F2 Rw F2",
    "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 3Rw' U2 Rw U2 Rw' U2 Rw'"]
    for a in algs5:
        s=C5.case_of(a); r=report(C5,s)
        print(r['unpaired'],r['centers_bad'],[pname(C5,k) for k in unpaired_pos(C5,s)],'|',a)
    for a in ["Dw R F' U R' F Dw'","Dw' R F' U R' F Dw","Uw R U R' F R' F' R Uw'","Uw' R U R' F R' F' R Uw"]:
        s=C4.case_of(a); print([pname(C4,k) for k in unpaired_pos(C4,s)],a)
