// Makes the 1200 × 630 share image for every Kazama Kit page from tools/_share.json (written by _build.py).
// Run after a build: node tools/_share.js
// Needs playwright-core and Chrome. Set PLAYWRIGHT to the playwright-core folder if it is not installed here.
const path = require('path'), fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright-core');
const ROOT = __dirname, items = JSON.parse(fs.readFileSync(path.join(ROOT, '_share.json'), 'utf8'));
const CAT = { img: '#a9d3f2', txt: '#e6f21a', chk: '#ffc2dc', link: '#beff96' };
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const logo = fs.readFileSync(path.join(ROOT, '..', 'assets', 'logo.svg'), 'utf8');
const page = it => `<!doctype html><html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;800&display=swap"><style>
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#f1f1ef;font-family:"Inter Tight",sans-serif;color:#121212;overflow:hidden;position:relative}
.card{position:absolute;inset:44px;background:#fff;border-radius:44px;padding:64px 70px;display:flex;flex-direction:column;box-shadow:0 30px 60px -40px #0004}
.kick{display:flex;align-items:center;gap:14px;font-size:27px;font-weight:600;color:#121212a3}
.ic{width:84px;height:84px;border-radius:24px;display:grid;place-items:center;background:${it.brand || CAT[it.cat] || '#a9d3f2'}}
.ic svg{width:46px;height:46px;fill:none;stroke:${it.brand ? '#fff' : '#121212'};stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
h1{font-size:${it.title.length > 38 ? 66 : 76}px;line-height:1.02;letter-spacing:-.045em;font-weight:800;margin-top:34px;max-width:860px;text-wrap:balance}
p{font-size:30px;line-height:1.3;color:#121212a3;margin-top:22px;max-width:820px}
.foot{margin-top:auto;display:flex;align-items:center;gap:14px;font-size:25px;font-weight:600}
.foot svg{width:40px;height:40px}.foot span{margin-left:auto;padding:10px 20px;border-radius:99px;background:#121212;color:#fff;font-size:22px}
.big{position:absolute;right:-60px;top:40px;width:420px;height:420px;opacity:.06}.big svg{width:100%;height:100%;fill:none;stroke:#121212;stroke-width:1.4}
</style></head><body><div class="card"><div class="big"><svg viewBox="0 0 24 24">${it.icon}</svg></div>
<div class="kick"><div class="ic"><svg viewBox="0 0 24 24">${it.icon}</svg></div>${esc(it.kick)}</div>
<h1>${esc(it.title)}</h1><p>${esc(it.sub)}</p>
<div class="foot">${logo.replace(/<svg/, '<svg aria-hidden="true"')}Kazama Kit<span>Free · runs on your device</span></div></div></body></html>`;
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const it of items) {
    await p.setContent(page(it), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    const out = path.join(ROOT, it.file); fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.screenshot({ path: out, type: 'jpeg', quality: 82 });
  }
  await b.close(); console.log('share images:', items.length);
})();
