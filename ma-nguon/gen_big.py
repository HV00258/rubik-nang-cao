from anal import *
from rendern import *
from l2e import unpaired_pos, pname
from l2ekey import key as l2ekey
import json

C4 = Cube(4); C5 = Cube(5)

def card(C, cid, grp, alg, mode, view, note=None, alt=None, need=None, arrows_on=False):
    alg = simplify(alg)
    s = norm(C, C.case_of(alg))
    r = report(C, s)
    if need:
        for k, v in need.items():
            assert r[k] == v, (cid, k, r[k], v, alg)
    hl = None
    if mode == 'edges':
        hl = set()
        ups = set(unpaired_pos(C, s))
        for key_, ids in edge_groups(C).items():
            if key_ in ups: hl |= set(ids)
    if view == 'top':
        svg = top_svg(C, s, mode, arrows(C, s) if arrows_on else None, hl=hl)
    else:
        svg = iso_svg(C, s, mode, hl=hl)
    # check solved after alg
    assert (norm(C, C.apply(C.case_of(alg), alg)) == C.solved).all()
    d = dict(id=cid, grp=grp, alg=alg, svg=svg)
    if note: d['note'] = note
    if alt: d['alt'] = simplify(alt)
    return d

L2C = [
 "Rw U Rw'", "Rw U2 Rw'", "Rw U' Rw'",
 "Rw U' Rw' U Rw U' Rw' U",
 "Rw U Rw' Rw U Rw' U' Rw U' Rw' Rw U' Rw' Rw U' Rw' U Rw U Rw'",
 "Rw U' Rw' U' Rw U' Rw' Rw U2 Rw' U Rw U2 Rw' Rw U Rw' U Rw U Rw' Rw U2 Rw' U' Rw U2 Rw'",
 "Rw U' Rw' Rw U' Rw' U2 Rw U' Rw' Rw U2 Rw' Rw U2 Rw' U2 Rw U' Rw'",
 "Rw U Rw' U' Rw U2 Rw' Rw U' Rw' U Rw U2 Rw' Rw U' Rw' U Rw U' Rw' Rw U Rw' U' Rw U Rw'",
 "Rw U Rw' U Rw U2 Rw' Rw U' Rw' U' Rw U2 Rw' Rw U' M' U Rw' U' M",
]

def centers(C, tag):
    out = []; seen = set(); n = 0
    for a in L2C:
        s = norm(C, C.case_of(simplify(a)))
        r = report(C, s)
        if r['centers_moved'] == 0 or not set(r['centers_bad']) <= {'U', 'F'}:
            continue
        k = tuple(C.color(s, i) for i in range(C.n) if C.kind(i) == 'center')
        if k in seen:
            continue
        seen.add(k); n += 1
        grp = 'Nhóm thao tác cơ bản' if len(simplify(a).split()) <= 3 else 'Hai tâm cuối (U và F)'
        out.append(card(C, f'{tag} Tâm {n}', grp, a, 'centers', 'iso'))
    return out

# ---------- 4x4 ----------
f4 = []
f4 += centers(C4, '4x4')
E4 = [
 ("Rw' U' R' U R' F R F' Rw", 'top'),
 ("Rw U2 Rw2 U2 Rw' U2 Rw U2 Rw' U2 Rw2 U2 Rw", 'top'),
 ("Rw' U2 Rw' U2 B2 Rw' B2 Rw' F2 Lw2 F2 Rw U2 Rw2", 'top'),
 ("Dw' R F' U R' F Dw", 'iso'),
 ("Uw R U R' F R' F' R Uw'", 'iso'),
]
for i, (a, v) in enumerate(E4, 1):
    grp = 'Hai cạnh cuối ở UF và UB' if v == 'top' else 'Ghép cạnh trên tầng giữa (cạnh ở FR, BR)'
    f4.append(card(C4, f'4x4 Cạnh {i}', grp, a, 'edges', v, need={'unpaired': 2, 'centers_moved': 0}))
P4 = [
 ('OLL parity', "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 Rw' U2 Rw U2 Rw' U2 Rw'", 'oll', False, 'Một cạnh đôi bị lật ở tầng trên. Dùng ở bước OLL, sau đó làm OLL như 3x3.'),
 ('OLL parity (thuần)', "2R2 B2 U2 2L U2 2R' U2 2R U2 F2 2R F2 2L' B2 2R2", 'full', False, 'Chỉ lật cạnh UF, không đụng mảnh nào khác. Chậm hơn nhưng dùng được bất cứ lúc nào.'),
 ('PLL parity (cạnh đối)', "2R2 U2 2R2 Uw2 2R2 Uw2 U2", 'full', True, 'Đổi chỗ hai cạnh đối diện UF và UB.'),
 ('PLL parity (thuần)', "Rw2 F2 U2 Rw2 R2 U2 F2 Rw2", 'full', True, 'Cùng tác dụng, giữ nguyên các góc.'),
 ('PLL parity (cạnh kề)', "R' U R U' 2R2 U2 2R2 Uw2 2R2 Uw2 U2 U R' U' R", 'full', True, 'Đổi chỗ hai cạnh kề nhau.'),
]
for name, a, mode, arr, note in P4:
    f4.append(card(C4, name, 'Parity 4x4', a, mode, 'top', note=note, arrows_on=arr, need={'unpaired': 0, 'centers_moved': 0}))

# ---------- 5x5 ----------
f5 = []
f5 += centers(C5, '5x5')
L5 = [
 "Rw' U' R' U R' F R F' Rw", "Lw U' R' U R' F R F' Lw'",
 "Rw' Lw U' R' U R' F R F' Rw Lw'", "Rw2 F2 U2 Rw2 U2 F2 Rw2",
 "Rw U2 Rw2 U2 Rw' U2 Rw U2 Rw' U2 Rw2 U2 Rw", "Rw' U2 Rw2 U2 Rw U2 Rw' U2 Rw U2 Rw2 U2 Rw'",
 "Rw' U2 Rw' U2 B2 Rw' B2 Rw' F2 Lw2 F2 Rw U2 Rw2", "Lw' U2 Lw' U2 F2 Lw' F2 Rw U2 Rw' U2 Lw2",
 "Lw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Lw2 U2 F2 Lw' F2", "Rw2 F2 U2 Lw' U2 Lw2 F2 Lw' U2 Rw2 U2 F2 Rw F2",
]
PAR5 = {4, 5, 6, 7, 8, 9}  # filled below by test: cases needing parity-type algs
seen = set()
for i, a in enumerate(L5, 1):
    s = norm(C5, C5.case_of(a)); k = l2ekey(C5, s); assert k not in seen; seen.add(k)
    short = len(a.split()) <= 11
    grp = 'L2E không parity' if short else 'L2E có parity'
    f5.append(card(C5, f'L2E {i}', grp, a, 'edges', 'top', need={'unpaired': 2, 'centers_moved': 0}))
f5.append(card(C5, 'Parity cạnh 5x5', 'Parity 5x5', "Rw U2 x Rw U2 Rw U2 Rw' U2 Lw U2 3Rw' U2 Rw U2 Rw' U2 Rw'", 'edges', 'top',
               note='Cạnh cuối cùng có hai mảnh cánh bị đảo. Thuật toán đổi chỗ hai cánh này.', need={'unpaired': 1, 'centers_moved': 0}))
json.dump(dict(c4=f4, c5=f5), open('data_big.json', 'w'), ensure_ascii=False)
for d in f4 + f5:
    print(d['id'], '|', d['grp'], '|', d['alg'])
