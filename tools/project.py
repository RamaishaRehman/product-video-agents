"""Project coordinator CLI (SOP Agent 1: stage control, approval gates, blockers, export, archive).

usage (from the repo root):
  python tools/project.py new <slug> [--product P] [--role R] [--audience A] [--company C] [--url URL]
                                     [--video NAME:TYPE ...]      # TYPE = demo | tutorial | onboarding
  python tools/project.py use <slug>                  # make it the active project (projects/.active)
  python tools/project.py list
  python tools/project.py status [--json]             # 12 stages, 5 gates, blockers, which deliverables exist
  python tools/project.py stage <NN|key> <todo|in_progress|done|blocked|skipped> [--note "..."]
  python tools/project.py approve <gate> [--video V] --by "<name>" [--note "..."]   # only after the owner said yes
  python tools/project.py revoke <gate> [--video V]
  python tools/project.py block "<what is missing and who can fix it>"  |  unblock <n>
  python tools/project.py check                       # preflight: tools, config, access, voice, brand (SOP rule 13)
  python tools/project.py export <video>              # gate "final": copy master + SRT to 10_Final_Exports, verify
  python tools/project.py archive [--zip]             # gate "final": manifest of every production asset (stage 12)
Gates: inventory, recording, script, voiceover, final (SOP section 6). Add --project <slug> to target another project.
"""
import argparse, datetime as dt, hashlib, json, os, re, shutil, socket, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
import project_config as PC  # noqa: E402

NOW = lambda: dt.datetime.now().isoformat(timespec='seconds')
VIDEO_TYPES = {
    'demo': {'target_seconds': [120, 180], 'audience': 'decision-makers evaluating the product'},
    'tutorial': {'target_seconds': [240, 300], 'audience': 'end users learning the product step by step'},
    'onboarding': {'target_seconds': [90, 120], 'audience': 'new customers or teams adopting the product'},
}


def log(st, msg):
    st.setdefault('log', []).append({'at': NOW(), 'msg': msg})


# ------------------------------------------------------------------------------------------------ new / use / list
def cmd_new(a):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', a.slug):
        raise SystemExit('slug: lowercase letters, digits and dashes, e.g. lms-creator-demo')
    d = PC.PROJECTS / a.slug
    if d.exists():
        raise SystemExit(f'{d} already exists')
    shutil.copytree(PC.TEMPLATE, d)
    for rel in PC.LAYOUT.values():
        (d / rel).mkdir(parents=True, exist_ok=True)
    f = d / PC.LAYOUT['config_dir'] / 'project.config.json'
    cfg = json.loads(f.read_text(encoding='utf-8'))
    pr = cfg['project']; pr['slug'] = a.slug
    for k in ('product', 'role', 'audience', 'company'):
        if getattr(a, k): pr[k] = getattr(a, k)
    if a.url:
        cfg['product_url'] = a.url.rstrip('/')
        cfg['portal_match'] = re.sub(r'^https?://', '', cfg['product_url']).split('/')[0]
    if a.company or a.product:
        cfg['brand']['name'] = ' '.join(x for x in (a.company, a.product) if x)
    if a.video:
        cfg['videos'] = {}
        for spec in a.video:
            name, _, typ = spec.partition(':'); typ = typ or 'tutorial'
            if typ not in VIDEO_TYPES: raise SystemExit(f'video type must be one of {", ".join(VIDEO_TYPES)}')
            cfg['videos'][name] = {'type': typ, 'title': f"{pr.get('product', 'Product')}: {name.replace('-', ' ').title()}",
                                   'audience': VIDEO_TYPES[typ]['audience'], 'target_seconds': VIDEO_TYPES[typ]['target_seconds']}
    first = next(iter(cfg['videos']), None)
    for c in cfg.get('cards', []):
        if c.get('video') not in cfg['videos']: c['video'] = first
    f.write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    for ex in (d / PC.LAYOUT['scenes']).glob('example.scenes.js'):
        for v in cfg['videos']:
            shutil.copy(ex, ex.parent / f'{v}.scenes.js')
        ex.unlink()
    for ex in (d / PC.LAYOUT['timelines']).glob('example.timeline.json'):
        for v in cfg['videos']:
            (ex.parent / f'{v}.timeline.json').write_text(ex.read_text(encoding='utf-8').replace('"video": "example"', f'"video": "{v}"'), encoding='utf-8')
        ex.unlink()
    st = {'stages': {'01': {'status': 'in_progress', 'at': NOW()}}, 'approvals': {}, 'blockers': [], 'log': []}
    log(st, f'project created from template ({", ".join(cfg["videos"])})')
    (d / PC.LAYOUT['config_dir'] / 'status.json').write_text(json.dumps(st, indent=1), encoding='utf-8')
    (PC.PROJECTS / '.active').write_text(a.slug, encoding='utf-8')
    print(f'created {d.relative_to(ROOT)} and made it the active project.\nNext: fill 00_Project_Config/project.config.json and '
          f'INPUTS_CHECKLIST.md, then run: python tools/project.py check')


