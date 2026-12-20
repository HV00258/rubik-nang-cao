from simn import *
from render import COL, STROKE
import math

def _fill(C, s, i, mode, hl=None):
    k = C.color(s, i)
    kind = C.kind(i)
    if hl is not None:
        return COL[k] if (kind == 'center' or i in hl) else COL['X']
    if mode == 'oll':
        return COL['U'] if k == 'U' else COL['X']
    if mode == 'centers' and kind != 'center':
        return COL['X']
    if mode == 'edges' and kind == 'corner':
        return COL['X']
    return COL[k]


def top_svg(C, s, mode='full', arrows=None, size=140, hl=None):
    N = C.N; m = N - 1
    cell = 120 / N; o = 24; W = o * 2 + 120
    out = [f'<svg viewBox="0 0 {W} {W}" width="{size}" height="{size}" role="img" aria-hidden="true">']
    def cx(v):  # coord -> index
        return (v + m) // 2
    for i, (p, n) in enumerate(C.ST):
        if p[1] != m:
            continue
        x, _, z = p
        X = o + cx(x) * cell; Y = o + cx(z) * cell
        f = _fill(C, s, i, mode, hl)
        if n == (0, 1, 0):
            g = 1.2 if N > 3 else 1.5
            out.append(f'<rect x="{X+g:.1f}" y="{Y+g:.1f}" width="{cell-2*g:.1f}" height="{cell-2*g:.1f}" rx="{3 if N>3 else 4}" fill="{f}" stroke="{STROKE}" stroke-width="1.3"/>')
        else:
            t = 9; gp = 4; pad = 2 if N > 3 else 3
            if n == (0, 0, 1): r = (X + pad, o + 120 + gp, cell - 2 * pad, t)
            elif n == (0, 0, -1): r = (X + pad, o - gp - t, cell - 2 * pad, t)
            elif n == (1, 0, 0): r = (o + 120 + gp, Y + pad, t, cell - 2 * pad)
            else: r = (o - gp - t, Y + pad, t, cell - 2 * pad)
            out.append(f'<rect x="{r[0]:.1f}" y="{r[1]:.1f}" width="{r[2]:.1f}" height="{r[3]:.1f}" rx="2" fill="{f}" stroke="{STROKE}" stroke-width="1.1"/>')
    if arrows:
        out.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#111"/></marker></defs>')
        for (a, b, two) in arrows:
            def pt(q):
                return o + (q[0] + m) / (2 * m) * (120 - cell) + cell / 2, o + (q[2] + m) / (2 * m) * (120 - cell) + cell / 2
            x1, y1 = pt(a); x2, y2 = pt(b)
            dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
            sh = 9; x1 += ux * sh; y1 += uy * sh; x2 -= ux * sh; y2 -= uy * sh
            ms = 'marker-start="url(#ah)" ' if two else ''
            for w, col in ((6, '#fff'), (2.6, '#111')):
                mk = f'{ms}marker-end="url(#ah)"' if col == '#111' else ''
                out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" {mk}/>')
    out.append('</svg>')
    return ''.join(out)


def iso_svg(C, s, mode='full', size=140, hl=None):
    N = C.N; m = N - 1
    c30 = math.cos(math.pi / 6); sc = 26 * 3 / N  # unit per 2 coords? coords step 2 -> scale
    def P(v):
        x, y, z = v
        k = 1.5 / N  # coord units: face at N -> 1.5
        x, y, z = x * k, y * k, z * k
        return ((x - z) * c30 * 26 + 100, (-y + (x + z) * 0.5) * 26 + 100)
    out = [f'<svg viewBox="22 16 156 170" width="{size}" height="{size*170/156:.0f}" role="img" aria-hidden="true">']
    hull = [P(v) for v in ((-N, N, -N), (N, N, -N), (N, -N, -N), (N, -N, N), (-N, -N, N), (-N, N, N))]
    out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in hull) + f'" fill="{STROKE}" stroke="{STROKE}" stroke-width="3" stroke-linejoin="round"/>')
    for i, (p, n) in enumerate(C.ST):
        if n not in ((0, 1, 0), (0, 0, 1), (1, 0, 0)):
            continue
        f = _fill(C, s, i, mode, hl)
        ctr = np.array(p) + np.array(n)
        ax = [np.array(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if np.dot(a, n) == 0]
        h = 0.9
        pts = [P(ctr + sa * h * ax[0] + sb * h * ax[1]) for sa, sb in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="{f}" stroke="{STROKE}" stroke-width="0.7" stroke-linejoin="round"/>')
    out.append('</svg>')
    return ''.join(out)


def arrows(C, s):
    """arrows between U-layer piece groups (corners, dedges) from current position to home position."""
    m = C.N - 1
    def grp(p):
        # corner: exact; edge: snap the tangent coordinate to 0
        q = list(p)
        for k in (0, 2):
            if abs(q[k]) != m:
                q[k] = 0
        return tuple(q)
    moves = {}
    for i, (p, n) in enumerate(C.ST):
        if p[1] == m and n == (0, 1, 0) and C.kind(i) != 'center':
            a = grp(p); b = grp(C.ST[s[i]][0])
            if b[1] != m:
                continue
            if a != b:
                moves[a] = b
    res = []; seen = set()
    for a, b in moves.items():
        if (b, a) in seen:
            continue
        two = moves.get(b) == a
        seen.add((a, b)); res.append((a, b, two))
    return res


def simplify(alg):
    toks = alg.split()
    def split(t):
        if t.endswith("2'"): return t[:-2], 2
        if t.endswith("'"): return t[:-1], 3
        if t.endswith('2'): return t[:-1], 2
        return t, 1
    out = []
    for t in toks:
        b, c = split(t)
        if out and out[-1][0] == b:
            c = (out[-1][1] + c) % 4; out.pop()
            if c == 0:
                continue
        out.append((b, c))
    return ' '.join(b + {1: '', 2: '2', 3: "'"}[c] for b, c in out)
