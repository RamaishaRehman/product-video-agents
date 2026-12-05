// Loads the active project (projects/<slug>/00_Project_Config/project.config.json) and its privacy mask
// (projects/<slug>/01_Product_Access/mask.config.json). Mirrors config/project_config.py.
// Active project: env VIDEO_PROJECT (or `--project <slug>` on any recorder command), else projects/.active.
// Paths in the config are relative to the project folder; they are returned resolved to absolute paths.
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const PROJECTS = path.join(ROOT, 'projects');
const TEMPLATE = path.join(PROJECTS, '_template');

const LAYOUT = {
  config_dir: '00_Project_Config', access: '01_Product_Access', redact: '01_Product_Access/redact', brand: '02_Branding_Assets',
  inventory: '03_Feature_Inventory', workflows: '04_Workflow_Documentation', recordings: '05_Screen_Recordings',
  raw: '05_Screen_Recordings/raw', manual: '05_Screen_Recordings/record', scenes: '05_Screen_Recordings/scenes',
  screenshots: '06_Screenshots', scripts: '07_Script_Storyboard', voice: '08_Voiceover', editing: '09_Video_Editing',
  timelines: '09_Video_Editing/timelines', edit: '09_Video_Editing/out', canva: '09_Video_Editing/canva',
  exports: '10_Final_Exports', qa: '11_QA_Reports', review_errors: '11_QA_Reports/errors', frames: '11_QA_Reports/frames',
};
const GATES = {
  inventory: 'Feature inventory approval (before recording)',
  recording: 'Screen recording completeness approval',
  script: 'Script and storyboard approval (before voiceover)',
  voiceover: 'Voiceover approval (before the final edit)',
  final: 'Final video approval (before export and archive)',
};
const DEFAULT_BRAND = { name: 'Product', logo: null, font: path.join(ROOT, 'assets/fonts/Outfit-VF.ttf'), font_css: 'Outfit', primary: '#9CC145', dark: '#2E2728', accent: '#E6F6C4', text: '#FFFFFF' };

// `--project <slug>` anywhere on the command line selects the project (and is removed from argv).
const ai = process.argv.indexOf('--project');
if (ai > 1 && process.argv[ai + 1]) { process.env.VIDEO_PROJECT = process.argv[ai + 1]; process.argv.splice(ai, 2); }

function activeSlug() {
  let s = (process.env.VIDEO_PROJECT || '').trim();
  const f = path.join(PROJECTS, '.active');
  if (!s && fs.existsSync(f)) s = fs.readFileSync(f, 'utf8').trim();
  return s || null;
}

function projectDir() {
  const slug = activeSlug();
  if (!slug) throw new Error('No active project. Run `python tools/project.py new <slug>` or `python tools/project.py use <slug>`, or pass --project <slug>.');
  const d = path.join(PROJECTS, slug);
  if (!fs.existsSync(path.join(d, LAYOUT.config_dir, 'project.config.json'))) throw new Error(`project "${slug}" not found (${path.join(d, LAYOUT.config_dir, 'project.config.json')} missing)`);
  return d;
}

const defaultChrome = () => ({
  win32: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  darwin: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
}[process.platform] || '/usr/bin/google-chrome');

