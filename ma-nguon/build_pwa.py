"""Build the installable app (PWA) into pwa/ from index.html.
Bump VERSION for every release: installed apps pick up the new version and offer to reload."""
import re, shutil, os, json, hashlib

VERSION = '1.3.0'
OUT = 'pwa'
FS = '/tmp/fs/package'

os.makedirs(f'{OUT}/fonts', exist_ok=True)
# fonts: latin, latin-ext, vietnamese; weights used by the page
css = []
for w in (400, 500, 700, 800):
    src = open(f'{FS}/{w}.css').read()
    for block in re.findall(r'/\* be-vietnam-pro-([a-z-]+)-\d+-normal \*/\s*(@font-face \{.*?\})', src, re.S):
        sub, rule = block
        if sub not in ('latin', 'latin-ext', 'vietnamese'):
            continue
        fn = f'be-vietnam-pro-{sub}-{w}-normal.woff2'
        shutil.copy(f'{FS}/files/{fn}', f'{OUT}/fonts/{fn}')
        rule = re.sub(r"src: url\(\./files/([^)]+\.woff2)\) format\('woff2'\), url\([^)]+\) format\('woff'\);",
                      r"src: url(fonts/\1) format('woff2');", rule)
        css.append(rule)
open(f'{OUT}/fonts.css', 'w').write('\n'.join(css) + '\n')
for lic in ('LICENSE',):
    if os.path.exists(f'{FS}/{lic}'):
        shutil.copy(f'{FS}/{lic}', f'{OUT}/fonts/OFL-LICENSE.txt')

os.makedirs(f'{OUT}/vendor', exist_ok=True)
shutil.copy('/tmp/cj/b/package/build/three.min.js', f'{OUT}/vendor/three.min.js')
shutil.copy('/tmp/cj/a/package/lib/cube.js', f'{OUT}/vendor/cube.js')
shutil.copy('/tmp/cj/a/package/lib/solve.js', f'{OUT}/vendor/solve.js')
shutil.copy('/tmp/cj/b/package/LICENSE', f'{OUT}/vendor/LICENSE-three.txt')
shutil.copy('/tmp/cj/a/package/LICENSE', f'{OUT}/vendor/LICENSE-cubejs.txt')
page = open('index.html').read()
head_extra = f'''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#141a26">
<meta name="application-name" content="Rubik nâng cao">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Rubik nâng cao">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="stylesheet" href="fonts.css">
<script>window.THREE_SRC='vendor/three.min.js';window.CUBEJS_SRC=['vendor/cube.js','vendor/solve.js']</script>
<style>
.hero{{padding-top:calc(40px + env(safe-area-inset-top))}}
#upd{{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(16px + env(safe-area-inset-bottom));z-index:20;display:flex;gap:12px;align-items:center;background:#141a26;color:#fff;border:2px solid #ffd43b;border-radius:14px;padding:10px 12px 10px 16px;box-shadow:0 6px 24px rgba(0,0,0,.3);max-width:calc(100% - 24px)}}
#upd button,#chk{{font:700 15px "Be Vietnam Pro",sans-serif;border:0;border-radius:10px;padding:10px 14px;min-height:44px;cursor:pointer;background:#ffd43b;color:#141a26}}
#chk{{background:transparent;color:#ffd43b;border:1px solid #ffd43b;margin-top:12px}}
.ver{{margin-top:10px}}
@media print{{#upd,#chk{{display:none!important}}}}
</style>
'''
# viewport-fit=cover goes with the safe-area padding above
page = page.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
page = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\s*<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>',
              head_extra, page)
