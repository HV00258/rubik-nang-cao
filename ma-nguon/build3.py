"""Build index.html with tabs 2x2, 3x3, 4x4, 5x5, Pyraminx, Scan. Reuses build2 helpers and templates."""
import json, html, re
import importlib.util
from simn import Cube
from rendern import iso_svg as iso_n, top_svg as top_n
import notation as NT
import pyra as P
import pyra_draw as PD

# run build2 to get its replacement dict and the rendered page (it writes index.html; we post-process that)
spec = importlib.util.spec_from_file_location('b2', 'build2.py'); b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
E = html.escape
page = open('index.html').read()


def cards(items, prefix, n=None):
    """like build2.cards, plus a 3D 'Mô phỏng' button when n is given ('pyra' for Pyraminx)"""
    h = b2.cards(items, prefix)
    if n is None:
        return h
    def add(m):
        art = m.group(0)
        alg = re.search(r'data-a="([^"]*)"', art).group(1)
        title = re.search(r'<h4>(.*?)</h4>', art).group(1)
        extra = ' data-type="pyra"' if n == 'pyra' else ''
        btn = f'<button class="sim" type="button" data-n="{3 if n == "pyra" else n}"{extra} data-a="{alg}" data-t="{title}">Mô phỏng</button>'
        return art.replace('</div></article>', btn + '</div></article>')
    return re.sub(r'<article class="card".*?</article>', add, h, flags=re.S)


# --- add sim buttons to existing 3x3/4x4/5x5 cards: rebuild those sections from data ---
D3 = json.load(open('data.json')); DB = json.load(open('data_big.json'))
for it in D3['f2l'] + D3['oll'] + D3['pll']:
    cid = it['id'].replace(' ', '-').lower()
    m = re.search(r'<article class="card" id="c-' + re.escape(cid) + r'".*?</article>', page, flags=re.S)
    assert m, cid
    art = m.group(0)
    btn = f'<button class="sim" type="button" data-n="3" data-a="{E(it["alg"])}" data-t="{E(it["id"])}">Mô phỏng</button>'
    page = page.replace(art, art.replace('</div></article>', btn + '</div></article>'))
c4 = DB['c4']; c5 = DB['c5']
grpC = {'Nhóm thao tác cơ bản', 'Hai tâm cuối (U và F)'}
for items, pre, n in ((b2.split(c4, grpC), 'c4-', 4), ([x for x in c4 if x['id'].startswith('4x4 Cạnh')], 'c4-', 4), (b2.split(c4, {'Parity 4x4'}), 'c4-', 4),
                      (b2.split(c5, grpC), 'c5-', 5), (b2.split(c5, {'L2E không parity', 'L2E có parity'}), 'c5-', 5), (b2.split(c5, {'Parity 5x5'}), 'c5-', 5)):
    # build2 renumbered marker ids after rendering, so match card by card instead
    for it in items:
        cid = pre + b2.slug(it['id'])
        m = re.search(r'<article class="card" id="c-' + re.escape(cid) + r'".*?</article>', page, flags=re.S)
        assert m, cid
        art = m.group(0)
        btn = f'<button class="sim" type="button" data-n="{n}" data-a="{E(it["alg"])}" data-t="{E(it["id"])}">Mô phỏng</button>'
        page = page.replace(art, art.replace('</div></article>', btn + '</div></article>'))


# --- notation diagram grids ---
def mvgrid(N, items):
    return ''.join(f'<li>{NT.move_svg(N, t, 130)}<b>{E(t)}</b><span>{E(d)}</span></li>' for t, d in items)
MV_TG = [('U', 'Hai lớp quanh đỉnh trên, theo chiều kim đồng hồ khi nhìn từ trên xuống'), ("U'", 'Ngược chiều U'),
         ('L', 'Hai lớp quanh đỉnh trái'), ('R', 'Hai lớp quanh đỉnh phải'), ('B', 'Hai lớp quanh đỉnh sau'),
         ("R'", 'Ngược chiều R'), ('u', 'Chỉ chóp nhỏ ở đỉnh trên'), ('r', 'Chỉ chóp nhỏ ở đỉnh phải')]
mvtg = ''.join(f'<li>{PD.note_svg(t, 130)}<b>{E(t)}</b><span>{E(d)}</span></li>' for t, d in MV_TG)
page = page.replace('<ul class="not">', '<ul class="mv">{{MVX}}</ul><ul class="not">', 3)
for N in (3, 4, 5):
    page = page.replace('{{MVX}}', mvgrid(N, NT.SETS[N]), 1)

