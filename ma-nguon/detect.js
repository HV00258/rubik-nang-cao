/* Find the 3x3 face of a Rubik's cube in an image: stickers are bright or saturated blobs separated by dark gaps.
   FaceDetect.detect(ctx, W, H) -> {cx, cy, side, cells: [[r,g,b] x9] | null, n} in canvas pixels, or null. */
window.FaceDetect = (() => {
  const SW = 180; // analysis width
  const work = document.createElement('canvas');
  const wctx = work.getContext('2d', {willReadFrequently: true});

  function detect(src, W, H) {
    const sw = SW, sh = Math.max(1, Math.round(H * SW / W)), k = W / sw;
    work.width = sw; work.height = sh;
    wctx.drawImage(src.canvas || src, 0, 0, W, H, 0, 0, sw, sh);
    const d = wctx.getImageData(0, 0, sw, sh).data, N = sw * sh;
    // sticker mask
    const m = new Uint8Array(N);
    for (let i = 0, p = 0; i < N; i++, p += 4) {
      const r = d[p], g = d[p + 1], b = d[p + 2], mx = Math.max(r, g, b), mn = Math.min(r, g, b);
      const v = mx / 255, s = mx ? (mx - mn) / mx : 0;
      m[i] = (s > 0.38 && v > 0.28) || (v > 0.6 && s < 0.24) ? 1 : 0;
    }
    // light erosion to split stickers that touch through glare
    const e = new Uint8Array(N);
    for (let y = 1; y < sh - 1; y++) for (let x = 1; x < sw - 1; x++) {
      const i = y * sw + x;
      e[i] = m[i] && m[i - 1] && m[i + 1] && m[i - sw] && m[i + sw] ? 1 : 0;
    }
    // connected components
    const lab = new Int32Array(N), comps = [], stack = new Int32Array(N);
    for (let i = 0; i < N; i++) {
      if (!e[i] || lab[i]) continue;
      const id = comps.length + 1; let top = 0, area = 0, sx = 0, sy = 0, x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
      stack[top++] = i; lab[i] = id;
      while (top) {
        const j = stack[--top], x = j % sw, y = (j / sw) | 0;
        area++; sx += x; sy += y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        const nb = [j - 1, j + 1, j - sw, j + sw];
        for (const q of nb) if (q >= 0 && q < N && e[q] && !lab[q] && Math.abs((q % sw) - x) <= 1) { lab[q] = id; stack[top++] = q; }
      }
      const w = x1 - x0 + 1, h = y1 - y0 + 1;
      comps.push({id, area, cx: sx / area, cy: sy / area, w, h, x0, y0, x1, y1});
    }
    const cand = comps.filter(c => c.area >= N * 0.0012 && c.area <= N * 0.07 && c.w / c.h > 0.5 && c.w / c.h < 2 && c.area / (c.w * c.h) > 0.5);
    if (cand.length < 5) return null;
    // grow clusters of similar-size blobs on a grid
    let best = null;
    const order = cand.slice().sort((a, b) => Math.hypot(a.cx - sw / 2, a.cy - sh / 2) - Math.hypot(b.cx - sw / 2, b.cy - sh / 2));
    for (const seed of order.slice(0, 12)) {
      const size = Math.sqrt(seed.area);
      const pool = cand.filter(c => c.area > seed.area / 2.6 && c.area < seed.area * 2.6);
      const cl = [seed]; let grew = true;
      while (grew) {
        grew = false;
        for (const c of pool) {
          if (cl.includes(c)) continue;
          if (cl.some(o => Math.hypot(o.cx - c.cx, o.cy - c.cy) < size * 1.75)) { cl.push(c); grew = true; }
        }
      }
      if (cl.length < 5 || cl.length > 16) continue;
      // pitch = median nearest-neighbour distance, angle = median direction of neighbour links (mod 90°)
      const nn = cl.map(a => Math.min(...cl.filter(b => b !== a).map(b => Math.hypot(a.cx - b.cx, a.cy - b.cy))));
      nn.sort((a, b) => a - b); const pitch = nn[nn.length >> 1];
      const angs = [];
      for (const a of cl) for (const b of cl) if (a !== b) {
        const dd = Math.hypot(a.cx - b.cx, a.cy - b.cy);
        if (dd > pitch * 0.75 && dd < pitch * 1.3) { let t = Math.atan2(b.cy - a.cy, b.cx - a.cx); t = ((t % (Math.PI / 2)) + Math.PI / 2) % (Math.PI / 2); if (t > Math.PI / 4) t -= Math.PI / 2; angs.push(t); }
      }
      angs.sort((a, b) => a - b); const ang = angs.length ? angs[angs.length >> 1] : 0;
      const ca = Math.cos(-ang), sa = Math.sin(-ang);
      const rot = c => [c.cx * ca - c.cy * sa, c.cx * sa + c.cy * ca];
      for (const o of cl) {   // try every blob as the centre sticker
        const [ox, oy] = rot(o), grid = {};
        for (const c of cl) {
          const [x, y] = rot(c), fc = (x - ox) / pitch, fr = (y - oy) / pitch, col = Math.round(fc), row = Math.round(fr);
          const res = Math.hypot(fc - col, fr - row);
          if (Math.abs(col) > 1 || Math.abs(row) > 1 || res > 0.38) continue;
          const key = (row + 1) * 3 + (col + 1);
          if (!grid[key] || grid[key].res > res) grid[key] = {c, res};
        }
        const keys = Object.keys(grid).map(Number), n = keys.length;
        if (n < 5) continue;
        const cols = new Set(keys.map(k => k % 3)), rows = new Set(keys.map(k => (k / 3) | 0));
        if (cols.size < 3 || rows.size < 3) continue;
        const score = n * 10 - keys.reduce((s, k) => s + grid[k].res, 0) - Math.hypot(o.cx - sw / 2, o.cy - sh / 2) / sw;
        if (!best || score > best.score) {
          const g = {}; keys.forEach(k => g[k] = grid[k].c);
          best = {score, grid: g, pitch, ang, o, n};
        }
      }
    }
    if (!best) return null;
    const {grid, pitch, ang, o, n} = best;
    // centre of the face = centre sticker position (blob o is at grid centre)
    const cx = o.cx * k, cy = o.cy * k, side = pitch * 3 * k;
    const cellPos = i => { const col = (i % 3) - 1, row = ((i / 3) | 0) - 1; return [o.cx + (col * Math.cos(ang) - row * Math.sin(ang)) * pitch, o.cy + (col * Math.sin(ang) + row * Math.cos(ang)) * pitch]; };
    // sample each cell at full resolution: centre of its blob if found, else grid centre
    const ctx = src.canvas ? src : null;
    let cells = null;
    if (ctx) {
      cells = [];
      for (let i = 0; i < 9; i++) {
        const c = grid[i];
        const gp = cellPos(i), px = (c ? c.cx : gp[0]) * k, py = (c ? c.cy : gp[1]) * k;
        const r = Math.max(2, Math.round((c ? Math.min(c.w, c.h) : pitch * 0.7) * k * 0.22));
        const im = ctx.getImageData(Math.round(px - r), Math.round(py - r), 2 * r, 2 * r).data;
        const ch = [[], [], []];
        for (let q = 0; q < im.length; q += 4) { ch[0].push(im[q]); ch[1].push(im[q + 1]); ch[2].push(im[q + 2]); }
        cells.push(ch.map(a => a.sort((p, q) => p - q)[a.length >> 1]));
      }
    }
    return {cx, cy, side, cells, n, angle: ang};
  }
  return {detect};
})();
