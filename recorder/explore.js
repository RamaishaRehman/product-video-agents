// Product exploration (SOP stage 03), READ-ONLY. Visits the product's pages by URL only (it never clicks, types or
// submits), with the privacy mask on, and writes for the product-explorer agent:
//   <project>/03_Feature_Inventory/exploration.json   per page: title, headings, navigation, tabs, buttons (never-click
//                                                     ones flagged hover-only), form fields (labels only, never values),
//                                                     tables, visible errors, test data, leak warnings
//   <project>/06_Screenshots/explore/NN_<page>.png     masked 1920x1080 screenshot per page (withheld if a leak is seen)
// Usage (from the repo root):
//   node recorder/explore.js [--project <slug>] [--max 40] [route ...]       live: the user's signed-in Chrome (CDP)
//   node recorder/explore.js --public [route ...]                          public pages (login, signup...) headless
// Routes: CLI args, else project config "explore": {"routes": ["/dashboard", ...]}, else a breadth-first crawl of
// same-site links starting at the current tab (live) or product_url (public), up to --max pages.
// Links matching logout / delete / download / export / "explore.skip" (regex) are never visited.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const { project, requireRealMask } = require('./config');
const { OVERLAY, IDENTITY_SOURCE, ERROR_SOURCE, TEST_DATA_SOURCE, NEVER_CLICK, NEVER_HREF } = require('./rec-lib');

