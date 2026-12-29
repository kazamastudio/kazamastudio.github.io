/* Kazama Kit: QR codes and PDFs, written for the browser. No libraries, nothing uploaded.
   QR follows the QR Code Model 2 standard (byte mode, versions 1 to 40). */
const KQ = (() => {
  const ECC = { L: [1, 0], M: [0, 1], Q: [3, 2], H: [2, 3] }; // [format bits, table row]
  const EPB = [
    [-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
    [-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [-1, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30]];
  const NB = [
    [-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
    [-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68],
    [-1, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81]];
  const raw = v => { let r = (16 * v + 128) * v + 64; if (v >= 2) { const a = Math.floor(v / 7) + 2; r -= (25 * a - 10) * a - 55; if (v >= 7) r -= 36; } return r; };
  const dataCw = (v, row) => Math.floor(raw(v) / 8) - EPB[row][v] * NB[row][v];
  /* Reed-Solomon over GF(256), polynomial 0x11D */
  const mul = (x, y) => { let z = 0; for (let i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11d); z ^= ((y >>> i) & 1) * x; } return z & 255; };
  const divisor = deg => { const r = new Array(deg).fill(0); r[deg - 1] = 1; let root = 1; for (let i = 0; i < deg; i++) { for (let j = 0; j < deg; j++) { r[j] = mul(r[j], root); if (j + 1 < deg) r[j] ^= r[j + 1]; } root = mul(root, 2); } return r; };
  const remainder = (data, div) => { const r = div.map(() => 0); for (const b of data) { const f = b ^ r.shift(); r.push(0); div.forEach((c, i) => r[i] ^= mul(c, f)); } return r; };

  function encode(text, ecl = 'M', forceMask = -1) {
    const bytes = [...new TextEncoder().encode(text)], [fmt, row] = ECC[ecl];
    let v = 1; for (; v <= 40; v++) if (4 + (v <= 9 ? 8 : 16) + bytes.length * 8 <= dataCw(v, row) * 8) break;
    if (v > 40) throw new Error('Too long for a QR code');
    /* bits */
    const bits = []; const put = (val, n) => { for (let i = n - 1; i >= 0; i--) bits.push((val >>> i) & 1); };
    put(4, 4); put(bytes.length, v <= 9 ? 8 : 16); bytes.forEach(b => put(b, 8));
    const cap = dataCw(v, row) * 8; put(0, Math.min(4, cap - bits.length)); put(0, (8 - bits.length % 8) % 8);
    for (let p = 0xec; bits.length < cap; p ^= 0xec ^ 0x11) put(p, 8);
    const data = []; for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2));
    /* blocks and error correction */
    const nb = NB[row][v], el = EPB[row][v], rc = Math.floor(raw(v) / 8), ns = nb - rc % nb, sl = Math.floor(rc / nb), div = divisor(el), blocks = [];
    for (let i = 0, k = 0; i < nb; i++) { const d = data.slice(k, k + sl - el + (i < ns ? 0 : 1)); k += d.length; const e = remainder(d, div); if (i < ns) d.push(0); blocks.push(d.concat(e)); }
    const all = []; for (let i = 0; i < blocks[0].length; i++) blocks.forEach((b, j) => { if (i !== sl - el || j >= ns) all.push(b[i]); });
    /* matrix */
    const n = v * 4 + 17, M = [...Array(n)].map(() => Array(n).fill(false)), F = [...Array(n)].map(() => Array(n).fill(false));
    const set = (x, y, d) => { M[y][x] = d; F[y][x] = true; };
    for (let i = 0; i < n; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
    const finder = (x, y) => { for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) { const d = Math.max(Math.abs(dx), Math.abs(dy)), xx = x + dx, yy = y + dy; if (xx >= 0 && xx < n && yy >= 0 && yy < n) set(xx, yy, d !== 2 && d !== 4); } };
    finder(3, 3); finder(n - 4, 3); finder(3, n - 4);
    const al = []; if (v > 1) { const na = Math.floor(v / 7) + 2, step = v === 32 ? 26 : Math.ceil((v * 4 + 4) / (na * 2 - 2)) * 2; al.push(6); for (let p = n - 7; al.length < na; p -= step) al.splice(1, 0, p); }
    al.forEach((a, i) => al.forEach((b, j) => { if ((i === 0 && j === 0) || (i === 0 && j === al.length - 1) || (i === al.length - 1 && j === 0)) return; for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) set(a + dx, b + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1); }));
    const format = mask => { const d = fmt << 3 | mask; let r = d; for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537); const b = (d << 10 | r) ^ 0x5412, g = i => ((b >>> i) & 1) === 1;
      for (let i = 0; i <= 5; i++) set(8, i, g(i)); set(8, 7, g(6)); set(8, 8, g(7)); set(7, 8, g(8)); for (let i = 9; i < 15; i++) set(14 - i, 8, g(i));
      for (let i = 0; i < 8; i++) set(n - 1 - i, 8, g(i)); for (let i = 8; i < 15; i++) set(8, n - 15 + i, g(i)); set(8, n - 8, true); };
    format(0);
    if (v >= 7) { let r = v; for (let i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1f25); const b = v << 12 | r; for (let i = 0; i < 18; i++) { const c = ((b >>> i) & 1) === 1, a = n - 11 + i % 3, bb = Math.floor(i / 3); set(a, bb, c); set(bb, a, c); } }
    /* place data in the zigzag */
    let i = 0; for (let right = n - 1; right >= 1; right -= 2) { if (right === 6) right = 5; for (let vert = 0; vert < n; vert++) for (let j = 0; j < 2; j++) { const x = right - j, up = ((right + 1) & 2) === 0, y = up ? n - 1 - vert : vert; if (!F[y][x] && i < all.length * 8) { M[y][x] = ((all[i >>> 3] >>> (7 - (i & 7))) & 1) === 1; i++; } } }
    const masks = [(x, y) => (x + y) % 2 === 0, (x, y) => y % 2 === 0, x => x % 3 === 0, (x, y) => (x + y) % 3 === 0, (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0, (x, y) => x * y % 2 + x * y % 3 === 0, (x, y) => (x * y % 2 + x * y % 3) % 2 === 0, (x, y) => ((x + y) % 2 + x * y % 3) % 2 === 0];
    const apply = m => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!F[y][x] && masks[m](x, y)) M[y][x] = !M[y][x]; };
    const penalty = () => { let p = 0, dark = 0; const line = get => { let run = 1; for (let k = 1; k < n; k++) { if (get(k) === get(k - 1)) { run++; if (run === 5) p += 3; else if (run > 5) p++; } else run = 1; } };
      for (let y = 0; y < n; y++) { line(k => M[y][k]); line(k => M[k][y]); }
      for (let y = 0; y < n - 1; y++) for (let x = 0; x < n - 1; x++) { const c = M[y][x]; if (c === M[y][x + 1] && c === M[y + 1][x] && c === M[y + 1][x + 1]) p += 3; }
      const pat = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0], tap = [...pat].reverse(), hit = (g, k) => pat.every((b, q) => +g(k + q) === b) || tap.every((b, q) => +g(k + q) === b);
      for (let y = 0; y < n; y++) for (let k = 0; k + 11 <= n; k++) { if (hit(q => M[y][q], k)) p += 40; if (hit(q => M[q][y], k)) p += 40; }
      M.forEach(r => r.forEach(c => dark += c)); p += (Math.ceil(Math.abs(dark * 20 - n * n * 10) / (n * n)) - 1) * 10; return p; };
    let best = forceMask, low = Infinity;
    if (best < 0) for (let m = 0; m < 8; m++) { apply(m); format(m); const s = penalty(); if (s < low) { low = s; best = m; } apply(m); }
    apply(best); format(best);
    return { size: n, version: v, mask: best, dark: (x, y) => M[y][x] };
  }

  /* draw a QR code: style "square" or "dots" */
  function draw(ctx, q, x0, y0, size, { fg = '#121212', bg = '#ffffff', style = 'square', quiet = 4 } = {}) {
    const n = q.size + quiet * 2, m = size / n;
    if (bg) { ctx.fillStyle = bg; ctx.fillRect(x0, y0, size, size); }
    ctx.fillStyle = fg;
    const eye = (x, y) => (x < 7 && y < 7) || (x >= q.size - 7 && y < 7) || (x < 7 && y >= q.size - 7);
    for (let y = 0; y < q.size; y++) for (let x = 0; x < q.size; x++) {
      if (!q.dark(x, y)) continue; const px = x0 + (x + quiet) * m, py = y0 + (y + quiet) * m;
      if (style === 'dots' && !eye(x, y)) { ctx.beginPath(); ctx.arc(px + m / 2, py + m / 2, m * .46, 0, 7); ctx.fill(); }
      else ctx.fillRect(px - .01, py - .01, m + .02, m + .02);
    }
  }
  function svg(q, { fg = '#121212', bg = '#ffffff', quiet = 4 } = {}) {
    const n = q.size + quiet * 2; let d = '';
    for (let y = 0; y < q.size; y++) for (let x = 0; x < q.size; x++) if (q.dark(x, y)) d += `M${x + quiet} ${y + quiet}h1v1h-1z`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges">${bg ? `<rect width="${n}" height="${n}" fill="${bg}"/>` : ''}<path fill="${fg}" d="${d}"/></svg>`;
  }

  /* a simple PDF made of full-page JPEG images: pages = [{ jpeg: Uint8Array, w, h }] (pixels) */
  function pdf(pages) {
    const enc = new TextEncoder(), parts = [], offs = []; let len = 0;
    const add = x => { const u = typeof x === 'string' ? enc.encode(x) : x; parts.push(u); len += u.length; };
    const obj = (id, body) => { offs[id] = len; add(`${id} 0 obj\n`); body(); add('\nendobj\n'); };
    add('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n');
    const n = pages.length, kids = pages.map((_, i) => `${3 + i * 3} 0 R`).join(' ');
    obj(1, () => add('<< /Type /Catalog /Pages 2 0 R >>'));
    obj(2, () => add(`<< /Type /Pages /Kids [${kids}] /Count ${n} >>`));
    pages.forEach((p, i) => {
      /* optional page size and placement in points: { pw, ph, at: [x, y, w, h] } (y measured from the top, white page behind) */
      const id = 3 + i * 3, W = (p.pw || p.w * .75).toFixed(2), H = (p.ph || p.h * .75).toFixed(2),
        cs = p.pw ? `q 1 1 1 rg 0 0 ${W} ${H} re f Q q ${p.at[2].toFixed(2)} 0 0 ${p.at[3].toFixed(2)} ${p.at[0].toFixed(2)} ${(p.ph - p.at[1] - p.at[3]).toFixed(2)} cm /Im0 Do Q` : `q ${W} 0 0 ${H} 0 0 cm /Im0 Do Q`;
      /* clickable links: p.links = [{ x, y, w, h, url }] in points, y from the top */
      const esc = s => s.replace(/[\\()]/g, m => '\\' + m).replace(/[^\x20-\x7e]/g, c => encodeURI(c));
      const annots = (p.links || []).map(l => `<< /Type /Annot /Subtype /Link /Rect [${l.x.toFixed(2)} ${(H - l.y - l.h).toFixed(2)} ${(l.x + l.w).toFixed(2)} ${(H - l.y).toFixed(2)}] /Border [0 0 0] /A << /S /URI /URI (${esc(l.url)}) >> >>`).join(' ');
      obj(id, () => add(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /XObject << /Im0 ${id + 2} 0 R >> >> /Contents ${id + 1} 0 R${annots ? ` /Annots [${annots}]` : ''} >>`));
      obj(id + 1, () => { add(`<< /Length ${cs.length} >>\nstream\n`); add(cs); add('\nendstream'); });
      obj(id + 2, () => { add(`<< /Type /XObject /Subtype /Image /Width ${p.w} /Height ${p.h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${p.jpeg.length} >>\nstream\n`); add(p.jpeg); add('\nendstream'); });
    });
    const total = 3 + n * 3, x = len;
    add(`xref\n0 ${total}\n0000000000 65535 f \n` + offs.slice(1).map(o => String(o).padStart(10, '0') + ' 00000 n \n').join(''));
    add(`trailer\n<< /Size ${total} /Root 1 0 R >>\nstartxref\n${x}\n%%EOF`);
    return new Blob(parts, { type: 'application/pdf' });
  }

  /* wrap text into lines that fit maxWidth */
  function wrap(ctx, text, maxW) {
    const out = [];
    for (const para of text.split('\n')) {
      if (!para.trim()) { out.push(''); continue; }
      let line = '';
      for (const w of para.split(/(\s+)/)) { const t = line + w; if (ctx.measureText(t).width > maxW && line.trim()) { out.push(line.trimEnd()); line = w.trimStart(); } else line = t; }
      out.push(line.trimEnd());
    }
    return out;
  }
  return { encode, draw, svg, pdf, wrap };
})();