assert 'fonts.googleapis' not in page
foot_extra = f'''<p class="ver">Phiên bản {VERSION}</p><button id="chk" type="button">Kiểm tra cập nhật</button>'''
page = page.replace('không làm hỏng phần đã xếp.</div></footer>', 'không làm hỏng phần đã xếp.' + foot_extra + '</div></footer>')
assert foot_extra in page
sw_reg = '''<div id="upd" hidden role="status"><span>Đã có bản cập nhật mới.</span><button id="updgo" type="button">Cập nhật</button></div>
<script>
{
const upd=document.getElementById('upd'),go=document.getElementById('updgo'),chk=document.getElementById('chk');
let reg=null,reloading=false;
function offer(w){if(!w)return;upd.hidden=false;go.onclick=()=>{go.textContent='Đang cập nhật…';w.postMessage('skip')}}
if('serviceWorker' in navigator && location.protocol!=='file:'){
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(!reloading){reloading=true;location.reload()}});
  navigator.serviceWorker.register('sw.js').then(r=>{
    reg=r;
    if(r.waiting&&navigator.serviceWorker.controller)offer(r.waiting);
    r.addEventListener('updatefound',()=>{const w=r.installing;w&&w.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)offer(w)})});
    setInterval(()=>r.update().catch(()=>{}),60*60*1000);
  }).catch(()=>{});
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&reg)reg.update().catch(()=>{})});
}
chk.addEventListener('click',async()=>{
  if(!reg){chk.textContent='Mở ứng dụng từ trang web đã cài để cập nhật';return}
  chk.textContent='Đang kiểm tra…';
  try{await reg.update();chk.textContent=reg.waiting||reg.installing?'Có bản mới, xem thông báo bên dưới':'Bạn đang dùng bản mới nhất'}
  catch(e){chk.textContent='Không kiểm tra được (không có mạng?)'}
  setTimeout(()=>{chk.textContent='Kiểm tra cập nhật'},3500);
});
}
</script>
</body>'''
page = page.replace('</body>', sw_reg, 1)
open(f'{OUT}/index.html', 'w').write(page)

manifest = {
    "name": "Công thức Rubik nâng cao",
    "short_name": "Rubik nâng cao",
    "description": "Công thức Rubik 2x2, 3x3, 4x4, 5x5 và tam giác có sơ đồ, mô phỏng 3D, và giải khối 3x3 từ ảnh chụp. Dùng được khi không có mạng.",
    "lang": "vi",
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#141a26",
    "theme_color": "#141a26",
    "categories": ["education", "games"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
    "shortcuts": [
        {"name": "Rubik 2x2", "url": "./#ky-hieu-2"},
        {"name": "Rubik 3x3", "url": "./#ky-hieu"},
        {"name": "Rubik 4x4", "url": "./#ky-hieu-4"},
        {"name": "Rubik 5x5", "url": "./#ky-hieu-5"},
        {"name": "Giải từ ảnh", "url": "./#giai-tu-anh"},
    ],
}
json.dump(manifest, open(f'{OUT}/manifest.webmanifest', 'w'), ensure_ascii=False, indent=2)

files = ['./', 'index.html', 'manifest.webmanifest', 'fonts.css'] + \
        [f'fonts/{f}' for f in sorted(os.listdir(f'{OUT}/fonts')) if f.endswith('.woff2')] + \
        [f'icons/{f}' for f in sorted(os.listdir(f'{OUT}/icons')) if f.endswith('.png')] + \
        ['vendor/three.min.js', 'vendor/cube.js', 'vendor/solve.js']
digest = hashlib.sha256(page.encode()).hexdigest()[:10]
sw = f'''// Service worker: makes the app work offline and delivers updates.
// To release an update: change the files, bump VERSION in build_pwa.py, rebuild, upload.
const VERSION = '{VERSION}-{digest}';
const CACHE = 'rubik-' + VERSION;
const FILES = {json.dumps(files, indent=1)};

self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {{cache: 'reload'}})))));
}});
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('rubik-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener('message', e => {{ if (e.data === 'skip') self.skipWaiting(); }});
self.addEventListener('fetch', e => {{
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith(
    caches.match(req, {{ignoreSearch: true}}).then(hit => hit ||
      fetch(req).catch(() => req.mode === 'navigate' ? caches.match('index.html') : Response.error()))
  );
}});
'''
open(f'{OUT}/sw.js', 'w').write(sw)
for f in os.listdir(f'{OUT}/icons'):
    if f.endswith('.svg'):
        os.remove(f'{OUT}/icons/{f}')
print('built', VERSION, digest, len(files), 'files cached')
