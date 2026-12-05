// Recording helpers (product-agnostic). Two modes:
//  - start(name)            : fresh headless Chrome (public pages, e.g. signup / login screens; never submits)
//  - start(name,{live:true}): attach over CDP to the user's signed-in Chrome tab (port from the project config)
// Capture = CDP screencast frames (JPEG q92) -> ffmpeg -> 1080p30 H.264. Supports pause()/resume() (gap is cut out).
// The privacy mask (projects/<slug>/01_Product_Access/mask.config.json) is injected into every page and is always on.
// r.click() refuses any control whose label matches NEVER_CLICK (Save, Submit, Delete, Logout, Pay, ...): the scene stops.
// Run `node recorder/rec-lib.js` for a self-test (loads config, builds the overlay; no browser needed).
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { ROOT, project, mask, requireRealMask } = require('./config');

process.chdir(project._dir); // relative paths in scene files resolve against the project folder

// Hard safety rule, enforced in code: controls that change data, spend money, end the session or send messages are never
// clicked. Extend per product with "safety": {"never_click": ["Enroll", ...]} in the project config.
const NEVER_CLICK_WORDS = ['save', 'save draft', 'save changes', 'submit', 'apply', 'apply now', 'start application', 'verify', 'verify email',
  'delete', 'delete account', 'remove', 'logout', 'log out', 'sign out', 'login', 'log in', 'sign in', 'signup', 'sign up', 'register',
  'create account', 'send', 'send reset link', 'send message', 'pay', 'pay now', 'purchase', 'buy', 'checkout', 'place order', 'confirm',
  'publish', 'invite', 'approve', 'reject', 'archive', 'deactivate', 'cancel subscription', 'upload', 'import', 'complete profile',
  ...project.never_click.map(s => String(s).toLowerCase())];
const NEVER_CLICK = new RegExp('^\\s*(' + NEVER_CLICK_WORDS.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/ /g, '\\s+')).join('|') + ')\\b', 'i');
const NEVER_HREF = /logout|log-out|signout|sign-out|delete|remove|unsubscribe|deactivate/i;
const BRAND = project.brand;

