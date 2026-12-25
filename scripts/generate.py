#!/usr/bin/env python3
import argparse
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from PIL import Image, ImageOps

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(REPO_ROOT, "sources", "catalog.json")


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
    if eng == "py_pack":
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

    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return cfg


def render_source(work_dir: str, meta: dict, cfg: dict) -> str:
    eng = meta["engine"]
    if eng == "py_pack":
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
        subprocess.run(["node", "build.js"], cwd=work_dir, env=env, check=True)
        return os.path.join(work_dir, "out3", meta["target"])
    raise ValueError(f"Unknown engine: {eng}")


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

    src_dir = os.path.join(REPO_ROOT, "sources", args.source)
    with tempfile.TemporaryDirectory() as tmp:
        work_dir = os.path.join(tmp, args.source)
        shutil.copytree(src_dir, work_dir)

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
        rendered_path = render_source(work_dir, meta, cfg)
        if not os.path.isfile(rendered_path):
            raise RuntimeError(f"Expected output not found: {rendered_path}")

        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        shutil.copy2(rendered_path, args.out)
        size = os.path.getsize(args.out)
        print(f"Generated {args.out} ({size} bytes)")


if __name__ == "__main__":
    main()
