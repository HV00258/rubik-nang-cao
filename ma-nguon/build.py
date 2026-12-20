import json, html
from render import *

D = json.load(open('data.json'))

# Hero: 4 CFOP stages as iso cubes with masks
def stage_svg(stage):
    s = SOLVED.copy()
    c30 = math.cos(math.pi / 6)
    def P(v):
        x, y, z = v
        return ((x - z) * c30 * 26 + 100, (-y + (x + z) * 0.5) * 26 + 100)
    out = ['<svg viewBox="22 16 156 170" role="img" aria-hidden="true">']
    hull = [P(v) for v in ((-1.5, 1.5, -1.5), (1.5, 1.5, -1.5), (1.5, -1.5, -1.5), (1.5, -1.5, 1.5), (-1.5, -1.5, 1.5), (-1.5, 1.5, 1.5))]
    out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in hull) + f'" fill="{STROKE}" stroke="{STROKE}" stroke-width="3" stroke-linejoin="round"/>')
    for i, (p, n) in enumerate(STICK):
        if n not in ((0, 1, 0), (0, 0, 1), (1, 0, 0)):
            continue
        k = HOME[i]
        x, y, z = p
        if stage == 0:   # cross: bottom edges + centres
            show = (y == -1 and (x == 0 or z == 0)) or (y == 0 and (p.count(0) == 2))
        elif stage == 1:
            show = y < 1
        elif stage == 2:
            show = y < 1 or n == (0, 1, 0)
        else:
            show = True
        fill = COL[k] if show else COL['X']
        ctr = np.array(p) + 0.5 * np.array(n)
        ax = [np.array(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if np.dot(a, n) == 0]
        pts = [P(ctr + sa * 0.45 * ax[0] + sb * 0.45 * ax[1]) for sa, sb in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="{fill}" stroke="{STROKE}" stroke-width="0.8" stroke-linejoin="round"/>')
    out.append('</svg>')
    return ''.join(out)

E = html.escape

def cards(items, sec):
    out = []
    last = None
    for it in items:
        if it['grp'] != last:
            if last is not None:
                out.append('</div>')
            n = sum(1 for x in items if x['grp'] == it['grp'])
            out.append(f'<h3 class="grp">{E(it["grp"])} <span>{n}</span></h3><div class="grid">')
            last = it['grp']
        cid = it['id'].replace(' ', '-').lower()
        alt = f'<p class="alt">Cách khác: <code>{E(it["alt"])}</code></p>' if it.get('alt') else ''
        two = '<span class="tag">2-look</span>' if it.get('two') else ''
        out.append(
            f'<article class="card" id="c-{cid}" data-s="{E((it["id"]+" "+it["grp"]+" "+it["alg"]).lower())}" data-two="{1 if it.get("two") else 0}">'
            f'<div class="pic">{it["svg"]}</div>'
            f'<div class="meta"><div class="top"><h4>{E(it["id"])}</h4>{two}'
            f'<label class="lr"><input type="checkbox" id="k-{cid}" data-k="{cid}"> Đã thuộc</label></div>'
            f'<p class="alg"><code>{E(it["alg"])}</code><button class="cp" type="button" data-a="{E(it["alg"])}" aria-label="Chép công thức {E(it["id"])}">Chép</button></p>{alt}</div></article>')
    out.append('</div>')
    return ''.join(out)

stages = [('Cross', 'Dấu cộng trắng ở mặt đáy, tự làm theo trực giác'),
          ('F2L', 'Ghép góc và cạnh vào 4 khe: 41 trường hợp'),
          ('OLL', 'Lật mặt vàng lên trên: 57 trường hợp'),
          ('PLL', 'Hoán vị tầng cuối: 21 trường hợp')]
stage_html = ''.join(f'<li><div class="st">{stage_svg(i)}</div><b>{a}</b><span>{b}</span></li>' for i, (a, b) in enumerate(stages))

notation = [
    ('R L U D F B', 'Xoay mặt Phải, Trái, Trên, Dưới, Trước, Sau 90° theo chiều kim đồng hồ, khi nhìn thẳng vào mặt đó.'),
    ("R'", 'Dấu phẩy: xoay ngược chiều kim đồng hồ.'),
    ('R2', 'Xoay 180° (chiều nào cũng được).'),
    ('r l u d f', 'Chữ thường: xoay 2 lớp cùng lúc (mặt đó và lớp giữa kề nó).'),
    ('M E S', 'Lớp giữa. M xoay cùng chiều L, E cùng chiều D, S cùng chiều F.'),
    ('x y z', 'Xoay cả khối: x theo chiều R, y theo chiều U, z theo chiều F.'),
]
not_html = ''.join(f'<li><code>{E(a)}</code><span>{E(b)}</span></li>' for a, b in notation)

tpl = open('page.html').read()
page = (tpl.replace('{{STAGES}}', stage_html).replace('{{NOTATION}}', not_html)
        .replace('{{F2L}}', cards(D['f2l'], 'f2l')).replace('{{OLL}}', cards(D['oll'], 'oll')).replace('{{PLL}}', cards(D['pll'], 'pll')))
open('index.html', 'w').write(page)
print(len(page))
