# Branding assets

Put the approved brand files here and point `project.config.json` -> `brand` at them:

| File | Config key | Used by |
|---|---|---|
| `logo.png` | `brand.logo` | intro, chapter and CTA cards (`assets/card.html`), Canva drafts |
| `fonts/<family>.ttf` | `brand.font` (file), `brand.font_css` (family name) | cards, captions and chapter pills (`editor/render.py`) |
| colours | `brand.primary`, `brand.dark`, `brand.accent`, `brand.text` | cards, caption box and accent bar, chapter pill, stage tracker |
| intro / outro references, guidelines | (not read by tools) | script-writer and editor follow them by hand |

If no font file is given, the framework default `assets/fonts/Outfit-VF.ttf` is used.
