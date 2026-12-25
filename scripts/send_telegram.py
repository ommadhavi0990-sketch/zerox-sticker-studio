#!/usr/bin/env python3
import argparse
import json
import mimetypes
import os
import re
import urllib.error
import urllib.request
import uuid


def multipart_post(url: str, fields: dict, files: dict | None = None):
    boundary = f"----ZeroXBoundary{uuid.uuid4().hex}"
    body = bytearray()

    for k, v in fields.items():
        if v is None:
            continue
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode())
        body.extend(str(v).encode("utf-8"))
        body.extend(b"\r\n")

    for file_field, file_path in (files or {}).items():
        if file_path and os.path.isfile(file_path):
            fname = os.path.basename(file_path)
            ctype = mimetypes.guess_type(fname)[0] or "application/octet-stream"
            body.extend(f"--{boundary}\r\n".encode())
            body.extend(
                f'Content-Disposition: form-data; name="{file_field}"; filename="{fname}"\r\n'.encode()
            )
            body.extend(f"Content-Type: {ctype}\r\n\r\n".encode())
            with open(file_path, "rb") as f:
                body.extend(f.read())
            body.extend(b"\r\n")

    body.extend(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        url,
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"Telegram API error {e.code}: {err}")


def api_json(url: str):
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def add_to_official_pack(base: str, bot_username: str, user_id: str, webm_path: str, pack_slug: str = "", pack_title: str = "") -> str:
    """Create or append video sticker to an official Telegram sticker pack."""
    if not str(user_id).lstrip("-").isdigit() or int(user_id) <= 0:
        return ""

    slug = re.sub(r"[^a-z0-9_]", "_", (pack_slug or f"zerox_studio_{user_id}").lower()).strip("_")
    if not slug or not slug[0].isalpha():
        slug = "z_" + slug
    pack_name = f"{slug[:45]}_by_{bot_username}"
    title = (pack_title or "ZEROX Sticker Studio").strip()[:64]
    input_sticker = {
        "sticker": "attach://sticker_file",
        "format": "video",
        "emoji_list": ["⚡"],
    }

    exists = False
    try:
        r = api_json(f"{base}/getStickerSet?name={pack_name}")
        exists = bool(r.get("ok"))
    except Exception:
        exists = False

    if exists:
        res = multipart_post(
            f"{base}/addStickerToSet",
            {"user_id": user_id, "name": pack_name, "sticker": json.dumps(input_sticker)},
            {"sticker_file": webm_path},
        )
        print(f"addStickerToSet [{pack_name}]:", res.get("ok"))
    else:
        res = multipart_post(
            f"{base}/createNewStickerSet",
            {"user_id": user_id, "name": pack_name, "title": title, "stickers": json.dumps([input_sticker])},
            {"sticker_file": webm_path},
        )
        print(f"createNewStickerSet [{pack_name}]:", res.get("ok"))

    return f"https://t.me/addstickers/{pack_name}"


def deliver_to_chat(base: str, bot_username: str, chat_id: str, webm_path: str, source_id: str, job_id: str, studio_url: str, pack_slug: str, pack_title: str):
    pack_url = ""
    if bot_username:
        try:
            pack_url = add_to_official_pack(base, bot_username, chat_id, webm_path, pack_slug, pack_title)
        except Exception as e:
            print(f"Sticker pack warning [{chat_id}]:", e)

    buttons = [[{"text": "Open Sticker Studio", "web_app": {"url": studio_url}}]]
    if pack_url:
        buttons.append([{"text": "Add Official Sticker Pack", "url": pack_url}])
    reply_markup = json.dumps({"inline_keyboard": buttons})

    size_kb = round(os.path.getsize(webm_path) / 1024, 1)
    caption = (
        f"Sticker Ready: {source_id}\n"
        f"Size: {size_kb} KB (512px VP9 WebM)\n"
        f"Job: {job_id}"
    )
    if pack_url:
        caption += f"\nPack: {pack_url}"

    try:
        res_st = multipart_post(
            f"{base}/sendSticker",
            {"chat_id": chat_id, "reply_markup": reply_markup},
            {"sticker": webm_path},
        )
        print(f"sendSticker [{chat_id}]:", res_st.get("ok"))
    except Exception as e:
        print(f"sendSticker warning [{chat_id}]:", e)

    try:
        res_doc = multipart_post(
            f"{base}/sendDocument",
            {"chat_id": chat_id, "caption": caption, "reply_markup": reply_markup},
            {"document": webm_path},
        )
        print(f"sendDocument [{chat_id}]:", res_doc.get("ok"))
    except Exception as e:
        print(f"sendDocument error [{chat_id}]:", e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--webm", required=True)
    ap.add_argument("--chat-id", default="")
    ap.add_argument("--source-id", default="")
    ap.add_argument("--job-id", default="")
    ap.add_argument("--pack-slug", default="")
    ap.add_argument("--pack-title", default="ZEROX Sticker Studio")
    ap.add_argument("--studio-url", default="https://ommadhavi0990-sketch.github.io/zerox-sticker-studio/")
    args = ap.parse_args()

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    admin_raw = os.environ.get("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    user_chat = (args.chat_id or "").strip()

    if not token:
        print("TELEGRAM_BOT_TOKEN not set; skipping Telegram delivery.")
        return
    if user_chat.lower() in ("none", "off", "skip", "false"):
        print("Telegram delivery disabled for this job.")
        return

    recipients = []
    for src in (user_chat, admin_raw):
        if src:
            for cid in src.split(","):
                cid = cid.strip()
                if cid and cid not in recipients:
                    recipients.append(cid)

    if not recipients:
        print("No Telegram chat_id configured; skipping Telegram delivery.")
        return

    base = f"https://api.telegram.org/bot{token}"
    bot_username = ""
    try:
        bot_username = api_json(f"{base}/getMe").get("result", {}).get("username", "")
    except Exception as e:
        print("getMe warning:", e)

    for cid in recipients:
        deliver_to_chat(base, bot_username, cid, args.webm, args.source_id, args.job_id, args.studio_url, args.pack_slug, args.pack_title)


if __name__ == "__main__":
    main()