def cmd_use(a):
    PC.project_dir(a.slug)
    (PC.PROJECTS / '.active').write_text(a.slug, encoding='utf-8')
    print('active project:', a.slug)


def cmd_list(a):
    act = PC.active_slug()
    for d in sorted(PC.PROJECTS.iterdir()):
        f = d / PC.LAYOUT['config_dir'] / 'project.config.json'
        if d.name.startswith(('_', '.')) or not f.exists(): continue
        c = json.loads(f.read_text(encoding='utf-8')).get('project', {})
        print(f"{'*' if d.name == act else ' '} {d.name:<28} {c.get('product', '')} | {c.get('role', '')} | {', '.join(json.loads(f.read_text(encoding='utf-8')).get('videos', {}))}")


# ------------------------------------------------------------------------------------------------ status
def deliverables(P):
    pa = {k: Path(v) for k, v in P['paths'].items()}
    out = [
        ('03', 'exploration report', pa['inventory'] / 'EXPLORATION_REPORT.md'),
        ('03', 'exploration data', pa['inventory'] / 'exploration.json'),
        ('04', 'feature inventory', pa['inventory'] / 'FEATURE_INVENTORY.md'),
        ('04', 'shot list', pa['workflows'] / 'SHOTLIST.md'),
        ('04', 'shot holds', pa['workflows'] / 'shots.json'),
        ('05', 'recordings manifest', pa['recordings'] / 'recordings.json'),
        ('06', 'storyboard', pa['scripts'] / 'STORYBOARD.md'),
    ]
    for v, c in P['videos'].items():
        out += [('05', f'{v}: scene file', Path(c['scenes'])), ('06', f'{v}: script', Path(c['script'])),
                ('08', f'{v}: voice durations', Path(c['tts_dir']) / 'durations.json'),
                ('09', f'{v}: timeline', Path(c['timeline'])), ('09', f'{v}: master', pa['edit'] / f'{v}_master.mp4'),
                ('10', f'{v}: media check', pa['qa'] / f'media_check_{v}.json')]
    out += [('10', 'QA report', pa['qa'] / 'REVIEW.md'), ('11', 'export log', pa['exports'] / 'EXPORT_LOG.md'),
            ('12', 'archive manifest', pa['exports'] / 'ARCHIVE_MANIFEST.json')]
    return out


def cmd_status(a):
    P = PC.load_project(); st = PC.load_status()
    if a.json:
        print(json.dumps({'project': P['_slug'], **st}, indent=1)); return
    pr = P.get('project', {})
    print(f"Project {P['_slug']}: {pr.get('product')} | role {pr.get('role')} | audience {pr.get('audience')}")
    print(f"Videos: {', '.join(f'{k} ({v['type']}, {v.get('target_seconds')}s)' for k, v in P['videos'].items())}\n")
    print('Stages')
    for nn, key, title in PC.STAGES:
        s = st.get('stages', {}).get(nn, {})
        print(f"  {nn} {title:<40} {s.get('status', 'todo'):<12} {s.get('note', '')}")
    print('\nApproval gates')
    ap = st.get('approvals', {})
    for g, desc in PC.GATES.items():
        hits = {k: v for k, v in ap.items() if k == g or k.startswith(g + ':')}
        print(f"  {g:<10} {'APPROVED ' + ', '.join(f'{k} by {v.get('by')} {v.get('at', '')[:10]}' for k, v in hits.items()) if hits else 'pending':<60} {desc if not hits else ''}")
    print('\nBlockers' + ('' if st.get('blockers') else ': none'))
    for i, b in enumerate(st.get('blockers', []), 1):
        print(f"  {i}. {b['text']}  ({b['at'][:10]})")
    print('\nDeliverables')
    for nn, name, p in deliverables(P):
        print(f"  {nn} {'x' if p.exists() else ' '} {name:<26} {os.path.relpath(p, P['_dir'])}")


