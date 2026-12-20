import numpy as np, re

# Sticker model: each sticker = (pos, normal). x=R, y=U, z=F.
FACES = {'U': (0, 1, 0), 'D': (0, -1, 0), 'R': (1, 0, 0), 'L': (-1, 0, 0), 'F': (0, 0, 1), 'B': (0, 0, -1)}
STICK = []
for f, n in FACES.items():
    n = np.array(n)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                p = np.array((x, y, z))
                if p @ n == 1:
                    STICK.append((tuple(p), tuple(n)))
IDX = {s: i for i, s in enumerate(STICK)}
HOME = [None] * 54
for i, (p, n) in enumerate(STICK):
    HOME[i] = [k for k, v in FACES.items() if v == n][0]


def rot(axis):
    a = np.array(axis, float)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    t = -np.pi / 2
    Rm = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
    return np.rint(Rm).astype(int)


def perm_for(axis, layers):
    Rm = rot(axis)
    a = np.array(axis)
    P = np.arange(54)  # new_state[dest] = old_state[src]
    for i, (p, n) in enumerate(STICK):
        if (np.array(p) @ a) in layers:
            dp = tuple(Rm @ np.array(p)); dn = tuple(Rm @ np.array(n))
            P[IDX[(dp, dn)]] = i
    return P


BASE = {
    'U': ((0, 1, 0), {1}), 'D': ((0, -1, 0), {1}), 'R': ((1, 0, 0), {1}), 'L': ((-1, 0, 0), {1}),
    'F': ((0, 0, 1), {1}), 'B': ((0, 0, -1), {1}),
    'M': ((-1, 0, 0), {0}), 'E': ((0, -1, 0), {0}), 'S': ((0, 0, 1), {0}),
    'u': ((0, 1, 0), {1, 0}), 'd': ((0, -1, 0), {1, 0}), 'r': ((1, 0, 0), {1, 0}), 'l': ((-1, 0, 0), {1, 0}),
    'f': ((0, 0, 1), {1, 0}), 'b': ((0, 0, -1), {1, 0}),
    'x': ((1, 0, 0), {1, 0, -1}), 'y': ((0, 1, 0), {1, 0, -1}), 'z': ((0, 0, 1), {1, 0, -1}),
}
PERM = {k: perm_for(*v) for k, v in BASE.items()}


def parse(alg):
    toks = re.findall(r"[URFDLBMESurfdlbxyz](?:2'|2|')?", alg.replace('’', "'"))
    out = []
    for t in toks:
        m = t[0]; s = t[1:]
        c = {'': 1, "'": 3, '2': 2, "2'": 2}[s]
        out.append((m, c))
    return out


def invert(alg):
    return [(m, (4 - c) % 4) for m, c in reversed(parse(alg)) if c]


def apply(state, moves):
    if isinstance(moves, str):
        moves = parse(moves)
    for m, c in moves:
        for _ in range(c):
            state = state[PERM[m]]
    return state


SOLVED = np.arange(54)  # state[i] = which home-sticker sits at slot i
CENTERS = {f: IDX[(tuple(FACES[f]), tuple(FACES[f]))] for f in FACES}


def normalize(state):
    # rotate whole cube so that centers are home
    for seq in ['', 'x', 'x2', "x'", 'z', "z'"]:
        s1 = apply(state, seq)
        for s2 in ['', 'y', 'y2', "y'"]:
            s = apply(s1, s2)
            if HOME[s[CENTERS['U']]] == 'U' and HOME[s[CENTERS['F']]] == 'F':
                return s
    raise ValueError


def case_of(alg):
    """state such that applying alg solves it."""
    return normalize(apply(SOLVED.copy(), invert(alg)))


def color(state, i):
    return HOME[state[i]]


def sid(p, n):
    return IDX[(tuple(p), tuple(n))]
