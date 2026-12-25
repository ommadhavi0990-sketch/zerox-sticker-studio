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


def deliver_to_chat(base: str, chat_id: str, webm_path: str, caption: str, reply_markup: str):
    try:
        res_st = multipart_post(
            f"{base}/sendSticker",
            {"chat_id": chat_id, "reply_markup": reply_markup},
            "sticker",
            webm_path,
        )
        print(f"sendSticker [{chat_id}]:", res_st.get("ok"))
    except Exception as e:
        print(f"sendSticker warning [{chat_id}]:", e)

    try:
        res_doc = multipart_post(
            f"{base}/sendDocument",
            {"chat_id": chat_id, "caption": caption, "reply_markup": reply_markup},
            "document",
            webm_path,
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
    if user_chat:
        for cid in user_chat.split(","):
            cid = cid.strip()
            if cid and cid not in recipients:
                recipients.append(cid)
    if admin_raw:
        for cid in admin_raw.split(","):
            cid = cid.strip()
            if cid and cid not in recipients:
                recipients.append(cid)

    if not recipients:
        print("No Telegram chat_id configured; skipping Telegram delivery.")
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

    for cid in recipients:
        deliver_to_chat(base, cid, args.webm, caption, reply_markup)


if __name__ == "__main__":
    main()