# --- 2x2 and pyraminx panels ---
T2 = json.load(open('data_two.json'))
C2 = Cube(2)
steps2 = ''.join(f'<li><div class="st">{svg}</div><b>{a}</b><span>{b}</span></li>' for a, b, svg in (
    ('Mặt đầu tiên', 'Làm một mặt cùng màu theo trực giác (chưa cần đúng tầng).', iso_n(C2, C2.solved, 'centers', 170).replace('#c9ccd1', '#c9ccd1')),
    ('OLL', 'Lật mặt đối diện thành một màu: 7 ca.', T2['oll'][5]['svg']),
    ('PBL', 'Đổi chỗ góc ở cả hai tầng: 6 ca.', iso_n(C2, C2.solved, 'full', 170)),
    ('CLL (nâng cao)', 'Thay OLL + PBL bằng một bước: 42 ca.', T2['cll'][0]['svg'])))
# first-face picture: colour only D-face (show from below is hidden) -> use yellow top only
s_face = C2.solved
first = iso_n(C2, s_face, 'oll', 170)
steps2 = steps2.replace(iso_n(C2, C2.solved, 'centers', 170), first, 1)
panel2 = open('panels_new.html').read()
panel2 = (panel2.replace('{{STEPS2}}', steps2).replace('{{MV2}}', mvgrid(2, NT.SETS[2]))
          .replace('{{TWOOLL}}', cards(T2['oll'], 'c2-', 2)).replace('{{TWOPBL}}', cards(T2['pbl'], 'c2-', 2)).replace('{{TWOCLL}}', cards(T2['cll'], 'c2-', 2)))
ll = json.load(open('pyra_ll.json'))
NAMES_TG = {'none|2': ('Lật hai cạnh', 'Hai cạnh đúng chỗ nhưng bị lật.'), 'u|0': ('Ba cạnh xoay vòng (1)', 'Ba cạnh đổi chỗ vòng tròn, không lật.'),
            'u2|0': ('Ba cạnh xoay vòng (2)', 'Như ca (1) nhưng theo chiều ngược lại.'), 'u|2': ('Xoay vòng và lật (1)', 'Ba cạnh đổi chỗ, hai cạnh bị lật.'),
            'u2|2': ('Xoay vòng và lật (2)', 'Như ca (1) nhưng theo chiều ngược lại.')}
tg = []
for k in ('none|2', 'u|0', 'u2|0', 'u|2', 'u2|2'):
    nm, note = NAMES_TG[k]
    tg.append(dict(id=f'Tam giác: {nm}', grp='Tầng cuối', alg=ll[k], note=note, svg=PD.case_svg(ll[k], 140)))
stepstg = ''.join(f'<li><div class="st">{svg}</div><b>{a}</b><span>{b}</span></li>' for a, b, svg in (
    ('Chóp', 'Xoay 4 chóp nhỏ (u, l, r, b) cho khớp màu tâm bên dưới.', P.top_svg(P.SOLVED, 150, gray_fn=lambda i: i not in PD.TIP)),
    ('Tâm', 'Ghép 3 tâm quanh đỉnh dưới cho cùng màu mặt đáy.', P.top_svg(P.SOLVED, 150, gray_fn=lambda i: P.layer_of(i, 'U') < 2)),
    ('Tầng đầu', 'Đưa 3 cạnh đáy vào chỗ: cả tầng đáy xong.', P.top_svg(P.SOLVED, 150, gray_fn=lambda i: P.layer_of(i, 'U') < 2 and i not in PD.TIP)),
    ('Tầng cuối', '5 ca tầng cuối, hoặc 95 ca L4E cho cách giải nhanh.', P.top_svg(P.SOLVED, 150))))
panel6 = open('panels_new2.html').read()
L4E = json.load(open('data_l4e.json'))
for c in L4E:
    if c['id'] == 'L4E 27': c['note'] += ' Công thức R L R\' L\' trong bảng của bạn giải cùng ca này khi cầm khối xoay sang hướng khác.'
    if c['id'] == 'L4E 28': c['note'] += ' Trùng với công thức L R\' L\' R trong bảng của bạn.'
panel6 = (panel6.replace('{{STEPSTG}}', stepstg).replace('{{MVTG}}', mvtg).replace('{{TGLL}}', cards(tg, 'tg-', 'pyra')).replace('{{TGL4E}}', cards(L4E, 'tg-', 'pyra')))

