"""Minimal Telegram long-polling bot; Python stdlib only."""
import json
import logging
import os
import signal
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
ALLOW = os.environ.get("ALLOWED_CHAT_ID", "").strip()
if not TOKEN or TOKEN == "replace_with_your_bot_token":
    raise SystemExit("Missing TELEGRAM_BOT_TOKEN. Set it in Codespaces Secrets / environment.")
BASE = f"https://api.telegram.org/bot{TOKEN}/"
RUNNING = True
START = time.monotonic()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def stop(_signum, _frame):
    global RUNNING
    RUNNING = False


signal.signal(signal.SIGINT, stop)
signal.signal(signal.SIGTERM, stop)


def call(method, params=None, timeout=40):
    data = urllib.parse.urlencode(params or {}).encode()
    req = urllib.request.Request(BASE + method, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        payload = json.load(response)
    if not payload.get("ok"):
        raise RuntimeError(f"Telegram API returned error: {payload.get('description')}")
    return payload["result"]


def reply(chat_id, text):
    call("sendMessage", {"chat_id": chat_id, "text": text}, timeout=15)


def handle(message):
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    if chat_id is None:
        return
    if ALLOW and str(chat_id) != ALLOW:
        logging.warning("Ignoring unauthorized chat ID %s", chat_id)
        return
    text = message.get("text", "").split(maxsplit=1)[0].split("@")[0]
    if text == "/start":
        reply(chat_id, "Bot is online! Try /ping, /status or /job")
    elif text == "/ping":
        reply(chat_id, "pong ✅")
    elif text == "/status":
        reply(chat_id, f"Running. Uptime: {int(time.monotonic() - START)} seconds. UTC: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}")
    elif text == "/job":
        # Replace with your own SHORT, safe task (no shell execution).
        result = sum(range(1, 101))
        reply(chat_id, f"Demo job complete ✅ Result: {result}")


def main():
    # getUpdates cannot run simultaneously with another polling process.
    # A pre-existing webhook also conflicts with polling; this example does not delete it.
    me = call("getMe", timeout=15)
    logging.info("Bot started: @%s", me.get("username", "unknown"))
    offset = None
    while RUNNING:
        try:
            params = {"timeout": 25, "allowed_updates": json.dumps(["message"])}
            if offset is not None:
                params["offset"] = offset
            updates = call("getUpdates", params, timeout=35)
            for update in updates:
                offset = update["update_id"] + 1
                try:
                    handle(update.get("message", {}))
                except Exception:
                    logging.exception("Could not process update")
        except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
            if RUNNING:
                logging.warning("Connection/API issue: %s", type(exc).__name__)
                time.sleep(5)
    logging.info("Bot stopped")


if __name__ == "__main__":
    main()
