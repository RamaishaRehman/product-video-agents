# Product video agents

A Claude Code pipeline that turns **any live web product** into finished, client-ready videos:

| Video type | Audience | Length | Style |
|---|---|---|---|
| `demo` | decision-makers evaluating the product | ~2-3 min | challenges, capabilities, operational benefits, value, CTA |
| `tutorial` | end users learning a role | ~4-5 min | step by step, one action per line, chapters |
| `onboarding` | new customers or teams adopting it | ~90-120 s | benefits-led tour, CTA |

It films the **real product** (never mock-ups) with a privacy mask that swaps the test account's identity for a demo persona. It narrates with **ElevenLabs** and edits branded 1080p videos with captions, chapter cards, music, zoom-follow and a CTA end card. Optionally it prepares editable Canva drafts. The process follows [`MASTER_VIDEO_PRODUCTION_SOP.md`](MASTER_VIDEO_PRODUCTION_SOP.md): **12 fixed stages, six agents, five human approval gates**. Only the project inputs change between productions.

## How it works
```
01 init -> 02 inputs -> 03 explore -> 04 feature inventory  [GATE 1: inventory]
        -> 05 screen recording                              [GATE 2: recording]
        -> 06 concept + storyboard + script                 [GATE 3: script]
        -> 08 ElevenLabs voiceover                          [GATE 4: voiceover]
        -> 09 edit -> 10 QA                                 [GATE 5: final]
        -> 11 export + verify -> 12 archive
```

| SOP agent | Claude Code agent | Does |
|---|---|---|
| 1 Project coordination | `/make-video` + `tools/project.py` | stage control, approvals, blockers, export, archive |
| 2 Product exploration | `product-explorer` | read-only exploration, feature inventory, workflows, shot list |
| 3 Browser automation | `recorder` | Playwright scenes at 1080p30, never-click guard, branded cards |
| 4 Scriptwriting | `script-writer` | concept, storyboard, narration per video type and audience |
| 5 Voiceover and editing | `voiceover`, `editor` | ElevenLabs narration; master MP4, captions, stems, clips |
| 6 Quality assurance | `reviewer` | automated media checks + frame review, export verification |

The approval gates are enforced in code: recording refuses to start before the inventory is approved, voice before the script, rendering before the voice, and export before the final approval.

## Prerequisites
- Windows 10/11 or macOS (Linux works with a Chrome path change)
- Node.js 18+, Python 3.12+, Google Chrome
- Claude Code (for the agents; every tool also runs on its own)
- An ElevenLabs account and API key (edge-tts is built in for draft voices)
- About 2 GB of free disk space for dependencies and media

ffmpeg comes with the `imageio-ffmpeg` Python package; nothing else to install.

## Setup (once)
```bash
npm install
pip install -r requirements.txt
```
Set the ElevenLabs key as an environment variable (or put `ELEVENLABS_API_KEY=...` in a `.env` file in the repo root; it is gitignored):
```powershell
setx ELEVENLABS_API_KEY "<your key>"          # Windows (new terminals)
```
```bash
export ELEVENLABS_API_KEY="<your key>"        # macOS / Linux
```

## Start a production
From Claude Code:
```
/make-video new lms-creator-demo
```
The coordinator asks for the brief, creates the project and walks every stage, stopping at each gate for your approval. To do the setup step by hand:
```bash
python tools/project.py new lms-creator-demo --company "Acme" --product "LMS" --role "Creator" \
    --audience "University decision-makers" --url https://lms.example.com --video demo:demo --video creator-tutorial:tutorial
python tools/project.py check      # what is still missing (tools, access, mask, voice, brand)
python tools/project.py status     # stages, gates, blockers, deliverables
```
Then fill in, inside `projects/<slug>/`:
1. `00_Project_Config/project.config.json`: brief (audience, objective, message, CTA), `product_url`, `brand`, `voice` (approved ElevenLabs `voice_id`; `python voice/tts.py --list-voices`), `videos`, `cards`, `safety.never_click`.
2. `00_Project_Config/INPUTS_CHECKLIST.md`: the SOP input package.
3. `01_Product_Access/ACCESS.md` (no passwords) and `mask.config.json`: copy `mask.config.example.json` and replace every `REAL_*` with the strings that identify the test account on screen. Live exploration and recording refuse to run without it. It is gitignored. **Never commit it.**
4. `02_Branding_Assets/`: logo and font.

## Sign in (once per session, by hand)
The tools never log in. Start a separate Chrome with remote debugging and sign in yourself:

**Windows (PowerShell)**
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9333 --user-data-dir="$env:USERPROFILE\video-recording-profile"
```
**macOS**
```bash
open -na "Google Chrome" --args --remote-debugging-port=9333 --user-data-dir="$HOME/video-recording-profile"
```
Sign in with the role's test account and leave the window open. Use the same port as `cdp_port`. The dedicated `--user-data-dir` keeps your everyday profile away from the debug port.

## Tools by stage (all from the repo root; add `--project <slug>` to target a non-active project)
| Stage | Command |
|---|---|
| 01-02 | `python tools/project.py new|use|list|check|status` |
| 03 Explore | `node recorder/explore.js --public` · `node recorder/explore.js [--max 40] [route ...]` (read-only, navigation only) |
| 05 Record | `node recorder/rec-cards.js` · `node recorder/rec-scenes.js <video> --list` · `node recorder/rec-scenes.js <video> [scene ...]` |
| 08 Voice | `python voice/tts.py --video <video>` · `python voice/tts_qa.py --video <video>` · `python voice/tts.py --list-voices` |
| 09 Edit | `python editor/render.py <video> --plan` · `python editor/render.py <video>` |
| 10 QA | `python tools/media_check.py <video>` + the `reviewer` agent -> `11_QA_Reports/REVIEW.md` |
| Gates | `python tools/project.py approve <inventory|recording|script|voiceover|final> [--video V] --by "<name>"` |
| 11-12 | `python tools/project.py export <video>` · `python tools/project.py archive [--zip]` |

Scene errors (failed action, missing selector, visible error text, refused click) stop the scene. They are logged to `11_QA_Reports/errors/errors.json` with a screenshot, and the run moves on to the next scene.

## Project layout
```
projects/<slug>/
  00_Project_Config/       project.config.json, status.json (stages, approvals, blockers), INPUTS_CHECKLIST.md
  01_Product_Access/       ACCESS.md (no passwords), mask.config.json + redact/ (gitignored)
  02_Branding_Assets/      logo, fonts, references
  03_Feature_Inventory/    EXPLORATION_REPORT.md, FEATURE_INVENTORY.md, DISCREPANCIES.md, inputs/ (gitignored)
  04_Workflow_Documentation/ WORKFLOWS.md, SHOTLIST.md, shots.json
  05_Screen_Recordings/    scenes/<video>.scenes.js, RECORDING_REPORT.md, raw/ + record/ (gitignored)
  06_Screenshots/          exploration + reference screenshots (gitignored)
  07_Script_Storyboard/    <video>.json, STORYBOARD.md
  08_Voiceover/            <video>/*.mp3, durations.json, VOICE_REPORT.md (gitignored media)
  09_Video_Editing/        timelines/<video>.timeline.json, EDIT_NOTES.md, out/ + canva/ (generated)
  10_Final_Exports/        exported MP4 + SRT (gitignored), EXPORT_LOG.md, ARCHIVE_MANIFEST.json
  11_QA_Reports/           REVIEW.md, media_check_<video>.json, errors/, frames/
projects/_template/        what `project.py new` copies
projects/colaraz-admissions/  pilot project: a complete worked example (tutorial + onboarding)
```
Framework code: `.claude/` (agents, `/make-video`), `tools/` (project CLI, media checks), `recorder/` (explorer, scene runner, cards, mask), `voice/`, `editor/render.py`, `prompter/`, `canva/`, `assets/` (card template, default font), `config/project_config.py`.

## Manual recording option
To drive the product yourself instead: `node recorder/mask-keeper.js` keeps the mask on, `python prompter/build.py` builds a voice prompter, and you screen-record each scene to `05_Screen_Recordings/record/`. Full checklist: [`recorder/RECORDING_GUIDE.md`](recorder/RECORDING_GUIDE.md).

## Canva drafts (optional)
The Canva connector cannot upload video, so the editable draft is built from poster frames plus per-segment clips you drop in yourself. See [`canva/CANVA_PLAN.md`](canva/CANVA_PLAN.md). Nothing is committed in Canva without an explicit yes.

## Safety and privacy rules
These are built into the agents and the code. Keep them when you adapt the pipeline:
- **Never click** anything that changes data, spends money, ends the session or sends a message: Save, Submit, Apply, Delete, Logout, Login, Sign up, Send, Pay, Publish, Invite, Approve and similar. `r.click` refuses them and stops the scene. Add product-specific labels in `safety.never_click`. Hover and narrate instead.
- **Never log in** from code. You sign in by hand. Only one browser tool runs at a time. The explorer only navigates by URL and skips logout, delete and download links.
- **Never invent functionality.** Every scripted claim maps to a feature seen in the product.
- **Stop on error, one take per scene.** No retry loops against a production product.
- **Privacy mask always on.** Every shot is checked for `leak_patterns`; any `IDENTITY LEAK` discards the take, and the explorer withholds the page text and screenshot.
- **No personal data or secrets in git.** Masks, media, screenshots and source docs are gitignored; the ElevenLabs key lives only in the environment. Before pushing, grep the repo for the strings in your mask configs.
- **Human approval gates** cannot be skipped: only the owner approves.