function loadProject() {
  const dir = projectDir();
  const file = path.join(dir, LAYOUT.config_dir, 'project.config.json');
  const p = JSON.parse(fs.readFileSync(file, 'utf8'));
  const abs = rel => (rel && !path.isAbsolute(rel) ? path.resolve(dir, rel) : rel);
  p._file = file; p._dir = dir; p._slug = path.basename(dir);
  p.url = String(p.product_url || p.portal_url || '').replace(/\/+$/, '');
  p.portal_url = p.url;
  p.portal_match = p.portal_match || (p.url ? new URL(p.url).host : '');
  p.cdp_port = Number(p.cdp_port || 9333);
  p.cdp_url = `http://127.0.0.1:${p.cdp_port}`;
  p.chrome_path = p.chrome_path || defaultChrome();
  p.python = process.env.PYTHON || p.python || (process.platform === 'win32' ? 'python' : 'python3');
  p.viewport = p.viewport || { width: 1920, height: 1080 };
  const paths = { ...LAYOUT, ...(p.paths || {}) };
  p.paths = Object.fromEntries(Object.entries(paths).map(([k, v]) => [k, abs(v)]));
  p.brand = { ...DEFAULT_BRAND, ...(p.brand || {}) };
  for (const k of ['logo', 'font']) if (p.brand[k]) p.brand[k] = abs(p.brand[k]);
  if (!p.brand.font || !fs.existsSync(p.brand.font)) p.brand.font = DEFAULT_BRAND.font;   // same fallback as project_config.py
  if (p.brand.logo && !fs.existsSync(p.brand.logo)) p.brand.logo = null;                // no broken image on cards
  const vids = {};
  for (const [name, v0] of Object.entries(p.videos || {})) {
    const v = { type: 'tutorial', script: `${LAYOUT.scripts}/${name}.json`, tts_dir: `${LAYOUT.voice}/${name}`,
      timeline: `${LAYOUT.timelines}/${name}.timeline.json`, scenes: `${LAYOUT.scenes}/${name}.scenes.js`, ...v0 };
    for (const k of ['script', 'tts_dir', 'timeline', 'scenes']) v[k] = abs(v[k]);
    vids[name] = v;
  }
  p.videos = vids;
  // Product-specific never-click labels are added to the framework list (rec-lib.js NEVER_CLICK).
  p.never_click = [...(p.safety?.never_click || [])];
  return p;
}

function loadMask(dir) {
  const access = path.join(dir, LAYOUT.access);
  let file = [path.join(access, 'mask.config.json'), path.join(access, 'mask.config.example.json')].find(f => fs.existsSync(f))
    || path.join(TEMPLATE, LAYOUT.access, 'mask.config.example.json');
  const example = !file.endsWith(`${path.sep}mask.config.json`);
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  const m = { text: [], values: {}, initials: {}, placeholder_names: [], leak_patterns: [], test_data_patterns: [], hide_text_patterns: [], error_patterns: [], ...data };
  m.persona = { full_name: 'Alex Morgan', first_name: 'Alex', last_name: 'Morgan', initials: 'AM', email: 'alex.morgan@example.com', phone: '5550100', ...(m.persona || {}) };
  m._file = file; m._example = example;
  return m;
}

const project = loadProject();
const mask = loadMask(project._dir);

// Live recording against the real product needs the real mask list. The example file only holds placeholders.
function requireRealMask() {
  if (mask._example && !process.env.ALLOW_EXAMPLE_MASK) {
    throw new Error(`${path.relative(ROOT, path.join(project._dir, LAYOUT.access, 'mask.config.json'))} is missing. Copy mask.config.example.json next to it and fill in the ` +
      'real identity strings of the signed-in account before recording the live product (ALLOW_EXAMPLE_MASK=1 overrides for public pages only).');
  }
}

function videoCfg(name) {
  const v = project.videos[name];
  if (!v) throw new Error(`video "${name}" is not defined in ${path.relative(ROOT, project._file)} -> videos (have: ${Object.keys(project.videos).join(', ') || 'none'})`);
  return v;
}

function loadStatus() {
  const f = path.join(project._dir, LAYOUT.config_dir, 'status.json');
  try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return { approvals: {} }; }
}

// SOP section 6: refuse to run past an unapproved gate (ALLOW_UNGATED=1 for test runs only).
function requireGate(gate, video, what = 'this step') {
  const a = loadStatus().approvals || {};
  if (a[gate] || (video && a[`${gate}:${video}`])) return;
  const msg = `APPROVAL GATE "${gate}" not approved${video ? ' for ' + video : ''}: ${GATES[gate]}. ${what} is blocked.\n` +
    `Record the owner's approval with: python tools/project.py approve ${gate}${video ? ' --video ' + video : ''} --by "<name>"`;
  if (process.env.ALLOW_UNGATED) { console.log('WARNING (ALLOW_UNGATED, test run only):', msg.split('\n')[0]); return; }
  throw new Error(msg);
}

module.exports = { ROOT, PROJECTS, LAYOUT, GATES, project, mask, requireRealMask, videoCfg, requireGate, loadStatus };
