/* Scan a real 3x3 from 6 photos (or paint it by hand), check it, solve it (Kociemba two-phase via cubejs), play it in 3D. */
(() => {
  const root = document.getElementById('scan');
  if (!root) return;
  const CJ = window.CUBEJS_SRC || ['https://cdn.jsdelivr.net/npm/cubejs@1.3.2/lib/cube.js', 'https://cdn.jsdelivr.net/npm/cubejs@1.3.2/lib/solve.js'];
  const FACES = ['U', 'F', 'R', 'B', 'L', 'D'];             // scan order
  const KORDER = ['U', 'R', 'F', 'D', 'L', 'B'];             // facelet string order
  const HOW = {
    U: 'Mặt trên. Cầm khối với mặt trước hướng về bạn, nghiêng cho mặt trên nhìn thẳng vào máy ảnh. Cạnh giáp mặt trước nằm ở dưới ảnh.',
    F: 'Mặt trước. Mặt trên hướng lên trời.',
    R: 'Mặt phải. Từ tư thế trên, xoay cả khối sang trái một góc vuông để mặt phải hướng về bạn. Mặt trên vẫn hướng lên.',
    B: 'Mặt sau. Xoay tiếp sang trái một góc vuông. Mặt trên vẫn hướng lên.',
    L: 'Mặt trái. Xoay tiếp sang trái một góc vuông. Mặt trên vẫn hướng lên.',
    D: 'Mặt dưới. Quay lại tư thế mặt trước hướng về bạn, nghiêng cho mặt dưới nhìn thẳng vào máy ảnh. Cạnh giáp mặt trước nằm ở trên ảnh.'
  };
  const NAME = {U: 'Trên', F: 'Trước', R: 'Phải', B: 'Sau', L: 'Trái', D: 'Dưới'};
  const STD = {W: '#f8f9fa', Y: '#ffd43b', G: '#2fb344', B: '#1c7ed6', R: '#e03131', O: '#fd7e14'};
  const STDN = {W: 'trắng', Y: 'vàng', G: 'xanh lá', B: 'xanh dương', R: 'đỏ', O: 'cam'};
  // state: per face 9 colour keys (W/Y/G/B/R/O) or null
  const st = {}; FACES.forEach(f => st[f] = Array(9).fill(null));
  const DEF = {U: 'Y', D: 'W', F: 'G', B: 'B', R: 'O', L: 'R'};
  FACES.forEach(f => st[f][4] = DEF[f]);
  let brush = 'W', solution = null;
  const raw = {}; // sampled rgb per face

  // ---------- colour maths ----------
  const lab = ([r, g, b]) => {
    const f = c => { c /= 255; return c > .04045 ? ((c + .055) / 1.055) ** 2.4 : c / 12.92; };
    let R = f(r), G = f(g), B = f(b);
    let x = (R * .4124 + G * .3576 + B * .1805) / .95047, y = R * .2126 + G * .7152 + B * .0722, z = (R * .0193 + G * .1192 + B * .9505) / 1.08883;
    const h = t => t > .008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116;
    x = h(x); y = h(y); z = h(z);
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
  };
  const hex2rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
  const REF = {W: [230, 230, 225], Y: [235, 215, 40], G: [30, 160, 70], B: [25, 90, 200], R: [200, 30, 40], O: [245, 120, 20]};

  function provisional() {
    for (const f of FACES) if (raw[f]) st[f] = raw[f].map(c => { let b = 'W', bd = 1e9; const L = lab(c); for (const k in REF) { const dd = d2(L, lab(REF[k])); if (dd < bd) { bd = dd; b = k; } } return b; });
    drawNet(); check();
  }
  function classify() {
    // assign every sampled sticker to one of the 6 centres, at most 9 per colour
    const faces = FACES.filter(f => raw[f]);
    if (faces.length < 6) { provisional(); return false; }
    const centres = FACES.map(f => lab(raw[f][4]));
    // name centres by nearest standard colour (unique)
    const keys = Object.keys(REF), used = new Set(), cname = {};
    const pairs = [];
    FACES.forEach((f, i) => keys.forEach(k => pairs.push([d2(centres[i], lab(REF[k])), f, k])));
    pairs.sort((a, b) => a[0] - b[0]);
    for (const [, f, k] of pairs) if (!cname[f] && !used.has(k)) { cname[f] = k; used.add(k); }
    const items = [];
    FACES.forEach(f => raw[f].forEach((rgb, i) => { if (i !== 4) items.push({f, i, L: lab(rgb)}); }));
    const cand = [];
    items.forEach((it, n) => FACES.forEach((g, j) => cand.push([d2(it.L, centres[j]), n, g])));
    cand.sort((a, b) => a[0] - b[0]);
    const cap = {}; FACES.forEach(g => cap[g] = 8);
    const done = new Set();
    for (const [, n, g] of cand) {
      if (done.has(n) || cap[g] === 0) continue;
      const it = items[n]; st[it.f][it.i] = cname[g]; cap[g]--; done.add(n);
    }
    FACES.forEach(f => st[f][4] = cname[f]);
    return true;
  }

  // ---------- facelets / validation ----------
  function faceletString() {
    const map = {}; FACES.forEach(f => map[st[f][4]] = f);
    let s = '';
    for (const f of KORDER) for (const c of st[f]) { if (!c || !map[c]) return null; s += map[c]; }
    return s;
  }
  const CF = [[8, 9, 20], [6, 18, 38], [0, 36, 47], [2, 45, 11], [29, 26, 15], [27, 44, 24], [33, 53, 42], [35, 17, 51]];
  const CC = ['URF', 'UFL', 'ULB', 'UBR', 'DFR', 'DLF', 'DBL', 'DRB'];
  const EF = [[5, 10], [7, 19], [3, 37], [1, 46], [32, 16], [28, 25], [30, 43], [34, 52], [23, 12], [21, 41], [50, 39], [48, 14]];
  const EC = ['UR', 'UF', 'UL', 'UB', 'DR', 'DF', 'DL', 'DB', 'FR', 'FL', 'BL', 'BR'];
  function parity(p) { let s = 0; for (let i = 0; i < p.length; i++) for (let j = i + 1; j < p.length; j++) if (p[i] > p[j]) s ^= 1; return s; }
  function validate(s) {
    if (!s) return 'Còn ô chưa có màu.';
    const cnt = {}; for (const ch of s) cnt[ch] = (cnt[ch] || 0) + 1;
    const centres = [4, 13, 22, 31, 40, 49].map(i => s[i]);
    if (new Set(centres).size !== 6) return 'Hai mặt có cùng màu ô giữa. Kiểm tra lại màu ô giữa của các mặt.';
    for (const k of 'URFDLB') if (cnt[k] !== 9) {
      const f = FACES.find(x => x === k);
      return `Màu ${STDN[st[f][4]]} có ${cnt[k] || 0} ô, cần đúng 9 ô.`;
    }
    const cp = [], co = [], ep = [], eo = [];
    for (let i = 0; i < 8; i++) {
      const f = CF[i].map(k => s[k]);
      const o = f.findIndex(c => c === 'U' || c === 'D');
      if (o < 0) return `Góc ${CC[i]} không hợp lệ (không có màu trên/dưới).`;
      const c1 = f[(o + 1) % 3], c2 = f[(o + 2) % 3];
      const j = CC.findIndex(n => n[1] === c1 && n[2] === c2 && (n[0] === f[o]));
      if (j < 0) return `Có một góc mang tổ hợp màu không tồn tại (ở vị trí ${CC[i]}).`;
      cp.push(j); co.push(o);
    }
    for (let i = 0; i < 12; i++) {
      const a = s[EF[i][0]], b = s[EF[i][1]];
      let j = EC.findIndex(n => n[0] === a && n[1] === b), o = 0;
      if (j < 0) { j = EC.findIndex(n => n[0] === b && n[1] === a); o = 1; }
      if (j < 0) return `Có một cạnh mang tổ hợp màu không tồn tại (ở vị trí ${EC[i]}).`;
      ep.push(j); eo.push(o);
    }
    if (new Set(cp).size !== 8) return 'Có hai góc trùng màu: một góc bị nhận sai màu.';
    if (new Set(ep).size !== 12) return 'Có hai cạnh trùng màu: một cạnh bị nhận sai màu.';
    if (co.reduce((a, b) => a + b, 0) % 3) return 'Có một góc bị xoay lệch (khối đã bị tháo lắp hoặc một ô nhận sai màu).';
    if (eo.reduce((a, b) => a + b, 0) % 2) return 'Có một cạnh bị lật (khối đã bị tháo lắp hoặc một ô nhận sai màu).';
    if (parity(cp) !== parity(ep)) return 'Hai mảnh bị tráo chỗ (khối đã bị tháo lắp hoặc nhận sai màu).';
    return null;
  }

  // ---------- rendering ----------
  const netEl = root.querySelector('#net'), msg = root.querySelector('#scan-msg'), solEl = root.querySelector('#scan-sol');
  function drawNet() {
    const pos = {U: [1, 0], L: [0, 1], F: [1, 1], R: [2, 1], B: [3, 1], D: [1, 2]};
    netEl.innerHTML = FACES.map(f => `<div class="nf" style="grid-column:${pos[f][0] + 1};grid-row:${pos[f][1] + 1}" aria-label="Mặt ${NAME[f]}">` +
      st[f].map((c, i) => `<button type="button" class="ns${i === 4 ? ' nc' : ''}" data-f="${f}" data-i="${i}" style="background:${c ? STD[c] : 'transparent'}" aria-label="Mặt ${NAME[f]} ô ${i + 1}: ${c ? STDN[c] : 'chưa có'}"></button>`).join('') +
      `<span class="nl">${NAME[f]}</span></div>`).join('');
  }
  netEl.addEventListener('click', e => {
    const b = e.target.closest('.ns'); if (!b) return;
    const f = b.dataset.f, i = +b.dataset.i;
    if (i === 4) {
      // centres: swap colours with the face that currently has the brush colour
      const other = FACES.find(g => st[g][4] === brush);
      if (other) st[other][4] = st[f][4];
    }
    st[f][i] = brush; solution = null; solEl.hidden = true; drawNet(); check();
  });
  root.querySelector('#pal').innerHTML = Object.keys(STD).map(k => `<button type="button" data-c="${k}" style="background:${STD[k]}" aria-label="Chọn màu ${STDN[k]}" class="${k === brush ? 'on' : ''}"></button>`).join('');
  root.querySelector('#pal').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; brush = b.dataset.c;
    root.querySelectorAll('#pal button').forEach(x => x.classList.toggle('on', x === b));
  });
  function check() {
    const s = faceletString(), err = validate(s);
    msg.textContent = err || 'Khối hợp lệ. Bấm "Tìm lời giải".';
    msg.className = err ? 'bad' : 'ok';
    root.querySelector('#solve').disabled = !!err;
    return !err;
  }

  // ---------- photo capture ----------
  const shots = root.querySelector('#shots');
  shots.innerHTML = FACES.map(f => `<div class="shot" data-f="${f}">
      <div class="shot-h"><b>${NAME[f]}</b><span class="shot-ok" hidden>đã lấy màu</span></div>
      <p class="shot-auto" hidden>Đã tự tìm thấy mặt rubik trong ảnh. Nếu khung lệch, kéo khung hoặc chỉnh cỡ.</p>
      <p>${HOW[f]}</p>
      <label class="btn"><input type="file" accept="image/*" capture="environment" data-f="${f}" hidden> Chụp hoặc chọn ảnh</label>
      <div class="crop" hidden><canvas></canvas><div class="sq" tabindex="0" aria-label="Khung lấy màu, kéo để di chuyển"></div></div>
      <label class="sz" hidden>Cỡ khung <input type="range" min="20" max="100" value="70"></label>
    </div>`).join('');
  shots.addEventListener('change', e => {
    const inp = e.target.closest('input[type=file]'); if (!inp || !inp.files[0]) return;
    const f = inp.dataset.f, box = inp.closest('.shot');
    const img = new Image();
    img.onload = () => setupCrop(box, f, img);
    img.src = URL.createObjectURL(inp.files[0]);
  });
  function setupCrop(box, f, img) {
    const wrap = box.querySelector('.crop'), cv = wrap.querySelector('canvas'), sq = wrap.querySelector('.sq'), sz = box.querySelector('.sz input');
    wrap.hidden = false; box.querySelector('.sz').hidden = false;
    const W = Math.min(img.naturalWidth, 900), H = Math.round(img.naturalHeight * W / img.naturalWidth);
    cv.width = W; cv.height = H; const ctx = cv.getContext('2d', {willReadFrequently: true}); ctx.drawImage(img, 0, 0, W, H);
    let cx = .5, cy = .5, auto = null;
    try {
      const det = window.FaceDetect && FaceDetect.detect(ctx, W, H);
      if (det) {
        cx = det.cx / W; cy = det.cy / H;
        sz.value = Math.max(20, Math.min(100, Math.round(det.side / Math.min(W, H) * 100)));
        auto = det.cells;
        box.querySelector('.shot-auto').hidden = false;
      }
    } catch (e) { auto = null; }
    const place = () => {
      const s = +sz.value / 100, side = Math.min(cv.clientWidth, cv.clientHeight) * s;
      sq.style.width = sq.style.height = side + 'px';
      sq.style.left = (cx * cv.clientWidth - side / 2) + 'px'; sq.style.top = (cy * cv.clientHeight - side / 2) + 'px';
      sample();
    };
    const sample = () => {
      if (auto) { raw[f] = auto; box.querySelector('.shot-ok').hidden = false; if (classify()) { drawNet(); check(); } return; }
      const s = +sz.value / 100, side = Math.min(W, H) * s, x0 = cx * W - side / 2, y0 = cy * H - side / 2, out = [];
      for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
        const px = x0 + side * (c + .5) / 3, py = y0 + side * (r + .5) / 3, k = Math.max(2, Math.round(side / 18));
        const d = ctx.getImageData(Math.round(px - k), Math.round(py - k), 2 * k, 2 * k).data;
        const ch = [[], [], []];
        for (let i = 0; i < d.length; i += 4) { ch[0].push(d[i]); ch[1].push(d[i + 1]); ch[2].push(d[i + 2]); }
        out.push(ch.map(a => a.sort((p, q) => p - q)[a.length >> 1]));
      }
      raw[f] = out; box.querySelector('.shot-ok').hidden = false;
      // show raw preview inside the square
      if (classify()) { drawNet(); check(); }
    };
    sz.oninput = () => { auto = null; box.querySelector('.shot-auto').hidden = true; place(); };
    let drag = false;
    sq.onpointerdown = e => { drag = true; auto = null; box.querySelector('.shot-auto').hidden = true; sq.setPointerCapture(e.pointerId); };
    sq.onpointermove = e => {
      if (!drag) return; const r = cv.getBoundingClientRect();
      cx = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); cy = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)); place();
    };
    sq.onpointerup = () => { drag = false; };
    requestAnimationFrame(place);
  }

  // ---------- live camera ----------
  const cam = root.querySelector('#cam');
  if (cam) {
    const video = cam.querySelector('video'), ov = cam.querySelector('canvas'), octx = ov.getContext('2d');
    const grab = document.createElement('canvas'), gctx = grab.getContext('2d', {willReadFrequently: true});
    const faceEl = cam.querySelector('#cam-face'), howEl = cam.querySelector('#cam-how'), take = cam.querySelector('#cam-take');
    const autoEl = cam.querySelector('#cam-auto'), stat = cam.querySelector('#cam-stat');
    let stream = null, timer = null, cur = 0, last = null, stable = 0, lastSig = '', box = null, miss = 0;
    const showFace = () => {
      const f = FACES[cur]; faceEl.textContent = `Mặt ${cur + 1}/6: ${NAME[f]}`; howEl.textContent = HOW[f];
    };
    async function start() {
      try {
        stream = await navigator.mediaDevices.getUserMedia({video: {facingMode: 'environment', width: {ideal: 1280}, height: {ideal: 720}}, audio: false});
      } catch (e) {
        stat.textContent = 'Không mở được camera ở đây (trình duyệt hoặc trang không cho phép). Hãy dùng ứng dụng đã cài, hoặc nút "Chụp hoặc chọn ảnh" bên dưới.';
        stat.className = 'bad'; return;
      }
      video.srcObject = stream; await video.play().catch(() => {});
      cam.querySelector('.cam-live').hidden = false; cam.querySelector('#cam-start').hidden = true;
      cur = FACES.findIndex(f => !raw[f]); if (cur < 0) cur = 0; showFace();
      const loop = () => { if (!stream) return; try { tick(); } catch (e) {} timer = setTimeout(loop, 90); };
      loop();
    }
    function stop() {
      clearTimeout(timer); timer = null;
      if (stream) stream.getTracks().forEach(t => t.stop()); stream = null;
      cam.querySelector('.cam-live').hidden = true; cam.querySelector('#cam-start').hidden = false;
    }
    function tick() {
      const W = video.videoWidth, H = video.videoHeight; if (!W) return;
      if (grab.width !== W) { grab.width = W; grab.height = H; }
      gctx.drawImage(video, 0, 0, W, H);
      const det = FaceDetect.detect(gctx, W, H);
      ov.width = ov.clientWidth * devicePixelRatio; ov.height = ov.clientHeight * devicePixelRatio;
      octx.clearRect(0, 0, ov.width, ov.height);
      // video is shown with object-fit: cover; map video px -> overlay px
      const sc = Math.max(ov.width / W, ov.height / H), ox = (ov.width - W * sc) / 2, oy = (ov.height - H * sc) / 2;
      if (det && det.cells) {
        miss = 0;
        // smooth the frame so it does not jump
        box = box ? {cx: box.cx * .5 + det.cx * .5, cy: box.cy * .5 + det.cy * .5, side: box.side * .5 + det.side * .5, a: box.a * .5 + (det.angle || 0) * .5} : {cx: det.cx, cy: det.cy, side: det.side, a: det.angle || 0};
        last = det;
        const sig = det.cells.map(c => nearestName(c)).join('');
        stable = sig === lastSig && det.n === 9 ? stable + 1 : 0; lastSig = sig;
      } else { stable = 0; last = null; lastSig = ''; if (++miss > 3) box = null; }
      const dup = last && last.n === 9 && FACES.some(g => raw[g] && g !== FACES[cur] && nearestName(raw[g][4]) === nearestName(last.cells[4]));
      const ready = last && last.n === 9 && !dup;
      take.disabled = !ready;
      if (box) {
        octx.save(); octx.translate(ox + box.cx * sc, oy + box.cy * sc); octx.rotate(box.a); octx.translate(-(ox + box.cx * sc), -(oy + box.cy * sc));
        const x = ox + (box.cx - box.side / 2) * sc, y = oy + (box.cy - box.side / 2) * sc, s3 = box.side * sc;
        octx.lineWidth = 4 * devicePixelRatio; octx.strokeStyle = dup ? '#ff6b6b' : ready ? (stable >= 3 ? '#40c057' : '#ffd43b') : '#ffffffaa';
        octx.strokeRect(x, y, s3, s3);
        octx.lineWidth = 1.5 * devicePixelRatio;
        for (let i = 1; i < 3; i++) { octx.beginPath(); octx.moveTo(x + s3 * i / 3, y); octx.lineTo(x + s3 * i / 3, y + s3); octx.moveTo(x, y + s3 * i / 3); octx.lineTo(x + s3, y + s3 * i / 3); octx.stroke(); }
        if (last && last.cells) last.cells.forEach((c, i) => {
          const px = x + s3 * ((i % 3) + .5) / 3, py = y + s3 * (((i / 3) | 0) + .5) / 3;
          octx.beginPath(); octx.arc(px, py, 9 * devicePixelRatio, 0, 7); octx.fillStyle = `rgb(${c[0]},${c[1]},${c[2]})`; octx.fill();
          octx.lineWidth = 2 * devicePixelRatio; octx.strokeStyle = '#141a26'; octx.stroke();
        });
        octx.restore();
      }
      stat.className = '';
      stat.textContent = dup ? 'Mặt này đã lấy rồi (trùng màu ô giữa). Xoay khối sang mặt ' + NAME[FACES[cur]] + '.' : ready ? (stable >= 3 ? 'Khung đã khớp, giữ yên.' : 'Đã thấy mặt rubik, giữ yên một chút.') : 'Đưa một mặt rubik vào giữa hình, đủ sáng, không chói.';
      if (ready && autoEl.checked && stable >= 6) capture();
    }
    function nearestName(c) {
      let b = '', bd = 1e9; const L = lab(c);
      for (const k in REF) { const dd = d2(L, lab(REF[k])); if (dd < bd) { bd = dd; b = k; } }
      return b;
    }
    function capture() {
      if (!last || last.n !== 9) return;
      const f = FACES[cur]; raw[f] = last.cells;
      const sb = shots.querySelector(`.shot[data-f="${f}"]`); sb.querySelector('.shot-ok').hidden = false;
      if (classify()) { drawNet(); check(); }
      stable = 0; lastSig = '';
      const next = FACES.findIndex((g, i) => i > cur && !raw[g]);
      const any = next >= 0 ? next : FACES.findIndex(g => !raw[g]);
      if (any < 0) { stop(); msg.textContent = 'Đã quét đủ 6 mặt. Kiểm tra màu rồi bấm "Tìm lời giải".'; return; }
      cur = any; showFace();
      stat.textContent = 'Đã lấy mặt ' + NAME[f] + '. Chuyển sang mặt tiếp theo.';
    }
    cam.querySelector('#cam-start').addEventListener('click', start);
    cam.querySelector('#cam-stop').addEventListener('click', stop);
    take.addEventListener('click', capture);
    cam.querySelector('#cam-prev').addEventListener('click', () => { cur = (cur + 5) % 6; showFace(); });
    cam.querySelector('#cam-next').addEventListener('click', () => { cur = (cur + 1) % 6; showFace(); });
    if (!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia)) { cam.querySelector('#cam-start').disabled = true; stat.textContent = 'Trình duyệt này không hỗ trợ camera trực tiếp. Hãy dùng nút "Chụp hoặc chọn ảnh".'; }
  }

  // ---------- solve ----------
  let cjLoading = null;
  function loadCJ() {
    if (window.Cube && Cube.prototype.solve) return Promise.resolve();
    if (!cjLoading) cjLoading = CJ.reduce((p, src) => p.then(() => new Promise((ok, bad) => {
      const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => { cjLoading = null; bad(new Error('Không tải được bộ giải (cần mạng lần đầu).')); }; document.head.appendChild(s);
    })), Promise.resolve());
    return cjLoading;
  }
  let ready = false;
  root.querySelector('#solve').addEventListener('click', async () => {
    if (!check()) return;
    const s = faceletString();
    msg.className = 'ok'; msg.textContent = ready ? 'Đang tìm lời giải…' : 'Đang chuẩn bị bộ giải (lần đầu mất vài giây)…';
    try { await loadCJ(); } catch (e) { msg.className = 'bad'; msg.textContent = e.message; return; }
    await new Promise(r => setTimeout(r, 30));
    if (!ready) { Cube.initSolver(); ready = true; }
    const c = Cube.fromString(s);
    if (c.isSolved()) { msg.textContent = 'Khối đã được giải rồi.'; return; }
    const sol = c.solve();
    const chk = Cube.fromString(s); chk.move(sol);
    if (!chk.isSolved()) { msg.className = 'bad'; msg.textContent = 'Không tìm được lời giải hợp lệ. Kiểm tra lại màu.'; return; }
    solution = sol;
    const n = sol.trim().split(/\s+/).length;
    msg.textContent = `Tìm được lời giải ${n} nước.`;
    solEl.hidden = false;
    solEl.querySelector('code').textContent = sol;
    solEl.querySelector('.cp').dataset.a = sol;
  });
  root.querySelector('#play').addEventListener('click', () => {
    if (!solution) return;
    const colors = {};
    for (const f of FACES) colors[f] = STD[st[f][4]];
    Player.open({N: 3, alg: solution, title: 'Lời giải khối của bạn', colors});
  });
  root.querySelector('#reset').addEventListener('click', () => {
    FACES.forEach(f => { st[f] = Array(9).fill(null); st[f][4] = DEF[f]; delete raw[f]; });
    shots.querySelectorAll('.crop,.sz,.shot-ok').forEach(x => x.hidden = true);
    solution = null; solEl.hidden = true; drawNet(); check();
  });
  root.querySelector('#demo').addEventListener('click', () => {
    // a scrambled example so the flow can be tried without a cube
    const ex = 'DUBRUURDULFRLRRUFFURBRFUFBFDDRDDDBBUFBBLLUDLLDBRFBFLLL';
    const back = {}; FACES.forEach(f => back[f] = f);
    const letter = {U: 'Y', R: 'O', F: 'G', D: 'W', L: 'R', B: 'B'};
    let k = 0; for (const f of KORDER) for (let i = 0; i < 9; i++) st[f][i] = letter[ex[k++]];
    solution = null; solEl.hidden = true; drawNet(); check();
  });
  drawNet(); check();
})();
