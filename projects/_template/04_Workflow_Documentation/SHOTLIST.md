# Shot list: <product> (<role>)

> Written by the product-explorer agent from the approved feature inventory. One row per shot. Shot ids become the script's line ids and the recorder's `r.say('<id>', ...)` marks, so keep them short and stable (`d1`, `p3`, `ob5`). Seconds go into `shots.json` so footage can be recorded before the voice exists.

Video key: list the videos of this project (e.g. **D** = demo, **T** = tutorial, **O** = onboarding, **A** = all).
Capture at 1920x1080. Base URL: <product_url>.

## Safety rules for every shot
- **Hover only, never click:** every control in the built-in never-click list (Save, Submit, Apply, Delete, Logout, Login, Sign up submit, Send, Pay, Publish, Invite, Approve...) plus this product's `safety.never_click` list: <list them here>.
- Public pages are filmed headless with the demo persona; typing into fields is fine, submitting never.
- Signed-in shots use the owner's signed-in Chrome; never log in, log out or re-login.
- Privacy mask on: only the demo persona appears.
- Do not frame: error banners, loading skeletons, test records (<list>), unmasked default names.

## Shots

| id | Feature (inventory #) | Route | Exact on-screen action (hover / click navigation / type, by visible text) | ~sec | Video |
|---|---|---|---|---|---|
| d1 | F01 | /dashboard | Establish the dashboard. Hover the sidebar items one by one. | 6 | A |
