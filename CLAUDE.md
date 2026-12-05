# CLAUDE.md

A reusable, product-agnostic pipeline for **product demo, tutorial and onboarding videos** of any web product. It films the real product (never a mock-up) with a privacy mask, narrates it with an AI voice (edge-tts, free, no key), and edits branded 1080p videos with captions. It implements `MASTER_VIDEO_PRODUCTION_SOP.md`: 12 fixed stages, six agents, five human approval gates. Only the project inputs change between productions; the workflow does not.

Run everything from the repo root. Coordinate with `/make-video` (`.claude/commands/make-video.md`).

## Projects
One production (product + role + audience) = one folder `projects/<slug>/` with the SOP layout:
`00_Project_Config` (config, status.json, inputs checklist) · `01_Product_Access` (ACCESS.md, mask.config.json, gitignored) · `02_Branding_Assets` · `03_Feature_Inventory` · `04_Workflow_Documentation` (workflows, SHOTLIST.md, shots.json) · `05_Screen_Recordings` (scenes/*.js; raw/ gitignored) · `06_Screenshots` · `07_Script_Storyboard` · `08_Voiceover` · `09_Video_Editing` (timelines; out/ gitignored) · `10_Final_Exports` · `11_QA_Reports`.
- `python tools/project.py new <slug> ...` copies `projects/_template/` and makes the new project active; `use <slug>` switches; any tool also accepts `--project <slug>`.
- `projects/colaraz-admissions/` is the pilot: a complete worked example (scripts, scenes, timelines). Copy patterns from it, never its product-specific content.
- Config loaders: Python `config/project_config.py`, JS `recorder/config.js`. Paths in a project config are relative to the project folder.

## Agents (`.claude/agents/`) mapped to the SOP
| SOP | Agent | Stages | Main outputs |
|---|---|---|---|
| 1 Coordination | `/make-video` (main session) + `tools/project.py` | all, gates | status.json, approvals, blockers, export, archive |
| 2 Product exploration | product-explorer | 03-04 | exploration report, feature inventory, workflows, shot list |
| 3 Browser automation | recorder | 05 | scene files, raw recordings, cards, recording report |
| 4 Scriptwriting | script-writer | 06 | concept, storyboard, `<video>.json` |
| 5 Voiceover + editing | voiceover, editor | 08, 09 | AI-voice narration; master MP4, SRT, clips |
| 6 Quality assurance | reviewer | 10-11 | REVIEW.md, media checks, export verification |

Stage order: init -> inputs -> explore -> inventory **[gate 1]** -> record **[gate 2]** -> script/storyboard **[gate 3]** -> voice **[gate 4]** -> edit -> QA -> **[gate 5]** export -> archive.
Gates are enforced in code: recording needs `inventory`, voiceover needs `script`, rendering needs `voiceover`, export/archive need `final`. Only the owner approves, in conversation; the coordinator records it with `python tools/project.py approve <gate> [--video V] --by "<name>"`. Never record an approval on your own. `ALLOW_UNGATED=1` is for dry runs only.

## Key contracts
- Script JSON: `{scene: [[line_id, narration, cue], ...]}`. Line ids = shot ids from SHOTLIST.md; they link the recorder (`r.say(id, ...)`), voice files (`08_Voiceover/<video>/<id>.mp3`, `durations.json`) and timelines.
- Shot holds: `04_Workflow_Documentation/shots.json` `{id: seconds}` let footage be captured before the voice (SOP order); with voice present, shots hold for the voice line.
- Recorder output: `05_Screen_Recordings/raw/<scene>.mp4` + `.marks.json`, manifest `recordings.json`. The editor picks the newest recording whose marks contain a segment's line ids.
- Errors: `11_QA_Reports/errors/errors.json` + screenshots.
- Voice: project config `voice` (`edge_voice`, `rate`); any voice from `python voice/tts.py --list-voices`. No API key needed.

## Hard safety rules (every agent, every session)
- Never click Save / Submit / Apply / Select / Start / Verify / Delete / Remove / Logout / Login / Sign up / Send / Pay / Purchase / Publish / Invite / Approve or anything that changes data, spends money, ends the session or sends a message. Hover instead. `r.click` refuses these and stops the scene (extend per product via `safety.never_click`).
- Never log in or out. The owner signs in by hand in a Chrome started with `--remote-debugging-port`. Only one browser tool runs at a time; only the recorder runs scenes; the explorer is navigation-only.
- Stop a scene on any error, save a screenshot to `11_QA_Reports/errors/`, move on. One take per scene (`--retake` only on the owner's decision).
- Never invent functionality: every claim maps to a feature seen in the product (feature inventory). Real recordings only.
- Privacy mask always on. Never write real personal data or credentials into any tracked file, commit message, log or report. Before committing, grep the repo for the strings in every `projects/*/01_Product_Access/mask.config.json`.
- If a tool, permission, key or account is missing, report the exact blocker (`tools/project.py block`) and continue the independent work.
- Canva: never finalize, share or delete a design without explicit approval.

## Useful checks
```
python tools/project.py status            # stages, gates, blockers, deliverables
python tools/project.py check             # preflight: tools, access, mask, voice, brand
node recorder/rec-lib.js                  # config + mask + never-click self-test (no browser)
python editor/render.py <video> --plan
python voice/tts_qa.py --video <video>
python tools/media_check.py <video>
```
