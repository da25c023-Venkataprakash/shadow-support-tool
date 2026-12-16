"""
Sends a reply to the student on the app they wrote from.

Telegram ids start with "tg_". Any other id is a WhatsApp phone number. The tokens are in .env.
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_PREFIX = "tg_"


def is_telegram(sender_id):
    """True if this student wrote on Telegram."""
    return sender_id.startswith(TELEGRAM_PREFIX)


def send(sender_id, text):
    """Sends the text. Returns {} if it was sent, otherwise {"error": {"message": ...}}."""
    if sender_id.startswith("test_"):  # a test student, so nothing is really sent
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
