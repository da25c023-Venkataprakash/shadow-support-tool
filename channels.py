"""Sending a reply to the student on the channel they wrote from (used by the dashboard).

- WhatsApp: sender_id is the phone number (WhatsApp Cloud API, tokens in .env).
- Telegram: sender_id is "tg_" + the chat id (telegram_bot.py, token in .env) - the backup channel
  while the WhatsApp account is under review (2026-11-18).
Returns {} if sent, else {"error": {"message": ...}}.
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_PREFIX = "tg_"


def is_telegram(sender_id):
    return sender_id.startswith(TELEGRAM_PREFIX)


def send(sender_id, text):
    if sender_id.startswith("test_"):  # test_chat.py students: the reply is only saved, test_chat.py shows it
        return {}
    try:
        if is_telegram(sender_id):
            r = requests.post(f"https://api.telegram.org/bot{os.environ.get('TELEGRAM_BOT_TOKEN')}/sendMessage",
                              json={"chat_id": sender_id[len(TELEGRAM_PREFIX):], "text": text}, timeout=20).json()
            return {} if r.get("ok") else {"error": {"message": r.get("description", str(r))}}
        r = requests.post(f"https://graph.facebook.com/v21.0/{os.environ.get('WHATSAPP_PHONE_NUMBER_ID')}/messages",
                          headers={"Authorization": f"Bearer {os.environ.get('WHATSAPP_ACCESS_TOKEN')}"},
                          json={"messaging_product": "whatsapp", "to": sender_id, "type": "text",
                                "text": {"body": text}}, timeout=20).json()
        return {"error": r["error"]} if "error" in r else {}
    except requests.RequestException as e:
        return {"error": {"message": f"no connection: {e}"}}
