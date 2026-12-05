"""Prepare a Canva draft for one film from <project>/09_Video_Editing/out/<video>.plan.json.
Usage: python canva/prepare.py tutorial [--project <slug>]
Writes <project>/09_Video_Editing/canva/<video>/posters/<NN_name>.jpg (clean poster frame from each segment clip)
and .../canva/<video>/pages.json (per page: poster, clip, chapter, first caption, speaker notes with all caption timings).
"""
import json, sys
from pathlib import Path
import cv2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
import project_config as PC  # noqa: E402
PC.set_project_from_args()
P = PC.load_project(); PD = Path(P['_dir'])
video = sys.argv[1]
plan = json.loads((Path(P['paths']['edit']) / f'{video}.plan.json').read_text(encoding='utf-8'))
out = Path(P['paths']['canva']) / video; (out / 'posters').mkdir(parents=True, exist_ok=True)
pages = []
for i, s in enumerate(plan['segments']):
    clip = PD / s['clip']
    cap = cv2.VideoCapture(str(clip)); n = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    # poster: for scenes the frame at the start of the first line + 1 s, for cards 70% in (animation settled)
    t = (s['lines'][0]['seg_t'] + 1.0) if (s['kind'] == 'scene' and s['lines']) else s['duration'] * 0.7
    cap.set(cv2.CAP_PROP_POS_FRAMES, min(n - 1, int(t * 30))); ok, fr = cap.read()
    poster = out / 'posters' / f"{s['name']}.jpg"
    cv2.imwrite(str(poster), fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
    caps = s['captions']
    notes = [f"PAGE {i + 1}: {s['name']}  ({s['duration']:.1f} s)",
             f"Video: replace the background image with {s['clip']} (Uploads > Upload files, then select the image > Replace).",
             "Captions (seconds from page start; or use 09_Video_Editing/out/%s.srt in Canva's captions):" % video]
    notes += [f"  {c['seg_a']:.1f}-{c['seg_b']:.1f}  {' '.join(c['rows'])}" for c in caps]
    pages.append({'index': i + 1, 'name': s['name'], 'kind': s['kind'], 'duration': round(s['duration'], 2),
                  'clip': s['clip'], 'poster': str(poster.relative_to(PD)).replace('\\', '/'),
                  'chapter': s['chapter'], 'caption': ' '.join(caps[0]['rows']) if caps else None,
                  'notes': '\n'.join(notes)[:4900]})
(out / 'pages.json').write_text(json.dumps(pages, indent=1, ensure_ascii=False), encoding='utf-8')
print(f'{len(pages)} pages -> {out / "pages.json"}')
for p in pages: print(p['index'], p['name'], p['duration'], p['chapter'], '|', (p['caption'] or '')[:60])
