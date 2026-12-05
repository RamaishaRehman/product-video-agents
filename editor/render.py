#!/usr/bin/env python
"""Video editor (agent: editor). Product-agnostic: everything comes from the active project.

Renders <project>/09_Video_Editing/timelines/<video>.timeline.json into <project>/09_Video_Editing/out/ (written as
edit/ below; gitignored media). Brand colours and font come from the project config "brand" block.
  edit/<video>_master.mp4         1920x1080 30 fps H.264 crf 18 + AAC (voice + ducked music, -16 LUFS)
  edit/<video>.srt                captions
  edit/<video>_voice.wav          voice stem (placed on the master timeline)
  edit/<video>_music.wav          music stem (synthesised pad, ducked under voice)
  edit/<video>.plan.json          resolved timeline (segment starts, line times, caption chunks) for Canva
  edit/segments/<video>/<NN_name>.mp4   one clip per segment WITH its own audio (clean: no burned captions/tag
                                  unless "segment_overlays": true), for the Canva assembly
  edit/contact_<video>.png        contact sheet, one frame every 8 s

Usage (from the repo root or anywhere; add --project <slug> to pick a project other than the active one):
  python editor/render.py                       # every video of the project
  python editor/render.py tutorial              # one video
  python editor/render.py tutorial --preset veryfast --no-segments   # quicker test render
  python editor/render.py tutorial --plan       # resolve + print the timeline only (no rendering)
  python editor/render.py tutorial --only 05_dashboard,06_ch3   # partial render to edit/_tmp/
Assets are re-resolved on every run (newest raw/*.mp4 whose marks contain the scene's line ids, tts mp3s,
durations), so re-running after the final voice/recordings land is the whole update.
Timeline paths (card, src, windows, redact templates) are relative to the project folder; raw footage is in
05_Screen_Recordings/raw/. Optional "redact" entries blur template matches (e.g. test-data names) in every scene frame;
keep the template PNGs in 01_Product_Access/redact/ (gitignored, they may show real data).
A real render needs the "voiceover" approval gate (python tools/project.py approve voiceover); --plan always works.
"""
import argparse, glob, json, math, os, re, subprocess, sys, time, wave
from pathlib import Path

try:
    import numpy as np
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    import imageio_ffmpeg
    _IMPORT_ERROR = None
except ImportError as _e:  # keep --help usable before `pip install -r requirements.txt`
    _IMPORT_ERROR = _e

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
import project_config as PC  # noqa: E402
FF = None
W, H, SR = 1920, 1080, 48000
WHITE = (255, 255, 255)
# set by setup() from the active project
PROJ = None; EDIT = Path('edit'); RAW = Path('raw')
FONT = str(ROOT / 'assets' / 'fonts' / 'Outfit-VF.ttf')
LIME = (156, 193, 69)   # brand primary (accent bars, chapter number, stage tracker)
CHAR = (46, 39, 40)     # brand dark (caption / pill background)
CACHE = Path('edit/_cache'); TMP = Path('edit/_tmp')


def setup():
    """Loads the active project, moves into its folder (timeline paths are project-relative) and applies its brand."""
    global PROJ, EDIT, RAW, FONT, LIME, CHAR, CACHE, TMP
    PROJ = PC.load_project()
    os.chdir(PROJ['_dir'])
    EDIT = Path(PROJ['paths']['edit']); RAW = Path(PROJ['paths']['raw'])
    CACHE = EDIT / '_cache'; TMP = EDIT / '_tmp'
    b = PROJ['brand']; FONT = b['font']
    LIME = PC.hex_rgb(b['primary']); CHAR = PC.hex_rgb(b['dark'])


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------- fonts
_fonts = {}
def font(size, weight='Medium'):
    k = (size, weight)
    if k in _fonts: return _fonts[k]
    f = None
    try:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
    except Exception:
        for p in (['C:/Windows/Fonts/seguisb.ttf'] if weight in ('SemiBold', 'Bold') else []) + ['C:/Windows/Fonts/segoeui.ttf']:
            try: f = ImageFont.truetype(p, size); break
            except Exception: pass
    _fonts[k] = f or ImageFont.load_default()
    return _fonts[k]


# ----------------------------------------------------------------------------- media helpers
def probe_video(path):
    c = cv2.VideoCapture(str(path)); fps = c.get(cv2.CAP_PROP_FPS) or 30; n = c.get(cv2.CAP_PROP_FRAME_COUNT); c.release()
    return fps, n / fps


