"""
The server: receives student messages, then classifies and drafts each one.

Each message is saved first, so the volunteer sees it straight away. The slow work
(classifier, draft and mood) then runs in the background.
Run with: uvicorn main:app --port 8000
"""
import os
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from generate import draft_reply, format_history, harassment_by_search
from escalation import classify_message
from summarize_day import earlier_days_summary
from mood import update_if_due
from storage import (save_incoming, save_classification, save_draft, save_draft_failed, has_unanswered_flag, message_seen, save_student_name,
                     get_conversation, get_today_conversation)
from config import CLASSIFY_HISTORY, HISTORY_LIMIT

load_dotenv()
VERIFY_TOKEN = os.environ.get("WHATSAPP_VERIFY_TOKEN")
# message types the bot can't read, with the name shown to the volunteer
NON_TEXT = {"audio": "voice note", "image": "photo", "sticker": "sticker", "video": "video",
            "document": "file", "location": "location", "contacts": "contact card"}

app = FastAPI()


# a test message, sent without WhatsApp or Telegram
class IncomingMessage(BaseModel):
    sender_id: str
    message: str


# For testing. It works like the WhatsApp route below. Test ids should start with "test_".
@app.post("/message")
def receive_message(payload: IncomingMessage, background_tasks: BackgroundTasks):
    message_id = "test-" + uuid.uuid4().hex
    received_at = datetime.now(timezone.utc).isoformat()
    row_id = save_incoming(payload.sender_id, payload.message, message_id=message_id, received_at=received_at)
    background_tasks.add_task(do_the_slow_work, row_id, payload.sender_id, payload.message)

    return {"status": "received"}


# WhatsApp calls this once to check that the server is ours
@app.get("/whatsapp")
def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(content=challenge)
    return PlainTextResponse(content="Verification failed", status_code=403)


def do_the_slow_work(row_id, sender_id, message_text):
    """
    Classifies the message, writes the draft and updates the mood.

    The message is already saved, so each step only adds to the same row.
    """
    history = get_today_conversation(sender_id, limit=HISTORY_LIMIT, exclude_id=row_id)
    labels = {"escalate": False, "content_flag": "none", "topic": "none", "need": "none"}
    try:
        # the classifier also sees earlier messages, including from previous days
        recent = get_conversation(sender_id, limit=CLASSIFY_HISTORY, exclude_id=row_id)
        number = sum(m["direction"] == "incoming" for m in history) + 1  # the number of this message today
        labels = classify_message(message_text, format_history(recent, show_moves=True) if recent else "(none)",
                                  number=number)
        # a second check for harassment, in case the classifier missed it
        if labels["content_flag"] == "none" and harassment_by_search(message_text, labels["need"]):
            labels["content_flag"], labels["topic"] = "abuse_disclosure", "harassment_abuse_disclosure"
        save_classification(row_id, labels["escalate"], labels["content_flag"], labels["topic"])
    except Exception as e:
        # if the check fails, treat the message as a risk, because a false alarm is better than a missed one
        print(f"classification failed for row {row_id}: {e}")
        save_classification(row_id, True, "classifier_failed")

    try:
        # a risk reply if this message or an earlier unanswered one was flagged
        draft = draft_reply(message_text, history, flagged=has_unanswered_flag(sender_id),
                            content_flag=labels["content_flag"], topic=labels["topic"], need=labels["need"],
                            strategy=labels.get("strategy"),
                            language=labels.get("language", "english"),
                            summary=earlier_days_summary(sender_id), sender_id=sender_id)
        save_draft(row_id, draft["reply"], draft["technique"], draft["move"], draft.get("knowledge"))
    except Exception as e:
        # mark it as failed, so the volunteer knows to write the reply
        print(f"draft failed for row {row_id}: {e}")
        save_draft_failed(row_id)

    try:
        # the mood comes last, so the draft never waits for it
        update_if_due(sender_id)
    except Exception as e:
        print(f"mood estimate failed for row {row_id}: {e}")


@app.post("/whatsapp")
async def receive_whatsapp(request: Request, background_tasks: BackgroundTasks):
    """Receives a WhatsApp message, saves it and starts the slow work."""

    payload = await request.json()

    # WhatsApp also reports if our replies were delivered, so print that in the log
    try:
        for s in payload["entry"][0]["changes"][0]["value"].get("statuses", []):
            print(f"WhatsApp reply status: {s.get('status')}"
                  + (f" - {[(e.get('code'), e.get('title'), e.get('error_data', {}).get('details')) for e in s['errors']]}"
                     if s.get("errors") else ""), flush=True)
    except (KeyError, IndexError):
        pass

    try:
        message_data = payload["entry"][0]["changes"][0]["value"]["messages"][0]
    except (KeyError, IndexError):
        return {"status": "ignored"}

    sender_id = message_data["from"]
    message_id = message_data["id"]
    if message_seen(message_id):  # WhatsApp sent it twice
        return {"status": "duplicate"}
    try:  # the student's WhatsApp name, for the dashboard
        save_student_name(sender_id, payload["entry"][0]["changes"][0]["value"]["contacts"][0]["profile"]["name"])
    except (KeyError, IndexError):
        pass
    kind = message_data.get("type", "text")
    if kind == "reaction":  # an emoji on a message needs no answer
        return {"status": "ignored"}

    received_at = datetime.fromtimestamp(int(message_data["timestamp"]), tz=timezone.utc).isoformat()
    if kind != "text":
        # the bot can't read voice notes or photos, so the volunteer answers these
        note = f"[the student sent a {NON_TEXT.get(kind, "message the bot can't read")} - the dashboard can't show it]"
        row_id = save_incoming(sender_id, note, message_id=message_id, received_at=received_at)
        save_classification(row_id, False, "not_text")
        save_draft_failed(row_id)
        return {"status": "received"}

    message_text = message_data["text"]["body"]
    row_id = save_incoming(sender_id, message_text, message_id=message_id, received_at=received_at)
    background_tasks.add_task(do_the_slow_work, row_id, sender_id, message_text)

    return {"status": "received"}