const reEscape = s => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// ---------------------------------------------------------------------------------------------- page overlay
// Serialised into the page with its config. Must not reference anything outside its own body.
function overlay(CFG) {
  if (window.__cur) return;
  const c = document.createElement('div'); window.__cur = c;
  c.style.cssText = 'position:fixed;left:960px;top:540px;width:26px;height:26px;z-index:2147483647;pointer-events:none;transition:left .7s cubic-bezier(.4,0,.2,1),top .7s cubic-bezier(.4,0,.2,1);';
  c.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l16 9.5-7 1.5-3.5 7z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  const add = () => document.body && !c.isConnected && document.body.appendChild(c);
  window.__ripple = (x, y) => { const r = document.createElement('div');
    r.style.cssText = 'position:fixed;left:' + (x - 22) + 'px;top:' + (y - 22) + 'px;width:44px;height:44px;border-radius:50%;background:' + CFG.ripple + ';z-index:2147483646;pointer-events:none;transform:scale(.2);opacity:1;transition:transform .45s ease-out,opacity .6s ease-out';
    document.body.appendChild(r); requestAnimationFrame(() => { r.style.transform = 'scale(1.4)'; r.style.opacity = '0'; }); setTimeout(() => r.remove(), 700); };
  // Privacy mask: swap the real account identity for the demo persona (display only, no input events fired).
  const TXT = (CFG.text || []).map(t => [new RegExp(t.pattern, t.flags || ''), t.replace]);
  const VAL = CFG.values || {};
  const INI = CFG.initials || {};
  const FULL = CFG.persona.full_name;
  const PH = CFG.placeholder_names || [];
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const GREET = PH.length ? new RegExp('((?:Good (?:morning|afternoon|evening)|Welcome back|Hi|Hello),?\\s*)(?:' + PH.map(esc).join('|') + ')\\b', 'gi') : null;
  const HIDE = (CFG.hide_text_patterns || []).map(s => new RegExp(s, 'i'));
  const HIDE_BTN = CFG.hide_buttons || [];
  const setV = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  window.__maskOn = true;
  const mask = () => {
    add(); if (!window.__maskOn || !document.body) return;
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) {
      let v = n.nodeValue; const o = v;
      for (const [re, s] of TXT) v = v.replace(re, s);
      const tr = v.trim();
      if (INI[tr]) v = v.replace(tr, INI[tr]);
      else if (PH.includes(tr)) v = v.replace(tr, FULL);
      if (GREET) v = v.replace(GREET, '$1' + FULL);
      if (v !== o) n.nodeValue = v;
    }
    // Display-only: hide known, non-actionable backend noise listed in mask.config.json -> hide_text_patterns
    // (the nearest box with a background is hidden) and hide_buttons (exact button labels, e.g. "Retry").
    if (HIDE.length) {
      const w2 = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n; (n = w2.nextNode());) { const t = n.nodeValue.trim(); const el = n.parentElement; if (!t || !el || el.dataset.hid) continue;
        if (HIDE.some(re => re.test(t))) { let e = el; for (let k = 0; k < 6 && e.parentElement; k++) { const bg = getComputedStyle(e).backgroundColor; if (bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') break; e = e.parentElement; } e.style.visibility = 'hidden'; e.dataset.hid = 1; el.dataset.hid = 1; } }
    }
    if (HIDE_BTN.length) for (const b of document.querySelectorAll('button')) { const t = b.innerText && b.innerText.trim(); if (HIDE_BTN.includes(t) && !b.dataset.hid) { b.style.visibility = 'hidden'; b.dataset.hid = 1; } }
    for (const i of document.querySelectorAll('input')) if (VAL[i.value] && document.activeElement !== i) { i.dataset.real = i.value; setV.call(i, VAL[i.value]); }
  };
  window.__unmask = () => { window.__maskOn = false; for (const i of document.querySelectorAll('input[data-real]')) { setV.call(i, i.dataset.real); delete i.dataset.real; } };
  window.__remask = () => { window.__maskOn = true; mask(); };
  setInterval(mask, 120);
  let busy = false; const mo = new MutationObserver(() => { if (busy) return; busy = true; try { mask(); } finally { busy = false; } });
  const hook = () => { mask(); mo.observe(document.documentElement, { childList: true, subtree: true, characterData: true }); };
  if (document.documentElement) hook(); else document.addEventListener('DOMContentLoaded', hook);
  document.addEventListener('DOMContentLoaded', mask);
}

const rgba = (hex, a) => { const h = String(hex).replace('#', ''); return `rgba(${parseInt(h.slice(0, 2), 16)},${parseInt(h.slice(2, 4), 16)},${parseInt(h.slice(4, 6), 16)},${a})`; };
const MASK_PAYLOAD = { persona: mask.persona, text: mask.text, values: mask.values, initials: mask.initials, placeholder_names: mask.placeholder_names,
  hide_text_patterns: mask.hide_text_patterns, hide_buttons: mask.hide_buttons || [], ripple: rgba(BRAND.primary, 0.45) };
const OVERLAY = `(${overlay.toString()})(${JSON.stringify(MASK_PAYLOAD)});`;

// Regex source (case-insensitive, multiline) for anything that must never be on screen.
const LEAK_SOURCE = [
  ...mask.leak_patterns,
  ...mask.test_data_patterns,
  'Network Error',
  ...mask.placeholder_names.flatMap(n => [`Good \\w+, ${reEscape(n)}`, `^${reEscape(n)}$`]),
].filter(Boolean).join('|');
// Visible text that stops a scene (error rule). Generic defaults + product-specific mask.config.json -> error_patterns.
const ERROR_SOURCE = ['Network Error', 'Something went wrong', 'Forbidden', 'Could not load', 'could not be loaded', 'Failed to', 'Unable to',
  'Internal Server Error', 'Bad Gateway', 'Service Unavailable', 'Page not found', '\\b404\\b', '\\bError\\b', ...mask.error_patterns].join('|');
// Identity only (real-person strings and unmasked default names), used by the explorer to withhold page text.
const IDENTITY_SOURCE = [...mask.leak_patterns, ...mask.placeholder_names.flatMap(n => [`Good \\w+, ${reEscape(n)}`, `^${reEscape(n)}$`])].filter(Boolean).join('|') || '(?!x)x';
// Test data in the live catalog (scenes avoid filming it).
const TEST_DATA_SOURCE = mask.test_data_patterns.filter(Boolean).join('|') || '(?!x)x';

// Hold per line id: voice durations (TTS_DIR/durations.json) when the voice exists, else shot holds (SHOT_HOLDS json,
// written by the product-explorer as 04_Workflow_Documentation/shots.json) so footage can be captured before the voice (SOP order).
let _holds = null, _holdsKey = null;
function holds() {
  const key = `${process.env.SHOT_HOLDS}|${process.env.TTS_DIR}`;
  if (_holds && _holdsKey === key) return _holds;
  _holds = {}; _holdsKey = key;
  for (const f of [process.env.SHOT_HOLDS, process.env.TTS_DIR && `${process.env.TTS_DIR}/durations.json`]) {
    if (!f || !fs.existsSync(f)) continue;
    const d = JSON.parse(fs.readFileSync(f, 'utf8')); for (const [k, v] of Object.entries(d)) _holds[k] = typeof v === 'number' ? v : (v.seconds ?? v.hold ?? 3);
  }
  return _holds;
}

// Recording manifest for the "recording completeness" gate: 05_Screen_Recordings/recordings.json
function manifest(name, entry) {
  const f = path.join(project.paths.recordings, 'recordings.json');
  let m = {}; try { m = JSON.parse(fs.readFileSync(f, 'utf8')); } catch {}
  m[name] = entry; fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(m, null, 1));
}

let _ff;
const FF = () => _ff || (_ff = cp.execSync(`${project.python} -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"`).toString().trim());

async function start(name, { live = false } = {}) {
  let browser, ctx, page;
  const { width: VW, height: VH } = project.viewport;
  const RAW = project.paths.raw; const ERR = project.paths.review_errors;
  if (live) {
    requireRealMask();
    browser = await chromium.connectOverCDP(project.cdp_url);
    ctx = browser.contexts()[0];
    page = ctx.pages().find(p => p.url().includes(project.portal_match));
    if (!page) throw new Error(`No signed-in tab for ${project.portal_match} found on ${project.cdp_url} (sign in manually first; see README)`);
    await page.addInitScript(OVERLAY); await page.evaluate(OVERLAY);
    const s = await ctx.newCDPSession(page);
    await s.send('Emulation.setDeviceMetricsOverride', { width: VW, height: VH, deviceScaleFactor: 1, mobile: false });
    page.__emu = s;
  } else {
    browser = await chromium.launch({ executablePath: project.chrome_path, headless: true });
    ctx = await browser.newContext({ viewport: { width: VW, height: VH } });
    await ctx.addInitScript(OVERLAY);
    page = await ctx.newPage();
  }
  fs.mkdirSync(RAW, { recursive: true });
  const fdir = `${RAW}/${name}_frames`; fs.rmSync(fdir, { recursive: true, force: true }); fs.mkdirSync(fdir, { recursive: true });
  const cdp = await ctx.newCDPSession(page); const frames = []; let n = 0;
  let paused = false, gap = 0, pausedAt = 0;            // gap = total paused seconds (wall clock)
  const now = () => Date.now() / 1000;
  cdp.on('Page.screencastFrame', f => {
    cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
    if (paused) return;
    const file = `${fdir}/f${String(n++).padStart(6, '0')}.jpg`;
    fs.writeFileSync(file, Buffer.from(f.data, 'base64')); frames.push({ file, t: now() - gap });
  });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: VW, maxHeight: VH });
  const t0 = now(); const marks = []; const errors = [];
  const api = {
    page, misses: [],
    mark: label => marks.push({ label, t: +(now() - gap - t0).toFixed(2) }),
    // Narration sync: marks line start, runs the on-screen action, then holds until the voice line (plus a breath) is done.
    async say(id, action, breath = 450) {
      const D = holds();
      api.mark(id); const s0 = Date.now(); const g0 = gap;
      // Error rule: any action failure, selector miss, or VISIBLE error text stops the scene (logged to review/errors).
      const miss0 = api.misses.length; let err = null;
      if (action) { try { await action(); } catch (e) { err = 'action failed: ' + e.message.split('\n')[0]; } }
      if (!err && api.misses.length > miss0) err = 'selector not found: ' + api.misses.slice(miss0).join(' ; ');
      if (!err) err = await page.evaluate(src => { const re = new RegExp(src); const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        for (let n; (n = w.nextNode());) { if (!re.test(n.nodeValue)) continue; const e = n.parentElement; if (!e) continue; const b = e.getBoundingClientRect(); const cs = getComputedStyle(e); if (b.width && b.height && b.top < innerHeight && b.bottom > 0 && b.left < innerWidth && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity !== 0) return 'visible error text: ' + n.nodeValue.trim().slice(0, 160); } return null; }, ERROR_SOURCE).catch(() => null);
      if (err) await api.stop(id, err);
      const leak = await page.evaluate(src => { const s = document.body.innerText + ' ' + [...document.querySelectorAll('input,textarea')].map(i => i.value).join(' '); const m = s.match(new RegExp(src, 'im')); return m && m[0]; }, LEAK_SOURCE).catch(() => null);
      if (leak) console.log('  IDENTITY LEAK during', id, ':', leak);
      // Paused (cut) time during the action doesn't count as on-screen time.
      if (D[id] == null) console.log('   ', id, 'has no voice duration or shot hold: holding 3 s');
      const left = (D[id] ?? 3) * 1000 + breath - (Date.now() - s0) + (gap - g0) * 1000;
      if (left > 0) await page.waitForTimeout(left); else console.log('  ', id, 'action overran voice by', (-left / 1000).toFixed(1), 's');
    },
    // Error rule: log to <qa>/errors/errors.json with a screenshot, then stop the scene (the runner moves on).
    async stop(id, err) {
      fs.mkdirSync(ERR, { recursive: true }); const lf = `${ERR}/errors.json`;
      let log = []; try { log = JSON.parse(fs.readFileSync(lf, 'utf8')); } catch {}
      const k = log.filter(x => x.scene === name).length + 1; const shot = `${ERR}/${name}_${k}.png`;
      await page.screenshot({ path: shot }).catch(() => {});
      log.push({ scene: name, line: id, url: page.url(), error: err, screenshot: path.relative(project._dir, shot), time: new Date().toISOString() }); fs.writeFileSync(lf, JSON.stringify(log, null, 1));
      errors.push(err); console.log('  STOP scene', name, 'at', id, '->', err);
      const e = new Error('SCENE STOPPED: ' + err); e.stop = true; throw e;
    },
    // Masked reference screenshot for documentation (SOP stage 05): <screenshots>/<scene>_<label>.png
    async snap(label) { const d = project.paths.screenshots; fs.mkdirSync(d, { recursive: true }); const f = `${d}/${name}_${label}.png`; await page.screenshot({ path: f }).catch(() => {}); return f; },
    wait: ms => page.waitForTimeout(ms),
    pause: async () => { if (paused) return; paused = true; pausedAt = now(); },
    resume: async () => { if (paused) { gap += now() - pausedAt; paused = false; } await page.waitForTimeout(150); },
    async moveTo(sel, hold = 800) {
      const el = typeof sel === 'string' ? page.locator(sel).first() : sel; const tm0 = Date.now();
      await el.scrollIntoViewIfNeeded({ timeout: 2500 }).catch(() => {});
      const b = await el.boundingBox({ timeout: 2500 }).catch(() => null); if (!b) { console.log('  (no box for', String(sel), ')'); api.misses.push(String(sel).slice(0, 120)); return null; }
      const x = b.x + Math.min(b.width / 2, 70), y = b.y + b.height / 2;
      await page.evaluate(([x, y]) => { window.__cur.style.left = x + 'px'; window.__cur.style.top = y + 'px'; }, [x, y]);
      marks.push({ label: 'cur', t: +(now() - gap - t0 + 0.35).toFixed(2), x: Math.round(x), y: Math.round(y) });
      await page.mouse.move(x, y, { steps: 10 });
      if (process.env.REC_DEBUG && Date.now() - tm0 > 700) console.log('    slow moveTo', String(sel).slice(0, 60), Date.now() - tm0, 'ms');
      await page.waitForTimeout(hold);
      return { x, y };
    },
    async click(sel, hold = 700, mhold = 800) {
      const el = typeof sel === 'string' ? page.locator(sel).first() : sel;
      const info = await el.evaluate(e => { const b = e.closest('button,[role=button],input[type=submit],input[type=button],a') || e;
        return { tag: b.tagName.toLowerCase(), type: (b.getAttribute('type') || '').toLowerCase(), role: b.getAttribute('role') || '', href: b.getAttribute('href') || '',
          label: ((b.innerText || b.value || '') + ' ' + (b.getAttribute('aria-label') || '') + ' ' + (b.getAttribute('title') || '')).trim() }; }, null, { timeout: 2500 }).catch(() => null);
      if (info) {
        const isButton = info.tag === 'button' || info.role === 'button' || (info.tag === 'input' && /submit|button/.test(info.type)) || info.type === 'submit';
        if ((isButton && NEVER_CLICK.test(info.label)) || NEVER_HREF.test(info.href))
          await api.stop('click', `SAFETY: refused to click "${info.label.slice(0, 60)}" (never-click rule; hover it instead)`);
      }
      const p = await api.moveTo(el, mhold); if (!p) return false; await page.evaluate(([x, y]) => window.__ripple(x, y), [p.x, p.y]); await page.mouse.click(p.x, p.y); await page.waitForTimeout(hold); return true;
    },
    async type(sel, text, delay = 85, fast = false) { await (fast ? api.click(sel, 250, 350) : api.click(sel)); await page.keyboard.press('Control+A'); await page.keyboard.type(text, { delay }); await page.waitForTimeout(400); },
    async scroll(dy, steps = 24, hold = 800) { marks.push({ label: 'scroll', t: +(now() - gap - t0).toFixed(2) }); await page.mouse.move(VW * 0.6, VH / 2); for (let i = 0; i < steps; i++) { await page.mouse.wheel(0, dy / steps); await page.waitForTimeout(25); } await page.waitForTimeout(hold); },
    async finish() {
      if (paused) { gap += now() - pausedAt; paused = false; } else await page.waitForTimeout(400);
      await cdp.send('Page.stopScreencast').catch(() => {});
      const tEnd = now() - gap;
      if (live) { await page.__emu.send('Emulation.clearDeviceMetricsOverride').catch(() => {}); } else { await ctx.close(); await browser.close(); }
      if (!frames.length) { console.log('  no frames captured for', name); fs.rmSync(fdir, { recursive: true, force: true }); return; }
      // The screencast only emits on change: if the page was static after the first resume, extend the first frame back to the first line mark.
      const firstMark = marks.find(m => m.label !== 'cur' && m.label !== 'scroll');
      if (firstMark && t0 + firstMark.t - 0.8 < frames[0].t) frames[0].t = t0 + firstMark.t - 0.8;
      let list = 'ffconcat version 1.0\n';
      frames.forEach((f, i) => { const nx = i + 1 < frames.length ? frames[i + 1].t : tEnd; list += `file '${path.resolve(f.file).replace(/\\/g, '/')}'\nduration ${Math.max(0.001, nx - f.t).toFixed(4)}\n`; });
      list += `file '${path.resolve(frames[frames.length - 1].file).replace(/\\/g, '/')}'\n`;
      fs.writeFileSync(`${RAW}/${name}.ffconcat`, list);
      cp.execFileSync(FF(), ['-y', '-loglevel', 'error', '-safe', '0', '-f', 'concat', '-i', `${RAW}/${name}.ffconcat`, '-vf', `fps=30,scale=${VW}:${VH},format=yuv420p`, '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', `${RAW}/${name}.mp4`]);
      const shift = t0 - frames[0].t;
      const m2 = marks.map(m => ({ ...m, t: +(m.t + shift).toFixed(2) }));
      fs.writeFileSync(`${RAW}/${name}.marks.json`, JSON.stringify(m2, null, 1));
      fs.rmSync(fdir, { recursive: true, force: true }); fs.rmSync(`${RAW}/${name}.ffconcat`);
      manifest(name, { file: path.relative(project._dir, `${RAW}/${name}.mp4`), seconds: +(tEnd - frames[0].t).toFixed(1), live,
        lines: m2.filter(m => m.label !== 'cur' && m.label !== 'scroll').map(m => m.label), errors, recorded: new Date().toISOString() });
      console.log(`saved ${RAW}/${name}.mp4`, frames.length, 'frames, dur', (tEnd - frames[0].t).toFixed(1), 's', JSON.stringify(m2.filter(m => m.label !== 'cur').map(m => m.label + '@' + m.t)));
    },
  };
  return api;
}

