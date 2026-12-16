"""
The Telegram bot: receives student messages and queues them for drafting.

It uses the same steps as WhatsApp (main.py). It asks Telegram for new messages, so it needs
no public address. The volunteer answers from the dashboard (channels.py sends the reply).

Setup: make a bot with @BotFather and put its token in .env as TELEGRAM_BOT_TOKEN.
Run with: python telegram_bot.py
"""
import os
import queue
import threading
import time
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

from channels import TELEGRAM_PREFIX
from storage import save_incoming, save_classification, save_draft_failed, message_seen, save_student_name

load_dotenv()
API = f"https://api.telegram.org/bot{os.environ.get('TELEGRAM_BOT_TOKEN')}/"
# message types the bot can't read, with the name shown to the volunteer
NON_TEXT = {"voice": "voice note", "audio": "audio file", "photo": "photo", "sticker": "sticker", "video": "video",
            "video_note": "video note", "document": "file", "location": "location", "contact": "contact card"}
drafts = queue.Queue()  # one draft at a time, in order


def drafter():
    """Drafts the queued messages one by one, in the background."""
    from main import do_the_slow_work
    while True:
        row_id, sender_id, text = drafts.get()
        try:
            do_the_slow_work(row_id, sender_id, text)
        except Exception as e:  # one failure doesn't stop the bot
            print(f"drafting failed for row {row_id}: {e}", flush=True)


def handle(message):
    """Saves one Telegram message, and queues it for drafting if it is text."""
    chat = message["chat"]["id"]
    sender_id, message_id = f"{TELEGRAM_PREFIX}{chat}", f"tg-{chat}-{message['message_id']}"
    if message_seen(message_id):
        return
    who = message.get("from", {})
    save_student_name(sender_id, " ".join(x for x in (who.get("first_name"), who.get("last_name")) if x)
                      or who.get("username"))
    received_at = datetime.fromtimestamp(message["date"], tz=timezone.utc).isoformat()
    text = message.get("text")
    if text is None:
        # the bot can't read voice notes or photos, so the volunteer answers these
        kind = next((NON_TEXT[k] for k in NON_TEXT if k in message), "message the bot can't read")
        row_id = save_incoming(sender_id, f"[the student sent a {kind} - the dashboard can't show it]",
                               message_id=message_id, received_at=received_at)
        save_classification(row_id, False, "not_text")
        save_draft_failed(row_id)
        return
    if text.strip().lower().startswith("/start"):  # the button that opens the chat
        text = "hi"
    row_id = save_incoming(sender_id, text, message_id=message_id, received_at=received_at)
    drafts.put((row_id, sender_id, text))


def main():
    """Keeps asking Telegram for new messages until it is stopped."""
    if not os.environ.get("TELEGRAM_BOT_TOKEN"):
        raise SystemExit("TELEGRAM_BOT_TOKEN is not set in .env")
    me = requests.get(API + "getMe", timeout=20).json()
    print(f"Telegram bot @{me.get('result', {}).get('username')} is listening", flush=True)
    threading.Thread(target=drafter, daemon=True).start()
    offset = None
    while True:
        try:
            r = requests.get(API + "getUpdates", params={"timeout": 30, "offset": offset,
                                                         "allowed_updates": '["message"]'}, timeout=40).json()
        except requests.RequestException as e:
            print(f"no connection to Telegram ({e}), trying again", flush=True)
            time.sleep(5)
            continue
        if not r.get("ok"):
            print(f"Telegram said: {r.get('description', r)}", flush=True)
            time.sleep(10)
            continue
        for update in r["result"]:
            offset = update["update_id"] + 1  # tells Telegram this one is handled
            if "message" in update:
                handle(update["message"])


if __name__ == "__main__":
    main()
