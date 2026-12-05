# AI-POWERED PRODUCT VIDEO PRODUCTION
## Master Standard Operating Procedure (SOP)

**Version:** 1.0 (generic)
**Purpose:** Repeatable production of professional, client-ready product videos (demos, tutorials and onboarding videos) for any web product, using Claude Code, VS Code, AI agents, browser automation and AI voice generation.

---

## 1. Objective

Establish one standardized, reusable workflow to produce videos for any product, any user role and any audience.

The production system should automate as much of the process as possible, from product exploration and screen recording to scripting, voiceover, editing and final video export.

The workflow remains fixed. Only the product, role, features, branding, audience and project-specific requirements change.

## 2. Video types

| Type | Audience | Typical length | Focus |
|---|---|---|---|
| Product demo | Decision-makers evaluating the product | 2-3 min | Challenges, capabilities, operational benefits, value, call to action |
| Tutorial | End users learning a role | 4-5 min | Step by step, one action at a time, chapters |
| Onboarding | New customers or teams adopting the product | 90-120 s | Benefits-led tour, call to action |

## 3. Production technology

| Tool | Purpose |
|---|---|
| VS Code | Main production environment |
| Claude Code | AI orchestration and production management (`/make-video`) |
| Six AI agents | Specialized production responsibilities |
| Browser automation (Playwright) | Product exploration and screen recording |
| edge-tts | AI voiceover (neural voices, no key) |
| Video editing pipeline (`editor/render.py`) | Assembly, synchronization, captions and rendering |
| Brand assets of the product owner | Visual identity and consistency |

Reuse existing project configurations, agents, scripts and integrations wherever possible. Do not rebuild working components without a demonstrated need.

---

# 4. Fixed video production workflow

Every video follows these 12 stages in the same sequence.

## Stage 01: Project initialization
Create a new project from the template (`python tools/project.py new <slug>`). Define the company, product, user role, target audience, video type(s), video objective, main product message, desired duration, and format and resolution.

**Output:** project configuration and production folder.

## Stage 02: Input collection
- **A. Product access:** product URL; a dedicated test account for the selected role (credentials stay with the owner, who signs in by hand); the login or signup journey to demonstrate; the test account's permissions.
- **B. Product documentation:** the approved feature list; feature descriptions; modules and submodules; relevant workflows; sample or demo data.
- **C. Branding:** logo, brand colours, fonts, intro and outro references, visual guidelines.
- **D. Video requirements:** target audience, main communication objective, call to action, preferred language, voiceover style and the approved voice, and duration.

**Output:** a complete and verified input package (`INPUTS_CHECKLIST.md`, `python tools/project.py check`).

## Stage 03: Product exploration
The product explorer accesses the actual product with the designated test account, read-only. It opens the product URL, reviews the login journey, reaches the role dashboard, explores every approved module and feature, identifies the available actions and workflows, identifies the most important capabilities, and documents the navigation sequence. No functionality is invented or assumed.

**Output:** product exploration report.

## Stage 04: Feature inventory and workflow mapping
For every feature, document the module, feature name, purpose, user action, workflow steps, expected result, screen reference and importance for the target audience. Categorize features as core, supporting or advanced, and prioritize them against the video objective.

**Output:** approved feature inventory, shot list and recording sequence.

## Stage 05: Screen recording
The browser automation agent executes the documented workflows and captures real product interactions. The recordings use a consistent resolution and zoom in a clean browser, with smooth navigation and no unnecessary mouse movement. Important actions are clearly visible, no credentials or confidential data are exposed, and loading screens are cut out. Reference screenshots are captured separately.

**Output:** organized raw recordings, screenshots and a recording report.

## Stage 06: Video concept and storyboard
The scriptwriting agent develops the narrative for the intended audience and video type. For decision-makers, it emphasizes the challenges, product capabilities, operational benefits, efficiency improvements and value.

The storyboard has one row per scene: scene number, scene title, duration, visual, voiceover, on-screen text and transition.

**Output:** video concept, script and storyboard.

## Stage 07: Human approval of the script
The project owner reviews product accuracy, feature coverage, narrative flow, audience relevance, voiceover text, call to action and duration. No voiceover production begins until the script is approved.

## Stage 08: Voiceover
The approved narration is divided into lines and generated with the approved AI voice and style. Pronunciation, pacing and audio quality are reviewed. The voice stays consistent across all videos of the same company.

