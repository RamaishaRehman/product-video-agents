"""QA + review concat for a TTS folder.

usage (from the repo root; --project <slug> for a project other than the active one):
  python voice/tts_qa.py --video tutorial [CONCAT_WAV]     # paths from the project config
  python voice/tts_qa.py SCRIPT_JSON OUTDIR CONCAT_WAV
Per line: duration, words/sec, leading/trailing silence (ffmpeg silencedetect -50dB), peak (volumedetect).
Flags: wps outside 2.0-3.2, lead silence < 0.02 s (clipped start), trail silence < 0.02 s (clipped end), peak >= -0.1 dB.
Writes CONCAT_WAV = all lines in script order with 0.4 s gaps (review only; default <tts_dir>/_review.wav).
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
from project_config import video_cfg, set_project_from_args  # noqa: E402


def probe(FF, p):
    e = subprocess.run([FF, "-hide_banner", "-i", p, "-af", "silencedetect=n=-50dB:d=0.01,volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e).groups()
    d = int(h) * 3600 + int(m) * 60 + float(s)
    starts = [float(x) for x in re.findall(r"silence_start: ([-\d.]+)", e)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    lead = ends[0] if starts and starts[0] <= 0.01 and ends else 0.0
    trail = d - starts[-1] if starts and (len(ends) < len(starts) or ends[-1] >= d - 0.05) else 0.0
    peak = float(re.search(r"max_volume: ([-\d.]+)", e).group(1))
    return d, lead, trail, peak


def main():
    set_project_from_args()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="SCRIPT_JSON OUTDIR CONCAT_WAV, or just CONCAT_WAV with --video")
    ap.add_argument("--video")
    a = ap.parse_args()
    target = None
    if a.video:
        v = video_cfg(a.video); target = v.get("target_seconds")
        script, outdir = str(ROOT / v["script"]), str(ROOT / v["tts_dir"])
        concat = a.paths[0] if a.paths else os.path.join(outdir, "_review.wav")
    elif len(a.paths) == 3:
        script, outdir, concat = a.paths
    else:
        ap.error("give --video NAME or SCRIPT_JSON OUTDIR CONCAT_WAV")

    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    lines = json.load(open(script, encoding="utf-8"))
    items = [(lid, text) for sc in lines.values() for lid, text, *_ in sc]

    bad, total = [], 0.0
    print(f"{'id':5} {'dur':>6} {'w/s':>5} {'lead':>5} {'trail':>5} {'peak':>6}")
    for lid, text in items:
        p = os.path.join(outdir, f"{lid}.mp3")
        d, lead, trail, peak = probe(FF, p)
        total += d
        wps = len(re.findall(r"[A-Za-z0-9']+", text)) / d
        flags = []
        if not 2.0 <= wps <= 3.2: flags.append("WPS")
        if lead < 0.02: flags.append("CLIP-START")
        if trail < 0.02: flags.append("CLIP-END")
        if peak >= -0.1: flags.append("PEAK")
        if flags: bad.append(lid)
        print(f"{lid:5} {d:6.2f} {wps:5.2f} {lead:5.2f} {trail:5.2f} {peak:6.1f} {' '.join(flags)}")
    print(f"TOTAL {total:.1f}s ({total/60:.2f} min) over {len(items)} lines; flagged: {bad}")
    if target:
        lo, hi = target
        verdict = "within" if lo * 0.85 <= total <= hi else ("SHORT of" if total < lo * 0.85 else "OVER")
        print(f"target {lo}-{hi}s of finished video: narration is {verdict} the target (cards, pauses and transitions add ~10-15%)")

    # concat with 0.4 s gaps
    gap = os.path.join(outdir, "_gap.wav")
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.4", gap], check=True)
    ins = []
    for lid, _ in items:
        ins += ["-i", os.path.join(outdir, f"{lid}.mp3"), "-i", gap]
    n = len(items) * 2 - 1
    args = [FF, "-y", "-loglevel", "error"] + ins[:-2]
    filt = "".join(f"[{i}:a]aresample=24000,aformat=channel_layouts=mono[a{i}];" for i in range(n))
    filt += "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
    subprocess.run(args + ["-filter_complex", filt, "-map", "[out]", concat], check=True)
    os.remove(gap)
    print("wrote", concat, "(%.1fs incl. gaps)" % (total + 0.4 * (len(items) - 1)))


if __name__ == "__main__":
    main()
