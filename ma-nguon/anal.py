from simn import *
import itertools

ROT24 = []
for a in ['', 'x', 'x2', "x'", 'z', "z'"]:
    for b in ['', 'y', 'y2', "y'"]:
        ROT24.append((a + ' ' + b).strip())


def norm(C, s):
    best = None
    for r in ROT24:
        t = C.apply(s, r)
        sc = int((t == C.solved).sum())
        if best is None or sc > best[0]:
            best = (sc, t)
    return best[1]


def edge_groups(C):
    m = C.N - 1; g = {}
    for i, (p, n) in enumerate(C.ST):
        if C.kind(i) != 'edge':
            continue
        key = tuple((k, p[k]) for k in range(3) if abs(p[k]) == m)
        g.setdefault(key, []).append(i)
    return g


def report(C, s):
    s = norm(C, s)
    out = {}
    cen = [i for i in range(C.n) if C.kind(i) == 'center' and s[i] != i]
    # centres: colour mismatch per face
    bad_c = {f for f in FACES for i in range(C.n) if C.kind(i) == 'center' and C.HOME[i] == f and C.color(s, i) != f}
    out['centers_bad'] = sorted(bad_c)
    unp = []
    for key, ids in edge_groups(C).items():
        sides = {}
        for i in ids:
            sides.setdefault(C.ST[i][1], set()).add(C.color(s, i))
        if any(len(v) > 1 for v in sides.values()):
            unp.append(key)
    out['unpaired'] = len(unp)
    out['edges_moved'] = int(sum(1 for i in range(C.n) if C.kind(i) == 'edge' and s[i] != i))
    out['corners_moved'] = int(sum(1 for i in range(C.n) if C.kind(i) == 'corner' and s[i] != i))
    out['centers_moved'] = int(sum(1 for i in range(C.n) if C.kind(i) == 'center' and C.color(s, i) != C.HOME[i]))
    return out


if __name__ == '__main__':
    C4 = Cube(4); C5 = Cube(5)
    T = {
        '4 OLLP': (C4, "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 Rw' U2 Rw U2 Rw' U2 Rw'"),
        '4 OLLP pure': (C4, "Rw U2 x Rw U2 Rw R' U2 x' Lw' L U2 Lw L' U2 Rw' R U2 Rw R' U2 Rw' U2 Rw'"),
        '4 PLLP inner': (C4, "2R2 U2 2R2 Uw2 2R2 Uw2"),
        '4 PLLP wide': (C4, "Rw2 U2 Rw2 Uw2 Rw2 Uw2"),
        '4 PLLP Rw2R2': (C4, "Rw2 R2 U2 Rw2 R2 Uw2 Rw2 R2 Uw2"),
        '4 PLLP pure?': (C4, "Rw2 F2 U2 Rw2 R2 U2 F2 Rw2"),
        '4 KP': (C4, "Rw' U Rw' U' Rw2 R' U' Rw' U' R U2 Rw' U' Rw' Rw' Rw' U2 Rw' U2 Rw'"),
        '4 flipalg': (C4, "2R2 B2 U2 2L U2 2R' U2 2R U2 F2 2R F2 2L' B2 2R2"),
        '4 L2E Dw': (C4, "Dw R F' U R' F Dw'"),
        '4 L2E Dw2': (C4, "Dw' R F' U R' F Dw"),
        '4 L2E Uw': (C4, "Uw R U R' F R' F' R Uw'"),
        '5 OLLP 3Rw': (C5, "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 3Rw' U2 Rw U2 Rw' U2 Rw'"),
        '5 L2E 02': (C5, "Rw' U' R' U R' F R F' Rw"),
        '5 L2E 01': (C5, "Rw' Lw U' R' U R' F R F' Rw Lw'"),
        '5 L2E 03': (C5, "3Lw U' R' U R' F R F' Rw'"),
        '5 L2E 04': (C5, "Rw2 F2 U2 Rw2 U2 F2 Rw2"),
        '5 kz M': (C5, "M' U' R' U R' F R F' M"),
    }
    for k, (C, a) in T.items():
        print(k, report(C, C.case_of(a)))
