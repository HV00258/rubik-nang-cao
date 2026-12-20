from sim import *
import math

COL = {'U': '#ffd43b', 'D': '#f8f9fa', 'F': '#2fb344', 'B': '#1c7ed6', 'R': '#fd7e14', 'L': '#e03131', 'X': '#c9ccd1'}
STROKE = '#1b2230'


def cell_xy(x, z, o=24, s=40):
    return o + (x + 1) * s, o + (z + 1) * s


def top_svg(state, mode, arrows=None, size=150):
    """mode 'oll': yellow vs gray; 'pll': full colours."""
    s = 40; o = 24; W = o * 2 + 3 * s
    out = [f'<svg viewBox="0 0 {W} {W}" width="{size}" height="{size}" role="img" aria-hidden="true">']

    def c(i):
        k = color(state, i)
        if mode == 'oll':
            return COL['U'] if k == 'U' else COL['X']
        return COL[k]
    for i, (p, n) in enumerate(STICK):
        if p[1] != 1:
            continue
        x, _, z = p
        if n == (0, 1, 0):
            X, Y = cell_xy(x, z)
            out.append(f'<rect x="{X+1.5}" y="{Y+1.5}" width="{s-3}" height="{s-3}" rx="4" fill="{c(i)}" stroke="{STROKE}" stroke-width="1.5"/>')
        else:
            # side strip
            X, Y = cell_xy(x, z)
            t = 9; g = 4
            if n == (0, 0, 1):
                r = (X + 3, o + 3 * s + g, s - 6, t)
            elif n == (0, 0, -1):
                r = (X + 3, o - g - t, s - 6, t)
            elif n == (1, 0, 0):
                r = (o + 3 * s + g, Y + 3, t, s - 6)
            else:
                r = (o - g - t, Y + 3, t, s - 6)
            out.append(f'<rect x="{r[0]}" y="{r[1]}" width="{r[2]}" height="{r[3]}" rx="2" fill="{c(i)}" stroke="{STROKE}" stroke-width="1.2"/>')
    if arrows:
        out.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#111"/></marker></defs>')
        for (a, b, two) in arrows:
            x1, y1 = cell_xy(a[0], a[2]); x2, y2 = cell_xy(b[0], b[2])
            x1 += s / 2; y1 += s / 2; x2 += s / 2; y2 += s / 2
            dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
            sh = 9
            x1 += ux * sh; y1 += uy * sh; x2 -= ux * sh; y2 -= uy * sh
            ms = 'marker-start="url(#ah)" ' if two else ''
            for w, col in ((6, '#fff'), (2.6, '#111')):
                mk = f'{ms}marker-end="url(#ah)"' if col == '#111' else ''
                out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" {mk}/>')
    out.append('</svg>')
    return ''.join(out)


def iso_svg(state, size=150, gray_ll=True):
    c30 = math.cos(math.pi / 6); s30 = 0.5
    def P(v):
        x, y, z = v
        return ((x - z) * c30 * 26 + 100, (-y + (x + z) * s30) * 26 + 100)
    polys = []
    for i, (p, n) in enumerate(STICK):
        if n not in ((0, 1, 0), (0, 0, 1), (1, 0, 0)):
            continue
        home = state[i]
        hp = STICK[home][0]
        k = HOME[home]
        fill = COL['X'] if (gray_ll and hp[1] == 1) else COL[k]
        ctr = np.array(p) + 0.5 * np.array(n)
        ax = [np.array(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if np.dot(a, n) == 0]
        h = 0.45
        pts = [ctr + sa * h * ax[0] + sb * h * ax[1] for sa, sb in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        # sort order for proper polygon
        pts2 = [P(q) for q in pts]
        polys.append(' '.join(f'{a:.1f},{b:.1f}' for a, b in pts2))
        polys[-1] = (polys[-1], fill)
    # body
    body = [P(v) for v in ((1.5, 1.5, -1.5), (1.5, 1.5, 1.5), (-1.5, 1.5, 1.5))]
    out = [f'<svg viewBox="22 16 156 170" width="{size}" height="{size*170/156:.0f}" role="img" aria-hidden="true">']
    hull = [P(v) for v in ((-1.5, 1.5, -1.5), (1.5, 1.5, -1.5), (1.5, -1.5, -1.5), (1.5, -1.5, 1.5), (-1.5, -1.5, 1.5), (-1.5, 1.5, 1.5))]
    out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in hull) + f'" fill="{STROKE}" stroke="{STROKE}" stroke-width="3" stroke-linejoin="round"/>')
    for pts, fill in polys:
        out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{STROKE}" stroke-width="0.8" stroke-linejoin="round"/>')
    out.append('</svg>')
    return ''.join(out)


def pll_arrows(state):
    Ru = rot((0, 1, 0))
    best = None
    for j in range(4):
        arrows = []
        for i, (p, n) in enumerate(STICK):
            if p[1] == 1 and n == (0, 1, 0) and p != (0, 1, 0):
                q = np.array(STICK[state[i]][0])
                for _ in range(j):
                    q = Ru @ q
                q = tuple(int(v) for v in q)
                if q != p:
                    arrows.append((p, q))
        if best is None or len(arrows) < len(best):
            best = arrows
    pairs = set(); res = []
    for a, b in best:
        if (b, a) in pairs:
            continue
        two = (b, a) in best
        pairs.add((a, b)); res.append((a, b, two))
    return res