def cmd_stage(a):
    key = {k: nn for nn, k, _ in PC.STAGES}.get(a.stage, a.stage.zfill(2))
    if key not in {nn for nn, _, _ in PC.STAGES}: raise SystemExit('unknown stage ' + a.stage)
    st = PC.load_status(); st.setdefault('stages', {})[key] = {'status': a.state, 'at': NOW(), **({'note': a.note} if a.note else {})}
    log(st, f'stage {key} -> {a.state}' + (f' ({a.note})' if a.note else '')); PC.save_status(st)
    print(f'stage {key} = {a.state}')


def cmd_approve(a):
    if a.gate not in PC.GATES: raise SystemExit(f'gate must be one of {", ".join(PC.GATES)}')
    if a.video: PC.video_cfg(a.video)
    k = f'{a.gate}:{a.video}' if a.video else a.gate
    st = PC.load_status(); st.setdefault('approvals', {})[k] = {'by': a.by, 'at': NOW(), **({'note': a.note} if a.note else {})}
    log(st, f'APPROVED {k} by {a.by}' + (f': {a.note}' if a.note else '')); PC.save_status(st)
    print(f'approved {k} ({PC.GATES[a.gate]}) by {a.by}')


def cmd_revoke(a):
    k = f'{a.gate}:{a.video}' if a.video else a.gate
    st = PC.load_status(); st.get('approvals', {}).pop(k, None); log(st, f'revoked {k}'); PC.save_status(st)
    print('revoked', k)


def cmd_block(a):
    st = PC.load_status(); st.setdefault('blockers', []).append({'text': a.text, 'at': NOW()}); log(st, 'BLOCKER: ' + a.text); PC.save_status(st)
    print('recorded blocker', len(st['blockers']))


def cmd_unblock(a):
    st = PC.load_status(); b = st.get('blockers', []).pop(int(a.n) - 1); log(st, 'resolved: ' + b['text']); PC.save_status(st)
    print('resolved:', b['text'])