def decode_audio(path):
    r = subprocess.run([FF, '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True)
    if r.returncode or not r.stdout: return None
    return np.frombuffer(r.stdout, np.float32).copy()


def write_wav(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    if x.ndim == 1: x = x[:, None]
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(pcm.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def ffwriter(path, preset):
    cmd = [FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
           '-c:v', 'libx264', '-preset', preset, '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', str(path)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, bufsize=W * H * 3 * 2)


def smooth01(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)


# ----------------------------------------------------------------------------- cursor detection (fallback when marks have no 'cur')
def _cursor_template(scale=1.0):
    S = 8; sc = 26 / 24 * S
    p = np.round(np.array([[4, 2], [20, 11.5], [13, 13], [9.5, 20]]) * sc).astype(np.int32)
    big = np.full((26 * S, 26 * S), 128, np.uint8); m = np.zeros_like(big)
    cv2.fillPoly(big, [p], 17); cv2.polylines(big, [p], True, 255, int(1.6 * sc), cv2.LINE_AA)
    cv2.fillPoly(m, [p], 255); cv2.polylines(m, [p], True, 255, int(1.6 * sc), cv2.LINE_AA)
    n = max(8, int(round(26 * scale)))
    t = cv2.resize(big, (n, n), interpolation=cv2.INTER_AREA)
    mk = (cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA) > 200).astype(np.uint8)
    return t, mk


def detect_cursor(path, step=5, thresh=2600):
    """Track the recorder's overlay arrow by masked template matching. Returns [[t,x,y],...] (div top-left, viewport px)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    st = os.stat(path); key = f'{st.st_size}-{int(st.st_mtime)}-{step}'
    cf = CACHE / (Path(path).stem + '.cursor.json')
    if cf.exists():
        d = json.loads(cf.read_text())
        if d.get('key') == key: return d['pts']
    T, M = _cursor_template(); Th, Mh = _cursor_template(0.5)
    cap = cv2.VideoCapture(str(path)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    pts = []; i = 0; t0 = time.time()
    while cap.grab():
        if i % step == 0:
            ok, f = cap.retrieve()
            if not ok: break
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            sm = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
            r = cv2.matchTemplate(sm, Th, cv2.TM_SQDIFF, mask=Mh)
            _, _, loc, _ = cv2.minMaxLoc(r)
            x0, y0 = max(0, loc[0] * 2 - 10), max(0, loc[1] * 2 - 10)
            roi = g[y0:y0 + 26 + 20, x0:x0 + 26 + 20]
            if roi.shape[0] >= 26 and roi.shape[1] >= 26:
                r2 = cv2.matchTemplate(roi, T, cv2.TM_SQDIFF, mask=M)
                mn, _, l2, _ = cv2.minMaxLoc(r2)
                if mn / M.sum() < thresh:
                    pts.append([round(i / fps, 3), x0 + l2[0], y0 + l2[1]])
        i += 1
    cap.release()
    cf.write_text(json.dumps({'key': key, 'pts': pts}))
    log(f'    cursor track {Path(path).name}: {len(pts)} hits in {time.time() - t0:.0f}s')
    return pts


# ----------------------------------------------------------------------------- overlays (pre-rendered RGBA)
def rounded_box(w, h, r, fill):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill)
    return im


def wrap_rows(text, maxc=60):
    rows, cur = [], ''
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > maxc: rows.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: rows.append(cur)
    return rows


def caption_chunks(text, maxc=60, rows=2):
    # sentence-aware: a chunk never ends mid-sentence unless the sentence itself needs > `rows` rows;
    # consecutive short sentences share a chunk when they fit
    chunks, cur = [], []
    for sent in re.split(r'(?<=[.!?])\s+', text.strip()):
        r = wrap_rows(sent, maxc)
        if cur and len(wrap_rows(' '.join(cur + [sent]), maxc)) <= rows: cur.append(sent); continue
        if cur: chunks.append(wrap_rows(' '.join(cur), maxc)); cur = []
        if len(r) <= rows: cur = [sent]
        else: chunks += [r[i:i + rows] for i in range(0, len(r), rows)]
    if cur: chunks.append(wrap_rows(' '.join(cur), maxc))
    return chunks


def caption_image(rows):
    f = font(40, 'Medium'); padx, pady, bar, lh = 40, 22, 8, 54
    tw = max(int(f.getlength(r)) for r in rows)
    w = tw + 2 * padx + bar + 6; h = lh * len(rows) + 2 * pady
    im = rounded_box(w, h, 20, CHAR + (217,))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, pady - 2, 14 + bar, h - pady + 2], 4, fill=LIME + (255,))
    for i, r in enumerate(rows):
        d.text((bar + 6 + padx + (tw - f.getlength(r)) / 2, pady + i * lh + lh / 2), r, font=f, fill=WHITE + (255,), anchor='lm')
    return np.array(im)


def tag_image(text):
    m = re.match(r'\s*(\d+)\s*·\s*(.+)', text)
    num, title = (m.group(1), m.group(2)) if m else ('', text)
    fb, fr = font(26, 'Bold'), font(26, 'Medium')
    h = 50; x = 10
    nw = int(fb.getlength(num)) + 28 if num else 0
    w = x + nw + (14 if num else 14) + int(fr.getlength(title)) + 24
    im = rounded_box(w, h, h // 2, CHAR + (217,)); d = ImageDraw.Draw(im)
    if num:
        d.rounded_rectangle([6, 6, 6 + nw, h - 7], (h - 12) // 2, fill=LIME + (255,))
        d.text((6 + nw / 2, h / 2), num, font=fb, fill=CHAR + (255,), anchor='mm')
    d.text((6 + nw + 14, h / 2), title, font=fr, fill=WHITE + (255,), anchor='lm')
    return np.array(im)


def stages_image(labels, prog, alpha=1.0, title='STAGES'):
    """Animated N-stage tracker panel (any process: onboarding steps, order status, approval flow...).
    prog in [0, len(labels)]: stages < prog are lit."""
    n = len(labels); pw, ph = 1500, 230
    im = rounded_box(pw, ph, 28, CHAR + (225,)); d = ImageDraw.Draw(im)
    d.text((48, 38), title.upper(), font=font(24, 'SemiBold'), fill=LIME + (255,), anchor='lm')
    xs = [130 + i * (pw - 260) / (n - 1) for i in range(n)]; cy = 118; r = 30
    d.line([xs[0], cy, xs[-1], cy], fill=(110, 100, 100, 255), width=6)
    k = max(0.0, min(n - 1.0, prog - 1.0))
    if prog > 0:
        xe = xs[int(k)] + (xs[min(n - 1, int(k) + 1)] - xs[int(k)]) * (k - int(k))
        d.line([xs[0], cy, xe, cy], fill=LIME + (255,), width=6)
    for i, (x, lab) in enumerate(zip(xs, labels)):
        a = max(0.0, min(1.0, prog - i))  # 0 -> off, 1 -> lit
        if a > 0:
            pr = r + 10 * math.sin(math.pi * min(1, a * 1.0)) * (1 - a) * 2
            d.ellipse([x - pr, cy - pr, x + pr, cy + pr], fill=LIME + (255,))
            d.text((x, cy), '\u2713' if a >= 1 else str(i + 1), font=font(30, 'Bold'), fill=CHAR + (255,), anchor='mm')
        else:
            d.ellipse([x - r, cy - r, x + r, cy + r], fill=(70, 62, 62, 255), outline=(140, 130, 130, 255), width=3)
            d.text((x, cy), str(i + 1), font=font(28, 'SemiBold'), fill=(200, 195, 195, 255), anchor='mm')
        d.text((x, cy + r + 32), lab, font=font(27, 'SemiBold' if a > 0 else 'Regular'),
               fill=(WHITE if a > 0 else (190, 184, 184)) + (255,), anchor='mm')
    arr = np.array(im)
    if alpha < 1: arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8)
    return arr


def blend(frame, rgba, x, y, alpha=1.0):
    if alpha <= 0.003: return
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4].astype(np.float32) * (alpha / 255.0)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    rgb = src[..., 2::-1].astype(np.float32)  # RGBA -> BGR
    frame[y0:y1, x0:x1] = (roi + (rgb - roi) * a).astype(np.uint8)


# ----------------------------------------------------------------------------- music bed
def synth_music(seconds, seed=7, chord_len=8.0):
    rng = np.random.default_rng(seed)
    SR_OUT, SR = 48000, 16000   # synthesise at 16 kHz (pad content < 4 kHz), upsample at the end
    n = int(seconds * SR) + SR
    out = np.zeros((n, 2), np.float32)
    mid = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    # warm, slow progression in D: Dmaj9 - Bm7(add11) - Gmaj9 - A6sus
    chords = [[50, 54, 57, 61, 64], [47, 50, 54, 57, 64], [43, 47, 50, 54, 57], [45, 52, 54, 59, 62]]
    ov = 3.0
    ci = 0; t_start = -ov
    while t_start < seconds:
        notes = chords[ci % len(chords)]
        L = chord_len + 2 * ov
        a = max(0, int(t_start * SR)); b = min(n, int((t_start + L) * SR))
        if b > a:
            t = (np.arange(a, b) / SR).astype(np.float32); lt = t - t_start
            env = np.ones_like(t)
            env = np.minimum(env, np.clip(lt / ov, 0, 1)); env = np.minimum(env, np.clip((L - lt) / ov, 0, 1))
            env = 0.5 - 0.5 * np.cos(np.pi * env)
            bright = 0.55 + 0.45 * np.sin(2 * np.pi * 0.045 * t + ci)
            for ch, det in ((0, (-6, 1)), (1, (6, -1))):
                acc = np.zeros_like(t)
                for m in notes + [notes[0] - 12]:
                    f0 = mid(m); sub = m == notes[0] - 12
                    for cents in det:
                        f = f0 * 2 ** (cents / 1200)
                        for h in (1, 2, 3, 4):
                            amp = (0.9 if sub else 1.0) / h ** 1.8 * (bright if h > 1 else 1.0)
                            if sub and h > 2: break
                            acc += amp * np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)).astype(np.float32)
                out[a:b, ch] += acc * env
            # soft bell on the chord's 3rd and 5th, slow decay
            for j, m in enumerate((notes[2] + 12, notes[3] + 12)):
                s0 = t_start + ov + j * chord_len / 2
                ia = int(s0 * SR)
                if 0 <= ia < n:
                    tb = np.arange(0, min(n - ia, int(4 * SR))) / SR
                    bell = (np.sin(2 * np.pi * mid(m) * tb) + 0.3 * np.sin(2 * np.pi * mid(m) * 2.01 * tb)) * np.exp(-tb * 1.3) * np.minimum(1, tb / 0.03)
                    out[ia:ia + len(tb), 0] += 0.35 * bell; out[ia:ia + len(tb), 1] += 0.35 * bell
        t_start += chord_len; ci += 1
    out = out[:int(seconds * SR)]
    # gentle one-pole low-pass via cumulative-free approach: simple moving average (warmth)
    k = 3; ker = np.ones(k, np.float32) / k
    for ch in range(2): out[:, ch] = np.convolve(out[:, ch], ker, mode='same')
    m = int(seconds * SR_OUT); xs = np.arange(m) * (SR / SR_OUT)
    return np.stack([np.interp(xs, np.arange(len(out)), out[:, ch]).astype(np.float32) for ch in range(2)], 1)


# ----------------------------------------------------------------------------- planning
class Line:
    def __init__(self, lid, text):
        self.id, self.text = lid, text
        self.s = None; self.d = None; self.voice = None; self.o = None; self.T = None; self.marked = False


class Seg:
    pass


def load_script(path):
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    text = {}; scenes = {}
    for sc, lines in d.items():
        scenes[sc] = [l[0] for l in lines]
        for l in lines: text[l[0]] = l[1]
    return text, scenes


def read_marks(mp4):
    p = Path(str(mp4)[:-4] + '.marks.json')
    if not p.exists(): return {}, [], []
    m = json.loads(p.read_text())
    lines, cur, scroll = {}, [], []
    for e in m:
        if e['label'] == 'cur' and 'x' in e: cur.append([e['t'], e['x'], e['y']])
        elif e['label'] == 'scroll': scroll.append(e['t'])
        elif e['label'] not in lines: lines[e['label']] = e['t']
    return lines, cur, scroll


_ready = {}
def is_ready(mp4):
    """False while the recorder is still writing this file (frames dir / ffconcat present, empty or unreadable mp4)."""
    mp4 = str(mp4); stem = mp4[:-4]
    if not os.path.exists(mp4) or os.path.getsize(mp4) == 0: return False
    if os.path.isdir(stem + '_frames') or os.path.exists(stem + '.ffconcat'): return False
    key = (mp4, os.path.getsize(mp4), os.path.getmtime(mp4))
    if key not in _ready:
        c = cv2.VideoCapture(mp4); ok = c.isOpened() and c.get(cv2.CAP_PROP_FRAME_COUNT) > 0 and c.read()[0]; c.release()
        _ready[key] = bool(ok)
    return _ready[key]


def candidates():
    """Ready raw recordings (not cards) with their line labels, newest first."""
    out = []
    for mj in glob.glob(str(RAW / '*.marks.json')):
        mp4 = mj[:-11] + '.mp4'
        if Path(mp4).name.startswith('cards_') or not is_ready(mp4): continue
        out.append((os.path.getmtime(mp4), mp4, read_marks(mp4)[0]))
    return sorted(out, reverse=True)


def find_src(seg, ids):
    src = seg.get('src', 'auto')
    if src and src != 'auto':
        c = [p for p in sorted(glob.glob(src), key=os.path.getmtime, reverse=True) if is_ready(p)]
        return c[0] if c else None
    if not ids: return None
    best = None
    for mt, mp4, labels in candidates():
        score = sum(1 for i in ids if i in labels)
        if score and (best is None or (score, mt) > best[0]): best = ((score, mt), mp4)
    return best[1] if best else None


def split_auto(sc, ids):
    """If a scene's lines live in different recordings, return one sub-segment config per recording (in line order)."""
    if sc.get('src', 'auto') != 'auto' or 'card' in sc or 'windows' in sc or not ids: return [sc]
    cands = candidates(); owner = []
    for i in ids:
        f = next((mp4 for mt, mp4, labels in cands if i in labels), None)
        owner.append(f if f else (owner[-1] if owner else None))
    if None in owner and any(owner) and not sc.get('placeholder'):  # no stand-in: lines without a recording join the first one
        first = next(o for o in owner if o); owner = [o or first for o in owner]
    groups = []
    for i, f in zip(ids, owner):
        if groups and groups[-1][0] == f: groups[-1][1].append(i)
        else: groups.append([f, [i]])
    if len(groups) <= 1: return [sc]
    out = []
    for n, (f, g) in enumerate(groups):
        d = dict(sc); d['name'] = f"{sc['name']}{'abcdefgh'[n]}"; d['lines'] = g
        if f: d['src'] = f; d.pop('placeholder', None)
        else: d['src'] = '__no_recording__'   # -> placeholder window
        out.append(d)
    return out


class Voice:
    def __init__(self, tts_dir, est_durations=None):
        self.dir = Path(tts_dir); self.cache = {}
        dj = self.dir / 'durations.json'
        self.dur = json.loads(dj.read_text()) if dj.exists() else {}
        self.est = est_durations or {}

    def get(self, lid, text):
        if lid in self.cache: return self.cache[lid]
        p = self.dir / f'{lid}.mp3'; a = None
        if p.exists(): a = decode_audio(p)
        if a is not None and len(a) > SR * 0.3:
            res = (a, len(a) / SR, True)
        else:
            d = self.dur.get(lid) or self.est.get(lid) or (len(text.split()) / 2.6 + 0.3)
            res = (None, float(d), False)
        self.cache[lid] = res
        return res


def plan_segment(sc, cfg, texts, scenes, voice, fps):
    g = cfg
    lead, tail, gap = g.get('lead', 0.8), g.get('tail', 0.8), g.get('line_gap', 0.3)
    s = Seg(); s.cfg = sc; s.name = sc['name']; s.kind = 'card' if 'card' in sc else 'scene'
    ids = sc.get('lines') or scenes.get(sc.get('scene'), [])
    s.warnings = []
    s.placeholder = False
    s.win_cam = None
    if 'windows' in sc:   # b-roll segment: concatenate tutorial-footage windows (hard cuts), lines placed sequentially
        ph = build_windows(s, sc, cfg, ids, texts, voice)
        sc = dict(sc); sc['placeholder'] = ph; s.cfg = sc
    if s.kind == 'card':
        s.src = sc['card'] if os.path.exists(sc['card']) else None
        if not s.src and sc.get('fallback') and os.path.exists(sc['fallback']): s.src = sc['fallback']; s.warnings.append('card missing, using fallback')
    else:
        s.src = None if 'windows' in sc else find_src(sc, ids)
        if not s.src and sc.get('placeholder'):
            ph = sc['placeholder']; s.src = ph['src']; s.placeholder = True
    drop = set(cfg.get('drop', [])) | set(sc.get('drop', []))
    s.dropped = [i for i in ids if i in drop]
    s.estimated = False
    if not s.src or not is_ready(s.src):
        if not cfg.get('_estimate'):
            raise SystemExit(f'[{s.name}] no readable source video (src={s.src or sc.get("src", sc.get("card"))}); '
                             'if a recording is still being written, re-run when it is finished')
        return estimate_segment(s, sc, cfg, ids, drop, texts, voice, fps)
    s.fps_src, s.V = probe_video(s.src)
    marks, cur, scroll = read_marks(s.src)
    if s.placeholder: marks = {}   # keep cursor/scroll marks of the stand-in clip, ignore its line marks
    s.cur, s.scroll = cur, scroll
    s.lines = []
    prev = None
    ph = sc.get('placeholder') if s.placeholder else None
    base = (ph.get('in', 0) + lead) if ph else (0.5 if s.kind == 'card' else lead)
    if sc.get('line_start') is not None: base = sc['line_start']
    for lid in ids:
        L = Line(lid, texts.get(lid, ''))
        L.voice, L.d, has = voice.get(lid, L.text)
        if not has: s.warnings.append(f'voice {lid} missing (using {L.d:.1f}s silence)')
        if lid in marks and s.kind == 'scene':
            L.s = marks[lid]; L.marked = True
            if L.s < -0.5: s.warnings.append(f'mark {lid} at {L.s:.1f}s is before the video starts (broken recording?)')
        else:
            L.s = (prev.s + prev.d + gap) if prev else base
            if s.kind == 'scene' and not s.placeholder: s.warnings.append(f'no mark for {lid}, placed after previous line')
        if prev and L.s < prev.s + 0.1: L.s = prev.s + 0.1
        L.drop = lid in drop
        s.lines.append(L); prev = L
    # dropped lines: remove them and cut their footage span (dropped line start -> just before the next kept line)
    s.cuts = {}
    allL = s.lines; s.lines = [L for L in allL if not L.drop]
    if s.kind == 'scene' and s.dropped:
        for i, L in enumerate(allL):
            if not L.drop or (i and allL[i - 1].drop): continue
            j = i
            while j < len(allL) and allL[j].drop: j += 1
            before = next((x for x in reversed(allL[:i]) if not x.drop), None)
            after = allL[j] if j < len(allL) else None
            if before and after:   # middle run -> cut; leading/trailing runs are handled by in/out
                s.cuts[before.id] = (L.s, max(L.s, after.s - 0.3))
    # in / out (source seconds)
    if 'in' in sc: s.inn = sc['in']
    elif s.kind == 'card': s.inn = 0.0
    elif ph: s.inn = ph.get('in', 0.0)
    elif s.lines: s.inn = max(0.0, s.lines[0].s - lead)
    else: s.inn = 0.0
    need = (s.lines[-1].s + s.lines[-1].d + tail) if s.lines else 0
    if 'out' in sc: s.out = sc['out']
    elif s.kind == 'card': s.out = max(need, 3.0) if s.lines else min(s.V, sc.get('dur', cfg.get('card_dur', s.V)))
    elif ph: s.out = need if s.lines else ph.get('out', s.V)
    elif s.lines: s.out = need
    else: s.out = s.V
    # holds where a (new, longer) voice line would run into the next line's action
    # time map: piecewise-linear knots (output t, source t). Flat pieces = freeze-frame holds where a (new, longer)
    # voice line would run into the next line's action; steep pieces = "smart speed" over long silent action gaps.
    tg = sc.get('tighten', cfg.get('tighten')) if s.kind == 'scene' else None
    s.holds, s.speedups = [], []
    k = [(0.0, s.inn)]
    pre = (lead - (s.lines[0].s - s.inn)) if (s.kind == 'scene' and s.lines and 'in' not in sc) else 0
    if pre > 0.05: k.append((pre, s.inn)); s.holds.append((s.inn, pre))   # line starts right at video start: pre-roll freeze
    def adv(xn):
        o, x = k[-1]
        if xn > x: k.append((o + xn - x, xn))
    for a, b in zip(s.lines, s.lines[1:]):
        ve = a.s + a.d + min(gap, 0.25)
        cut = s.cuts.get(a.id)
        if cut:   # footage of dropped line(s) between a and b is removed (zero output time)
            c0, c1 = max(cut[0], min(ve, cut[1])), cut[1]
            spans = [(ve, c0), (c1, b.s)] if c0 > ve else [(c1, b.s)]
            adv(min(ve, c0))
            gp = sum(max(0, y - x) for x, y in spans)
            g2 = max(tg.get('max_gap', 1.0), gp / tg.get('max_speed', 2.0)) if (tg and gp > tg.get('max_gap', 1.0) + 0.3) else gp
            sc_ = g2 / gp if gp > 0 else 1
            for x, y in spans:
                o, xc = k[-1]
                if x > xc + 1e-6: k.append((o + 1e-4, x)); o += 1e-4   # jump over the cut
                k.append((o + (y - x) * sc_, y))
            if gp > g2: s.speedups.append((ve, gp, g2))
            continue
        if ve > b.s + 0.02:
            h = max(a.s, b.s - 0.05); adv(h); L = ve - b.s
            k.append((k[-1][0] + L, k[-1][1])); s.holds.append((h, L))
            if a.marked and b.marked: s.warnings.append(f'{a.id} voice {L:.2f}s longer than recorded gap -> freeze-frame hold')
        elif tg and b.s - ve > tg.get('max_gap', 1.0) + 0.3:
            gp = b.s - ve; g2 = max(tg.get('max_gap', 1.0), gp / tg.get('max_speed', 2.0))
            adv(ve); k.append((k[-1][0] + g2, b.s)); s.speedups.append((ve, gp, g2))
    adv(s.out)
    s.knots = k
    if s.out > s.V + 0.05 and s.kind == 'scene' and not s.placeholder:
        s.warnings.append(f'out {s.out:.1f}s beyond video end {s.V:.1f}s -> last frame held')
    s.D = k[-1][0]
    s.N = int(round(s.D * fps))
    for L in s.lines: L.o = _out_of_src(s, L.s)
    # caption chunks (segment output time)
    s.caps = []
    if sc.get('captions', True):
        for L in s.lines:
            chunks = caption_chunks(L.text, g.get('caption_chars', 60))
            nw = [sum(len(r.split()) for r in c) for c in chunks]; tot = max(1, sum(nw)); t = L.o
            for i, (c, k) in enumerate(zip(chunks, nw)):
                dur = L.d * k / tot
                s.caps.append({'line': L.id, 'rows': c, 'a': t, 'b': t + dur, 'first': i == 0, 'last': i == len(chunks) - 1})
                t += dur
    s.chapter = sc.get('chapter')
    return s


def build_windows(s, sc, cfg, ids, texts, voice):
    """windows: [{"src", "in", "out"} or {"src", "in", "line": id}, ...]. A window tied to a line lasts that line's voice
    (+ lead on the first window, + line gap, + tail on the last). Concatenated into edit/_cache/win_<name>.mp4 (cached).
    Each window may set "zoom": [z0, z1] and "focus": [x, y] for a slow push (Ken Burns) instead of cursor follow."""
    lead, tail, gap = cfg.get('lead', 0.8), cfg.get('tail', 0.8), cfg.get('line_gap', 0.3)
    wins = sc['windows']; parts = []; t = 0.0; s.win_cam = []
    for i, w in enumerate(wins):
        if 'line' in w:
            _, d, _ = voice.get(w['line'], texts.get(w['line'], ''))
            L = d + (lead if i == 0 else 0) + (tail if i == len(wins) - 1 else gap)
        else:
            L = w['out'] - w['in']
        if not is_ready(w['src']): raise SystemExit(f'[{s.name}] window source not ready: {w["src"]}')
        fps_w, V = probe_video(w['src'])
        if w['in'] + L > V + 0.05: s.warnings.append(f'window {w["src"]}@{w["in"]} needs {L:.1f}s, only {V - w["in"]:.1f}s -> freeze')
        parts.append((w['src'], w['in'], L))
        z = w.get('zoom', [1.0, 1.0]); f = w.get('focus', [W / 2, H / 2])
        s.win_cam.append((t, t + L, z[0], z[1], f[0], f[1])); t += L
    CACHE.mkdir(parents=True, exist_ok=True)
    key = json.dumps([(p, round(a, 3), round(L, 3), os.path.getmtime(p), os.path.getsize(p)) for p, a, L in parts])
    out = CACHE / f'win_{cfg.get("video", "x")}_{s.name}.mp4'; kf = out.with_suffix('.key')
    if not (out.exists() and kf.exists() and kf.read_text() == key):
        args, flt = [], []
        for i, (p, a, L) in enumerate(parts):
            args += ['-i', p]
            flt.append(f'[{i}:v]trim=start={a:.3f},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration={L:.3f},'
                       f'trim=duration={L:.3f},setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
        flt.append(''.join(f'[v{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[o]')
        run_ff(args + ['-filter_complex', ';'.join(flt), '-map', '[o]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-r', '30', str(out)])
        kf.write_text(key)
    return {'src': str(out), 'in': 0.0}


def estimate_segment(s, sc, cfg, ids, drop, texts, voice, fps):
    """--plan only: recording not ready yet -> duration estimated from voice + padding (no footage-gap allowance)."""
    lead, tail, gap = cfg.get('lead', 0.8), cfg.get('tail', 0.8), cfg.get('line_gap', 0.3)
    s.estimated = True; s.src = None; s.V = 0.0; s.fps_src = 30.0; s.placeholder = False; s.holds, s.speedups, s.cuts = [], [], {}
    s.lines = []; t = lead
    for lid in ids:
        if lid in drop: continue
        L = Line(lid, texts.get(lid, '')); L.voice, L.d, _ = voice.get(lid, L.text); L.s = L.o = t; t += L.d + gap
        s.lines.append(L)
    s.inn, s.out = 0.0, (t - gap + tail if s.lines else cfg.get('card_dur', 3.0))
    s.D = s.out; s.N = int(round(s.D * fps)); s.caps = []; s.chapter = sc.get('chapter'); s.knots = [(0, 0), (s.D, s.D)]
    s.warnings.append('recording not ready: duration ESTIMATED from voice + padding (+ real action gaps later)')
    return s


def _out_of_src(s, x):
    k = s.knots; r = x - s.inn
    for (o0, x0), (o1, x1) in zip(k, k[1:]):
        if x1 > x0 and x0 <= x <= x1: r = o0 + (x - x0) * (o1 - o0) / (x1 - x0)
    return r


def _src_of_out(s, o):
    k = s.knots
    x = float(np.interp(o, [p[0] for p in k], [p[1] for p in k])) if len(k) > 1 else s.inn + o
    return min(max(x, 0.0), s.V - 1.0 / s.fps_src)


def plan_camera(s, cfg, fps):
    sc = s.cfg
    Z = float(sc.get('zoom', cfg.get('defaults', {}).get('zoom', 1.0) if s.kind == 'scene' else 1.0))
    nF = int(s.V * s.fps_src) + 2
    s.Z = Z
    s.cur_source = None
    if getattr(s, 'win_cam', None) and not s.estimated:   # slow push per window (no cursor follow)
        tt = np.arange(nF) / s.fps_src
        z = np.ones(nF, np.float32); cx = np.full(nF, W / 2, np.float32); cy = np.full(nF, H / 2, np.float32)
        for t0, t1, z0, z1, fx, fy in s.win_cam:
            m = (tt >= t0) & (tt < t1 + (1e9 if t1 == s.win_cam[-1][1] else 0))
            p = np.clip((tt[m] - t0) / max(0.1, t1 - t0), 0, 1); p = p * p * (3 - 2 * p)
            z[m] = z0 + (z1 - z0) * p; cx[m] = fx; cy[m] = fy
        hw = W / (2 * z); hh = H / (2 * z)
        s.cam = (np.clip(cx, hw, W - hw), np.clip(cy, hh, H - hh), z); s.Z = float(z.max()); s.cur_source = 'slow-push'
        return
    if Z <= 1.001 or s.estimated:
        s.cam = None; return
    tt = np.arange(nF) / s.fps_src
    pts = [tuple(p) for p in s.cur]
    s.cur_source = 'marks' if pts else None
    dead = 0
    if not pts and sc.get('cursor_track', True):
        pts = [tuple(p) for p in detect_cursor(s.src)]; s.cur_source = 'detected' if pts else None; dead = 70
    # per-line manual focus overrides [x, y] (viewport px)
    focus = sc.get('focus', {})
    tx = np.full(nF, W / 2, np.float32); ty = np.full(nF, H / 2, np.float32)
    if pts:
        pts.sort(); j = 0; cx, cy = pts[0][1], pts[0][2]
        for f in range(nF):
            while j < len(pts) and pts[j][0] <= tt[f]:
                if math.hypot(pts[j][1] - cx, pts[j][2] - cy) > dead: cx, cy = pts[j][1], pts[j][2]
                j += 1
            tx[f], ty[f] = cx, cy
    for i, L in enumerate(s.lines):
        if L.id in focus:
            a = L.s; b = s.lines[i + 1].s if i + 1 < len(s.lines) else 1e9
            m = (tt >= a) & (tt < b); tx[m], ty[m] = focus[L.id]
    # zoom envelope: 0 inside "wide" intervals, eased back to 1 over R seconds
    iv = [(-1e9, s.inn + 0.35, 1.2), (min(s.out, s.V) - 0.45, 1e9, 1.0)]
    for t in s.scroll: iv.append((t - 0.25, t + 1.5, 0.7))
    ov = set(sc.get('overview', []))
    for L in s.lines:
        if L.id in ov: iv.append((L.s - 0.1, L.s + L.d, 0.8))
    for a, b in sc.get('wide', []): iv.append((a, b, 0.8))
    w = np.ones(nF, np.float32)
    for a, b, R in iv:
        dist = np.maximum(np.maximum(a - tt, tt - b), 0) / R
        x = np.clip(dist, 0, 1); w = np.minimum(w, x * x * x * (x * (6 * x - 15) + 10))
    z = 1 + (Z - 1) * w
    # critically damped spring follow
    om = float(sc.get('follow', cfg.get('follow', 3.2))); dt = 1 / s.fps_src
    cx = np.zeros(nF, np.float32); cy = np.zeros(nF, np.float32)
    x, y, vx, vy = tx[0], ty[0], 0.0, 0.0
    for f in range(nF):
        ax = om * om * (tx[f] - x) - 2 * om * vx; ay = om * om * (ty[f] - y) - 2 * om * vy
        vx += ax * dt; vy += ay * dt; x += vx * dt; y += vy * dt
        cx[f], cy[f] = x, y
    hw = W / (2 * z); hh = H / (2 * z)
    s.cam = (np.clip(cx, hw, W - hw), np.clip(cy, hh, H - hh), z)


def build_plan(cfg_path, args, vcfg=None):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    if vcfg:   # script + voice folder come from the project config unless the timeline overrides them
        cfg.setdefault('script', vcfg['script']); cfg.setdefault('tts_dir', vcfg['tts_dir']); cfg.setdefault('video', vcfg.get('_name'))
    cfg['_estimate'] = bool(args.plan)
    fps = cfg.get('fps', 30)
    texts, scenes = load_script(cfg['script'])
    voice = Voice(cfg['tts_dir'], cfg.get('est_durations'))
    segs = []
    for sc0 in cfg['segments']:
        for sc in split_auto(sc0, sc0.get('lines') or scenes.get(sc0.get('scene'), [])):
            if args.only and sc['name'] not in args.only and sc0['name'] not in args.only: continue
            s = plan_segment(sc, cfg, texts, scenes, voice, fps); segs.append(s)
    X = int(round(cfg.get('xfade', 0.4) * fps))
    S = 0
    for i, s in enumerate(segs):
        s.S = S; S += s.N - X
        for L in s.lines: L.T = s.S / fps + L.o
    total = segs[-1].S + segs[-1].N
    return cfg, segs, X, total, fps


def print_plan(video, segs, total, fps):
    log(f'\n== {video}: {len(segs)} segments, {total / fps:.1f}s ({int(total / fps // 60)}:{total / fps % 60:04.1f})')
    for s in segs:
        hold = sum(L for h, L in s.holds); saved = sum(g - g2 for _, g, g2 in s.speedups)
        log(f'  {s.name:<16} {s.kind:<5} {(os.path.basename(s.src) if s.src else '(not ready)'):<24} start {s.S / fps:6.1f}  dur {s.D:5.1f}  in {s.inn:5.1f} out {s.out:5.1f}'
            f'{"  holds %.1fs" % hold if hold else ""}{"  sped -%.1fs" % saved if saved else ""}'
            f'{("  [windows]" if "windows" in s.cfg else "  [PLACEHOLDER]") if s.placeholder else ""}  zoom {getattr(s, "Z", 1):.2f} cur:{getattr(s, "cur_source", None)}  lines {",".join(L.id for L in s.lines)}')
        if s.dropped: log(f'      - dropped lines: {",".join(s.dropped)}' + (f'  (footage cut after {",".join(s.cuts)})' if s.cuts else ''))
        for w in s.warnings: log(f'      ! {w}')


# ----------------------------------------------------------------------------- frame generation
class Reader:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(str(path)); self.i = -1; self.f = None

    def get(self, idx):
        while self.i < idx:
            ok = self.cap.grab()
            if not ok: break
            self.i += 1
            if self.i == idx: self.f = self.cap.retrieve()[1]
        if self.f is None: self.f = np.zeros((H, W, 3), np.uint8)
        return self.f


def redactor(items):
    """items: [{"template": png, "thresh": 0.85, "t": [a, b], "pad": 6}] -> fn(frame, src_t) blurring every match in place."""
    R = []
    for it in items or []:
        tp = cv2.imread(it['template'])
        if tp is None: log(f'  ! redact template missing: {it["template"]}'); continue
        g = cv2.cvtColor(tp, cv2.COLOR_BGR2GRAY)
        R.append((cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2), interpolation=cv2.INTER_AREA), g.shape, it))
    def apply(fr, t):
        sm = None
        for th, (h, w), it in R:
            a, b = it.get('t', [-1e9, 1e9])
            if not a <= t <= b: continue
            if sm is None: sm = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
            r = cv2.matchTemplate(sm, th, cv2.TM_CCOEFF_NORMED)
            for _ in range(4):
                _, mx, _, loc = cv2.minMaxLoc(r)
                if mx < it.get('thresh', 0.85): break
                p = it.get('pad', 6); x0, y0 = max(0, loc[0] * 2 - p), max(0, loc[1] * 2 - p)
                x1, y1 = min(W, loc[0] * 2 + w + p), min(H, loc[1] * 2 + h + p)
                fr[y0:y1, x0:x1] = cv2.GaussianBlur(fr[y0:y1, x0:x1], (0, 0), 7)
                r[max(0, loc[1] - 6):loc[1] + 6, max(0, loc[0] - 10):loc[0] + 10] = -1
        return fr
    return apply if R else None


def seg_frames(s, cfg, fps):
    """Yields (clean_frame, overlaid_frame) for each output frame of the segment."""
    rd = Reader(s.src)
    red = redactor(s.cfg.get('redact', []) + (cfg.get('redact', []) if s.kind == 'scene' else []))
    freezes = s.cfg.get('freeze', [])
    cap_imgs = {}
    tag = tag_image(s.chapter) if s.chapter else None
    stg = [o for o in s.cfg.get('overlays', []) if o.get('type') == 'stages']
    for o in stg:
        L = next((l for l in s.lines if l.id == o['line']), None)
        labels = o['labels']   # required: the product's real stage names, in order
        if L:
            words = re.findall(r"[\w']+", L.text.lower()); times = []
            for i, lab in enumerate(labels):
                k = next((j for j, w in enumerate(words) if w == lab.split()[0].lower()), None)
                times.append(L.o + L.d * (k / len(words)) if k is not None else L.o + L.d * (0.3 + 0.6 * i / len(labels)))
            o['_t'] = times; o['_a'] = L.o - 0.2; o['_b'] = L.o + L.d + float(o.get('hold', 1.2))
        o['_labels'] = labels
    for k in range(s.N):
        o = k / fps
        src_t = _src_of_out(s, o)
        for a, b in freezes:
            if a <= src_t < b: src_t = a
        fi = min(int(round(src_t * s.fps_src)), int(s.V * s.fps_src) - 1)
        fr = rd.get(fi)
        if red: fr = red(fr.copy(), src_t)
        if s.cam is not None:
            cx, cy, zz = s.cam; z = float(zz[fi])
            if z > 1.002:
                M = np.float32([[z, 0, W / 2 - z * cx[fi]], [0, z, H / 2 - z * cy[fi]]])
                fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        clean = fr
        ov = fr.copy()
        for c in s.caps:
            if c['a'] - 0.01 <= o < c['b'] + (0.25 if c['last'] else 0):
                a = 1.0
                if c['first']: a = min(a, (o - c['a']) / 0.18 + 1e-3 if o >= c['a'] else 0)
                if c['last'] and o > c['b']: a = min(a, 1 - (o - c['b']) / 0.25)
                key = id(c)
                if key not in cap_imgs: cap_imgs[key] = caption_image(c['rows'])
                im = cap_imgs[key]
                blend(ov, im, (W - im.shape[1]) // 2, H - 96 - im.shape[0], max(0.0, min(1.0, a)))
                break
        if tag is not None:
            a = min(smooth01((o - 0.6) / 0.5), smooth01((s.D - 0.5 - o) / 0.5))
            blend(ov, tag, 40, H - 36 - tag.shape[0], a)
        for st in stg:
            if '_t' in st and st['_a'] <= o <= st['_b'] + 0.4:
                prog = sum(smooth01((o - t) / 0.35) for t in st['_t'])
                a = min(smooth01((o - st['_a']) / 0.4), smooth01((st['_b'] + 0.4 - o) / 0.4))
                im = stages_image(st['_labels'], prog, title=st.get('title', 'STAGES'))
                blend(ov, im, (W - im.shape[1]) // 2, int(st.get('y', 600)), a)
        yield clean, ov


# ----------------------------------------------------------------------------- audio
def run_ff(args, capture=False):
    r = subprocess.run([FF, '-y', '-hide_banner'] + args, capture_output=True, text=True)
    if r.returncode: raise RuntimeError('ffmpeg failed: ' + r.stderr[-2000:])
    return r.stderr


def build_audio(video, cfg, segs, total, fps):
    n = int(round(total / fps * SR))
    v = np.zeros(n, np.float32)
    for s in segs:
        for L in s.lines:
            if L.voice is None: continue
            a = max(0, int(round(L.T * SR))); b = min(n, a + len(L.voice))
            v[a:b] += L.voice[:b - a]
    act = np.abs(v) > 0.02
    if act.any():
        rms = float(np.sqrt(np.mean(v[act] ** 2))); v *= 10 ** (cfg.get('voice_rms_db', -18) / 20) / max(rms, 1e-6)
    mc = cfg.get('music', {})
    m = synth_music(total / fps, mc.get('seed', 7), mc.get('chord_len', 8.0))
    m = m[:n] if len(m) >= n else np.pad(m, ((0, n - len(m)), (0, 0)))
    rms = float(np.sqrt(np.mean(m ** 2))); m *= 10 ** (mc.get('gain_db', -24) / 20) / max(rms, 1e-6)
    fi, fo = int(mc.get('fade_in', 2.5) * SR), int(mc.get('fade_out', 4.0) * SR)
    m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    TMP.mkdir(parents=True, exist_ok=True)
    vw, mw = EDIT / f'{video}_voice.wav', TMP / f'{video}_music_raw.wav'
    write_wav(vw, v); write_wav(mw, m)
    duck = mc.get('duck', 'threshold=0.02:ratio=8:attack=25:release=500:knee=3')
    graph = (f'[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc];[1:a][sc]sidechaincompress={duck}[md];'
             f'[md]asplit=2[m1][m2];[v][m1]amix=inputs=2:normalize=0:duration=first[mx]')
    I = cfg.get('loudnorm', -16)
    st = run_ff(['-i', str(vw), '-i', str(mw), '-filter_complex', graph + f';[mx]loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json[o]',
                 '-map', '[o]', '-map', '[m2]', '-f', 'null', '-'])
    js = json.loads(st[st.rindex('{'):st.rindex('}') + 1])
    ln = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    mix = TMP / f'{video}_mix.wav'
    run_ff(['-i', str(vw), '-i', str(mw), '-filter_complex', graph + f';[mx]{ln},aresample={SR}[o]',
            '-map', '[o]', '-c:a', 'pcm_s16le', str(mix), '-map', '[m2]', '-c:a', 'pcm_s16le', '-ar', str(SR), str(EDIT / f'{video}_music.wav')])
    log(f'  audio: voice stem, music stem, mix (input {js["input_i"]} LUFS -> {I})')
    return mix


# ----------------------------------------------------------------------------- outputs
def srt_time(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def write_srt(video, segs, fps):
    out = []; i = 1
    for s in segs:
        for c in s.caps:
            a, b = s.S / fps + c['a'], s.S / fps + c['b']
            out.append(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n' + '\n'.join(c['rows']) + '\n'); i += 1
    (EDIT / f'{video}.srt').write_text('\n'.join(out), encoding='utf-8')


def write_plan_json(video, segs, total, fps, X):
    d = {'video': video, 'fps': fps, 'xfade_frames': X, 'duration': total / fps, 'segments': []}
    for s in segs:
        d['segments'].append({
            'name': s.name, 'kind': s.kind, 'src': os.path.relpath(s.src) if s.src else None, 'placeholder': s.placeholder, 'start': s.S / fps, 'duration': s.N / fps,
            'in': s.inn, 'out': s.out, 'holds': s.holds, 'speedups': s.speedups, 'chapter': s.chapter, 'zoom': getattr(s, 'Z', 1.0),
            'cursor_source': getattr(s, 'cur_source', None),
            'clip': os.path.relpath(EDIT / 'segments' / video / f'{s.name}.mp4'),   # relative to the project folder
            'lines': [{'id': L.id, 'text': L.text, 'seg_t': round(L.o, 3), 't': round(L.T, 3), 'dur': round(L.d, 3), 'has_voice': L.voice is not None} for L in s.lines],
            'captions': [{'rows': c['rows'], 'seg_a': round(c['a'], 3), 'seg_b': round(c['b'], 3)} for c in s.caps],
            'warnings': s.warnings})
    (EDIT / f'{video}.plan.json').write_text(json.dumps(d, indent=1), encoding='utf-8')


def contact_sheet(mp4, out, every=8.0, cols=4):
    cap = cv2.VideoCapture(str(mp4)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    want = [int(t * fps) for t in np.arange(every / 2, n / fps, every)]; thumbs = []; i = 0; wi = 0
    while wi < len(want) and cap.grab():
        if i == want[wi]:
            f = cap.retrieve()[1]; th = cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA)
            t = i / fps; lab = f'{int(t // 60)}:{t % 60:04.1f}'
            cv2.rectangle(th, (0, 0), (92, 26), (40, 39, 46), -1); cv2.putText(th, lab, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
            thumbs.append(th); wi += 1
        i += 1
    while len(thumbs) % cols: thumbs.append(np.zeros_like(thumbs[0]))
    rows = [np.hstack(thumbs[r:r + cols]) for r in range(0, len(thumbs), cols)]
    cv2.imwrite(str(out), np.vstack(rows))


def render(video, args):
    t0 = time.time()
    vcfg = PC.video_cfg(video); vcfg['_name'] = video
    cfg_path = Path(vcfg['timeline'])
    if not cfg_path.exists():
        raise SystemExit(f'no timeline {cfg_path}; available: {", ".join(p.name.split(".")[0] for p in cfg_path.parent.glob("*.timeline.json"))}')
    if not args.plan:
        PC.require_gate('voiceover', video, 'Rendering')
    cfg, segs, X, total, fps = build_plan(cfg_path, args, vcfg)
    for s in segs: plan_camera(s, cfg, fps)
    print_plan(video, segs, total, fps)
    if args.plan: return
    partial = bool(args.only)
    pre = TMP / f'{video}_partial' if partial else EDIT / video
    TMP.mkdir(parents=True, exist_ok=True)
    if not partial:
        write_srt(video, segs, fps); write_plan_json(video, segs, total, fps, X)
    mix = build_audio(video if not partial else video + '_partial', cfg, segs, total, fps) if not partial else None
    do_segs = not args.no_segments and not partial
    segdir = EDIT / 'segments' / video
    if do_segs:
        segdir.mkdir(parents=True, exist_ok=True)
        for old in segdir.glob('*.mp4'): old.unlink()
    vid_tmp = TMP / f'{Path(pre).name}_video.mp4'
    master = ffwriter(vid_tmp, args.preset)
    gens, writers = {}, {}
    seg_over = cfg.get('segment_overlays', False)
    for g in range(total):
        parts = []
        for k, s in enumerate(segs):
            if s.S <= g < s.S + s.N:
                if k not in gens:
                    gens[k] = seg_frames(s, cfg, fps)
                    if do_segs: writers[k] = ffwriter(TMP / f'seg_{video}_{s.name}.mp4', args.seg_preset or args.preset)
                clean, ov = next(gens[k])
                if do_segs: writers[k].stdin.write((ov if seg_over else clean).tobytes())
                parts.append((k, g - s.S, ov))
                if g - s.S == s.N - 1:
                    del gens[k]
                    if do_segs: writers[k].stdin.close(); writers[k].wait()
        if len(parts) == 1: fr = parts[0][2]
        else:
            a = (parts[1][1] + 1) / (X + 1)
            fr = cv2.addWeighted(parts[0][2], 1 - a, parts[1][2], a, 0)
        master.stdin.write(fr.tobytes())
        if g % 300 == 0:
            el = time.time() - t0; log(f'  frame {g}/{total} ({g / fps:.0f}s)  {el:.0f}s elapsed')
    master.stdin.close(); master.wait()
    out = Path(f'{pre}_master.mp4')
    if mix:
        run_ff(['-i', str(vid_tmp), '-i', str(mix), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out)])
        vid_tmp.unlink()
    else:
        os.replace(vid_tmp, out)
    if do_segs:
        for s in segs:
            sv = TMP / f'seg_{video}_{s.name}.mp4'
            d = s.N / fps
            run_ff(['-i', str(sv), '-ss', f'{s.S / fps:.4f}', '-t', f'{d:.4f}', '-i', str(mix), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', f'afade=t=in:d=0.03,afade=t=out:st={max(0, d - 0.05):.3f}:d=0.05',
                    '-movflags', '+faststart', str(segdir / f'{s.name}.mp4')])
            sv.unlink()
    if not args.no_contact:
        contact_sheet(out, EDIT / f'contact_{video}.png' if not partial else TMP / f'contact_{video}_partial.png')
    log(f'  done {out}  {total / fps:.1f}s in {time.time() - t0:.0f}s')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('videos', nargs='*', help='video names from the project config (default: all)')
    ap.add_argument('--preset', default='medium', help='x264 preset for the master (medium; use veryfast for tests)')
    ap.add_argument('--seg-preset', default=None, help='x264 preset for segment clips (defaults to --preset)')
    ap.add_argument('--no-segments', action='store_true', help='skip per-segment clips')
    ap.add_argument('--no-contact', action='store_true', help='skip the contact sheet')
    ap.add_argument('--plan', action='store_true', help='print the resolved timeline and exit')
    ap.add_argument('--only', type=lambda x: x.split(','), default=None, help='comma list of segment names (partial test render to edit/_tmp)')
    PC.set_project_from_args()
    args = ap.parse_args()
    if _IMPORT_ERROR:
        raise SystemExit(f'missing dependency ({_IMPORT_ERROR}); run: pip install -r requirements.txt')
    global FF
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    setup()
    EDIT.mkdir(parents=True, exist_ok=True)
    for v in args.videos or list(PROJ['videos']): render(v, args)


if __name__ == '__main__':
    main()
