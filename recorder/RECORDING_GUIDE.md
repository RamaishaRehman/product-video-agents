# Recording it yourself: quick guide

Use this when you want to drive the product by hand instead of letting the recorder agent do it. All commands run from the repo root, against the active project (`python tools/project.py status`; add `--project <slug>` to pick another).

## Before you start (once)
1. **Signed-in Chrome:** start Chrome with remote debugging and sign in by hand (see `01_Product_Access/ACCESS.md` in the project). Keep the window maximised at 100 % zoom, with no extensions, popups or devtools visible.
2. **Mask helper:** run `node recorder/mask-keeper.js` and leave it running. It swaps the test account's real details (from `01_Product_Access/mask.config.json`) for the demo persona, and prints a WARNING if anything from `leak_patterns` is still visible. It refuses to start without the mask config.
3. **Prompter:** run `python prompter/build.py`, then open `prompter/index.html` in a *different* browser window. Put it on a second screen if you have one.
4. **Screen recorder:** on Windows, Xbox Game Bar (Win+G, then the gear → Capturing → Audio to record: **All**) or OBS; on macOS, OBS or QuickTime with system audio. Record the **Chrome window only**, with system audio on (the prompter's beep and voice are used for syncing).

## For each scene
1. In the prompter, choose the video and the scene.
2. Click Chrome and start recording (Game Bar: **Win+Alt+R**).
3. Click **Start** in the prompter and switch back to Chrome during the 3-2-1 countdown. The beep marks the start.
4. Do each **green action** while its voice line plays. Move the mouse calmly and pause on the thing being described.
5. Press **Space** in the prompter to pause it if you need time (e.g. a slow page load).
6. When it says **Done**, stop recording.
7. Save the file as `projects/<slug>/05_Screen_Recordings/record/<video>_<scene>.mp4`.

## Never click
Anything that changes data, spends money, ends the session or sends a message: Save / Submit / Apply / Select / Start / Verify / Delete / Remove / Logout / Login / Sign up / Send / Pay / Purchase / Publish / Invite / Approve, plus the product's own list in the shot list. Hover over them instead.

## If something goes wrong
- An error banner, "Forbidden", a loading skeleton or an unmasked default name appears: stop, discard the take, wait for the page to load fully, and record the scene again later (one more take, with the owner's agreement).
- mask-keeper prints a WARNING: stop recording, delete the take, add the missing string to the mask config, and restart mask-keeper.

## Done?
Tell Claude which files are in `05_Screen_Recordings/record/`. The editor points the timeline segment's `src` at each file, syncs it to the voice, and renders.
