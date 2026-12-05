"""Automated media QA for a rendered or exported video (SOP stages 10 and 11). Used by the reviewer and by export.

usage (from the repo root; --project <slug> for a project other than the active one):
  python tools/media_check.py tutorial                      # <edit>/tutorial_master.mp4 + tutorial.srt
  python tools/media_check.py tutorial --file path/to.mp4   # any file (e.g. an export)
  python tools/media_check.py --file any.mp4 --no-project   # outside a project (no targets)

Checks (FAIL = blocker, WARN = look at it):
  format      resolution / fps match the project format (default 1920x1080 @ 30), H.264 + AAC, faststart
  duration    within the video's target_seconds (+-15 %)
  av_sync     audio and video stream lengths differ by < 0.2 s
  black       black stretches >= 0.5 s (blank screens)               blackdetect
  freeze      frozen picture >= 4 s (looks broken; long holds)        freezedetect
  loudness    integrated loudness -16 LUFS +-2, true peak <= -1 dBTP  ebur128
  silence     narration gaps >= 3 s                                   silencedetect
  captions    SRT: monotonic, no overlaps, <= 2 rows, <= 64 chars per row, inside the video
Writes <project>/11_QA_Reports/media_check_<name>.json and prints a table. Exit code 1 if any check FAILs.
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
import project_config as PC  # noqa: E402


def ff():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args):
    return subprocess.run([ff(), '-hide_banner', '-nostats'] + args, capture_output=True, text=True, encoding='utf-8', errors='replace').stderr


def last_time(err):
    # with -nostats there is no progress line; use the muxer summary of the null output instead
    t = re.findall(r'time=(\d+):(\d+):([\d.]+)', err)
    if not t: return None
    h, m, s = t[-1]; return int(h) * 3600 + int(m) * 60 + float(s)


def hms(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def probe(path):
    e = run(['-i', str(path)])
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e)
    v = re.search(r'Stream #\S+.*Video: (\w+).*?, (\d{2,5})x(\d{2,5})[ ,].*?([\d.]+) fps', e)
    a = re.search(r'Stream #\S+.*Audio: (\w+).*?, (\d+) Hz', e)
    return {
        'duration': int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else None,
        'vcodec': v.group(1) if v else None, 'width': int(v.group(2)) if v else None, 'height': int(v.group(3)) if v else None,
        'fps': float(v.group(4)) if v else None, 'acodec': a.group(1) if a else None, 'sample_rate': int(a.group(2)) if a else None,
    }


def faststart(path):
    with open(path, 'rb') as f:
        head = f.read(1 << 16)
    m, mo = head.find(b'mdat'), head.find(b'moov')
    return mo != -1 and (m == -1 or mo < m)


def video_pass(path):
    e = subprocess.run([ff(), '-hide_banner', '-i', str(path), '-map', '0:v:0', '-vf',
                        'blackdetect=d=0.5:pix_th=0.10,freezedetect=n=-60dB:d=4', '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    black = [(float(a), float(b)) for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)]
    fs = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', e)]
    fe = [float(x) for x in re.findall(r'freeze_end: ([\d.]+)', e)]
    vlen = last_time(e)
    freeze = [(a, fe[i] if i < len(fe) else vlen or a) for i, a in enumerate(fs)]
    return black, freeze, vlen


def audio_pass(path):
    e = subprocess.run([ff(), '-hide_banner', '-i', str(path), '-map', '0:a:0', '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=3',
                        '-vn', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    summ = e[e.rfind('Summary:'):] if 'Summary:' in e else ''
    I = re.search(r'I:\s+(-?[\d.]+) LUFS', summ)
    tp = re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', summ)
    ss = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', e)]
    se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    alen = last_time(e)
    sil = [(a, se[i] if i < len(se) else alen or a) for i, a in enumerate(ss)]
    return (float(I.group(1)) if I else None), (float(tp.group(1)) if tp and tp.group(1) != '-inf' else None), sil, alen


def srt_check(srt, vdur):
    issues = []
    if not srt or not Path(srt).exists():
        return ['no SRT file next to the video']
    blocks = [b for b in re.split(r'\n\s*\n', Path(srt).read_text(encoding='utf-8').strip()) if b.strip()]
    prev_end = -1.0
    ts = lambda x: (lambda h, m, s, ms: int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000)(*re.match(r'(\d+):(\d+):(\d+),(\d+)', x).groups())
    for b in blocks:
        ls = b.splitlines()
        m = re.match(r'(\S+) --> (\S+)', ls[1] if len(ls) > 1 else '')
        if not m: issues.append(f'malformed cue: {ls[:2]}'); continue
        a, z = ts(m.group(1)), ts(m.group(2)); rows = ls[2:]
        if z <= a: issues.append(f'cue {ls[0]} ends before it starts')
        if a < prev_end - 0.01: issues.append(f'cue {ls[0]} overlaps the previous cue')
        if len(rows) > 2: issues.append(f'cue {ls[0]} has {len(rows)} rows')
        if any(len(r) > 64 for r in rows): issues.append(f'cue {ls[0]} has a row over 64 chars')
        if vdur and z > vdur + 0.5: issues.append(f'cue {ls[0]} ends after the video')
        prev_end = z
    return issues


def check(path, srt=None, target=None, fmt=None):
    fmt = fmt or {'width': 1920, 'height': 1080, 'fps': 30}
    res = []
    add = lambda name, level, msg: res.append({'check': name, 'level': level, 'detail': msg})
    if not Path(path).exists():
        add('file', 'FAIL', f'missing: {path}'); return res
    p = probe(path)
    ok_fmt = p['width'] == fmt['width'] and p['height'] == fmt['height'] and p['fps'] and abs(p['fps'] - fmt['fps']) < 0.1
    add('format', 'PASS' if ok_fmt else 'FAIL', f"{p['width']}x{p['height']} @ {p['fps']} fps (want {fmt['width']}x{fmt['height']} @ {fmt['fps']})")
    add('codecs', 'PASS' if p['vcodec'] == 'h264' and p['acodec'] == 'aac' else ('FAIL' if not p['acodec'] else 'WARN'),
        f"video {p['vcodec']}, audio {p['acodec'] or 'NONE'} {p['sample_rate'] or ''}")
    add('faststart', 'PASS' if faststart(path) else 'WARN', 'moov atom at the start (streams in browsers)' if faststart(path) else 'moov atom not at the start')
    D = p['duration'] or 0
    if target:
        lo, hi = target
        lvl = 'PASS' if lo * 0.85 <= D <= hi * 1.15 else 'WARN'
        add('duration', lvl, f'{hms(D)} ({D:.1f}s), target {lo}-{hi}s')
    else:
        add('duration', 'PASS', f'{hms(D)} ({D:.1f}s)')
    black, freeze, vlen = video_pass(path)
    I, tp, sil, alen = audio_pass(path) if p['acodec'] else (None, None, [], None)
    if vlen and alen:
        dv = abs(vlen - alen)
        add('av_sync', 'PASS' if dv < 0.2 else 'FAIL', f'video {vlen:.2f}s vs audio {alen:.2f}s (diff {dv:.2f}s)')
    black_mid = [(a, b) for a, b in black if a > 0.6 and b < D - 0.6]   # fades at the very start/end are fine
    add('black', 'PASS' if not black_mid else 'FAIL', ', '.join(f'{hms(a)}-{hms(b)}' for a, b in black_mid) or 'no blank screens')
    add('freeze', 'PASS' if not freeze else 'WARN', ', '.join(f'{hms(a)}-{hms(b)} ({b - a:.1f}s)' for a, b in freeze) or 'no frozen stretches >= 4 s')
    if p['acodec']:
        add('loudness', 'PASS' if I is not None and abs(I + 16) <= 2 else 'WARN', f'{I} LUFS integrated (target -16 +-2)')
        add('peak', 'PASS' if tp is not None and tp <= -1.0 else ('FAIL' if tp is not None and tp > -0.1 else 'WARN'), f'true peak {tp} dBTP (max -1)')
        sil_mid = [(a, b) for a, b in sil if a > 1 and b < D - 2]
        add('silence', 'PASS' if not sil_mid else 'WARN', ', '.join(f'{hms(a)}-{hms(b)}' for a, b in sil_mid) or 'no narration gaps >= 3 s')
    if srt is not False:
        iss = srt_check(srt, D)
        add('captions', 'PASS' if not iss else 'WARN', '; '.join(iss[:6]) + (f' (+{len(iss) - 6} more)' if len(iss) > 6 else '') if iss else f'{Path(srt).name} OK')
    return res


def main():
    PC.set_project_from_args()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video', nargs='?')
    ap.add_argument('--file'); ap.add_argument('--srt'); ap.add_argument('--no-project', action='store_true')
    a = ap.parse_args()
    target = fmt = None; out_dir = None
    if not a.no_project:
        P = PC.load_project(); edit = Path(P['paths']['edit']); out_dir = Path(P['paths']['qa'])
        f = P.get('project', {}).get('format') or {}
        fmt = {'width': f.get('width', 1920), 'height': f.get('height', 1080), 'fps': f.get('fps', 30)}
        if a.video:
            v = PC.video_cfg(a.video); target = v.get('target_seconds')
            a.file = a.file or str(edit / f'{a.video}_master.mp4')
            a.srt = a.srt or str(edit / f'{a.video}.srt')
    if not a.file:
        ap.error('give a video name or --file')
    if not a.srt:
        cand = Path(a.file).with_suffix('.srt'); a.srt = str(cand) if cand.exists() else False
    res = check(a.file, a.srt, target, fmt)
    name = a.video or Path(a.file).stem
    print(f'media check: {a.file}')
    for r in res:
        print(f"  {r['level']:<4}  {r['check']:<10} {r['detail']}")
    fails = [r for r in res if r['level'] == 'FAIL']
    print('RESULT:', 'FAIL' if fails else 'PASS', f"({len(fails)} fail, {sum(r['level'] == 'WARN' for r in res)} warn)")
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f'media_check_{name}.json').write_text(json.dumps({'file': os.path.relpath(a.file, out_dir.parent), 'results': res}, indent=1), encoding='utf-8')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
