# ZEROX Sticker Studio — Architecture & Developer/AI Guide

This repository powers **ZEROX Studio**, a 100% free GitHub Pages + GitHub Actions + Telegram Bot automation system that previews, customizes, renders, and delivers animated Telegram video stickers (`.webm`, `512px` wide, `<= 3.0s`, `VP9`, `<= 255 KB`).

---

## 1. Repository Layout

```
zerox-sticker-studio/
├── docs/                          # GitHub Pages static web app (branch: main, path: /docs)
│   ├── index.html                 # Frontend UI + Telegram Mini App + Actions dispatcher + Live Logs
│   ├── catalog.json               # Master list of all sticker templates (must match sources/catalog.json)
│   └── previews/<id>.webm         # Auto-playing preview animations shown in the UI
├── sources/
│   ├── catalog.json               # Backend template registry used by scripts/generate.py
│   ├── pro_engine/                # HTML5 Canvas + Playwright engine for Exclusive 3D templates
│   │   ├── render_pro.js
│   │   ├── fonts/
│   │   └── assets/logo.jpg
│   ├── 01_zerox_gfx_tg/           # Python + OpenCV + Pillow renderer
│   ├── 02_zerox_gfx_coin/         # Python + Pillow + NumPy renderer
│   ├── 03_zerox_thunder/ ... 09_payment_cash/  # Shared Python Pillow/NumPy pack renderers
│   ├── 10_zerox_gfx_v2/           # Frame-overlay OpenCV + Pillow renderer
│   ├── 11_pay_mohit/              # Python Pillow gold-hex renderer (make_sticker.py)
│   └── bgmi_01/ ... bgmi_18/      # Node.js + Playwright + Canvas renderers (build.js + engine.js)
├── scripts/
│   ├── generate.py                # Universal entry point: logo crop/pad -> config patch -> render -> Telegram spec check
│   └── send_telegram.py           # Delivers .webm via @ZEROX_GFXBOT + creates/appends Official Telegram Sticker Pack
├── bot/
│   └── telegram_bot.py            # Optional zero-dependency polling bot for /start & /studio replies
└── .github/workflows/
    ├── generate.yml               # Renders a sticker on workflow_dispatch, delivers to Telegram, uploads 24h logs & release
    └── build_previews.yml         # Renders missing docs/previews/*.webm files and commits them
```

---

## 2. End-to-End Automation Flow

1. **Frontend (`docs/index.html`)**:
   - Loads `docs/catalog.json` and displays categories (`All`, `Exclusive 3D`, `Payment`, `Brand / GFX`, `BGMI / Store`).
   - Any uploaded image is auto-cropped (`cover` or `contain`) on `<canvas>` to fit GitHub `workflow_dispatch` payload limits (`<= 54 KB` base64).
   - Dispatches `.github/workflows/generate.yml` via GitHub REST API using the user's locally stored PAT (`localStorage` + `Telegram.WebApp.CloudStorage`).
   - Polls job steps in real time (`System Logs`), extracts the `.webm` artifact (with fallback to GitHub Release `renders`), and plays/downloads it.

2. **Backend Renderer (`scripts/generate.py`)**:
   - Copies the template folder to a temporary directory.
   - Normalizes any uploaded logo via Pillow (`EXIF` transpose, `684x684` square `cover`/`contain`, converts to `.jpg` or `.png` depending on `logo_mode`, sets `logo_crop: null`).
   - Updates `config.json` with user text inputs (`params_json`).
   - Runs the template's engine (`render.py`, `make_sticker.py`, `build.js`, or `render_pro.js`).
   - Runs `enforce_telegram_limits()` using `ffprobe` + `ffmpeg` (`libvpx-vp9`) to guarantee `width=512`, `height <= 512`, `duration <= 3.0s`, and `size <= 255 KB`.

3. **Telegram Delivery & Official Sticker Pack (`scripts/send_telegram.py`)**:
   - Uses GitHub Secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ADMIN_CHAT_ID` (comma-separated list supported).
   - Creates or appends to an official Telegram video sticker set (`createNewStickerSet` / `addStickerToSet`, format `video`) named `<slug>_by_<bot_username>`.
   - Sends the sticker (`sendSticker`), raw file (`sendDocument`), and clickable **Add Official Sticker Pack** + **Open Sticker Studio** buttons.

4. **Retention & Logs**:
   - `generate.yml` captures full render + Telegram logs into `out/system_<job_id>.log`.
   - Both `sticker-<job_id>` and `logs-<job_id>` artifacts have `retention-days: 1` (auto-deleted after 24 hours).

---

## 3. How to Add a New Sticker Template

### Option A: Add a new Exclusive 3D template (Recommended — fastest & no bar clones)
1. Open `sources/pro_engine/render_pro.js`:
   - Add entry in `META` (`{ h: 360, fps: 30, frames: 87 }`, keeping `h <= 512`).
   - Write `renderMyNewStyle(ctx, t, cfg)` using helpers (`drawCircleLogo`, `draw3DText`, `drawPill`, `drawSparks`).
   - Register it in `RENDERERS`.
2. Add the template metadata object to **both** `sources/catalog.json` and `docs/catalog.json` with `"category": "exclusive"`, `"engine": "pro_3d"`, `"logo_path": "assets/logo.jpg"`, `"logo_mode": "jpg"`.
3. Add the template ID to `.github/workflows/build_previews.yml` and trigger **Build Missing Previews** in GitHub Actions to generate `docs/previews/<id>.webm`.

### Option B: Add a standalone Python or Node sticker source
1. Put the source folder under `sources/<new_id>/` (with `config.json`, `render.py` or `build.js`, `fonts/`, `assets/`).
2. Add support in `scripts/generate.py` (`patch_config` and `render_source`) if its `config.json` schema differs from existing engines (`py_pack`, `py_coin_v2`, `py_tg_v1`, `py_cv_v2`, `py_mohit`, `node_bgmi`, `pro_3d`).
3. Register it in both `sources/catalog.json` and `docs/catalog.json` (and update `.github/workflows/generate.yml` dependency condition if it needs Node/Playwright or OpenCV).
4. Place its `512px` preview `.webm` at `docs/previews/<new_id>.webm` (or generate it via `build_previews.yml`).

---

## 4. Required GitHub Secrets (for `.github/workflows/generate.yml`)

- `TELEGRAM_BOT_TOKEN`: Bot token from `@BotFather`.
- `TELEGRAM_ADMIN_CHAT_ID`: Comma-separated Telegram numeric chat IDs (e.g. `7175040031,1969067694`).
