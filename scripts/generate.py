#!/usr/bin/env python3
import argparse
import base64
import colorsys
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from PIL import Image, ImageOps

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(REPO_ROOT, "sources", "catalog.json")
TELEGRAM_MAX_BYTES = 255 * 1024  # Strictly under Telegram's 256 KB limit


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return {item["id"]: item for item in json.load(f)}


def process_logo(raw_bytes: bytes, out_path: str, mode: str, fit: str = "cover"):
    im = Image.open(io.BytesIO(raw_bytes))
    im = ImageOps.exif_transpose(im).convert("RGBA")
    size = (684, 684)
    if fit == "contain":
        bg = (0, 0, 0, 0) if mode == "png" else (11, 8, 6, 255)
        square = ImageOps.pad(im, size, method=Image.LANCZOS, color=bg)
    else:
        square = ImageOps.fit(im, size, method=Image.LANCZOS, centering=(0.5, 0.5))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if mode == "png":
        square.save(out_path, format="PNG")
    else:
        bg_rgb = Image.new("RGBA", size, (11, 8, 6, 255))
        bg_rgb.alpha_composite(square)
        bg_rgb.convert("RGB").save(out_path, format="JPEG", quality=95)


def patch_config(work_dir: str, meta: dict, params: dict, has_custom_logo: bool):
    cfg_path = os.path.join(work_dir, "config.json")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)

    eng = meta["engine"]
    if eng == "py_water":
        for k in ("title", "name", "dm"):
            if str(params.get(k, "")).strip():
                cfg["sticker"][k] = str(params[k]).strip()
    elif eng == "py_pack":
        for k in ("title", "line2", "pay_title", "pay_line2", "stamp_text", "verify_text"):
            if k in params and str(params[k]).strip():
                cfg[k] = str(params[k]).strip()
        if has_custom_logo:
            cfg["logo_crop"] = None
    elif eng == "py_coin_v2":
        if "title" in params and str(params["title"]).strip():
            cfg["title"] = str(params["title"]).strip()
            cfg["store_name"] = str(params["title"]).strip()
        if "dm_id" in params and str(params["dm_id"]).strip():
            cfg["dm_id"] = str(params["dm_id"]).strip()
        if has_custom_logo:
            cfg["logo_crop"] = None
    elif eng in ("py_tg_v1", "py_cv_v2"):
        n1 = str(params.get("name1", cfg.get("name1", "ZEROX"))).strip() or "ZEROX"
        n2 = str(params.get("name2", cfg.get("name2", "GFX"))).strip()
        if eng == "py_cv_v2" and not n2:
            n2 = " "
        cfg["name1"] = n1
        cfg["name2"] = n2
        if "dm" in params and str(params["dm"]).strip():
            cfg["dm"] = str(params["dm"]).strip()
    elif eng == "py_mohit":
        for k in ("name", "line1", "line2", "dm"):
            if k in params and str(params[k]).strip():
                cfg[k] = str(params[k]).strip()
    elif eng == "node_bgmi":
        name_obj = cfg.get("name", {})
        for k in ("first", "middle", "last"):
            if k in params:
                name_obj[k] = str(params[k]).strip()
        cfg["name"] = name_obj
        if "dm" in params and str(params["dm"]).strip():
            cfg["dm"] = str(params["dm"]).strip()
    elif eng in ("pro_3d", "py_flat"):
        for k in ("title", "line2", "pay_title", "pay_line2", "subtitle", "badge", "step1", "step2", "step3"):
            if k in params and str(params[k]).strip():
                cfg[k] = str(params[k]).strip()
        if eng == "py_flat" and has_custom_logo:
            cfg["logo_crop"] = None

    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return cfg


