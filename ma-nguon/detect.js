/* Find the 3x3 face of a Rubik's cube in an image. Works for stickered and stickerless cubes:
   searches for the square whose outline and two inner grid lines have strong edges while the inside of each of the
   9 cells is flat (low colour variance, few edges). Coarse axis-aligned search with integral images, then a fine
   search over tilt (±15°), size and position.
   FaceDetect.detect(ctx, W, H) -> {cx, cy, side, angle, cells:[[r,g,b] x9], n:9, q} in canvas pixels, or null. */
window.FaceDetect = (() => {
  const SW = 128;
  const work = document.createElement('canvas');
  const wctx = work.getContext('2d', {willReadFrequently: true});

  function detect(src, W, H) {
    const sw = SW, sh = Math.max(8, Math.round(H * SW / W)), k = W / sw, N = sw * sh;
    work.width = sw; work.height = sh;
    wctx.drawImage(src.canvas || src, 0, 0, W, H, 0, 0, sw, sh);
    const d = wctx.getImageData(0, 0, sw, sh).data;
    const ch = [new Float32Array(N), new Float32Array(N), new Float32Array(N)];
    for (let i = 0, p = 0; i < N; i++, p += 4) { ch[0][i] = d[p]; ch[1][i] = d[p + 1]; ch[2][i] = d[p + 2]; }
    // colour Sobel magnitude, dilated 3x3, normalised by its 95th percentile
    const g = new Float32Array(N);
    for (let c = 0; c < 3; c++) {
      const x = ch[c];
      for (let yy = 1; yy < sh - 1; yy++) for (let xx = 1; xx < sw - 1; xx++) {
        const i = yy * sw + xx;
        const gx = (x[i - sw + 1] + 2 * x[i + 1] + x[i + sw + 1]) - (x[i - sw - 1] + 2 * x[i - 1] + x[i + sw - 1]);
        const gy = (x[i + sw - 1] + 2 * x[i + sw] + x[i + sw + 1]) - (x[i - sw - 1] + 2 * x[i - sw] + x[i - sw + 1]);
        g[i] += Math.hypot(gx, gy);
      }
    }
    const sorted = Float32Array.from(g).sort(); const p95 = sorted[Math.floor(N * 0.95)] + 1e-6;
    const G = new Float32Array(N);
    for (let yy = 0; yy < sh; yy++) for (let xx = 0; xx < sw; xx++) {
      let m = 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const X = xx + dx, Y = yy + dy; if (X < 0 || Y < 0 || X >= sw || Y >= sh) continue;
        const v = g[Y * sw + X]; if (v > m) m = v;
      }
      G[yy * sw + xx] = m / p95;
    }
    // integral images (colour, colour², gradient)
    const W1 = sw + 1;
    const integ = f => { const I = new Float64Array(W1 * (sh + 1)); for (let y = 0; y < sh; y++) { let row = 0; for (let x = 0; x < sw; x++) { row += f(y * sw + x); I[(y + 1) * W1 + x + 1] = I[y * W1 + x + 1] + row; } } return I; };
    const I = ch.map(c => integ(i => c[i])), I2 = ch.map(c => integ(i => c[i] * c[i])), IG = integ(i => G[i]);
    const rect = (A, x0, y0, x1, y1) => A[y1 * W1 + x1] - A[y0 * W1 + x1] - A[y1 * W1 + x0] + A[y0 * W1 + x0];
    const at = (x, y) => { const X = x | 0, Y = y | 0; return (X < 0 || Y < 0 || X >= sw || Y >= sh) ? 0 : G[Y * sw + X]; };
    const TS = []; for (let i = 0; i < 14; i++) TS.push(0.06 + 0.88 * i / 13);

    // ---- coarse search, axis aligned ----
    const m = Math.min(sw, sh); const tops = [];
    for (let s = Math.round(m * 0.32); s <= Math.round(m * 0.97); s += Math.max(2, Math.round(m / 40))) {
      const step = Math.max(1, Math.round(s / 14)), c = s / 3;
      for (let y0 = 0; y0 + s < sh; y0 += step) for (let x0 = 0; x0 + s < sw; x0 += step) {
        let U = 0, Gi = 0;
        for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
          const xa = Math.round(x0 + j * c + .22 * c), xb = Math.round(x0 + j * c + .78 * c), ya = Math.round(y0 + i * c + .22 * c), yb = Math.round(y0 + i * c + .78 * c);
          const n = Math.max(1, (xb - xa) * (yb - ya)); let v = 0;
          for (let q = 0; q < 3; q++) { const S = rect(I[q], xa, ya, xb, yb) / n; v += Math.max(0, rect(I2[q], xa, ya, xb, yb) / n - S * S); }
          U += Math.sqrt(v / 3); Gi += rect(IG, xa, ya, xb, yb) / n;
        }
        U /= 9; Gi /= 9;
        let Eo = 0, Ei = 0;
        for (const t of TS) {
          const a = x0 + t * s, b = y0 + t * s;
          Eo += at(a, y0) + at(a, y0 + s) + at(x0, b) + at(x0 + s, b);
          Ei += at(a, y0 + c) + at(a, y0 + 2 * c) + at(x0 + c, b) + at(x0 + 2 * c, b);
        }
        Eo /= 4 * TS.length; Ei /= 4 * TS.length;
        const sc = Eo + 0.5 * Ei - U / 12 - Gi;
        const cand = {sc, cx: x0 + s / 2, cy: y0 + s / 2, s};
        if (tops.length < 5 || sc > tops[tops.length - 1].sc) {
          const near = tops.findIndex(o => Math.hypot(o.cx - cand.cx, o.cy - cand.cy) < Math.min(o.s, s) / 4 && Math.abs(o.s - s) < 0.15 * s);
          if (near >= 0) { if (tops[near].sc < sc) tops[near] = cand; }
          else tops.push(cand);
          tops.sort((a, b) => b.sc - a.sc); if (tops.length > 5) tops.length = 5;
        }
      }
    }
    if (!tops.length) return null;

    // ---- fine search: tilt, size, position ----
    const US = [0.3, 0.4, 0.5, 0.6, 0.7];
    const inner = []; for (let a = 0; a < 12; a++) for (let b = 0; b < 12; b++) {
      const u = 0.08 + 0.84 * a / 11, v = 0.08 + 0.84 * b / 11;
      if (Math.abs(u * 3 - Math.round(u * 3)) > .22 && Math.abs(v * 3 - Math.round(v * 3)) > .22) inner.push([u, v]);
    }
    const px = (x, y, q) => { const X = Math.min(sw - 1, Math.max(0, x | 0)), Y = Math.min(sh - 1, Math.max(0, y | 0)); return ch[q][Y * sw + X]; };
    const evalAt = (cx, cy, S, ang) => {
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const P = (u, v) => { const X = (u - .5) * S, Y = (v - .5) * S; return [cx + X * ca - Y * sa, cy + X * sa + Y * ca]; };
      let U = 0;
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
        const acc = [0, 0, 0], acc2 = [0, 0, 0]; let n = 0;
        for (const a of US) for (const b of US) {
          const [X, Y] = P((j + a) / 3, (i + b) / 3);
          for (let q = 0; q < 3; q++) { const v = px(X, Y, q); acc[q] += v; acc2[q] += v * v; } n++;
        }
        let v = 0; for (let q = 0; q < 3; q++) { const mu = acc[q] / n; v += Math.max(0, acc2[q] / n - mu * mu); }
        U += Math.sqrt(v / 3);
      }
      U /= 9;
      let Eo = 0, Ei = 0;
      for (const t of TS) {
        let p;
        p = P(t, 0); Eo += at(p[0], p[1]); p = P(t, 1); Eo += at(p[0], p[1]); p = P(0, t); Eo += at(p[0], p[1]); p = P(1, t); Eo += at(p[0], p[1]);
        p = P(t, 1 / 3); Ei += at(p[0], p[1]); p = P(t, 2 / 3); Ei += at(p[0], p[1]); p = P(1 / 3, t); Ei += at(p[0], p[1]); p = P(2 / 3, t); Ei += at(p[0], p[1]);
      }
      Eo /= 4 * TS.length; Ei /= 4 * TS.length;
      let Gi = 0; for (const [u, v] of inner) { const p = P(u, v); Gi += at(p[0], p[1]); } Gi /= inner.length;
      return {sc: Eo + 0.5 * Ei - U / 12 - Gi, cx, cy, S, ang, Eo, Ei, U, Gi};
    };
    let fine = null;
    for (const t of tops) {
      let loc = null;
      for (let deg = -15; deg <= 15; deg += 3) for (const kk of [0.95, 1, 1.05]) for (let dx = -2; dx <= 2; dx += 2) for (let dy = -2; dy <= 2; dy += 2) {
        const r = evalAt(t.cx + dx, t.cy + dy, t.s * kk, deg * Math.PI / 180);
        if (!loc || r.sc > loc.sc) loc = r;
      }
      const base = loc;
      for (let dd = -1.5; dd <= 1.5; dd += 0.75) for (const kk of [0.98, 1, 1.02]) for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
        const r = evalAt(base.cx + dx, base.cy + dy, base.S * kk, base.ang + dd * Math.PI / 180);
        if (r.sc > loc.sc) loc = r;
      }
      if (!fine || loc.sc > fine.sc) fine = loc;
    }
    const f = fine;
    const ok = f.Ei >= 0.65 && f.Eo >= 0.7 && f.U <= 9 && f.Eo >= 2.5 * f.Gi && f.Ei >= 1.8 * f.Gi;
    FaceDetect._last = f;
    if (!ok) return null;
    // the whole face must be inside the image
    const ca = Math.cos(f.ang), sa = Math.sin(f.ang);
    const P = (u, v) => { const X = (u - .5) * f.S, Y = (v - .5) * f.S; return [(f.cx + X * ca - Y * sa) * k, (f.cy + X * sa + Y * ca) * k]; };
    const tol = f.S * k * 0.12;
    for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const [X, Y] = P(u, v); if (X < -tol || Y < -tol || X > W + tol || Y > H + tol) return null; }
    for (let i = 0; i < 9; i++) { const [X, Y] = P(((i % 3) + .5) / 3, (((i / 3) | 0) + .5) / 3); if (X < 0 || Y < 0 || X >= W || Y >= H) return null; }
    // sample each cell at full resolution: median of a 5x5 grid of points in the cell's inner area
    let cells = null;
    if (src.getImageData) {
      const img = src.getImageData(0, 0, W, H).data;
      cells = [];
      for (let i = 0; i < 9; i++) {
        const r = (i / 3) | 0, c = i % 3, R = [], Gc = [], B = [];
        // centre cell: sample a ring near its edge so a logo in the middle does not change the colour
        const pts = [];
        if (i === 4) { for (const a of [0.14, 0.24, 0.5, 0.76, 0.86]) for (const b of [0.14, 0.24, 0.5, 0.76, 0.86]) if (Math.max(Math.abs(a - .5), Math.abs(b - .5)) > 0.22) pts.push([a, b]); }
        else for (const a of US) for (const b of US) pts.push([a, b]);
        for (const [a, b] of pts) for (const e of [-1, 0, 1]) {
          const [X0, Y0] = P((c + a) / 3, (r + b) / 3), X = Math.min(W - 1, Math.max(0, Math.round(X0) + e)), Y = Math.min(H - 1, Math.max(0, Math.round(Y0)));
          const q = (Y * W + X) * 4; R.push(img[q]); Gc.push(img[q + 1]); B.push(img[q + 2]);
        }
        const med = a => a.sort((p, q) => p - q)[a.length >> 1];
        cells.push([med(R), med(Gc), med(B)]);
      }
    }
    return {cx: f.cx * k, cy: f.cy * k, side: f.S * k, angle: f.ang, cells, n: 9, q: f.sc};
  }
  return {detect};
})();
