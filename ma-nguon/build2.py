import json, html, re, unicodedata
from render import COL, STROKE
from simn import Cube
from rendern import iso_svg as iso_n
import build as b3  # reuses stage_svg, notation, cards

E = html.escape
D3 = json.load(open('data.json'))
DB = json.load(open('data_big.json'))


def slug(t):
    t = unicodedata.normalize('NFD', t.replace('đ', 'd').replace('Đ', 'D'))
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def cards(items, prefix=''):
    out = []; last = None
    for it in items:
        if it['grp'] != last:
            if last is not None:
                out.append('</div>')
            n = sum(1 for x in items if x['grp'] == it['grp'])
            out.append(f'<h3 class="grp">{E(it["grp"])} <span>{n}</span></h3><div class="grid">')
            last = it['grp']
        cid = prefix + slug(it['id']) if prefix else it['id'].replace(' ', '-').lower()
        alt = f'<p class="alt">Cách khác: <code>{E(it["alt"])}</code></p>' if it.get('alt') else ''
        note = f'<p class="note">{E(it["note"])}</p>' if it.get('note') else ''
        two = '<span class="tag">2-look</span>' if it.get('two') else ''
        out.append(
            f'<article class="card" id="c-{cid}" data-s="{E((it["id"]+" "+it["grp"]+" "+it["alg"]).lower())}" data-two="{1 if it.get("two") else 0}">'
            f'<div class="pic">{it["svg"]}</div>'
            f'<div class="meta"><div class="top"><h4>{E(it["id"])}</h4>{two}'
            f'<label class="lr"><input type="checkbox" id="k-{cid}" data-k="{cid}"> Đã thuộc</label></div>'
            f'{note}<p class="alg"><code>{E(it["alg"])}</code><button class="cp" type="button" data-a="{E(it["alg"])}" aria-label="Chép công thức {E(it["id"])}">Chép</button></p>{alt}</div></article>')
    out.append('</div>')
    return ''.join(out)


def split(items, groups):
    return [x for x in items if x['grp'] in groups]


C3, C4, C5 = Cube(3), Cube(4), Cube(5)
hero = ''.join(
    f'<a class="pick" href="#{'ky-hieu' if n == 3 else 'ky-hieu-' + str(n)}" data-p="p{n}"><span class="pc">{iso_n(C, C.solved, "full", 170)}</span><b>{n}x{n}</b><span>{d}</span></a>'
    for n, C, d in ((3, C3, '41 F2L · 57 OLL · 21 PLL'), (4, C4, 'Tâm · ghép cạnh · parity'), (5, C5, 'Tâm · L2E · parity cạnh')))


def steps_big(C, extra):
    s = C.solved
    st = [('Tâm', 'Ghép 6 mặt tâm. Dùng nhóm thao tác Rw U Rw\' và các ca hai tâm cuối.', iso_n(C, s, 'centers', 170)),
          ('Ghép cạnh', 'Ghép các mảnh cạnh cùng màu thành cạnh hoàn chỉnh.', iso_n(C, s, 'edges', 170)),
          ('Giải như 3x3', 'Dùng bộ CFOP ở tab 3x3, chỉ xoay các mặt ngoài.', iso_n(C, s, 'full', 170))]
    st.append(extra)
    return ''.join(f'<li><div class="st">{svg}</div><b>{a}</b><span>{b}</span></li>' for a, b, svg in st)


par4 = [x for x in DB['c4'] if x['id'] == 'PLL parity (cạnh đối)'][0]['svg']
par5 = [x for x in DB['c5'] if x['id'] == 'Parity cạnh 5x5'][0]['svg']
steps4 = steps_big(C4, ('Parity', 'Ca không có trên 3x3: lật một cạnh (OLL parity) hoặc đổi hai cạnh (PLL parity).', par4))
steps5 = steps_big(C5, ('Parity cạnh', 'Cạnh cuối có hai cánh bị đảo, xử lý ngay ở bước ghép cạnh.', par5))