# ------------------------------------------------------------------------------------------------ preflight
def cmd_check(a):
    P = PC.load_project(); rows = []
    add = lambda ok, what, fix='': rows.append((ok, what, fix))
    node = shutil.which('node')
    add(bool(node), 'Node.js', 'install Node 18+')
    if node:
        r = subprocess.run([node, '-e', "require('playwright-core')"], cwd=ROOT, capture_output=True)
        add(r.returncode == 0, 'playwright-core (browser automation)', 'npm install')
    for mod in ('imageio_ffmpeg', 'numpy', 'cv2', 'PIL', 'requests', 'edge_tts'):
        try: __import__(mod); add(True, f'python: {mod}')
        except ImportError: add(False, f'python: {mod}', 'pip install -r requirements.txt')
    chrome = P.get('chrome_path') or ''
    add(Path(chrome).exists(), f'Chrome at {chrome or "(chrome_path not set)"}', 'set chrome_path in the project config')
    url = P.get('url')
    add(bool(url) and '<' not in url, f'product_url {url or "(missing)"}', 'set product_url')
    mf, example = PC.mask_file()
    add(not example, f'privacy mask {os.path.relpath(mf, ROOT)}', 'copy mask.config.example.json to mask.config.json and fill the real strings (live recording is blocked until then)')
    acc = Path(P['paths']['access']) / 'ACCESS.md'
    add(acc.exists(), 'ACCESS.md (role, login journey, test account label; no passwords)', 'fill 01_Product_Access/ACCESS.md')
    b = P['brand']
    add(bool(b.get('logo')) and Path(b['logo']).exists(), f"brand logo {b.get('logo')}", 'put the logo in 02_Branding_Assets and set brand.logo')
    add(Path(b['font']).exists(), f"brand font {os.path.relpath(b['font'], ROOT)}")
    add(bool(P['videos']), f"videos: {', '.join(P['videos']) or 'none'}", 'define videos in the project config')
    for v, c in P['videos'].items():
        vc = c['voice_cfg']
        add(bool(vc.get('edge_voice')), f'{v}: AI voice (edge-tts) {vc.get("edge_voice")}', 'set voice.edge_voice (python voice/tts.py --list-voices)')
        add(Path(c['scenes']).exists(), f'{v}: scene file {os.path.relpath(c["scenes"], P["_dir"])}', 'written by the recorder agent from SHOTLIST.md')
        add(Path(c['timeline']).exists(), f'{v}: timeline {os.path.relpath(c["timeline"], P["_dir"])}', 'written by the editor agent')
    s = socket.socket(); s.settimeout(0.5)
    cdp = s.connect_ex(('127.0.0.1', int(P.get('cdp_port', 9333)))) == 0; s.close()
    add(cdp, f"signed-in Chrome on CDP port {P.get('cdp_port', 9333)} (only needed for live exploration/recording)",
        'the owner starts Chrome with --remote-debugging-port and signs in by hand')
    print(f"Preflight for {P['_slug']}")
    for ok, what, fix in rows:
        print(f"  {'OK     ' if ok else 'MISSING'} {what}" + ('' if ok or not fix else f'\n          -> {fix}'))
    missing = [w for ok, w, _ in rows if not ok]
    print(f"\n{len(missing)} missing" + (': report them as blockers and continue the work that does not depend on them (SOP rule 14).' if missing else '.'))


# ------------------------------------------------------------------------------------------------ export / archive
def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()


def cmd_export(a):
    P = PC.load_project(); v = PC.video_cfg(a.video)
    PC.require_gate('final', a.video, 'Final export')
    edit, exp = Path(P['paths']['edit']), Path(P['paths']['exports']); exp.mkdir(parents=True, exist_ok=True)
    src = edit / f'{a.video}_master.mp4'
    if not src.exists(): raise SystemExit(f'no master: {src} (render it first)')
    n = len(list(exp.glob(f"{P['_slug']}_{a.video}_v*.mp4"))) + 1
    base = f"{P['_slug']}_{a.video}_v{n}_{dt.date.today():%Y%m%d}"
    dst = exp / f'{base}.mp4'; shutil.copy2(src, dst)
    srt = edit / f'{a.video}.srt'
    if srt.exists(): shutil.copy2(srt, exp / f'{base}.srt')
    sys.path.insert(0, str(ROOT / 'tools')); import media_check as MC
    f = P.get('project', {}).get('format') or {}
    res = MC.check(dst, exp / f'{base}.srt' if srt.exists() else False, v.get('target_seconds'),
                   {'width': f.get('width', 1920), 'height': f.get('height', 1080), 'fps': f.get('fps', 30)})
    fails = [r for r in res if r['level'] == 'FAIL']
    for r in res: print(f"  {r['level']:<4}  {r['check']:<10} {r['detail']}")
    lg = exp / 'EXPORT_LOG.md'
    if not lg.exists(): lg.write_text('# Export log\n\n| date | file | sha256 | duration | verification |\n|---|---|---|---|---|\n', encoding='utf-8')
    dur = next((r['detail'].split(' ')[0] for r in res if r['check'] == 'duration'), '?')
    with open(lg, 'a', encoding='utf-8') as fh:
        fh.write(f"| {NOW()} | {dst.name} | {sha256(dst)[:16]}... | {dur} | {'FAIL: ' + '; '.join(r['check'] for r in fails) if fails else 'PASS'} |\n")
    st = PC.load_status(); log(st, f'exported {dst.name} ({"FAIL" if fails else "PASS"})'); PC.save_status(st)
    print(f"exported {os.path.relpath(dst, ROOT)} -> verification {'FAILED, do not deliver' if fails else 'passed'}."
          '\nStill required by SOP stage 11: the owner plays it from beginning to end and confirms audio/video sync.')
    sys.exit(1 if fails else 0)


