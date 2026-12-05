"""Shared project loader for every Python tool (voice, editor, prompter, canva, tools/).

A *project* is one product + role + audience production, kept in projects/<slug>/ with the SOP folder layout:

  00_Project_Config/project.config.json   brief + technical settings (committed, never secrets)
  00_Project_Config/status.json           stage tracker + approval gates (tools/project.py)
  01_Product_Access/                      ACCESS.md (no passwords), mask.config.json (gitignored), redact/ (gitignored)
  02_Branding_Assets/                     logo, fonts, intro/outro references
  03_Feature_Inventory/                   exploration report, feature inventory, discrepancies, inputs/ (gitignored)
  04_Workflow_Documentation/              workflows / user guide, SHOTLIST.md, shots.json
  05_Screen_Recordings/                   scenes/<video>.scenes.js (committed), raw/ + record/ (gitignored media)
  06_Screenshots/                         exploration + reference screenshots (gitignored)
  07_Script_Storyboard/                   <video>.json scripts, STORYBOARD.md
  08_Voiceover/<video>/                   one mp3 per line + durations.json (gitignored)
  09_Video_Editing/                       timelines/<video>.timeline.json (committed), out/ + canva/ (generated)
  10_Final_Exports/                       approved exports + EXPORT_LOG.md
  11_QA_Reports/                          REVIEW.md, media_check reports, errors/, frames/

Active project: env VIDEO_PROJECT (tools set it from --project), else the slug in projects/.active
(`python tools/project.py use <slug>`). Paths inside the config are relative to the project folder;
load_project() returns them resolved to absolute paths.

Python tools import it via:  sys.path.insert(0, str(ROOT / 'config')); from project_config import load_project, ROOT
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / 'projects'
TEMPLATE = PROJECTS / '_template'

LAYOUT = {
    'config_dir': '00_Project_Config',
    'access': '01_Product_Access',
    'redact': '01_Product_Access/redact',
    'brand': '02_Branding_Assets',
    'inventory': '03_Feature_Inventory',
    'workflows': '04_Workflow_Documentation',
    'recordings': '05_Screen_Recordings',
    'raw': '05_Screen_Recordings/raw',
    'manual': '05_Screen_Recordings/record',
    'scenes': '05_Screen_Recordings/scenes',
    'screenshots': '06_Screenshots',
    'scripts': '07_Script_Storyboard',
    'voice': '08_Voiceover',
    'editing': '09_Video_Editing',
    'timelines': '09_Video_Editing/timelines',
    'edit': '09_Video_Editing/out',
    'canva': '09_Video_Editing/canva',
    'exports': '10_Final_Exports',
    'qa': '11_QA_Reports',
    'review_errors': '11_QA_Reports/errors',
    'frames': '11_QA_Reports/frames',
}

# SOP section 3: twelve fixed stages, and section 6: five mandatory human approval gates.
STAGES = [
    ('01', 'init', 'Project initialization'),
    ('02', 'inputs', 'Input collection'),
    ('03', 'explore', 'Product exploration'),
    ('04', 'inventory', 'Feature inventory and workflow mapping'),
    ('05', 'record', 'Screen recording'),
    ('06', 'script', 'Video concept and storyboard'),
    ('07', 'script_approval', 'Human approval: script'),
    ('08', 'voice', 'Voiceover'),
    ('09', 'edit', 'Video editing and assembly'),
    ('10', 'qa', 'Quality assurance'),
    ('11', 'export', 'Final approval and export'),
    ('12', 'archive', 'Project archiving and reuse'),
]
GATES = {
    'inventory': 'Feature inventory approval (before recording)',
    'recording': 'Screen recording completeness approval (before scripting is final)',
    'script': 'Script and storyboard approval (before voiceover)',
    'voiceover': 'Voiceover approval (before the final edit)',
    'final': 'Final video approval (before export and archive)',
}

DEFAULT_BRAND = {
    'name': 'Product', 'logo': None, 'font': str(ROOT / 'assets' / 'fonts' / 'Outfit-VF.ttf'), 'font_css': 'Outfit',
    'primary': '#9CC145', 'dark': '#2E2728', 'accent': '#E6F6C4', 'text': '#FFFFFF',
}
DEFAULT_VOICE = {'provider': 'edge', 'edge_voice': 'en-US-AndrewMultilingualNeural', 'rate': '+2%'}


def active_slug():
    s = os.environ.get('VIDEO_PROJECT', '').strip()
    if not s and (PROJECTS / '.active').exists():
        s = (PROJECTS / '.active').read_text(encoding='utf-8').strip()
    return s or None


def project_dir(slug=None):
    slug = slug or active_slug()
    if not slug:
        raise SystemExit('No active project. Create or pick one first:\n'
                         '  python tools/project.py new <slug>      (new production from projects/_template)\n'
                         '  python tools/project.py use <slug>      (switch)\n'
                         'or pass --project <slug> / set VIDEO_PROJECT.')
    d = PROJECTS / slug
    if not (d / LAYOUT['config_dir'] / 'project.config.json').exists():
        raise SystemExit(f'project "{slug}" not found: {d / LAYOUT["config_dir"] / "project.config.json"} is missing')
    return d


def set_project_from_args(argv=None):
    """Lets any tool accept `--project <slug>` anywhere in its argv (removed before argparse sees it)."""
    import sys
    argv = sys.argv if argv is None else argv
    if '--project' in argv:
        i = argv.index('--project')
        if i + 1 < len(argv):
            os.environ['VIDEO_PROJECT'] = argv[i + 1]
            del argv[i:i + 2]


def hex_rgb(h):
    h = str(h).lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _voice(project_voice, video):
    v = dict(DEFAULT_VOICE)
    for src in (project_voice, video.get('voice')):
        if isinstance(src, dict):
            v.update(src)
        elif isinstance(src, str) and src:      # legacy: "voice": "<edge voice name>"
            v.update({'provider': 'edge', 'edge_voice': src})
    if video.get('rate'):
        v['rate'] = video['rate']
    return v


def load_project(slug=None):
    d = project_dir(slug)
    f = d / LAYOUT['config_dir'] / 'project.config.json'
    p = json.loads(f.read_text(encoding='utf-8'))
    p['_file'] = str(f)
    p['_dir'] = str(d)
    p['_slug'] = d.name
    p['url'] = (p.get('product_url') or p.get('portal_url') or '').rstrip('/')
    p['portal_url'] = p['url']
    paths = dict(LAYOUT); paths.update(p.get('paths') or {})
    p['paths'] = {k: str((d / v).resolve()) for k, v in paths.items()}
    brand = dict(DEFAULT_BRAND); brand.update(p.get('brand') or {})
    for k in ('logo', 'font'):
        if brand.get(k) and not Path(brand[k]).is_absolute():
            brand[k] = str((d / brand[k]).resolve())
    if brand.get('font') and not Path(brand['font']).exists():
        brand['font'] = DEFAULT_BRAND['font']
    p['brand'] = brand
    vids = {}
    for name, v in (p.get('videos') or {}).items():
        v = dict(v)
        v.setdefault('type', 'tutorial')
        v.setdefault('script', f"{LAYOUT['scripts']}/{name}.json")
        v.setdefault('tts_dir', f"{LAYOUT['voice']}/{name}")
        v.setdefault('timeline', f"{LAYOUT['timelines']}/{name}.timeline.json")
        v.setdefault('scenes', f"{LAYOUT['scenes']}/{name}.scenes.js")
        for k in ('script', 'tts_dir', 'timeline', 'scenes'):
            v[k] = str((d / v[k]).resolve())
        v['voice_cfg'] = _voice(p.get('voice'), v)
        v.setdefault('respell', {})
        v['respell'] = {**(p.get('respell') or {}), **v['respell']}
        vids[name] = v
    p['videos'] = vids
    return p


def video_cfg(name, slug=None):
    p = load_project(slug)
    v = p['videos'].get(name)
    if not v:
        raise SystemExit(f'video "{name}" is not defined in {p["_file"]} -> videos (have: {", ".join(p["videos"]) or "none"})')
    return v


def mask_file(slug=None):
    d = project_dir(slug) / LAYOUT['access']
    for name in ('mask.config.json', 'mask.config.example.json'):
        if (d / name).exists():
            return d / name, name.endswith('example.json')
    return TEMPLATE / LAYOUT['access'] / 'mask.config.example.json', True


# ------------------------------------------------------------------------------------------ approval gates
def status_file(slug=None):
    return project_dir(slug) / LAYOUT['config_dir'] / 'status.json'


def load_status(slug=None):
    f = status_file(slug)
    if f.exists():
        return json.loads(f.read_text(encoding='utf-8'))
    return {'stages': {}, 'approvals': {}, 'blockers': [], 'log': []}


def save_status(st, slug=None):
    status_file(slug).write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding='utf-8')


def gate_approved(gate, video=None, slug=None):
    a = load_status(slug).get('approvals', {})
    return bool(a.get(gate) or (video and a.get(f'{gate}:{video}')))


def require_gate(gate, video=None, what='this step', slug=None):
    """SOP section 6: tools refuse to run past an unapproved gate. ALLOW_UNGATED=1 overrides for dry runs only."""
    if gate_approved(gate, video, slug):
        return
    msg = (f'APPROVAL GATE "{gate}" not approved{" for " + video if video else ""}: {GATES[gate]}.\n'
           f'{what} is blocked until the project owner approves. Record it with:\n'
           f'  python tools/project.py approve {gate}{" --video " + video if video else ""} --by "<name>" --note "..."')
    if os.environ.get('ALLOW_UNGATED'):
        print('WARNING (ALLOW_UNGATED set, test run only):', msg.splitlines()[0])
        return
    raise SystemExit(msg)