common = [
    ("R L U D F B", "Xoay riêng lớp ngoài cùng của mặt Phải, Trái, Trên, Dưới, Trước, Sau 90° theo chiều kim đồng hồ khi nhìn thẳng vào mặt đó."),
    ("R'  R2", "Dấu phẩy: ngược chiều kim đồng hồ. Số 2: xoay 180°. R2' cũng là 180°."),
]
not4 = common + [
    ("Rw", "Xoay 2 lớp bên phải cùng lúc (lớp ngoài + lớp trong kề nó). Kiểu SiGN viết là r. Tương tự Lw, Uw, Dw, Fw, Bw."),
    ("2R", "Chỉ xoay lớp trong thứ 2 tính từ phải, lớp ngoài đứng yên. Nhiều trang viết là r (chữ thường), nên luôn xem nguồn đang dùng quy ước nào."),
    ("3Rw", "Xoay 3 lớp tính từ phải. Trên 4x4 tương đương L rồi xoay cả khối x (L x)."),
    ("M E S", "Theo WCA, trên 4x4 là cả 2 lớp giữa: M cùng chiều L, E cùng chiều D, S cùng chiều F."),
    ("x y z", "Xoay cả khối theo chiều R, U, F."),
    ("Rw2 R2", "Rw2 rồi R2: lớp ngoài quay về chỗ cũ, chỉ còn lớp trong xoay 180°, tức là 2R2."),
]
not5 = common + [
    ("Rw", "Xoay 2 lớp bên phải (lớp ngoài + lớp thứ 2). Kiểu SiGN viết là r."),
    ("3Rw", "Xoay 3 lớp bên phải, gồm cả lớp chính giữa. Kiểu SiGN viết là 3r."),
    ("2R", "Chỉ xoay lớp thứ 2 tính từ phải."),
    ("3R", "Chỉ xoay lớp chính giữa, cùng chiều R, tức là M'."),
    ("M E S", "Lớp chính giữa: M cùng chiều L, E cùng chiều D, S cùng chiều F."),
    ("x y z", "Xoay cả khối theo chiều R, U, F."),
]
not3 = [
    ('R L U D F B', 'Xoay mặt Phải, Trái, Trên, Dưới, Trước, Sau 90° theo chiều kim đồng hồ, khi nhìn thẳng vào mặt đó.'),
    ("R'", 'Dấu phẩy: xoay ngược chiều kim đồng hồ.'),
    ('R2', 'Xoay 180° (chiều nào cũng được).'),
    ('r l u d f b', 'Chữ thường trên 3x3: xoay 2 lớp cùng lúc (mặt đó và lớp giữa kề nó). WCA viết là Rw, Lw…'),
    ('M E S', 'Lớp giữa. M xoay cùng chiều L, E cùng chiều D, S cùng chiều F.'),
    ('x y z', 'Xoay cả khối: x theo chiều R, y theo chiều U, z theo chiều F.'),
]
nl = lambda L: ''.join(f'<li><code>{E(a)}</code><span>{E(b)}</span></li>' for a, b in L)

c4 = DB['c4']; c5 = DB['c5']
rep = {
    '{{HERO}}': hero, '{{STAGES}}': b3.stage_html, '{{STEPS4}}': steps4, '{{STEPS5}}': steps5,
    '{{NOT3}}': nl(not3), '{{NOT4}}': nl(not4), '{{NOT5}}': nl(not5),
    '{{F2L}}': cards(D3['f2l']), '{{OLL}}': cards(D3['oll']), '{{PLL}}': cards(D3['pll']),
    '{{C4CEN}}': cards(split(c4, {'Nhóm thao tác cơ bản', 'Hai tâm cuối (U và F)'}), 'c4-'),
    '{{C4EDG}}': cards([x for x in c4 if x['id'].startswith('4x4 Cạnh')], 'c4-'),
    '{{C4PAR}}': cards(split(c4, {'Parity 4x4'}), 'c4-'),
    '{{C5CEN}}': cards(split(c5, {'Nhóm thao tác cơ bản', 'Hai tâm cuối (U và F)'}), 'c5-'),
    '{{C5EDG}}': cards(split(c5, {'L2E không parity', 'L2E có parity'}), 'c5-'),
    '{{C5PAR}}': cards(split(c5, {'Parity 5x5'}), 'c5-'),
}
counts = {'N4C': len(split(c4, {'Nhóm thao tác cơ bản', 'Hai tâm cuối (U và F)'})), 'N5C': len(split(c5, {'Nhóm thao tác cơ bản', 'Hai tâm cuối (U và F)'}))}
page = open('page2.html').read()
for k, v in rep.items():
    page = page.replace(k, v)
for k, v in counts.items():
    page = page.replace('{{' + k + '}}', str(v))
assert '{{' not in page
_n = [0]
def _fix(m):
    _n[0] += 1
    return m.group(0).replace('id="ah"', f'id="ah{_n[0]}"').replace('url(#ah)', f'url(#ah{_n[0]})')
page = re.sub(r'<svg.*?</svg>', _fix, page, flags=re.S)
open('index.html', 'w').write(page)
print(len(page))
