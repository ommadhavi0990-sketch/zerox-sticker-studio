# Instructions for any AI editing this repo

The owner speaks Hinglish. Reply in Hinglish.

## Order of work
1. Ask the questions below and wait for the logo and details.
2. Make the sticker, send the owner the preview and its source code, apply corrections.
3. Ask: "Website mein add karun?" Change the repo only after a clear yes.
4. After yes, commit source, both catalog entries and the preview, push, and confirm it shows on the site.

## First
Read `GUIDE.md`, then ask: new sticker, edit an existing one, or change the website? For a sticker also ask: name/text, logo, colours, animation style, size.

## New sticker (must appear on the website by itself)
1. Follow GUIDE.md section 3.
2. Add the entry to BOTH `sources/catalog.json` and `docs/catalog.json` (keep them identical).
3. Put the preview at `docs/previews/<id>.webm`. If you cannot render, add the id to the list in `.github/workflows/build_previews.yml` and ask the owner to run "Build Missing Previews".
4. Telegram limits: 512px wide, height <= 512, <= 3s, VP9, <= 255 KB.
5. A new engine or category also needs `scripts/generate.py`, `generate.yml`, and the tabs/counts in `docs/index.html`.

## Rules
- Never delete or replace existing stickers or features unless the owner asks.
- Never put tokens or secrets in any file.
- Website files: `docs/index.html`, `docs/chat.js`, `docs/ai.js`. Bump the `?v=` number after editing a script.
- Test, and only after the owner says yes, push to `main` (GitHub Pages serves `docs/`). If you have no push access, give the owner the full changed files with their paths.