const argv = process.argv.slice(2);
const opt = n => { const i = argv.indexOf(n); if (i < 0) return null; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const PUBLIC = argv.includes('--public'); if (PUBLIC) argv.splice(argv.indexOf('--public'), 1);
const MAX = Number(opt('--max') || 40);
const cfg = project.explore || {};
const SKIP = new RegExp([NEVER_HREF.source, 'download', 'export', 'print', 'mailto:', 'tel:', 'javascript:', '\\.(pdf|zip|csv|xlsx?|docx?)$', ...(cfg.skip || [])].join('|'), 'i');
const OUT_JSON = path.join(project.paths.inventory, 'exploration.json');
const SHOTS = path.join(project.paths.screenshots, 'explore');
const HIDE_CURSOR = `setInterval(() => { if (window.__cur) window.__cur.style.display = 'none'; }, 30);`;

function summarize(src) {
  /* runs in the page */
  const vis = e => { const b = e.getBoundingClientRect(); const cs = getComputedStyle(e); return b.width > 0 && b.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const txt = e => (e.innerText || e.getAttribute('aria-label') || e.getAttribute('title') || e.value || '').replace(/\s+/g, ' ').trim().slice(0, 120);
  const uniq = a => [...new Set(a.filter(Boolean))];
  const q = s => [...document.querySelectorAll(s)].filter(vis);
  const labelOf = i => { const id = i.id && document.querySelector(`label[for="${CSS.escape(i.id)}"]`); return txt(id || i.closest('label') || {}) || i.getAttribute('placeholder') || i.getAttribute('aria-label') || i.name || ''; };
  const bodyText = document.body ? document.body.innerText : '';
  const find = re => { const m = bodyText.match(new RegExp(re, 'gim')); return m ? uniq(m.map(x => x.slice(0, 80))).slice(0, 10) : []; };
  return {
    title: document.title,
    headings: uniq(q('h1,h2,h3').map(txt)).slice(0, 40),
    navigation: uniq(q('nav a, aside a, [role=navigation] a, #sidebar a, #sidebar button, header a').map(e => `${txt(e)}${e.getAttribute('href') ? ' -> ' + e.getAttribute('href') : ''}`)).slice(0, 60),
    tabs: uniq(q('[role=tab]').map(txt)).slice(0, 30),
    buttons: uniq(q('button,[role=button],input[type=submit],input[type=button]').map(txt)).slice(0, 80),
    fields: q('input:not([type=hidden]),select,textarea').map(i => ({ label: labelOf(i).slice(0, 80), type: i.type || i.tagName.toLowerCase(), required: !!i.required })).slice(0, 60),
    tables: q('table').map(t => [...t.querySelectorAll('th')].map(txt)).filter(h => h.length).slice(0, 10),
    links: uniq([...document.querySelectorAll('a[href]')].map(a => a.href)).slice(0, 400),
    errors: find(src.err), test_data: find(src.test), leaks: find(src.leak),
    words: bodyText.split(/\s+/).length,
  };
}

(async () => {
  let browser, ctx, page, startUrl;
  const { width: VW, height: VH } = project.viewport;
  if (PUBLIC) {
    browser = await chromium.launch({ executablePath: project.chrome_path, headless: true });
    ctx = await browser.newContext({ viewport: { width: VW, height: VH } }); await ctx.addInitScript(HIDE_CURSOR + OVERLAY);
    page = await ctx.newPage(); startUrl = project.url;
  } else {
    requireRealMask();
    browser = await chromium.connectOverCDP(project.cdp_url);
    ctx = browser.contexts()[0];
    page = ctx.pages().find(p => p.url().includes(project.portal_match));
    if (!page) throw new Error(`No signed-in tab for ${project.portal_match} on ${project.cdp_url}. The owner signs in by hand first (never automated).`);
    await page.addInitScript(HIDE_CURSOR + OVERLAY); await page.evaluate(HIDE_CURSOR + OVERLAY);
    const s = await ctx.newCDPSession(page); await s.send('Emulation.setDeviceMetricsOverride', { width: VW, height: VH, deviceScaleFactor: 1, mobile: false }); page.__emu = s;
    startUrl = page.url();
  }
  const origin = new URL(startUrl || project.url).origin;
  const abs = r => (/^https?:/.test(r) ? r : origin + (r.startsWith('/') ? r : '/' + r));
  const norm = u => { const x = new URL(u); x.hash = ''; return x.href.replace(/\/$/, ''); };
  const seeds = argv.length ? argv : (cfg.routes && cfg.routes.length ? cfg.routes : [startUrl]);
  const queue = seeds.map(abs).map(norm); const seen = new Set(); const pages = [];
  fs.mkdirSync(SHOTS, { recursive: true });
  const prev = fs.existsSync(OUT_JSON) ? JSON.parse(fs.readFileSync(OUT_JSON, 'utf8')) : { pages: [] };
  const crawl = !argv.length && !(cfg.routes && cfg.routes.length);
  console.log(`exploring ${PUBLIC ? 'public' : 'signed-in'} ${origin} | ${crawl ? 'crawl, max ' + MAX : queue.length + ' routes'} | read-only`);
  while (queue.length && pages.length < MAX) {
    const url = queue.shift(); if (seen.has(url)) continue; seen.add(url);
    if (SKIP.test(url)) { console.log('  skip (unsafe/irrelevant)', url); continue; }
    const n = String(pages.length + 1).padStart(2, '0');
    const rec = { n: +n, url: url.replace(origin, '') || '/', mode: PUBLIC ? 'public' : 'signed-in' };
    try {
      const resp = await page.goto(url, { waitUntil: 'load', timeout: 30000 });
      await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
      await page.waitForTimeout(1500);
      rec.status = resp ? resp.status() : null; rec.final_url = page.url().replace(origin, '');
      if (!page.url().startsWith(origin)) { rec.note = 'redirected off-site; not explored'; pages.push(rec); continue; }
      Object.assign(rec, await page.evaluate(summarize, { err: ERROR_SOURCE, test: TEST_DATA_SOURCE, leak: IDENTITY_SOURCE }));
      rec.hover_only = rec.buttons.filter(b => NEVER_CLICK.test(b));
      rec.leaks = rec.leaks.length;   // never store the leaked text itself
      if (rec.leaks) {
        // the page text may contain the real identity: keep only what is needed to fix the mask
        for (const k of ['title', 'headings', 'navigation', 'tabs', 'buttons', 'fields', 'tables', 'hover_only', 'test_data', 'errors']) delete rec[k];
        rec.screenshot = null; rec.note = 'IDENTITY LEAK visible: page text and screenshot withheld; extend mask.config.json and explore this route again';
        console.log('  IDENTITY LEAK on', rec.url, '(text and screenshot withheld)');
      }
      else { const f = path.join(SHOTS, `${n}_${(rec.url.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'home').slice(0, 60)}.png`); await page.screenshot({ path: f }); rec.screenshot = path.relative(project._dir, f).replace(/\\/g, '/'); }
      if (crawl) for (const l of rec.links) { try { const u = norm(l); if (u.startsWith(origin) && !seen.has(u) && !SKIP.test(u)) queue.push(u); } catch {} }
      delete rec.links;
      if (!rec.leaks) console.log(`  ${n} ${rec.url}  "${(rec.headings[0] || rec.title || '').slice(0, 50)}"  ${rec.buttons.length} buttons, ${rec.fields.length} fields${rec.errors.length ? ', ERRORS: ' + rec.errors.join(' / ') : ''}`);
    } catch (e) { rec.error = e.message.split('\n')[0]; console.log('  error', url, rec.error); }
    pages.push(rec);
  }
  // keep pages from the other mode (public vs signed-in) explored earlier
  const other = (prev.pages || []).filter(p => p.mode !== (PUBLIC ? 'public' : 'signed-in'));
  const out = { project: project._slug, explored: new Date().toISOString(), origin_host: new URL(origin).host, pages: [...other, ...pages] };
  fs.mkdirSync(path.dirname(OUT_JSON), { recursive: true }); fs.writeFileSync(OUT_JSON, JSON.stringify(out, null, 1));
  if (!PUBLIC) { await page.goto(startUrl).catch(() => {}); await page.__emu.send('Emulation.clearDeviceMetricsOverride').catch(() => {}); }
  else await browser.close();
  console.log(`\n${pages.length} pages -> ${path.relative(process.cwd(), OUT_JSON)}, screenshots in ${path.relative(process.cwd(), SHOTS)}`);
  if (queue.length) console.log(`(${queue.length} more links not visited; raise --max or list routes in "explore.routes")`);
  process.exit(0);
})().catch(e => { console.error('EXPLORE ERROR', e.message); process.exit(1); });
