// Keeps the privacy mask active in the signed-in Chrome while YOU record by hand (see RECORDING_GUIDE.md).
// Read-only: it never clicks or navigates. No fake cursor (your real cursor is recorded).
// Run (from the repo root):  node recorder/mask-keeper.js     (leave it running; Ctrl+C to stop)
const { chromium } = require('playwright-core');
const { project, requireRealMask } = require('./config');
const { OVERLAY, LEAK_SOURCE } = require('./rec-lib');
const HIDE_CURSOR = `setInterval(() => { if (window.__cur) window.__cur.style.display = 'none'; }, 30);`;

(async () => {
  requireRealMask();
  const b = await chromium.connectOverCDP(project.cdp_url);
  const ctx = b.contexts()[0];
  const hooked = new WeakSet();
  const hook = async p => {
    if (hooked.has(p)) return; hooked.add(p);
    await p.addInitScript(HIDE_CURSOR + OVERLAY).catch(() => {});
    await p.evaluate(HIDE_CURSOR + OVERLAY).catch(() => {});
  };
  for (const p of ctx.pages()) await hook(p);
  ctx.on('page', hook);
  console.log('Mask active on', ctx.pages().length, 'tab(s). Keep this window open while recording. Ctrl+C to stop.');
  setInterval(async () => {
    for (const p of ctx.pages()) {
      if (!p.url().includes(project.portal_match)) continue;
      await p.evaluate(HIDE_CURSOR + OVERLAY).catch(() => {}); // re-apply after hard reloads
      const hit = await p.evaluate(re => { const s = document.body ? document.body.innerText + ' ' + [...document.querySelectorAll('input')].map(i => i.value).join(' ') : ''; const m = s.match(new RegExp(re, 'im')); return m && m[0]; }, LEAK_SOURCE).catch(() => null);
      if (hit) console.log(new Date().toLocaleTimeString(), 'WARNING: visible on screen ->', hit, '(pause the recording and fix the mask config)');
    }
  }, 1500);
})().catch(e => { console.error(e.message); process.exit(1); });
