/* 3D move player for NxN cubes (2..5). Loads three.js on first use.
   Player.open({N, alg, setup, title, colors}) : shows a dialog, applies `setup` instantly
   (default: inverse of alg) and lets the viewer play `alg` step by step. */
window.Player = (() => {
  const SRC = window.THREE_SRC || 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js';
  const STD = {U: '#ffd43b', D: '#f8f9fa', F: '#2fb344', B: '#1c7ed6', R: '#fd7e14', L: '#e03131'};
  const AX = {U: [0, 1, 0], D: [0, -1, 0], R: [1, 0, 0], L: [-1, 0, 0], F: [0, 0, 1], B: [0, 0, -1]};
  let loading = null;
  function load() {
    if (window.THREE) return Promise.resolve();
    if (!loading) loading = new Promise((ok, bad) => {
      const s = document.createElement('script'); s.src = SRC; s.onload = ok;
      s.onerror = () => { loading = null; bad(new Error('Không tải được thư viện 3D (cần mạng lần đầu).')); };
      document.head.appendChild(s);
    });
    return loading;
  }

  function parse(alg, N) {
    const out = [];
    const re = /(\d*)([URFDLBMESxyzurfdlb])(w?)(2'|2|')?/g;
    let m;
    const clean = alg.replace(/[’`]/g, "'").replace(/[()]/g, ' ');
    while ((m = re.exec(clean))) {
      const [tok, num, L0, w, suf] = m;
      const turns = suf === "'" ? 3 : (suf && suf[0] === '2') ? 2 : 1;
      let face, depths;
      const all = [...Array(N).keys()].map(i => i + 1);
      if ('xyz'.includes(L0)) { face = {x: 'R', y: 'U', z: 'F'}[L0]; depths = all; }
      else if ('MES'.includes(L0)) {
        face = {M: 'L', E: 'D', S: 'F'}[L0];
        depths = N % 2 ? [(N + 1) / 2] : [N / 2, N / 2 + 1];
      } else if ('urfdlb'.includes(L0)) { face = L0.toUpperCase(); depths = [1, 2]; }
      else {
        face = L0;
        const k = num ? +num : (w ? 2 : 1);
        depths = w ? [...Array(k).keys()].map(i => i + 1) : [k];
      }
      out.push({tok, face, depths: new Set(depths), turns});
    }
    return out;
  }
  function invert(alg) {
    const t = alg.replace(/[’`]/g, "'").replace(/[()]/g, ' ').trim().split(/\s+/).filter(Boolean).reverse();
    return t.map(x => x.endsWith("2'") ? x.slice(0, -1) : x.endsWith('2') ? x : x.endsWith("'") ? x.slice(0, -1) : x + "'").join(' ');
  }

  // ---------- scene ----------
  let dlg, canvas, renderer, scene, camera, root, cubies = [], N = 3, moves = [], idx = 0, playing = false, busy = false, speed = 1;
  let palette = STD;
  function build() {
    const T = THREE;
    if (cubies.length) { cubies.forEach(c => root.remove(c)); cubies = []; }
    const h = (N - 1) / 2, body = new T.MeshBasicMaterial({color: 0x161b26});
    const box = new T.BoxGeometry(0.97, 0.97, 0.97), sg = new T.PlaneGeometry(0.84, 0.84);
    const mats = {};
    for (const f in palette) mats[f] = new T.MeshBasicMaterial({color: palette[f], side: T.DoubleSide});
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
      const x = i - h, y = j - h, z = k - h;
      if (Math.max(Math.abs(x), Math.abs(y), Math.abs(z)) < h - 1e-6) continue;
      const g = new T.Group(); g.position.set(x, y, z);
      g.add(new T.Mesh(box, body));
      for (const f in AX) {
        const a = AX[f], c = [x, y, z];
        const on = a.some((v, q) => v !== 0 && Math.abs(c[q] - v * h) < 1e-6);
        if (!on) continue;
        const p = new T.Mesh(sg, mats[f]);
        p.position.set(a[0] * 0.495, a[1] * 0.495, a[2] * 0.495);
        p.lookAt(a[0] * 2, a[1] * 2, a[2] * 2);
        g.add(p);
      }
      root.add(g); cubies.push(g);
    }
    const d = N * 1.95;
    camera.position.set(d, d * 0.95, d * 1.25); camera.lookAt(0, 0, 0);
    root.rotation.set(0, 0, 0);
  }
  function layerOf(mv) {
    const a = AX[mv.face], h = (N - 1) / 2;
    return cubies.filter(c => {
      const p = c.position, cc = Math.round((p.x * a[0] + p.y * a[1] + p.z * a[2]) * 2) / 2;
      const depth = Math.round(h - cc) + 1;
      return mv.depths.has(depth);
    });
  }
  function snap(c) {
    c.position.set(Math.round(c.position.x * 2) / 2, Math.round(c.position.y * 2) / 2, Math.round(c.position.z * 2) / 2);
    const m = new THREE.Matrix4().makeRotationFromQuaternion(c.quaternion), e = m.elements;
    for (let i = 0; i < 16; i++) e[i] = Math.round(e[i]);
    c.quaternion.setFromRotationMatrix(m);
  }
  function turn(mv, ms) {
    const T = THREE, a = AX[mv.face];
    const axis = new T.Vector3(a[0], a[1], a[2]);
    const sel = layerOf(mv), pivot = new T.Group();
    root.add(pivot); sel.forEach(c => pivot.attach(c));
    const target = -Math.PI / 2 * (mv.turns === 3 ? -1 : mv.turns);
    const end = () => { pivot.quaternion.setFromAxisAngle(axis, target); pivot.updateMatrixWorld(true); sel.forEach(c => { root.attach(c); snap(c); }); root.remove(pivot); draw(); };
    if (!ms) { end(); return Promise.resolve(); }
    return new Promise(ok => {
      const t0 = performance.now(), dur = ms * (mv.turns === 2 ? 1.5 : 1);
      const step = now => {
        const k = Math.min(1, (now - t0) / dur), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        pivot.quaternion.setFromAxisAngle(axis, target * e); draw();
        if (k < 1) requestAnimationFrame(step); else { end(); ok(); }
      };
      requestAnimationFrame(step);
    });
  }
  function draw() { if (renderer) renderer.render(scene, camera); }
  function resize() {
    if (!renderer) return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); draw();
  }

  // ---------- dialog ----------
  function ui() {
    if (dlg) return;
    dlg = document.createElement('dialog'); dlg.id = 'player';
    dlg.innerHTML = `<div class="pl-head"><h3 id="pl-title"></h3><button type="button" class="pl-x" aria-label="Đóng">✕</button></div>
      <canvas id="pl-c" aria-label="Mô phỏng 3D, kéo để xoay khối"></canvas>
      <p class="pl-hint">Kéo trên hình để xoay góc nhìn.</p>
      <div class="pl-moves" id="pl-moves"></div>
      <div class="pl-ctl">
        <button type="button" data-a="reset" aria-label="Về đầu">⏮</button>
        <button type="button" data-a="back" aria-label="Lùi một nước">◀</button>
        <button type="button" data-a="play" class="pl-play" aria-label="Chạy">▶ Chạy</button>
        <button type="button" data-a="next" aria-label="Tới một nước">▶︎|</button>
        <label>Tốc độ <select id="pl-speed"><option value="1.6">Chậm</option><option value="1" selected>Vừa</option><option value=".55">Nhanh</option></select></label>
      </div>`;
    document.body.appendChild(dlg);
    canvas = dlg.querySelector('#pl-c');
    dlg.querySelector('.pl-x').onclick = () => { playing = false; dlg.close(); };
    dlg.addEventListener('close', () => { playing = false; });
    dlg.querySelector('#pl-speed').onchange = e => { speed = +e.target.value; };
    dlg.querySelector('.pl-ctl').addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      ({reset, back, next: () => stepTo(idx + 1), play: togglePlay})[b.dataset.a]();
    });
    dlg.querySelector('#pl-moves').addEventListener('click', e => {
      const b = e.target.closest('button[data-i]'); if (b) stepTo(+b.dataset.i + 1);
    });
    let drag = null;
    canvas.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', e => {
      if (!drag || !root) return;
      root.rotation.y += (e.clientX - drag[0]) * 0.01; root.rotation.x += (e.clientY - drag[1]) * 0.01;
      root.rotation.x = Math.max(-1.2, Math.min(1.2, root.rotation.x)); drag = [e.clientX, e.clientY]; draw();
    });
    canvas.addEventListener('pointerup', () => { drag = null; });
    new ResizeObserver(resize).observe(canvas);
  }
  function chips() {
    dlg.querySelector('#pl-moves').innerHTML = moves.map((m, i) =>
      `<button type="button" data-i="${i}" class="${i < idx ? 'done' : ''} ${i === idx ? 'cur' : ''}">${m.tok.replace(/[&<>]/g, '')}</button>`).join('');
    const pb = dlg.querySelector('.pl-play'); pb.textContent = playing ? '⏸ Dừng' : '▶ Chạy';
  }
  async function stepTo(n) {
    if (busy) return; n = Math.max(0, Math.min(moves.length, n)); busy = true;
    while (idx < n) { await turn(moves[idx], 320 * speed); idx++; chips(); }
    while (idx > n) { idx--; const m = moves[idx]; await turn({...m, turns: m.turns === 2 ? 2 : 4 - m.turns}, 320 * speed); chips(); }
    busy = false; chips();
  }
  function back() { stepTo(idx - 1); }
  async function reset() { playing = false; if (busy) return; busy = true; for (let i = idx - 1; i >= 0; i--) { const m = moves[i]; await turn({...m, turns: m.turns === 2 ? 2 : 4 - m.turns}, 0); } idx = 0; busy = false; chips(); }
  async function togglePlay() {
    if (playing) { playing = false; chips(); return; }
    if (idx >= moves.length) await reset();
    playing = true; chips();
    while (playing && idx < moves.length) { await stepTo(idx + 1); if (playing) await new Promise(r => setTimeout(r, 140 * speed)); }
    playing = false; chips();
  }

  async function open(o) {
    ui();
    dlg.querySelector('#pl-title').textContent = o.title || 'Mô phỏng';
    dlg.querySelector('#pl-moves').innerHTML = '<span class="pl-wait">Đang tải mô phỏng 3D…</span>';
    if (!dlg.open) dlg.showModal();
    try { await load(); } catch (e) { dlg.querySelector('#pl-moves').textContent = e.message; return; }
    const T = THREE;
    if (!renderer) {
      renderer = new T.WebGLRenderer({canvas, antialias: true, alpha: true});
      renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
      scene = new T.Scene(); camera = new T.PerspectiveCamera(32, 1, 0.1, 100); root = new T.Group(); scene.add(root);
    }
    N = o.N || 3; palette = o.colors || STD; playing = false; busy = false; idx = 0;
    build(); resize();
    const setup = o.setup != null ? o.setup : invert(o.alg);
    for (const m of parse(setup, N)) await turn(m, 0);
    moves = parse(o.alg, N); chips(); draw();
  }
  // test helper: colour seen at each sticker slot, keyed "x,y,z|nx,ny,nz" in simulator coordinates (step 2)
  function facelets() {
    const out = {}, T = THREE, h = (N - 1) / 2;
    root.updateMatrixWorld(true);
    cubies.forEach(c => c.children.forEach(m => {
      if (!m.geometry || m.geometry.type !== 'PlaneGeometry') return;
      const p = new T.Vector3(); m.getWorldPosition(p);
      const q = new T.Vector3(); c.getWorldPosition(q);
      const n = p.clone().sub(q).normalize();
      const r = v => Math.round(v);
      const key = [r(q.x * 2), r(q.y * 2), r(q.z * 2)].join(',') + '|' + [r(n.x), r(n.y), r(n.z)].join(',');
      const col = '#' + m.material.color.getHexString();
      out[key] = Object.keys(palette).find(f => palette[f].toLowerCase() === col) || col;
    }));
    return out;
  }
  return {open, parse, invert, STD, facelets, _root: () => root};
})();

document.addEventListener('click', e => {
  const b = e.target.closest('.sim'); if (!b) return;
  Player.open({N: +b.dataset.n, alg: b.dataset.a, title: b.dataset.t});
});
