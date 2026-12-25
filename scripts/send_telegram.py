#!/usr/bin/env python3
import argparse
import json
import mimetypes
import os
import urllib.error
import urllib.request
import uuid


def multipart_post(url: str, fields: dict, file_field: str = "", file_path: str = ""):
    boundary = f"----ZeroXBoundary{uuid.uuid4().hex}"
    body = bytearray()

    for k, v in fields.items():
        if v is None:
            continue
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode())
        body.extend(str(v).encode("utf-8"))
        body.extend(b"\r\n")

    if file_field and file_path and os.path.isfile(file_path):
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--webm", required=True)
    ap.add_argument("--chat-id", default="")
    ap.add_argument("--source-id", default="")
    ap.add_argument("--job-id", default="")
    ap.add_argument("--studio-url", default="https://ommadhavi0990-sketch.github.io/zerox-sticker-studio/")
    args = ap.parse_args()

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    admin_id = os.environ.get("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    chat_id = (args.chat_id or "").strip() or admin_id

    if not token:
        print("TELEGRAM_BOT_TOKEN not set; skipping Telegram delivery.")
        return
    if not chat_id:
        print("No Telegram chat_id configured; skipping Telegram delivery.")
        return
    if chat_id.lower() in ("none", "off", "skip", "false"):
        print("Telegram delivery disabled for this job.")
        return

    base = f"https://api.telegram.org/bot{token}"
    reply_markup = json.dumps({
        "inline_keyboard": [[
            {"text": "Open Sticker Studio", "web_app": {"url": args.studio_url}}
        ]]
    })

    size_kb = round(os.path.getsize(args.webm) / 1024, 1)
    caption = (
        f"Sticker Ready: {args.source_id}\n"
        f"Size: {size_kb} KB (512px VP9 WebM)\n"
        f"Job: {args.job_id}"
    )

    try:
        res_st = multipart_post(
            f"{base}/sendSticker",
            {"chat_id": chat_id, "reply_markup": reply_markup},
            "sticker",
            args.webm,
        )
        print("sendSticker:", res_st.get("ok"))
    except Exception as e:
        print("sendSticker warning (sending as document anyway):", e)

    res_doc = multipart_post(
        f"{base}/sendDocument",
        {"chat_id": chat_id, "caption": caption, "reply_markup": reply_markup},
        "document",
        args.webm,
    )
    print("sendDocument:", res_doc.get("ok"))


if __name__ == "__main__":
    main()
