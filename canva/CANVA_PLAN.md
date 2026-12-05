# Canva plan: editable versions of the films

How the pipeline turns the rendered films of any project into editable Canva drafts through the Canva connector tools. Paths below are relative to the project folder (`projects/<slug>/`); generated files live in `09_Video_Editing/out/` and `09_Video_Editing/canva/`. Findings come from an end-to-end test with one segment of the pilot project (nothing was committed). Rule: **never commit (finalize) a Canva design without explicit user approval.**

## What was tested (2026-11-30)

| Step | Tool | Result |
|---|---|---|
| Create a 1920x1080 design | `create-design` (format "Video (Landscape)", short brief) | OK: a 1-page 1920x1080 test design. Canva reports the design type as `unknown`, not explicitly "video". It also generates AI content (a title and a bar) that has to be deleted. |
| Upload segment **video** | `create-upload-url` + `POST` raw bytes (`canva/upload.py`) | **Rejected.** HTTP 400 `Unsupported file format MP4`, then `... MOV` and `... WEBM` (same clip remuxed or re-encoded). The agent upload endpoint does not accept video. |
| Upload a **poster frame** (PNG 1920x1080) | same | OK: HTTP 201 `{"mediaId":"..."}` |
| Build one segment page | `read-design` (open_transaction) + `edit-design` keep_open | OK: deleted the AI elements; `insert_fill` image at 0,0,1920x1080 (a replaceable media fill); caption box (`insert_shape` rounded rect in brand dark at 0.85 opacity, plus a brand-primary accent bar); caption `add_text` + `format_text` (36 px, white, centred); chapter pill shape + text ("04 · Find your program", 26 px bold white); `replace_speaker_notes` with the segment file and caption timings; `add_page` 1920x1080. The thumbnail matched the burned-in look of render.py. |
| Save | `edit-design` finalize | **Cancelled** (`finalize="cancel"`). Nothing was committed. |
| Other routes | `upload-asset-from-url`, `import-design-from-url` | Not usable. They need a public URL, and the tools forbid re-hosting local or generated files. Our footage is of a live portal, so it must not be put on public hosting. |
| Video generation | `create-video` | Not suitable. It generates AI footage (max 30 s) and cannot use our recordings or voice. |


## Constraint that shapes the plan
The agent tools **cannot put a video file into Canva.** Images, shapes, text, pages and notes all work. So the editable version is built as follows: Claude builds everything except the video fills, and the user drops the segment MP4s in. With `09_Video_Editing/out/segments/<video>/*.mp4` that is one bulk upload plus one drag per page.

## Recommended workflow (after approval and after the final render)
1. `python editor/render.py <video>`, then `python canva/prepare.py <video>` (poster frames + `09_Video_Editing/canva/<video>/pages.json` with per-page speaker notes). This produces `09_Video_Editing/out/segments/<video>/NN_name.mp4` (clean footage with auto-zoom, voice + ducked music, no burned captions), `09_Video_Editing/out/<video>.plan.json` (segment durations, caption chunks with per-segment times) and `09_Video_Editing/out/<video>.srt`.
2. For each segment, extract a poster frame (PNG) and upload it (`create-upload-url` + `canva/upload.py`). Also upload the brand logo (`brand.logo`, in `02_Branding_Assets/`) once.
3. Create one design per film, titled with the video's `title` from the project config (one page per segment, e.g. 15 for the pilot tutorial), 1920x1080. Each needs one `create-design`, then `add_page` until the page count matches `plan.json`.
4. Per page, in one `edit-design` transaction (keep_open):
   - `insert_fill` poster image at 0,0,1920x1080. This is a replaceable media fill and becomes the video slot. Alt text: "Replace with <segment>.mp4".
   - Chapter pill (shape + text) on scene pages.
   - **Captions:** one text layer per caption chunk in the lower third (box shape + brand-primary bar + white text). Canva's API cannot set per-element timing, so the chunks for a page are stacked as separate layers and their in/out times go in the speaker notes. The user sets timing in the Canva timeline, or (simpler, recommended) uploads `09_Video_Editing/out/<video>.srt` with Canva's own captions feature and keeps only the chapter pill and title text as layers.
   - Speaker notes: segment file name, duration, line ids + caption times from `plan.json`.
   - The cards (intro, chapters, outro, onboarding CTA) can be rebuilt natively in Canva as editable text on the brand colours, with the logo image. That makes chapter titles fully editable rather than baked into the card video.
5. Show page thumbnails to the user; **commit only after explicit approval.**
6. Manual step for the user (from Canva Help): Uploads > Upload files > select all `09_Video_Editing/out/segments/<video>/*.mp4` at once. Then on each page select the poster fill > Replace > pick the matching clip. Page length follows the clip length. Add 0.4 s Dissolve transitions between pages. The clip's own audio (voice + music) is kept.
7. Fallback / reference: `09_Video_Editing/out/<video>_master.mp4` is the finished film with burned-in captions. It can also be uploaded by hand as a single-page Canva video, but then it is not editable per segment.

## Known limits
- Font: `format_text` exposes size, weight, colour and alignment but no font family. Text layers come out in Canva's default sans, not the brand font. Switch the font in Canva (or apply a brand kit if one exists: `list-brand-kits`).
- Per-element timing (caption in/out within a page) is not settable through the tools. Use SRT captions in Canva, or set it manually.
- `edit-design` requires a before/after thumbnail review per page. Budget about 2 tool calls per page (around 30 for the tutorial).
- Uploads: each URL is single-use; `canva/upload.py` logs every upload to `canva/upload_log.jsonl`.
