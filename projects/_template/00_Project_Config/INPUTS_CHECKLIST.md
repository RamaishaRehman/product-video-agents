# Project inputs (SOP stages 01-02)

Fill this in with the project owner before product exploration starts. Tick each item when it is verified, not when it is promised. Missing items are recorded as blockers (`python tools/project.py block "..."`).

## Stage 01: project definition (also in `project.config.json` -> `project`)
- [ ] Company and product name
- [ ] User role to demonstrate (e.g. Creator, Instructor, Student, Administrator)
- [ ] Target audience (who watches, what they already know)
- [ ] Video objective (what the viewer should think, feel or do afterwards)
- [ ] Main product message (one sentence)
- [ ] Video type(s) and target duration: `demo` (~2-3 min, decision-makers), `tutorial` (~4-5 min, step by step), `onboarding` (~90-120 s, new customers)
- [ ] Format and resolution (default MP4 1920x1080, 16:9, 30 fps)

## Stage 02: input package

### A. Product access (`01_Product_Access/`)
- [ ] Product URL
- [ ] Dedicated test account for the selected role. The owner keeps the credentials and signs in by hand; they are never written to any file
- [ ] Login or signup journey to demonstrate (or "not in scope")
- [ ] Permissions of the test account confirmed (can see every feature in scope)
- [ ] Privacy mask: `mask.config.json` created from the example with the test account's real identity strings

### B. Product documentation (`03_Feature_Inventory/inputs/`, not committed)
- [ ] Approved feature-list PDF
- [ ] Feature descriptions
- [ ] Modules and submodules
- [ ] Relevant workflows
- [ ] Sample or demo data available in the test account (no real customer data)

### C. Branding (`02_Branding_Assets/` + `project.config.json` -> `brand`)
- [ ] Logo (PNG, transparent or on white)
- [ ] Brand colours: primary, dark, accent
- [ ] Font file (TTF/OTF) and its CSS family name
- [ ] Intro and outro references
- [ ] Visual guidelines

### D. Video requirements
- [ ] Target audience per video
- [ ] Main communication objective
- [ ] Call to action (exact wording and URL)
- [ ] Preferred language
- [ ] Voiceover style and the approved AI voice (`voice.edge_voice`, pick from `python voice/tts.py --list-voices`)
- [ ] Duration per video

**Output:** complete and verified input package. Run `python tools/project.py check` and resolve or record every MISSING line.
