"""Pyraminx sticker simulator + diagrams.
Vertices U (top), L, R, B. Faces named by the vertex they do NOT touch:
  F = face opposite B (front), L-face opposite R? -> we name faces by colour role:
  'D' bottom (opposite U), 'F' front (opposite B), 'Lf' left (opposite R), 'Rf' right (opposite L).
Moves (WCA): U L R B turn the two layers around that vertex 120 deg clockwise seen from outside that vertex;
u l r b turn only the tip."""
import numpy as np, math, re

s = 1 / math.sqrt(3)
V = {
    'U': np.array([0.0, 1.0, 0.0]),
}
# regular tetrahedron with apex U on +y, base below, B at the back
h = -1 / 3
r = math.sqrt(8) / 3
V['B'] = np.array([0, h, -r])
V['L'] = np.array([-r * math.sin(math.radians(60)), h, r * 0.5])
V['R'] = np.array([r * math.sin(math.radians(60)), h, r * 0.5])
FACE_V = {'F': ('U', 'L', 'R'), 'Lf': ('U', 'B', 'L'), 'Rf': ('U', 'R', 'B'), 'D': ('L', 'B', 'R')}
COLOR = {'F': '#2fb344', 'Lf': '#e03131', 'Rf': '#1c7ed6', 'D': '#ffd43b'}


def rot(axis, ang):
    a = axis / np.linalg.norm(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


ST = []  # (face, centroid, triangle points)
for f, (a, b, c) in FACE_V.items():
    A, B, Cc = V[a], V[b], V[c]
    # 9 small triangles of a 3-subdivision
    def P(i, j):  # barycentric grid point i steps toward B, j toward C (i+j<=3)
        return A + (B - A) * i / 3 + (Cc - A) * j / 3
    for i in range(3):
        for j in range(3 - i):
            tri = [P(i, j), P(i + 1, j), P(i, j + 1)]
            ST.append((f, sum(tri) / 3, tri))
            if i + j < 2:
                tri2 = [P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                ST.append((f, sum(tri2) / 3, tri2))
assert len(ST) == 36
CEN = np.array([c for _, c, _ in ST])
HOME = [f for f, _, _ in ST]


def _match(pts):
    d = ((CEN[None, :, :] - pts[:, None, :]) ** 2).sum(-1)
    return d.argmin(1)


_P = {}
def perm(v, depth):  # depth 1 tip, 2 two layers
    key = (v, depth)
    if key in _P:
        return _P[key]
    ax = V[v] / np.linalg.norm(V[v])
    proj = CEN @ ax
    lo = (np.array([V[k] for k in V if k != v]) @ ax).mean()  # opposite face plane
    hi = V[v] @ ax
    t = (proj - lo) / (hi - lo)
    sel = t > (2 / 3 if depth == 1 else 1 / 3)
    Rm = rot(ax, -2 * math.pi / 3)  # clockwise seen from outside the vertex
    new = CEN.copy(); new[sel] = CEN[sel] @ Rm.T
    dest = _match(new)
    P = np.arange(36)
    for i in range(36):
        P[dest[i]] = i
    assert sorted(P) == list(range(36))
    _P[key] = P
    return P


def parse(alg):
    out = []
    for L, suf in re.findall(r"([ULRBulrb])('?)", alg):
        out.append((L.upper(), 1 if L.isupper() and len(L) else 1, 2 if suf else 1, L.islower()))
    return [(v, (1 if tip else 2), c) for v, _, c, tip in out]


def apply(s, alg):
    mv = parse(alg) if isinstance(alg, str) else alg
    for v, d, c in mv:
        P = perm(v, d)
        for _ in range(c):
            s = s[P]
    return s


def invert(alg):
    return [(v, d, (3 - c) % 3) for v, d, c in reversed(parse(alg))]


SOLVED = np.arange(36)


def color(s, i):
    return HOME[s[i]]


def layer_of(i, v):
    ax = V[v] / np.linalg.norm(V[v])
    lo = (np.array([V[k] for k in V if k != v]) @ ax).mean(); hi = V[v] @ ax
    t = (CEN[i] @ ax - lo) / (hi - lo)
    return 0 if t > 2 / 3 else (1 if t > 1 / 3 else 2)


# ---------- drawing: view from above the U vertex (shows faces F, Lf, Rf) ----------
def top_svg(s, size=140, gray_fn=None, arrows=None):
    # project onto plane perpendicular to y, rotated so F is at the bottom
    def P(p):
        return (100 + p[0] * 70, 108 + p[2] * 70)
    out = [f'<svg viewBox="22 30 156 140" width="{size}" height="{size*140/156:.0f}" role="img" aria-hidden="true">']
    for i, (f, c, tri) in enumerate(ST):
        if f == 'D':
            continue
        col = COLOR[color(s, i)]
        if gray_fn and gray_fn(i):
            col = '#c9ccd1'
        pts = ' '.join(f'{P(q)[0]:.1f},{P(q)[1]:.1f}' for q in tri)
        out.append(f'<polygon points="{pts}" fill="{col}" stroke="#1b2230" stroke-width="1.6" stroke-linejoin="round"/>')
    if arrows:
        out.append(arrows(P))
    out.append('</svg>')
    return ''.join(out)


def iso_svg(s, size=140, hi=None, arrow=None):
    """front view: F face facing viewer, tilted so Lf and Rf edges show a bit; used for notation."""
    # camera: look from front-above
    def P(p):
        R1 = rot(np.array([0, 1, 0]), math.radians(0))
        q = R1 @ p
        R2 = rot(np.array([1, 0, 0]), math.radians(28))
        q = R2 @ q
        return (100 + q[0] * 72, 100 - q[1] * 72), q[2]
    polys = []
    for i, (f, c, tri) in enumerate(ST):
        nrm = np.cross(tri[1] - tri[0], tri[2] - tri[0]); nrm = nrm / np.linalg.norm(nrm)
        if nrm @ c < 0: nrm = -nrm
        R2 = rot(np.array([1, 0, 0]), math.radians(28))
        if (R2 @ nrm)[2] <= 0.05:
            continue
        col = COLOR[color(s, i)] if hi is None else ('#f4b63f' if hi(i) else '#ece8df')
        pts = [P(q)[0] for q in tri]
        depth = (R2 @ c)[2]
        polys.append((depth, ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts), col))
    out = [f'<svg viewBox="20 18 160 150" width="{size}" height="{size*150/160:.0f}" role="img" aria-hidden="true">']
    for _, pts, col in sorted(polys):
        out.append(f'<polygon points="{pts}" fill="{col}" stroke="#1b2230" stroke-width="1.6" stroke-linejoin="round"/>')
    if arrow:
        out.append(arrow(lambda p: P(p)[0]))
    out.append('</svg>')
    return ''.join(out)