// Shared scene helpers ----------------------------------------------------------------------------------
// Navigate off-camera (paused) and only resume once the page has fully loaded; retries slow backends.
const go = async (r, urlPath, ready, { stay = false, settle = 1500 } = {}) => {
  await r.pause();
  for (let i = 0; i < 4; i++) {
    await r.page.goto(/^https?:/.test(urlPath) ? urlPath : project.url + urlPath, { waitUntil: 'load' }).catch(() => {});
    try { if (ready) await r.page.getByText(ready).first().waitFor({ timeout: 25000 }); if (await r.page.getByText(/^Loading/).first().isVisible().catch(() => false)) await r.page.waitForTimeout(4000); break; } catch { console.log('  reload', urlPath); }
  }
  await r.wait(settle); if (stay) return; await r.resume(); await r.wait(900);
};
const btn = (p, name, exact = true) => p.getByRole('button', { name, exact }).first();

module.exports = { start, go, btn, OVERLAY, LEAK_SOURCE, IDENTITY_SOURCE, TEST_DATA_SOURCE, ERROR_SOURCE, NEVER_CLICK, NEVER_HREF, project, mask };

if (require.main === module) {
  // Self-test: config + overlay only. Never touches a browser.
  new Function(OVERLAY); // parses (does not run) the page script: catches syntax errors in the injected mask
  new RegExp(LEAK_SOURCE, 'im'); new RegExp(IDENTITY_SOURCE, 'im'); new RegExp(ERROR_SOURCE); for (const t of mask.text) new RegExp(t.pattern, t.flags || '');
  for (const s of mask.hide_text_patterns) new RegExp(s, 'i');
  for (const [lab, want] of [['Save', true], ['Apply Now', true], ['Log out', true], ['View Program', false], ['Profile Setup', false]])
    if (NEVER_CLICK.test(lab) !== want) throw new Error('NEVER_CLICK self-test failed on ' + lab);
  console.log('rec-lib OK');
  console.log('  project        :', project._slug, '->', path.relative(ROOT, project._file));
  console.log('  mask config    :', path.relative(ROOT, mask._file), mask._example ? '(EXAMPLE: placeholders only, live recording is blocked)' : '');
  console.log('  product        :', project.url || '(no product_url yet)', '| CDP', project.cdp_url, '| brand', project.brand.name);
  console.log('  never-click    :', NEVER_CLICK_WORDS.length, 'labels (+ logout/delete links)');
  console.log('  mask rules     :', mask.text.length, 'text,', Object.keys(mask.values).length, 'values,', mask.leak_patterns.length, 'leak patterns; overlay', OVERLAY.length, 'chars');
}