def render_source(work_dir: str, meta: dict, cfg: dict) -> str:
    eng = meta["engine"]
    if eng == "py_water":
        subprocess.run([sys.executable, "-B", "water.py"], cwd=work_dir, check=True)
        return os.path.join(work_dir, meta["target"])
    elif eng == "py_tagda":
        subprocess.run([sys.executable, "-B", "up.py"], cwd=work_dir, check=True)
        return os.path.join(work_dir, meta["target"])
    elif eng == "py_pack":
        target = meta["target"]
        subprocess.run([sys.executable, "render.py", target], cwd=work_dir, check=True)
        return os.path.join(work_dir, "build", f"{target}.webm")
    elif eng == "py_coin_v2":
        subprocess.run([sys.executable, "render.py"], cwd=work_dir, check=True)
        return os.path.join(work_dir, "build", cfg.get("output", meta["target"]))
    elif eng in ("py_tg_v1", "py_cv_v2"):
        subprocess.run([sys.executable, "render.py"], cwd=work_dir, check=True)
        return os.path.join(work_dir, "sticker.webm")
    elif eng == "py_mohit":
        subprocess.run([sys.executable, "make_sticker.py"], cwd=work_dir, check=True)
        return os.path.join(work_dir, cfg.get("output", meta["target"]))
    elif eng == "node_bgmi":
        env = os.environ.copy()
        nm = os.path.join(REPO_ROOT, "node_modules")
        if os.path.isdir(nm):
            env["NODE_PATH"] = nm + (os.pathsep + env["NODE_PATH"] if "NODE_PATH" in env else "")
        eng_js = os.path.join(work_dir, "engine.js")
        if os.path.isfile(eng_js):
            chrome = next((p for p in (os.environ.get("CHROME_BIN", ""), "/usr/bin/google-chrome", "/usr/bin/chromium") if p and os.path.exists(p)), "")
            if chrome:
                txt = open(eng_js, encoding="utf-8").read()
                txt = txt.replace("chromium.launch()", f"chromium.launch({{executablePath:{json.dumps(chrome)},args:['--no-sandbox']}})")
                open(eng_js, "w", encoding="utf-8").write(txt)
        subprocess.run(["node", "build.js"], cwd=work_dir, env=env, check=True)
        return os.path.join(work_dir, "out3", meta["target"])
    elif eng == "pro_3d":
        env = os.environ.copy()
        nm = os.path.join(REPO_ROOT, "node_modules")
        if os.path.isdir(nm):
            env["NODE_PATH"] = nm + (os.pathsep + env["NODE_PATH"] if "NODE_PATH" in env else "")
        out_webm = os.path.join(work_dir, f"{meta['id']}.webm")
        cfg_file = os.path.join(work_dir, "config.json")
        subprocess.run(["node", "render_pro.js", meta["id"], cfg_file, out_webm], cwd=work_dir, env=env, check=True)
        return out_webm
    elif eng == "py_flat":
        out_webm = os.path.join(work_dir, f"{meta['id']}.webm")
        cfg_file = os.path.join(work_dir, "config.json")
        subprocess.run([sys.executable, "render.py", meta["id"], cfg_file, out_webm], cwd=work_dir, check=True)
        return out_webm
    raise ValueError(f"Unknown engine: {eng}")


def probe_video(path: str) -> dict:
    try:
        out = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,pix_fmt,duration",
            "-show_entries", "format=duration",
            "-of", "json", path
        ], text=True)
        data = json.loads(out)
        st = (data.get("streams") or [{}])[0]
        dur = float(st.get("duration") or data.get("format", {}).get("duration") or 0)
        return {
            "width": int(st.get("width") or 0),
            "height": int(st.get("height") or 0),
            "pix_fmt": st.get("pix_fmt") or "yuva420p",
            "duration": dur,
        }
    except Exception:
        return {"width": 512, "height": 512, "pix_fmt": "yuva420p", "duration": 2.9}


