"""Voiceover (SOP stage 08): one mp3 per script line + <tts_dir>/durations.json, via edge-tts AI voices (free, no key).

usage (from the repo root; --project <slug> picks a project other than the active one):
  python voice/tts.py --video tutorial                 # script, folder, voice, respell from the project config
  python voice/tts.py --video tutorial --force d3,p2   # re-synthesise changed lines
  python voice/tts.py --video tutorial --voice en-GB-RyanNeural   # try any other AI voice
  python voice/tts.py --list-voices [--lang en]        # all available AI voices (optionally filtered by locale)
  python voice/tts.py SCRIPT_JSON OUTDIR [--voice V] [--rate +2%] [--only id,id] [--force id,id] [--respell "Word=Spoken"]

Voice settings (project config "voice", overridable per video in videos.<name>.voice):
  {"edge_voice": "en-US-AndrewMultilingualNeural", "rate": "+2%"}
Any voice from --list-voices works. Respelling applies to the spoken text only, never the script.
Existing mp3s are kept (skip); files < 2 KB are deleted and redone. Retries with backoff until every line exists.
--video runs are gated: the project owner must have approved the script (python tools/project.py approve script).
"""
import argparse, asyncio, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
import project_config as PC  # noqa: E402

DEFAULT_VOICE, DEFAULT_RATE = "en-US-AndrewMultilingualNeural", "+2%"


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def dur(path):
    out = subprocess.run([ffmpeg(), "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def spoken(text, respell):
    for k, v in respell.items():
        text = re.sub(r"\b%s\b" % re.escape(k), v, text)
    return text


def _check(tmp, path):
    if os.path.getsize(tmp) < 2000:
        os.remove(tmp)
        raise RuntimeError("tiny output")
    os.replace(tmp, path)


async def synth_edge(text, vc, path):
    import edge_tts
    tmp = path + ".part"
    await edge_tts.Communicate(text, vc.get("edge_voice") or DEFAULT_VOICE, rate=vc.get("rate") or DEFAULT_RATE).save(tmp)
    _check(tmp, path)


def list_voices(lang=""):
    import edge_tts
    voices = asyncio.run(edge_tts.list_voices())
    for v in sorted(voices, key=lambda x: x["ShortName"]):
        if lang and not v["Locale"].lower().startswith(lang.lower()):
            continue
        print(f"{v['ShortName']:<40} {v['Gender']:<7} {v['Locale']}")


def parse_args():
    PC.set_project_from_args()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--video", help="video name from the project config (sets script/outdir/voice/respell)")
    ap.add_argument("--voice", default=None, help="AI voice name (see --list-voices)")
    ap.add_argument("--rate", default=None, help="edge-tts rate, e.g. +2%%")
    ap.add_argument("--only", default="", help="comma ids to (re)generate; others untouched")
    ap.add_argument("--force", default="", help="comma ids to delete first and re-synthesise")
    ap.add_argument("--respell", action="append", default=[], help="Word=Spoken (TTS text only)")
    ap.add_argument("--list-voices", action="store_true", help="list available AI voices and exit")
    ap.add_argument("--lang", default="", help="with --list-voices: locale prefix filter, e.g. en or en-GB")
    a = ap.parse_args()
    if a.list_voices:
        list_voices(a.lang); raise SystemExit(0)
    respell, vc = {}, dict(PC.DEFAULT_VOICE)
    if a.video:
        v = PC.video_cfg(a.video)
        PC.require_gate("script", a.video, "Voiceover generation")
        a.script = a.script or v["script"]
        a.outdir = a.outdir or v["tts_dir"]
        vc = dict(v["voice_cfg"])
        respell.update(v.get("respell") or {})
    if not a.script or not a.outdir:
        ap.error("give --video NAME or SCRIPT_JSON OUTDIR")
    if a.voice:
        vc["edge_voice"] = a.voice
    if a.rate:
        vc["rate"] = a.rate
    vc["provider"] = "edge"
    respell.update(dict(r.split("=", 1) for r in a.respell))
    a.respell_map, a.vc = respell, vc
    return a


async def main(a):
    respell, vc = a.respell_map, a.vc
    synth = synth_edge
    print(f"voice {vc.get('edge_voice') or DEFAULT_VOICE} | rate {vc.get('rate') or DEFAULT_RATE} | out {a.outdir}")
    lines = json.load(open(a.script, encoding="utf-8"))
    items = [(lid, text) for sc in lines.values() for lid, text, *_ in sc]
    only = set(filter(None, a.only.split(",")))
    force = set(filter(None, a.force.split(",")))
    os.makedirs(a.outdir, exist_ok=True)

    for lid in force:
        p = os.path.join(a.outdir, f"{lid}.mp3")
        if os.path.exists(p):
            os.remove(p)

    todo = [(l, t) for l, t in items if not only or l in only]
    for rnd in range(30):
        missing = []
        for lid, text in todo:
            p = os.path.join(a.outdir, f"{lid}.mp3")
            if os.path.exists(p) and os.path.getsize(p) < 2000:
                os.remove(p)
            if not os.path.exists(p):
                missing.append((lid, text))
        if not missing:
            break
        for lid, text in missing:
            p = os.path.join(a.outdir, f"{lid}.mp3")
            for attempt in range(5):
                try:
                    await synth(spoken(text, respell), vc, p)
                    print("ok", lid, flush=True)
                    break
                except Exception as e:
                    print("retry", lid, attempt, type(e).__name__, str(e)[:120], flush=True)
                    if os.path.exists(p + ".part"):
                        os.remove(p + ".part")
                    await asyncio.sleep(min(2 + attempt * 3, 15))
        await asyncio.sleep(3 + rnd * 2)
    else:
        raise SystemExit("gave up: some lines still missing")

    # durations for every line in the script (merge with existing so other entries survive)
    dp = os.path.join(a.outdir, "durations.json")
    durs = json.load(open(dp)) if os.path.exists(dp) else {}
    for lid, _ in items:
        p = os.path.join(a.outdir, f"{lid}.mp3")
        if os.path.exists(p):
            durs[lid] = round(dur(p), 2)
    durs = {lid: durs[lid] for lid, _ in items if lid in durs}
    json.dump(durs, open(dp, "w"), indent=1)
    json.dump({"provider": "edge", "voice": vc.get("edge_voice") or DEFAULT_VOICE, "rate": vc.get("rate") or DEFAULT_RATE}, open(os.path.join(a.outdir, "voice.json"), "w"), indent=1)
    print("lines:", len(durs), "total narration: %.1fs" % sum(durs.values()))


if __name__ == "__main__":
    asyncio.run(main(parse_args()))