def cmd_archive(a):
    P = PC.load_project(); d = Path(P['_dir'])
    for v in P['videos']:
        PC.require_gate('final', v, 'Archiving')
    groups = {
        'final_video': ['10_Final_Exports/*.mp4', '10_Final_Exports/*.srt'], 'raw_recordings': ['05_Screen_Recordings/raw/*.mp4', '05_Screen_Recordings/record/*'],
        'screenshots': ['06_Screenshots/**/*.png'], 'approved_script': ['07_Script_Storyboard/*.json', '07_Script_Storyboard/*.md'],
        'storyboard': ['07_Script_Storyboard/STORYBOARD.md'], 'voiceover': ['08_Voiceover/**/*.mp3', '08_Voiceover/**/*.json'],
        'branding': ['02_Branding_Assets/**/*'], 'qa_report': ['11_QA_Reports/*.md', '11_QA_Reports/*.json'],
        'project_config': ['00_Project_Config/*'], 'inventory_and_workflows': ['03_Feature_Inventory/*.md', '03_Feature_Inventory/*.json', '04_Workflow_Documentation/*'],
        'scenes_and_timelines': ['05_Screen_Recordings/scenes/*', '09_Video_Editing/timelines/*'],
    }
    man = {'project': P['_slug'], 'created': NOW(), 'assets': {}}
    for g, pats in groups.items():
        files = sorted({p for pat in pats for p in d.glob(pat) if p.is_file()})
        man['assets'][g] = [{'path': str(p.relative_to(d)).replace('\\', '/'), 'bytes': p.stat().st_size,
                             **({'sha256': sha256(p)} if p.suffix in ('.mp4', '.json', '.md') else {})} for p in files]
    missing = [g for g, fl in man['assets'].items() if not fl]
    man['missing_groups'] = missing
    out = Path(P['paths']['exports']) / 'ARCHIVE_MANIFEST.json'; out.write_text(json.dumps(man, indent=1), encoding='utf-8')
    print(f'wrote {os.path.relpath(out, ROOT)}: ' + ', '.join(f'{g} {len(fl)}' for g, fl in man['assets'].items()))
    if missing: print('MISSING groups:', ', '.join(missing))
    if a.zip:
        z = shutil.make_archive(str(Path(P['paths']['exports']).parent.parent / f"{P['_slug']}_archive_{dt.date.today():%Y%m%d}"), 'zip', root_dir=d.parent, base_dir=d.name)
        print('zip:', os.path.relpath(z, ROOT), '(contains masked media; store it privately, never in git)')
    st = PC.load_status(); st.setdefault('stages', {})['12'] = {'status': 'done', 'at': NOW()}; log(st, 'archived'); PC.save_status(st)


def main():
    PC.set_project_from_args()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    n = sp.add_parser('new'); n.add_argument('slug')
    for k in ('product', 'role', 'audience', 'company', 'url'): n.add_argument('--' + k)
    n.add_argument('--video', action='append', help='NAME:TYPE (demo|tutorial|onboarding); repeatable')
    sp.add_parser('use').add_argument('slug'); sp.add_parser('list')
    sp.add_parser('status').add_argument('--json', action='store_true')
    s = sp.add_parser('stage'); s.add_argument('stage'); s.add_argument('state', choices=['todo', 'in_progress', 'done', 'blocked', 'skipped']); s.add_argument('--note')
    s = sp.add_parser('approve'); s.add_argument('gate'); s.add_argument('--video'); s.add_argument('--by', required=True); s.add_argument('--note')
    s = sp.add_parser('revoke'); s.add_argument('gate'); s.add_argument('--video')
    sp.add_parser('block').add_argument('text'); sp.add_parser('unblock').add_argument('n')
    sp.add_parser('check')
    sp.add_parser('export').add_argument('video')
    sp.add_parser('archive').add_argument('--zip', action='store_true')
    a = ap.parse_args()
    globals()['cmd_' + a.cmd](a)


if __name__ == '__main__':
    main()