**Output:** approved voiceover audio files.

## Stage 09: Video editing and assembly
Combine the real product recordings with the approved voiceover and branding. Where the concept calls for them, add an intro, scene titles or chapter cards, captions, transitions, background music, the logo, a closing call to action and an end card. The narration must match the screen being shown.

**Output:** first complete video draft.

## Stage 10: Quality assurance
- **Product accuracy:** features are genuine, screens and workflows are correct, and there are no misleading claims.
- **Visual quality:** consistent branding, readable captions, smooth transitions, correct resolution and no blank screens.
- **Audio quality:** clear narration, correct pronunciation, no clipping, proper sync and appropriate music levels.
- **Content quality:** logical narrative, relevance to the audience, appropriate pacing and a clear call to action.

**Output:** QA report and a revised video if required.

## Stage 11: Final approval and export
The owner reviews the final video. Once it is approved, the video is exported and the exported file is verified. The owner checks playback from beginning to end and confirms audio and video sync.

**Standard export:** MP4, 1920 × 1080, 16:9, unless another format is requested.

## Stage 12: Project archiving and reuse
Archive the final video, raw recordings, screenshots, approved script, storyboard, voiceover files, branding assets, QA report and project configuration. Preserve the framework for the next project: only project-specific inputs should need updating.

---

# 5. Six AI agent responsibilities

| Agent | Responsibility | Implementation | Deliverable |
|---|---|---|---|
| 1 | Project coordination | `/make-video` + `tools/project.py` | Stage control, approvals, blockers |
| 2 | Product exploration | `product-explorer` | Feature inventory and workflow mapping |
| 3 | Browser automation | `recorder` | Real screen recordings |
| 4 | Scriptwriting | `script-writer` | Concept, script and storyboard |
| 5 | Voiceover and editing | `voiceover`, `editor` | Audio and assembled video |
| 6 | Quality assurance | `reviewer` | QA report and final verification |

Agents work sequentially wherever one agent's output is required by the next. The coordinator tracks dependencies, status and blockers.

---

# 6. Standard project folder structure

```text
projects/<slug>/
├── 00_Project_Config/
├── 01_Product_Access/
├── 02_Branding_Assets/
├── 03_Feature_Inventory/
├── 04_Workflow_Documentation/
├── 05_Screen_Recordings/
├── 06_Screenshots/
├── 07_Script_Storyboard/
├── 08_Voiceover/
├── 09_Video_Editing/
├── 10_Final_Exports/
└── 11_QA_Reports/
```

Each product-role video project has its own folder.

---

# 7. Mandatory human approval checkpoints

1. Feature inventory approval.
2. Screen recording completeness approval.
3. Script and storyboard approval.
4. Voiceover approval.
5. Final video approval.

AI agents may continue automated preparation and validation, but they never bypass these gates. The tools enforce them, and only the project owner approves.

---

# 8. Reusable project configuration

| Field | Example |
|---|---|
| Company | Acme |
| Product | LMS |
| Role | Creator |
| Audience | University decision-makers |
| Video type | Demo, tutorial or onboarding |
| Website URL | Product URL |
| Access | Dedicated role account |
| Feature list | Approved feature document |
| Branding | The company's brand assets |
| Video objective | Product demonstration |
| Video duration | Project-specific |
| Voiceover | AI voice via edge-tts (approved voice) |
| Call to action | Project-specific |

Changing these inputs starts a new production project without changing this SOP.

---

# 9. Production rules

1. Never invent product functionality.
2. Always explore the actual product before scripting.
3. Use real product screen recordings, never fabricated interfaces.
4. Use approved branding assets.
5. Maintain consistent voiceover quality.
6. Keep narration synchronized with the product demonstration.
7. Never expose passwords, personal or confidential data.
8. Never perform destructive actions in production environments.
9. Preserve existing working code and integrations.
10. Never skip mandatory approval checkpoints.
11. Maintain consistent output quality across products.
12. Reuse the master workflow for every future project.
13. Verify that the browser automation, recording, voiceover and rendering tools actually exist before relying on them.
14. If a capability or permission is missing, report the exact blocker and continue the independent work that can safely proceed.

---

# Final operating principle

**One master workflow. Six specialized agents. Standardized inputs. Automated execution. Controlled human approvals. Consistent, client-ready videos.**