page = page.replace('<main>\n<div class="panel" id="p3">', open('extra.html').read() + '<main>\n' + panel2 + '<div class="panel" id="p3">')
page = page.replace('</main>', panel6 + '</main>')

# --- hero picks (6) and nav ---
C3, C4, C5 = Cube(3), Cube(4), Cube(5)
scan_icon = ('<svg viewBox="0 0 170 170" width="170" height="170" aria-hidden="true"><rect x="22" y="40" width="126" height="100" rx="16" fill="#2a3346" stroke="#ffd43b" stroke-width="4"/>'
             '<rect x="62" y="26" width="46" height="20" rx="6" fill="#2a3346" stroke="#ffd43b" stroke-width="4"/>'
             + ''.join(f'<rect x="{55+c*21}" y="{57+r*21}" width="18" height="18" rx="3" fill="{col}" stroke="#141a26" stroke-width="1.5"/>'
                       for r, row in enumerate([['#ffd43b', '#2fb344', '#e03131'], ['#1c7ed6', '#f8f9fa', '#fd7e14'], ['#2fb344', '#ffd43b', '#1c7ed6']]) for c, col in enumerate(row))
             + '</svg>')
picks = [('2', '#ky-hieu-2', iso_n(C2, C2.solved, 'full', 170), '2x2', 'Ortega · CLL 42 ca'),
         ('3', '#ky-hieu', iso_n(C3, C3.solved, 'full', 170), '3x3', '41 F2L · 57 OLL · 21 PLL'),
         ('4', '#ky-hieu-4', iso_n(C4, C4.solved, 'full', 170), '4x4', 'Tâm · ghép cạnh · parity'),
         ('5', '#ky-hieu-5', iso_n(C5, C5.solved, 'full', 170), '5x5', 'Tâm · L2E · parity cạnh'),
         ('6', '#ky-hieu-tg', P.top_svg(P.SOLVED, 170), 'Tam giác', 'Pyraminx · L4E 95 ca'),
         ('7', '#giai-tu-anh', scan_icon, 'Giải từ ảnh', 'Chụp 6 mặt · mô phỏng')]
hero = ''.join(f'<a class="pick" href="{h}" data-p="p{p}"><span class="pc">{svg}</span><b>{t}</b><span>{d}</span></a>' for p, h, svg, t, d in picks)
page = re.sub(r'<nav class="picks" aria-label="Chọn loại rubik">.*?</nav>', lambda m: f'<nav class="picks" aria-label="Chọn loại rubik">{hero}</nav>', page, count=1, flags=re.S)
page = page.replace('.picks{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:28px}',
                    '.picks{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;margin-top:28px}\n@media(max-width:1000px){.picks{grid-template-columns:repeat(3,minmax(0,1fr))}}')
page = page.replace('<h1>Công thức Rubik nâng cao: 3x3, 4x4 và 5x5</h1>', '<h1>Công thức Rubik nâng cao: 2x2 đến 5x5 và tam giác</h1>')
page = page.replace('<title>Công thức Rubik 3x3, 4x4, 5x5 nâng cao</title>', '<title>Công thức Rubik nâng cao</title>')
page = page.replace('Mỗi trường hợp có một sơ đồ, dựng bằng cách chạy ngược công thức trên khối rubik mô phỏng đúng kích thước, nên hình và công thức luôn khớp nhau. Chọn loại rubik:',
                    'Mỗi trường hợp có một sơ đồ dựng từ mô phỏng nên hình và công thức luôn khớp nhau, kèm mô phỏng 3D từng nước xoay. Có thêm phần chụp khối thật để tìm lời giải. Chọn loại rubik:')
nav_new = ('<div class="sub" data-for="p2"><b>2x2</b><a href="#ky-hieu-2">Ký hiệu</a><a href="#oll-2">OLL <small id="n-oll-2"></small></a><a href="#pbl-2">PBL <small id="n-pbl-2"></small></a><a href="#cll-2">CLL <small id="n-cll-2"></small></a></div>\n')
nav_new2 = ('<div class="sub" data-for="p6"><b>Tam giác</b><a href="#ky-hieu-tg">Ký hiệu</a><a href="#tang-cuoi-tg">Tầng cuối <small id="n-tang-cuoi-tg"></small></a><a href="#l4e-tg">L4E <small id="n-l4e-tg"></small></a></div>\n'
            '<div class="sub" data-for="p7"><b>Giải từ ảnh</b><a href="#giai-tu-anh">Chụp và giải</a></div>\n')
