"""NxN sticker simulator. Coordinates per cubie: odd/even ints in {-(N-1),..,N-1} step 2."""
import numpy as np, re, math

FACES = {'U': (0, 1, 0), 'D': (0, -1, 0), 'R': (1, 0, 0), 'L': (-1, 0, 0), 'F': (0, 0, 1), 'B': (0, 0, -1)}
SLICE = {'M': 'L', 'E': 'D', 'S': 'F'}
ROTS = {'x': 'R', 'y': 'U', 'z': 'F'}


def rotm(axis):
    a = np.array(axis, float)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    t = -np.pi / 2
    return np.rint(np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K).astype(int)


class Cube:
    def __init__(self, N):
        self.N = N
        m = N - 1
        coords = range(-m, m + 1, 2)
        st = []
        for f, n in FACES.items():
            n = np.array(n)
            for x in coords:
                for y in coords:
                    for z in coords:
                        p = np.array((x, y, z))
                        if p @ n == m:
                            st.append((tuple(int(v) for v in p), tuple(int(v) for v in n)))
        self.ST = st
        self.IDX = {s: i for i, s in enumerate(st)}
        self.HOME = [[k for k, v in FACES.items() if v == n][0] for p, n in st]
        self.n = len(st)
        self.solved = np.arange(self.n)
        self._cache = {}

    def kind(self, i):
        p, n = self.ST[i]
        m = self.N - 1
        ext = sum(1 for k in range(3) if n[k] == 0 and abs(p[k]) == m)
        return ['center', 'edge', 'corner'][ext]

    def perm(self, face, depths):
        key = (face, frozenset(depths))
        if key in self._cache:
            return self._cache[key]
        a = np.array(FACES[face]); Rm = rotm(a); m = self.N - 1
        coords = {m - 2 * (d - 1) for d in depths}
        P = np.arange(self.n)
        for i, (p, n) in enumerate(self.ST):
            if int(np.array(p) @ a) in coords:
                dp = tuple(int(v) for v in Rm @ np.array(p)); dn = tuple(int(v) for v in Rm @ np.array(n))
                P[self.IDX[(dp, dn)]] = i
        self._cache[key] = P
        return P

    def parse(self, alg):
        N = self.N
        alg = alg.replace('’', "'").replace('(', ' ').replace(')', ' ')
        toks = re.findall(r"(\d*)([URFDLBMESxyz])(w?)(2'|2|')?", alg)
        out = []
        for num, L, w, suf in toks:
            c = {'': 1, None: 1, "'": 3, '2': 2, "2'": 2}[suf or '']
            if L in ROTS:
                out.append((ROTS[L], set(range(1, N + 1)), c))
            elif L in SLICE:
                if N % 2:
                    d = {(N + 1) // 2}
                else:
                    d = {N // 2, N // 2 + 1}
                out.append((SLICE[L], d, c))
            else:
                k = int(num) if num else (2 if w else 1)
                if w:
                    d = set(range(1, k + 1))
                else:
                    d = {k}
                out.append((L, d, c))
        return out

    def apply(self, s, alg):
        mv = self.parse(alg) if isinstance(alg, str) else alg
        for f, d, c in mv:
            P = self.perm(f, d)
            for _ in range(c):
                s = s[P]
        return s

    def invert(self, alg):
        return [(f, d, (4 - c) % 4) for f, d, c in reversed(self.parse(alg))]

    def color(self, s, i):
        return self.HOME[s[i]]

    def case_of(self, alg, normalize=False):
        return self.apply(self.solved.copy(), self.invert(alg))
