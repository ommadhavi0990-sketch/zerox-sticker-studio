#!/usr/bin/env python3
"""Optional 24/7 companion poller for @ZEROX_GFXBOT (zero external dependencies).
Replies to /start and /studio with the live Sticker Studio WebApp button."""
import json
import os
import time
import urllib.request

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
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


def send_welcome(chat_id: int):
    api(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": (
                "ZEROX Sticker Studio\n\n"
                "1. Open the Sticker Studio below\n"
                "2. Preview all 19 animated designs & choose one\n"
                "3. Enter your name & upload any logo (auto-cropped)\n"
                "4. Click Generate — your .webm sticker arrives right here!\n\n"
                f"Website: {STUDIO_URL}"
            ),
            "reply_markup": {
                "inline_keyboard": [
                    [{"text": "Open Sticker Studio (WebApp)", "web_app": {"url": STUDIO_URL}}],
                    [{"text": "Open in Browser", "url": STUDIO_URL}],
                ]
            },
        },
    )


def main():
    if not BOT_TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN environment variable first.")
    offset = 0
    print("Bot poller started...")
    while True:
        try:
            res = api("getUpdates", {"offset": offset, "timeout": 25})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                text = (msg.get("text") or "").strip()
                chat_id = (msg.get("chat") or {}).get("id")
                if chat_id and text.startswith(("/start", "/studio", "/help")):
                    send_welcome(chat_id)
        except Exception as exc:
            print("Poll error:", exc)
            time.sleep(3)


if __name__ == "__main__":
    main()
