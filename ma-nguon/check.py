from sim import *
from algs import *

def piece_stickers(state, pos):
    """home sticker ids currently located at cubie position pos -> list of (slot, home)"""
    return [(i, state[i]) for i, (p, n) in enumerate(STICK) if p == pos]

def ll_only(state):
    for i, (p, n) in enumerate(STICK):
        if p[1] < 1 and state[i] != i:
            return False
    return True

def check_pll():
    ok = True
    for name, grp, alg in PLL:
        s = case_of(alg)
        good = ll_only(s) and all(color(s, i) == 'U' for i, (p, n) in enumerate(STICK) if n == (0, 1, 0))
        moved = sum(1 for i in range(54) if s[i] != i)
        print(name, 'OK' if good else 'FAIL', moved)
        ok &= good
    return ok

def oll_pattern(s):
    # tuple of 'U'-colored booleans for U face and top side row, under 4 AUF -> canonical
    keys = []
    for k in range(4):
        t = apply(s, 'U' * k)
        key = tuple(color(t, i) == 'U' for i, (p, n) in enumerate(STICK) if p[1] == 1)
        keys.append(key)
    return min(keys)

def edges_oriented(s):
    return sum(color(s, sid((x, 1, z), (0, 1, 0))) == 'U' for x, z in [(0, 1), (0, -1), (1, 0), (-1, 0)])

def corners_oriented(s):
    return sum(color(s, sid((x, 1, z), (0, 1, 0))) == 'U' for x in (-1, 1) for z in (-1, 1))

def check_oll():
    pats = {}
    grp_of = {n: g for g, l in OLL_GROUPS.items() for n in l}
    for n, alg in OLL.items():
        s = case_of(alg)
        good = ll_only(s)
        p = oll_pattern(s)
        e, c = edges_oriented(s), corners_oriented(s)
        if p in pats:
            print('DUP', n, pats[p])
        pats[p] = n
        print(n, 'OK' if good else 'FAIL', 'e', e, 'c', c, grp_of[n])
    print('distinct', len(pats))

if __name__ == '__main__':
    check_pll()
    check_oll()