page = page.replace('<div class="sub" data-for="p3">', nav_new + '<div class="sub" data-for="p3">', 1)
page = page.replace('<div class="tools">', nav_new2 + '<div class="tools">', 1)
page = page.replace("const TAB={'3x3':'p3','4x4':'p4','5x5':'p5'};", "const TAB={'2x2':'p2','3x3':'p3','4x4':'p4','5x5':'p5','tam-giac':'p6','giai':'p7'};")
page = page.replace("'Rubik':{p3:'3x3',p4:'4x4',p5:'5x5'}[c.closest('.panel').id]", "'Rubik':{p2:'2x2',p3:'3x3',p4:'4x4',p5:'5x5',p6:'Tam giác'}[c.closest('.panel').id]")
page = page.replace('placeholder="Tìm: T-perm, OLL 45, L2E…"', 'placeholder="Tìm: T-perm, OLL 45, CLL Sune…"')
page = page.replace('<meta name="claude:search" content="', '<meta name="claude:search" content="Bảng tra công thức Rubik nâng cao cho 2x2, 3x3, 4x4, 5x5 và Pyraminx (rubik tam giác), có hình minh họa ký hiệu, mô phỏng 3D từng nước xoay và công cụ chụp 6 mặt khối thật để tìm lời giải. ', 1)
# --- step tiles become links to their section ---
STEP_LINKS = {'p3': ['cross-tip', 'f2l', 'oll', 'pll'], 'p2': ['oll-2', 'oll-2', 'pbl-2', 'cll-2'], 'p4': ['tam-4', 'canh-4', 'ky-hieu', 'parity-4'],
              'p5': ['tam-5', 'canh-5', 'ky-hieu', 'parity-5'], 'p6': ['tg-tang-dau', 'tg-tang-dau', 'tg-tang-dau', 'tang-cuoi-tg']}
for pid, links in STEP_LINKS.items():
    start = page.index(f'<div class="panel" id="{pid}">')
    a = page.index('<ol class="stages', start); z = page.index('</ol>', a)
    block = page[a:z]
    items = re.findall(r'<li>(.*?)</li>', block, flags=re.S)
    assert len(items) == 4, (pid, len(items))
    nb = block
    for it, href in zip(items, links):
        nb = nb.replace(f'<li>{it}</li>', f'<li><a class="stg" href="#{href}">{it}</a></li>', 1)
    page = page[:a] + nb + page[z:]
page = page.replace('<p><b>Cầm khối thế nào</b>Mặt vàng lên trên, mặt xanh lá hướng về phía bạn, cam bên phải, đỏ bên trái, trắng ở đáy.</p>',
  '<p><b>Cầm khối thế nào</b>Mặt vàng lên trên, mặt xanh lá hướng về phía bạn, cam bên phải, đỏ bên trái, trắng ở đáy.</p>'
  '<p id="cross-tip"><b>Dấu cộng (Cross)</b>Ghép 4 cạnh trắng quanh tâm trắng sao cho màu thứ hai của mỗi cạnh khớp tâm bên cạnh. Làm theo trực giác, tập làm ngay khi trắng ở đáy và cố gắng trong 8 nước. Sau đó chuyển sang F2L.</p>', 1)
page = page.replace('<p><b>Tầng đầu</b>Làm theo trực giác:', '<p id="tg-tang-dau"><b>Tầng đầu</b>Làm theo trực giác:', 1)
page = page.replace('</main>', '</main>\n<button type="button" id="totop" aria-label="Lên đầu trang">↑</button>', 1)
# default panel when no hash stays 3x3
js = open('player.js').read() + '\n' + open('detect.js').read() + '\n' + open('solver.js').read() + '\n' + open('totop.js').read()
page = page.replace('</body>', '<script>\n' + js + '\n</script>\n</body>', 1)
assert '{{' not in page
# unique marker ids again (new svgs added)
n = [0]
def fix(m):
    n[0] += 1
    s = m.group(0)
    for a in set(re.findall(r'id="((?:ah|na|pa)\d*)"', s)):
        s = s.replace(f'id="{a}"', f'id="{a}x{n[0]}"').replace(f'url(#{a})', f'url(#{a}x{n[0]})')
    return s
page = re.sub(r'<svg.*?</svg>', fix, page, flags=re.S)
open('index.html', 'w').write(page)
print('size', len(page), 'cards', page.count('<article class="card"'), 'sim buttons', page.count('class="sim"'))