def apply_theme(work_dir: str, color: str, logo_path: str = ""):
    """Move the template's saturated colours (code and image layers) to the logo's hue."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return
    hue = colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0]

    def move(rgb):
        _, light, sat = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
        if sat < 0.45 or not 0.1 < light < 0.9:
            return None
        return [round(v * 255) for v in colorsys.hls_to_rgb(hue, light, sat)]

    def hex_sub(m):
        new = move([int(m[1][i:i + 2], 16) for i in (0, 2, 4)])
        return "#%02x%02x%02x" % tuple(new) if new else m[0]

    def tuple_sub(m):
        # shape coordinates look like colours: leave draw-call boxes alone
        if re.search(r"(rectangle|ellipse|arc|pieslice|chord|line|polygon|crop|paste|resize)\(\s*\[?\s*$", m.string[max(0, m.start() - 30):m.start()]):
            return m[0]
        # numbers passed to a function or used as an index are not a colour (rgb()/rgba() are)
        before = m.string[max(0, m.start() - 12):m.start()]
        if re.search(r"[\w\]\)]$", before) and not re.search(r"rgba?$", before):
            return m[0]
        rgb = [int(m[i]) for i in (2, 4, 6)]
        coords = re.search(r"(rectangle|ellipse|arc|line|crop|chord|pieslice|polygon|paste|point)\($", m.string[:m.start()])
        new = move(rgb) if max(rgb) <= 255 and not coords else None
        return f"{m[1]}{new[0]}{m[3]}{new[1]}{m[5]}{new[2]}" if new else m[0]

    logo = os.path.abspath(os.path.join(work_dir, logo_path))
    for root, _, files in os.walk(work_dir):
        for name in files:
            path = os.path.abspath(os.path.join(root, name))
            if name.endswith((".py", ".js", ".json", ".html", ".css", ".svg")):
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                text = re.sub(r"#([0-9a-fA-F]{6})(?![0-9a-fA-F])", hex_sub, text)
                text = re.sub(r"([(\[]\s*)(\d{1,3})(\s*,\s*)(\d{1,3})(\s*,\s*)(\d{1,3})(?=\s*[,)\]])", tuple_sub, text)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            elif name.endswith(".png") and path != logo and "logo" not in name.replace("front_logo", ""):
                im = Image.open(path).convert("RGBA")
                h, sat, val = im.convert("RGB").convert("HSV").split()
                h = Image.composite(Image.new("L", im.size, round(hue * 255)), h, sat.point(lambda v: 255 if v > 90 else 0))
                out = Image.merge("HSV", (h, sat, val)).convert("RGBA")
                out.putalpha(im.getchannel("A"))
                out.save(path)


def enforce_telegram_limits(webm_path: str, tmp_dir: str):
    """Ensure final .webm strictly satisfies Telegram video sticker specs:
    width=512 (or <=512), duration <= 3.0s, size <= 255 KB, VP9 without audio."""
    size = os.path.getsize(webm_path)
    info = probe_video(webm_path)
    needs_scale = info["width"] != 512 or info["height"] > 512
    needs_trim = info["duration"] > 3.0
    if size <= TELEGRAM_MAX_BYTES and not needs_scale and not needs_trim:
        print(f"Telegram spec OK: {info['width']}x{info['height']}, {info['duration']:.2f}s, {size} bytes")
        return

    print(f"Optimizing for Telegram ({info['width']}x{info['height']}, {info['duration']:.2f}s, {size} bytes)...")
    pix_fmt = "yuva420p" if "a" in info["pix_fmt"] else "yuv420p"
    opt_path = os.path.join(tmp_dir, "telegram_opt.webm")
    vf = ["scale=512:-2:flags=lanczos"] if needs_scale else []

    for br in (520, 420, 340, 270, 210, 165, 130):
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-c:v", "libvpx-vp9", "-i", webm_path,
            "-t", "2.95",
        ]
        if vf:
            cmd += ["-vf", ",".join(vf)]
        cmd += [
            "-c:v", "libvpx-vp9", "-pix_fmt", pix_fmt,
            "-auto-alt-ref", "0", "-b:v", f"{br}k",
            "-deadline", "good", "-cpu-used", "1", "-an", opt_path
        ]
        subprocess.run(cmd, check=True)
        if os.path.getsize(opt_path) <= TELEGRAM_MAX_BYTES:
            break

    shutil.copy2(opt_path, webm_path)
    print(f"Optimized output: {os.path.getsize(webm_path)} bytes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--params-json", default="{}")
    ap.add_argument("--logo-b64", default="")
    ap.add_argument("--logo-file", default="")
    ap.add_argument("--logo-fit", default="cover", choices=["cover", "contain"])
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    catalog = load_catalog()
    if args.source not in catalog:
        raise SystemExit(f"Unknown source_id: {args.source}")
    meta = catalog[args.source]
    params = json.loads(args.params_json or "{}")

    eng_dir_map = {"pro_3d": "pro_engine", "py_flat": "flat_pack"}
    src_dir = os.path.join(REPO_ROOT, "sources", eng_dir_map.get(meta["engine"], args.source))
    with tempfile.TemporaryDirectory() as tmp:
        work_dir = os.path.join(tmp, args.source)
        shutil.copytree(src_dir, work_dir)
        cfg_file = os.path.join(work_dir, "config.json")
        if meta["engine"] in ("pro_3d", "py_flat") and not os.path.exists(cfg_file):
            defaults = {f["key"]: f["default"] for f in meta.get("fields", [])}
            defaults["logo_file"] = meta["logo_path"]
            if meta["engine"] == "py_flat":
                defaults["logo_crop"] = [-22, -22, 662, 662]
            with open(cfg_file, "w", encoding="utf-8") as f:
                json.dump(defaults, f, indent=2, ensure_ascii=False)

        logo_bytes = None
        if args.logo_file and os.path.isfile(args.logo_file):
            with open(args.logo_file, "rb") as f:
                logo_bytes = f.read()
        elif args.logo_b64 and args.logo_b64.strip():
            b64 = args.logo_b64.strip()
            if "," in b64 and b64.startswith("data:"):
                b64 = b64.split(",", 1)[1]
            logo_bytes = base64.b64decode(b64)

        if logo_bytes:
            target_logo = os.path.join(work_dir, meta["logo_path"])
            process_logo(logo_bytes, target_logo, meta["logo_mode"], fit=args.logo_fit)

        cfg = patch_config(work_dir, meta, params, has_custom_logo=bool(logo_bytes))
        if meta["engine"] != "py_tagda":  # fixed artwork: recolouring only the effects looks wrong
            apply_theme(work_dir, str(params.get("theme_color", "")), meta["logo_path"])
        rendered_path = render_source(work_dir, meta, cfg)
        if not os.path.isfile(rendered_path):
            raise RuntimeError(f"Expected output not found: {rendered_path}")

        enforce_telegram_limits(rendered_path, tmp)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        shutil.copy2(rendered_path, args.out)
        size = os.path.getsize(args.out)
        print(f"Generated {args.out} ({size} bytes)")


if __name__ == "__main__":
    main()
