"""2x2 optimal solver over <R,U,F> (DBL corner fixed), full BFS on coordinates."""
import numpy as np, math, itertools, os
from simn import Cube

C = Cube(2)
POS = sorted({p for p, n in C.ST})  # 8 corner positions
FIX = (-1, -1, -1)                  # DBL, never moved by R U F
MOV = [p for p in POS if p != FIX]  # 7
UD = {(0, 1, 0), (0, -1, 0)}


def stick(p):
    """sticker slots of position p, ordered: U/D slot first, then clockwise (as seen from outside the corner)."""
    ids = [i for i, (q, n) in enumerate(C.ST) if q == p]
    ud = [i for i in ids if C.ST[i][1] in UD][0]
    rest = [i for i in ids if i != ud]
    # clockwise order around outward diagonal
    d = np.array(p, float)
    def ang(i):
        n = np.array(C.ST[i][1], float)
        ref = np.array(C.ST[ud][1], float)
        return math.atan2(np.dot(np.cross(ref, n), d), np.dot(ref, n))
    rest.sort(key=lambda i: -ang(i))
    return [ud] + rest


SL = {p: stick(p) for p in POS}


def to_coord(s):
    perm = []; ori = []
    for p in MOV:
        sl = SL[p]
        homes = [s[i] for i in sl]
        hp = C.ST[homes[0]][0]
        perm.append(MOV.index(hp))
        # orientation: which slot holds the piece's U/D sticker
        o = [k for k, h in enumerate(homes) if C.ST[h][1] in UD][0]
        ori.append(o)
    pi = 0
    rem = list(range(7))
    for x in perm:
        k = rem.index(x); pi = pi * len(rem) + k; rem.pop(k)
    oi = 0
    for o in ori[:6]:
        oi = oi * 3 + o
    return pi * 729 + oi


MOVES = [(f, c) for f in 'RUF' for c in (1, 2, 3)]
MNAME = [f + {1: '', 2: '2', 3: "'"}[c] for f, c in MOVES]
TABLE_FILE = '/home/claude/cube/two_depth.npy'


def build():
    # move tables via cubie effects derived from sticker perms
    P = {}
    for f, c in MOVES:
        p = np.arange(C.n)
        for _ in range(c):
            p = p[C.perm(f, {1})]
        P[(f, c)] = p
    # cubie effect: for each position, where its piece goes and orientation change
    eff = {}
    for mv, p in P.items():
        s = p.copy()  # state after move from solved: s[dest]=src
        e = {}
        for dest in MOV:
            homes = [s[i] for i in SL[dest]]
            src = C.ST[homes[0]][0]
            o = [k for k, h in enumerate(homes) if C.ST[h][1] in UD][0]
            e[src] = (dest, o)   # piece at src goes to dest, its UD sticker lands in slot o (from slot 0)
        eff[mv] = e
    # perm table
    perms = list(itertools.permutations(range(7)))
    pidx = {}
    def pindex(perm):
        pi = 0; rem = list(range(7))
        for x in perm:
            k = rem.index(x); pi = pi * len(rem) + k; rem.pop(k)
        return pi
    for q in perms:
        pidx[q] = pindex(q)
    # state as arrays: perm[pos]=piece, ori[pos]
    N = 5040 * 729
    depth = np.full(N, -1, np.int8)
    start = 0  # solved -> perm identity index 0, ori 0
    depth[start] = 0
    # Build full move table on (perm,ori) index by decoding
    def decode(idx):
        pi, oi = divmod(idx, 729)
        rem = list(range(7)); perm = []
        div = [720, 120, 24, 6, 2, 1, 1]
        for k in range(7):
            q, pi = divmod(pi, div[k]); perm.append(rem.pop(q))
        ori = []
        for k in range(6):
            ori.append((oi // 3 ** (5 - k)) % 3)
        ori.append((-sum(ori)) % 3)
        return perm, ori
    # vectorised: precompute perm move table (5040x9) and ori move table (729x9) assuming orientation change depends only on position
    pm = np.zeros((5040, 9), np.int32); om = np.zeros((729, 9), np.int32)
    plist = [None] * 5040
    for q in perms:
        plist[pidx[q]] = q
    for mi, mv in enumerate(MOVES):
        e = eff[mv]
        mp = {MOV.index(src): (MOV.index(d), o) for src, (d, o) in e.items()}
        for k, q in enumerate(plist):
            newp = [None] * 7
            for pos in range(7):
                d, o = mp[pos]; newp[d] = q[pos]
            pm[k, mi] = pidx[tuple(newp)]
        for oi in range(729):
            ori = [(oi // 3 ** (5 - k)) % 3 for k in range(6)]; ori.append((-sum(ori)) % 3)
            newo = [None] * 7
            for pos in range(7):
                d, o = mp[pos]; newo[d] = (ori[pos] + o) % 3
            v = 0
            for x in newo[:6]: v = v * 3 + x
            om[oi, mi] = v
    frontier = np.array([start], np.int64); d = 0
    while len(frontier):
        d += 1
        pi, oi = np.divmod(frontier, 729)
        nxt = (pm[pi] * 729 + om[oi]).ravel()
        nxt = np.unique(nxt)
        nxt = nxt[depth[nxt] == -1]
        depth[nxt] = d
        frontier = nxt
    np.save(TABLE_FILE, depth); np.save(TABLE_FILE.replace('depth', 'pm'), pm); np.save(TABLE_FILE.replace('depth', 'om'), om)
    return depth, pm, om


def load():
    if not os.path.exists(TABLE_FILE):
        return build()
    return np.load(TABLE_FILE), np.load(TABLE_FILE.replace('depth', 'pm')), np.load(TABLE_FILE.replace('depth', 'om'))


DEPTH, PM, OM = load()


def solve_state(s):
    idx = to_coord(s)
    assert DEPTH[idx] >= 0
    out = []
    while DEPTH[idx] > 0:
        pi, oi = divmod(idx, 729)
        for mi in range(9):
            j = PM[pi, mi] * 729 + OM[oi, mi]
            if DEPTH[j] == DEPTH[idx] - 1:
                out.append(MNAME[mi]); idx = j; break
    return ' '.join(out)


if __name__ == '__main__':
    print('max depth', DEPTH.max(), 'reached', (DEPTH >= 0).sum())
    # verify on random scrambles with the sticker sim
    rng = np.random.default_rng(1)
    for _ in range(20):
        scr = ' '.join(rng.choice(MNAME, 12))
        s = C.apply(C.solved.copy(), scr)
        sol = solve_state(s)
        assert (C.apply(s, sol) == C.solved).all(), (scr, sol)
    print('ok')
