/* Kazama Kit: shared helpers for every tool. Everything runs in the browser; nothing is uploaded. */
const K = (() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* toast */
  let tt;
  const toast = msg => {
    if (msg === 'Downloaded' && document.querySelector('.savesheet')) return; /* the save sheet says it instead */
    let t = $('#toast');
    if (!t) { t = document.createElement('div'); t.id = 'toast'; t.setAttribute('role', 'status'); document.body.append(t); }
    t.textContent = msg; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 1800);
  };

  /* copy text */
  const copy = async (text, msg = 'Copied') => {
    try { await navigator.clipboard.writeText(text); }
    catch { const a = document.createElement('textarea'); a.value = text; document.body.append(a); a.select(); document.execCommand('copy'); a.remove(); }
    toast(msg);
  };

  /* drop zone: click, drag and drop, or paste */
  const drop = (zone, { multiple = false, accept = 'image/*', local = false, onFiles }) => {
    const inp = document.createElement('input');
    inp.type = 'file'; inp.accept = accept; inp.multiple = multiple; zone.append(inp);
    const ok = f => accept.split(',').some(a => { a = a.trim(); return a.endsWith('/*') ? f.type.startsWith(a.slice(0, -1)) : a.startsWith('.') ? f.name.toLowerCase().endsWith(a) : f.type === a || a === '*/*'; });
    const send = list => { const fs = [...list].filter(ok); if (!fs.length) { toast('That file type won’t work here'); return; } onFiles(multiple ? fs : [fs[0]]); };
    zone.tabIndex = 0; zone.setAttribute('role', 'button');
    zone.addEventListener('click', e => { if (e.target !== inp) inp.click(); });
    zone.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inp.click(); } });
    inp.addEventListener('change', () => { if (inp.files.length) send(inp.files); inp.value = ''; });
    /* local: only drops on this zone count (for pages with more than one drop zone), and no paste */
    const host = local ? zone : document;
    ['dragenter', 'dragover'].forEach(ev => host.addEventListener(ev, e => { e.preventDefault(); zone.classList.add('over'); }));
    ['dragleave', 'drop'].forEach(ev => host.addEventListener(ev, e => { e.preventDefault(); if (ev === 'drop' || !e.relatedTarget || (local && !zone.contains(e.relatedTarget))) zone.classList.remove('over'); }));
    host.addEventListener('drop', e => { if (e.dataTransfer?.files.length) send(e.dataTransfer.files); });
    if (local) document.addEventListener('dragover', e => e.preventDefault()), document.addEventListener('drop', e => e.preventDefault());
    else document.addEventListener('paste', e => { const fs = [...(e.clipboardData?.files || [])]; if (fs.length) send(fs); });
    return { pick: () => inp.click() };
  };

  /* images */
  const bitmap = async file => {
    try { return await createImageBitmap(file, { imageOrientation: 'from-image' }); }
    catch {
      const url = URL.createObjectURL(file), im = new Image(); im.src = url; await im.decode(); return im;
    }
  };
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return [c, c.getContext('2d')]; };
  const blob = (c, type = 'image/jpeg', q = .92) => new Promise(r => c.toBlob(r, type, q));
  const base = name => (name || 'image').replace(/\.[^.]+$/, '').replace(/[^\w\- ]+/g, '').trim().slice(0, 40) || 'image';
  const fileSave = (b, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); };
  /* On phones a plain download lands in Files or Downloads, not the gallery, and iPhones show no alert.
     So on touch screens the file goes into a small sheet: "Save to Photos" opens the phone's share menu
     (Save Image / Save Video), and "Download file" is still there. Files saved together share one sheet. */
  const touch = matchMedia('(pointer:coarse)').matches;
  const inApp = /Instagram|FBAN|FBAV|FB_IAB|Snapchat|musical_ly|Bytedance|TikTok|LinkedInApp|Line\//i.test(navigator.userAgent);
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let sheet = null, files = [];
  const closeSheet = () => { if (!sheet) return; sheet.classList.remove('on'); const s = sheet; sheet = null; setTimeout(() => { s.querySelectorAll('img,video').forEach(m => URL.revokeObjectURL(m.src)); s.remove(); }, 250); files = []; };
  const openSheet = () => {
    sheet = document.createElement('div'); sheet.className = 'savesheet'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-modal', 'true'); sheet.setAttribute('aria-label', 'Save your file');
    sheet.innerHTML = `<div class="ss-bg"></div><div class="ss-card"><div class="ss-prev"></div><b class="ss-t"></b><p class="ss-n"></p>
      <button type="button" class="btn ss-share"></button><button type="button" class="btn ghost ss-file">Download file instead</button><button type="button" class="ss-x">Close</button></div>`;
    document.body.append(sheet); requestAnimationFrame(() => sheet && sheet.classList.add('on'));
    $('.ss-bg', sheet).onclick = $('.ss-x', sheet).onclick = closeSheet;
    $('.ss-share', sheet).onclick = async () => {
      try { await navigator.share({ files: files.map(f => f.file) }); closeSheet(); toast(files.length ? 'Saved' : 'Done'); }
      catch (e) { if (e && e.name === 'AbortError') return; toast('Sharing did not work here. Try “Download file instead”.'); }
    };
    $('.ss-file', sheet).onclick = () => { files.forEach(f => fileSave(f.b, f.name)); closeSheet(); toast(ios ? 'Saved to the Files app, in Downloads' : 'Saved to your Downloads folder'); };
  };
  const fillSheet = () => {
    const media = files.every(f => /^(image|video)\//.test(f.b.type)), vid = files.some(f => /^video\//.test(f.b.type)), n = files.length;
    const canShare = !!navigator.canShare && (() => { try { return navigator.canShare({ files: files.map(f => f.file) }); } catch { return false; } })();
    $('.ss-t', sheet).textContent = n > 1 ? `${n} files ready` : 'Your file is ready';
    $('.ss-share', sheet).hidden = !canShare;
    $('.ss-share', sheet).textContent = media ? (n > 1 ? `Save ${n} to Photos` : vid ? 'Save video to Photos' : 'Save to Photos') : 'Save or send';
    $('.ss-file', sheet).textContent = canShare ? 'Download file instead' : 'Download file';
    $('.ss-file', sheet).classList.toggle('ghost', canShare);
    $('.ss-n', sheet).textContent = inApp ? 'You are in an app’s built-in browser, where saving often fails. If nothing happens, tap ⋯ and choose “Open in browser”.'
      : canShare && media ? (ios ? `Then tap “${vid ? 'Save Video' : n > 1 ? 'Save Images' : 'Save Image'}” in the menu.` : 'Then pick Photos, Gallery or Files in the menu.')
      : (ios ? 'It goes to the Files app, in Downloads.' : 'It goes to your Downloads folder.');
    const pv = $('.ss-prev', sheet), last = files[n - 1];
    pv.innerHTML = /^image\//.test(last.b.type) ? `<img alt="" src="${URL.createObjectURL(last.b)}">` : /^video\//.test(last.b.type) ? `<video muted playsinline src="${URL.createObjectURL(last.b)}"></video>`
      : `<span class="ss-doc">${(last.name.split('.').pop() || 'file').toUpperCase()}</span>`;
    if (n > 1) pv.insertAdjacentHTML('beforeend', `<span class="ss-count">${n}</span>`);
  };
  const save = (b, name) => {
    if (!touch) return fileSave(b, name);
    let file = null; try { file = new File([b], name, { type: b.type || 'application/octet-stream' }); } catch { return fileSave(b, name); }
    files.push({ b, name, file }); if (!sheet) openSheet(); fillSheet();
  };
  /* draw src to cover (crop) or contain (fit) a box */
  const cover = (ctx, src, x, y, w, h, fx = .5, fy = .5) => {
    const s = Math.max(w / src.width, h / src.height), sw = w / s, sh = h / s;
    ctx.drawImage(src, (src.width - sw) * fx, (src.height - sh) * fy, sw, sh, x, y, w, h);
  };
  const average = src => { const [c, x] = canvas(8, 8); x.drawImage(src, 0, 0, 8, 8); const d = x.getImageData(0, 0, 8, 8).data; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } const n = d.length / 4; return '#' + [r, g, b].map(v => Math.round(v / n).toString(16).padStart(2, '0')).join(''); };

  /* zip (stored, no compression: images are already compressed) */
  const crcT = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc = u => { let c = 0xffffffff; for (let i = 0; i < u.length; i++) c = crcT[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const zip = async files => {
    const enc = new TextEncoder(), parts = [], dir = []; let off = 0;
    for (const f of files) {
      const data = new Uint8Array(await f.blob.arrayBuffer()), name = enc.encode(f.name), c = crc(data);
      const h = new DataView(new ArrayBuffer(30)); h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint32(14, c, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, name.length, true);
      parts.push(h, name, data);
      const d = new DataView(new ArrayBuffer(46)); d.setUint32(0, 0x02014b50, true); d.setUint16(4, 20, true); d.setUint16(6, 20, true); d.setUint32(16, c, true); d.setUint32(20, data.length, true); d.setUint32(24, data.length, true); d.setUint16(28, name.length, true); d.setUint32(42, off, true);
      dir.push(d, name); off += 30 + name.length + data.length;
    }
    const size = dir.reduce((s, p) => s + p.byteLength, 0), e = new DataView(new ArrayBuffer(22));
    e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, size, true); e.setUint32(16, off, true);
    return new Blob([...parts, ...dir, e], { type: 'application/zip' });
  };

  /* segmented buttons: <div class="seg" data-v="a"><button data-v="a"> */
  const seg = (el, on) => {
    const set = (v, fire = true) => { el.dataset.v = v; $$('button', el).forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v)); if (fire) on?.(v); };
    el.addEventListener('click', e => { const b = e.target.closest('button[data-v]'); if (b) set(b.dataset.v); });
    set(el.dataset.v ?? $('button', el).dataset.v, false);
    return { get: () => el.dataset.v, set };
  };


  /* colour choices: <div class="sw"> with <button data-c="#hex"> swatches. Adds a colour wheel for any colour,
     and with photo:true a button to use a photo instead. on(v) gets '#hex', 'photo' (the bitmap is .img) or any other data-c. */
  const colors = (el, { value, photo = false, on } = {}) => {
    let v = value ?? $('button[data-c]', el)?.dataset.c, img = null, url = '';
    let wheel = $('input[type=color]', el);
    if (!wheel) { wheel = document.createElement('input'); wheel.type = 'color'; el.append(wheel); }
    wheel.title = 'Any colour'; wheel.setAttribute('aria-label', 'Pick any colour');
    let pb = null;
    if (photo) {
      pb = document.createElement('button'); pb.type = 'button'; pb.className = 'swp'; pb.dataset.c = 'photo'; pb.title = 'Use a photo'; pb.setAttribute('aria-label', 'Use a photo');
      pb.innerHTML = '<svg viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="m4.5 17 5-5 4 4 2.5-2.5 3.5 3.5"/><circle cx="15.5" cy="9.5" r="1.4"/></svg>'; el.append(pb);
    }
    const fi = document.createElement('input'); fi.type = 'file'; fi.accept = 'image/*';
    const swatch = () => $$('button[data-c]', el).filter(b => b !== pb);
    const mark = () => {
      $$('button[data-c]', el).forEach(b => b.setAttribute('aria-pressed', b.dataset.c === v));
      wheel.classList.toggle('on', /^#/.test(v) && !swatch().some(b => b.dataset.c === v));
      if (pb) { pb.classList.toggle('has', !!img); pb.style.backgroundImage = img ? `url("${url}")` : ''; pb.title = img ? 'Your photo. Tap again to change it.' : 'Use a photo'; }
    };
    const set = (nv, fire = true) => { v = nv; if (/^#[0-9a-f]{6}$/i.test(v)) wheel.value = v; mark(); if (fire) on?.(v); };
    el.addEventListener('click', e => { const b = e.target.closest('button[data-c]'); if (!b) return; if (b === pb) { if (img && v !== 'photo') set('photo'); else fi.click(); return; } set(b.dataset.c); });
    wheel.addEventListener('input', () => set(wheel.value));
    fi.onchange = async () => {
      const f = fi.files[0]; fi.value = ''; if (!f) return; const bb = busy('Adding your photo…');
      try { img = await bitmap(f); if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(f); await bb.done(); set('photo'); }
      catch { await bb.done(); toast('That photo could not be opened'); }
    };
    mark();
    return { get: () => v, set, get img() { return img; }, pick: () => fi.click() };
  };

  /* text helpers */
  const seg8 = typeof Intl !== 'undefined' && Intl.Segmenter ? new Intl.Segmenter() : null;
  const chars = s => seg8 ? [...seg8.segment(s)].length : [...s].length;
  /* X counts most characters as 1 and CJK, emoji and some symbols as 2; links count as 23 */
  const xlen = s => {
    s = s.replace(/https?:\/\/\S+/g, 'x'.repeat(23));
    let n = 0; for (const g of seg8 ? [...seg8.segment(s)].map(x => x.segment) : [...s]) {
      const c = g.codePointAt(0);
      const one = (c <= 0x10ff) || (c >= 0x2000 && c <= 0x200d) || (c >= 0x2010 && c <= 0x201f) || (c >= 0x2032 && c <= 0x2037);
      n += one && g.length <= 2 && !/\p{Extended_Pictographic}/u.test(g) ? 1 : 2;
    }
    return n;
  };

  /* a short, smooth progress bar over the tool while files load or zips are made.
     It always runs for at least `min` ms so it never flashes. */
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const busy = (label = 'Getting things ready…', host = $('.app'), min = 650) => {
    const el = document.createElement('div'); el.className = 'busy'; el.setAttribute('role', 'status');
    el.innerHTML = `<div><b>${label}</b><div class="bar"><i></i></div></div>`; host.append(el);
    const bar = $('i', el), t0 = performance.now(); let real = 0, shown = 0, raf, told = false;
    requestAnimationFrame(() => el.classList.add('on'));
    const tick = () => { const fake = 1 - Math.exp(-(performance.now() - t0) / 500); shown = Math.max(shown, Math.min(.96, told ? real : fake * .9)); bar.style.width = shown * 100 + '%'; raf = requestAnimationFrame(tick); };
    tick();
    return {
      set: p => { told = true; real = Math.min(.96, Math.max(real, p)); },
      done: () => new Promise(res => setTimeout(() => {
        cancelAnimationFrame(raf); bar.style.width = '100%';
        setTimeout(() => { el.classList.remove('on'); setTimeout(() => { el.remove(); res(); }, 220); }, 180);
      }, calm ? 0 : Math.max(0, min - (performance.now() - t0)))),
    };
  };
  /* show an element with a soft rise */
  const show = el => { el.hidden = false; el.classList.remove('in'); void el.offsetWidth; el.classList.add('in'); };
  /* make a zip with a progress bar: items = [{name, make: async () => blob}] */
  const zipWith = async (items, file, label = 'Making your zip…') => {
    const b = busy(label), files = [];
    for (let i = 0; i < items.length; i++) { files.push({ name: items[i].name, blob: await items[i].make() }); b.set((i + 1) / items.length); await new Promise(r => setTimeout(r)); }
    const z = await zip(files); await b.done(); save(z, file); toast('Downloaded');
  };

  /* drag on an element (mouse or finger). move(dx, dy, e) gets the movement in CSS pixels since the last event. */
  const drag = (el, { start, move, end }) => {
    el.style.touchAction = 'none'; let last = null;
    el.addEventListener('pointerdown', e => { if (e.button > 0) return; if (start && start(e) === false) return; last = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); el.classList.add('dragging'); });
    el.addEventListener('pointermove', e => { if (!last) return; move(e.clientX - last[0], e.clientY - last[1], e); last = [e.clientX, e.clientY]; });
    const stop = () => { if (!last) return; last = null; el.classList.remove('dragging'); end?.(); };
    el.addEventListener('pointerup', stop); el.addEventListener('pointercancel', stop);
  };
  /* open a video file and make sure its length is known (some recordings report Infinity until the end is read) */
  const video = async (file, { muted = false } = {}) => {
    const v = document.createElement('video'); v.src = URL.createObjectURL(file); v.playsInline = true; v.preload = 'auto'; v.muted = muted;
    await new Promise((ok, no) => { v.onloadeddata = ok; v.onerror = () => no(new Error('bad video')); setTimeout(() => no(new Error('timeout')), 15000); });
    if (!isFinite(v.duration)) {
      await new Promise(ok => { v.ondurationchange = () => { if (isFinite(v.duration)) ok(); }; v.currentTime = 1e7; setTimeout(ok, 4000); });
      v.ondurationchange = null; v.currentTime = 0; await new Promise(ok => { v.onseeked = ok; setTimeout(ok, 1000); }); v.onseeked = null;
    }
    return v;
  };
  /* run fn at most once per frame */
  const frame = fn => { let q = 0; return () => { if (!q) q = requestAnimationFrame(() => { q = 0; fn(); }); }; };

  return { colors, video, $, $$, toast, busy, show, zipWith, drag, frame, copy, drop, bitmap, canvas, blob, base, save, cover, average, zip, seg, chars, xlen };
})();
