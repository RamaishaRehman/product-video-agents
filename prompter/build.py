"""Builds prompter/index.html: plays each voice line in order with its on-screen cue, so a human can record in sync.
Run (from the repo root): python prompter/build.py   (re-run if scripts or voice change)
Videos, scripts and voice folders come from the active project config (--project <slug> to pick another).
"""
import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'config'))
from project_config import load_project, set_project_from_args  # noqa: E402


def load(script, tts):
    s = json.load(open(script, encoding="utf-8"))
    dp = Path(tts) / "durations.json"
    d = json.load(open(dp)) if dp.exists() else {}
    if not d:
        print(f"  warning: {tts}/durations.json missing; run voice/tts.py first (durations default to 3 s)")
    return {scene: [{"id": i, "text": t, "act": a, "dur": d.get(i, 3), "src": (Path(tts) / f"{i}.mp3").as_uri()} for i, t, a in lines]
            for scene, lines in s.items()}


def main():
    set_project_from_args()
    videos = load_project().get("videos", {})
    data = {name.capitalize(): load(v["script"], v["tts_dir"]) for name, v in videos.items()}
    tpl = (ROOT / "prompter" / "template.html").read_text(encoding="utf-8")
    (ROOT / "prompter" / "index.html").write_text(tpl.replace("/*DATA*/null", json.dumps(data)), encoding="utf-8")
    print("wrote prompter/index.html")


if __name__ == "__main__":
    main()
