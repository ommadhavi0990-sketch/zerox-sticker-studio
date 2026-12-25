#!/usr/bin/env python3
"""Optional 24/7 companion poller for @ZEROX_GFXBOT (zero external dependencies).
- Authorized admins receive the Sticker Studio WebApp button.
- Unauthorized users receive a restricted-access notice directing them to DM @ONExZEROXX."""
import json
import os
import time
import urllib.request

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_IDS = {
    x.strip()
    for x in os.environ.get("TELEGRAM_ADMIN_CHAT_ID", "7175040031,1969067694").split(",")
    if x.strip()
}
OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "@ONExZEROXX").strip()
STUDIO_URL = os.environ.get(
    "STUDIO_URL", "https://ommadhavi0990-sketch.github.io/zerox-sticker-studio/"
)


def api(method: str, payload: dict | None = None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",
        data=data,
        headers={"Content-Type": "application/json"} if data else {},
        method="POST" if data else "GET",
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_admin_welcome(chat_id: int):
    api(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": (
                "ZEROX Sticker Studio (Admin)\n\n"
                "Open the Sticker Studio below to preview all 25 animated templates, "
                "upload a logo, and generate custom .webm stickers directly into your chat and official packs."
            ),
            "reply_markup": {
                "inline_keyboard": [
                    [{"text": "Open Sticker Studio (Mini App)", "web_app": {"url": STUDIO_URL}}],
                    [{"text": "Open in Browser", "url": STUDIO_URL}],
                ]
            },
        },
    )


def send_unauthorized_reply(chat_id: int):
    handle = OWNER_USERNAME.lstrip("@")
    api(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": (
                "Access to this bot is restricted.\n\n"
                f"To get custom animated Telegram stickers or packs made, please contact {OWNER_USERNAME} directly in DM."
            ),
            "reply_markup": {
                "inline_keyboard": [
                    [{"text": f"Contact {OWNER_USERNAME} in DM", "url": f"https://t.me/{handle}"}]
                ]
            },
        },
    )


def main():
    if not BOT_TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN environment variable first.")
    offset = 0
    print(f"Bot poller started (admins={sorted(ADMIN_IDS)})...")
    while True:
        try:
            res = api("getUpdates", {"offset": offset, "timeout": 25})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                chat_id = (msg.get("chat") or {}).get("id")
                if not chat_id:
                    continue
                if str(chat_id) in ADMIN_IDS:
                    text = (msg.get("text") or "").strip()
                    if text.startswith(("/start", "/studio", "/help")):
                        send_admin_welcome(chat_id)
                else:
                    send_unauthorized_reply(chat_id)
        except Exception as exc:
            print("Poll error:", exc)
            time.sleep(3)


if __name__ == "__main__":
    main()
