// Generic scene runner (SOP stage 05): records the scenes of one video of the active project.
// Usage (from the repo root):
//   node recorder/rec-scenes.js <video> [scene ...] [--project <slug>] [--retake]
//   node recorder/rec-scenes.js <video> --list
// Scenes live in projects/<slug>/05_Screen_Recordings/scenes/<video>.scenes.js (path overridable per video: "scenes"):
//   module.exports = ({ go, btn, project, mask, video, TEST_DATA_SOURCE }) => ({ scenes: {
//     dashboard: { name: '04_dashboard', live: true, async run(r, p) { await go(r, '/dashboard', 'Welcome'); await r.say('d1', ...); } },
//     signup:    { live: false, async run(r, p) { ... } },          // public page, fresh headless browser, never submits
//   } });
// Rules enforced here: the inventory gate must be approved; one take per scene (an existing take is never overwritten
// unless --retake is given after the owner asked for it); any scene error is logged and the runner moves on.
const fs = require('fs');
const path = require('path');
const { project, mask, videoCfg, requireGate } = require('./config');

const args = process.argv.slice(2);
const flags = new Set(args.filter(a => a.startsWith('--')));
const [video, ...want] = args.filter(a => !a.startsWith('--'));
if (!video) { console.log('usage: node recorder/rec-scenes.js <video> [scene ...] [--project <slug>] [--retake] [--list]'); process.exit(1); }
const v = videoCfg(video);
process.env.TTS_DIR = process.env.TTS_DIR || v.tts_dir;
const shots = path.join(project.paths.workflows, 'shots.json');
if (!process.env.SHOT_HOLDS && fs.existsSync(shots)) process.env.SHOT_HOLDS = shots;
const lib = require('./rec-lib');

if (!fs.existsSync(v.scenes)) {
  console.log(`no scene file for "${video}": ${path.relative(process.cwd(), v.scenes)}\nCopy projects/_template/05_Screen_Recordings/scenes/example.scenes.js and write the scenes from SHOTLIST.md.`);
  process.exit(1);
}
const { scenes } = require(v.scenes)({ ...lib, video, project, mask });

(async () => {
  if (flags.has('--list')) { for (const [k, s] of Object.entries(scenes)) console.log(k.padEnd(18), s.live ? 'live  ' : 'public', s.name || `${video}_${k}`); process.exit(0); }
  requireGate('inventory', video, 'Screen recording');
  const names = want.length ? want : Object.keys(scenes);
  const voiced = fs.existsSync(path.join(process.env.TTS_DIR, 'durations.json'));
  console.log(`project ${project._slug} | video ${video} | holds from ${voiced ? 'voice durations' : process.env.SHOT_HOLDS ? 'shots.json (capture before voice)' : 'defaults (3 s)'}`);
  const summary = [];
  for (const n of names) {
    const sc = scenes[n];
    if (!sc) { console.log('unknown scene', n, '- choose from', Object.keys(scenes).join(', ')); continue; }
    const out = sc.name || `${video}_${n}`;
    const mp4 = path.join(project.paths.raw, `${out}.mp4`);
    if (fs.existsSync(mp4) && !flags.has('--retake')) { console.log(`== skip ${n}: ${path.relative(project._dir, mp4)} exists (one take per scene; --retake only after owner approval)`); summary.push([n, 'kept existing take']); continue; }
    console.log('== scene', n, '->', out, sc.live ? '(live, signed-in Chrome)' : '(public, headless)');
    let r;
    try { r = await lib.start(out, { live: !!sc.live }); } catch (e) { console.log('SCENE ERROR', n, e.message.split('\n')[0]); summary.push([n, 'could not start: ' + e.message.split('\n')[0]]); if (sc.live) break; continue; }
    let status = 'ok';
    try { await sc.run(r, r.page); } catch (e) { status = (e.stop ? 'STOPPED: ' : 'SCENE ERROR: ') + e.message.split('\n')[0]; console.log(status); }
    await r.finish();
    summary.push([n, status]);
  }
  console.log('\nsummary'); for (const [n, s] of summary) console.log(' ', n.padEnd(18), s);
  process.exit(0);
})().catch(e => { console.error(e.message); process.exit(1); });
