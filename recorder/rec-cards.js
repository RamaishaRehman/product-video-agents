// Records the branded animated cards (intro, chapter cards, CTA / end card, stage trackers) of the active project
// to <raw>/cards_<name>.mp4, styled from the project config "brand" block (logo, colours, font).
// Usage (from the repo root): node recorder/rec-cards.js [card ...] [--project <slug>]   (default: all cards)
// Cards are defined in the project config:
//   "cards": [ {"name": "00_intro", "video": "tutorial", "k": "Video tutorial", "t": "Product<br><em>Name</em>",
//               "s": "subtitle", "c": "Chip A|Chip B", "n": "01", "stages": "A|B|C", "lines": ["i1", "i2"], "ms": 3300} ]
// A card with "lines" holds until each voice line of its video ends (voice durations, else shots.json holds);
// a card without lines runs "ms" milliseconds (the editor holds the last frame to fit its narration).
const path = require('path');
const { pathToFileURL } = require('url');
const { project, videoCfg, ROOT } = require('./config');

const B = project.brand;
const hex = h => String(h || '').replace('#', '');
const brandQ = {
  primary: hex(B.primary), dark: hex(B.dark), accent: hex(B.accent), text: hex(B.text), font: B.font_css || 'Outfit',
  ...(B.font ? { fontfile: pathToFileURL(B.font).href } : {}), ...(B.logo ? { logo: pathToFileURL(B.logo).href } : { nologo: '1' }),
};
const url = q => pathToFileURL(path.join(ROOT, 'assets', 'card.html')).href + '?' + new URLSearchParams({ ...brandQ, ...q }).toString();
const CARDS = project.cards || [];

(async () => {
  const only = process.argv.slice(2).filter(a => !a.startsWith('--'));
  if (!CARDS.length) { console.log('no "cards" in', path.relative(ROOT, project._file)); process.exit(0); }
  for (const c of CARDS) {
    if (only.length && !only.includes(c.name)) continue;
    const { name, video, lines, ms, ...q } = c;
    if (video) process.env.TTS_DIR = videoCfg(video).tts_dir;
    const shots = path.join(project.paths.workflows, 'shots.json'); process.env.SHOT_HOLDS = process.env.SHOT_HOLDS || shots;
    const { start } = require('./rec-lib');
    const r = await start('cards_' + name);
    try {
      await r.page.goto(url(q), { waitUntil: 'load' }); await r.page.evaluate(() => document.fonts.ready);
      if (lines && lines.length) { await r.wait(700); for (const l of lines) await r.say(l, null, 350); await r.wait(1200); }
      else await r.wait(ms || 3300);
    } catch (e) { console.log('CARD ERROR', name, e.message.split('\n')[0]); }
    await r.finish();
  }
  process.exit(0);
})();
