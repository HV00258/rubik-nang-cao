"""Move-notation diagrams: iso cube, the turning layer(s) tinted, a blue arrow showing where stickers go.
Arrow direction is computed from the simulator's rotation for that move, so it is exact."""
import numpy as np, math
from simn import Cube, FACES, rotm

BASE = '#ece8df'; HI = '#f4b63f'; HI_SIDE = '#e9a52a'; LINE = '#1b2230'; ARROW = '#1f5fbf'
_uid = [0]


def move_svg(N, tok, size=150):
    C = Cube(N)
    mv = C.parse(tok)
    assert len(mv) == 1, tok
    face, depths, cnt = mv[0]
    a = np.array(FACES[face])
    m = N - 1
    coords = {m - 2 * (d - 1) for d in depths}
    c30 = math.cos(math.pi / 6)

    def P(v):
        k = 1.5 / N
        x, y, z = v[0] * k, v[1] * k, v[2] * k
        return ((x - z) * c30 * 26 + 100, (-y + (x + z) * 0.5) * 26 + 100)

    out = [f'<svg viewBox="16 10 168 182" width="{size}" height="{size*182/168:.0f}" role="img" aria-label="{tok}">']
    hull = [P(v) for v in ((-N, N, -N), (N, N, -N), (N, -N, -N), (N, -N, N), (-N, -N, N), (-N, N, N))]
    out.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in hull) + f'" fill="{LINE}" stroke="{LINE}" stroke-width="3" stroke-linejoin="round"/>')
    for i, (p, n) in enumerate(C.ST):
        if n not in ((0, 1, 0), (0, 0, 1), (1, 0, 0)):
            continue
        moving = int(np.array(p) @ a) in coords
        fill = (HI if n == (0, 1, 0) else HI_SIDE) if moving else BASE
        ctr = np.array(p) + np.array(n)
        ax = [np.array(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if np.dot(v, n) == 0]
        pts = [P(ctr + sa * .9 * ax[0] + sb * .9 * ax[1]) for sa, sb in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        out.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="{fill}" stroke="{LINE}" stroke-width="0.8" stroke-linejoin="round"/>')
    # arrow on a visible face perpendicular to the axis
    for nv in ((0, 0, 1), (0, 1, 0), (1, 0, 0)):
        if np.dot(nv, a) == 0:
            n = np.array(nv); break
    t = np.cross(a, n)
    mid = np.mean(sorted(coords))
    ctr = a * mid + n * (N + 0.15)
    R = np.linalg.matrix_power(rotm(a), cnt % 4 or 4)
    d = R @ (ctr + t * 1.0) - (ctr + t * 1.0)
    s = 1 if np.dot(d, t) > 0 else -1
    if cnt == 2:
        s = 1 if np.dot(rotm(a) @ (ctr + t) - (ctr + t), t) > 0 else -1
    L = N * 0.78
    p1 = P(ctr - s * t * L); p2 = P(ctr + s * t * L)
    _uid[0] += 1; mid_ = f'na{_uid[0]}'
    out.append(f'<defs><marker id="{mid_}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto"><path d="M0 0L10 5L0 10z" fill="{ARROW}"/></marker></defs>')
    out.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#fff" stroke-width="9" stroke-linecap="round"/>')
    out.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{ARROW}" stroke-width="5" stroke-linecap="round" marker-end="url(#{mid_})"/>')
    if cnt == 2:
        cx, cy = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="#fff" stroke="{ARROW}" stroke-width="2"/><text x="{cx:.1f}" y="{cy+4.5:.1f}" text-anchor="middle" font-size="13" font-weight="800" fill="{ARROW}" font-family="sans-serif">2</text>')
    out.append('</svg>')
    return ''.join(out)


SETS = {
 2: [('R', 'Mặt phải, theo chiều kim đồng hồ khi nhìn vào mặt phải: lớp phải đi lên'), ('L', 'Mặt trái: lớp trái đi xuống'),
     ('U', 'Mặt trên: lớp trên quay sang trái'), ('D', 'Mặt dưới: lớp dưới quay sang phải'),
     ('F', 'Mặt trước: lớp trước quay sang phải'), ('B', 'Mặt sau: lớp sau quay sang trái'),
     ("R'", 'Dấu phẩy: ngược chiều, lớp phải đi xuống'), ('R2', 'Xoay 180°'),
     ('x', 'Lật cả khối theo chiều R'), ('y', 'Xoay cả khối theo chiều U'), ('z', 'Nghiêng cả khối theo chiều F')],
 3: [('R', 'Mặt phải, theo chiều kim đồng hồ khi nhìn vào mặt phải: lớp phải đi lên'), ('L', 'Mặt trái: lớp trái đi xuống'),
     ('U', 'Mặt trên: lớp trên quay sang trái'), ('D', 'Mặt dưới: lớp dưới quay sang phải'),
     ('F', 'Mặt trước: lớp trước quay sang phải'), ('B', 'Mặt sau: lớp sau quay sang trái'),
     ("R'", 'Dấu phẩy: ngược chiều, lớp phải đi xuống'), ('R2', 'Xoay 180°'),
     ('x', 'Lật cả khối theo chiều R'), ('y', 'Xoay cả khối theo chiều U'), ('z', 'Nghiêng cả khối theo chiều F'),
     ('Rw', '2 lớp bên phải cùng lúc (viết tắt r)'), ('M', 'Lớp giữa dọc, cùng chiều L: đi xuống'),
     ('E', 'Lớp giữa ngang, cùng chiều D: sang phải'), ('S', 'Lớp giữa đứng, cùng chiều F: sang phải'),
     ('Uw', '2 lớp trên cùng lúc (viết tắt u)')],
 4: [('R', 'Chỉ lớp ngoài cùng bên phải'), ('Rw', '2 lớp bên phải (SiGN: r)'), ('2R', 'Chỉ lớp trong thứ 2 từ phải'),
     ('3Rw', '3 lớp bên phải'), ('Lw', '2 lớp bên trái: đi xuống'), ('Uw', '2 lớp trên: quay sang trái'),
     ('2U', 'Chỉ lớp thứ 2 từ trên'), ('Fw', '2 lớp trước: quay sang phải'), ('M', '2 lớp giữa dọc, cùng chiều L'),
     ("Rw'", 'Ngược chiều Rw: 2 lớp phải đi xuống'), ('Rw2', '2 lớp phải xoay 180°')],
 5: [('R', 'Chỉ lớp ngoài cùng bên phải'), ('Rw', '2 lớp bên phải (SiGN: r)'), ('3Rw', '3 lớp bên phải, gồm lớp chính giữa'),
     ('2R', 'Chỉ lớp thứ 2 từ phải'), ('3R', 'Chỉ lớp chính giữa, cùng chiều R (= M\')'), ('M', 'Lớp chính giữa, cùng chiều L'),
     ('Uw', '2 lớp trên'), ('3Uw', '3 lớp trên'), ('Lw', '2 lớp bên trái'), ('Fw', '2 lớp trước'), ("Rw'", 'Ngược chiều Rw')],
}

if __name__ == '__main__':
    import subprocess
    svgs = [move_svg(3, t, 200) for t, _ in SETS[3][:8]] + [move_svg(4, t, 200) for t in ('2R', '3Rw', 'Uw')] + [move_svg(5, '3R', 200)]
    for i, s in enumerate(svgs):
        open(f'/tmp/n{i}.svg', 'w').write(s.replace('font: ', ''))
        subprocess.run(['rsvg-convert', '-b', 'white', f'/tmp/n{i}.svg', '-o', f'/tmp/n{i}.png'], check=True)
    from PIL import Image
    ims = [Image.open(f'/tmp/n{i}.png') for i in range(len(svgs))]
    w, h = ims[0].size; c = Image.new('RGB', (w * 6, h * 2), 'white')
    for k, im in enumerate(ims): c.paste(im, ((k % 6) * w, (k // 6) * h))
    c.save('/home/claude/cube/notation_test.png')
