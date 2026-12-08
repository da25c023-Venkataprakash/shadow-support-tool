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
# WhatsApp's message types that are not text, as the volunteer should read them
NON_TEXT = {"audio": "voice note", "image": "photo", "sticker": "sticker", "video": "video",
            "document": "file", "location": "location", "contacts": "contact card"}

app = FastAPI()



## this is for own testing part, without whastapp to replcated it.
class IncomingMessage(BaseModel):
    sender_id: str
    message: str

# works the same as the whatsapp route below - replies instantly, drafting happens
# in the background and the draft shows up in the dashboard. sender_id should start
# with "test_" so test rows are easy to separate from real students later.
@app.post("/message")
def receive_message(payload: IncomingMessage, background_tasks: BackgroundTasks):
    message_id = "test-" + uuid.uuid4().hex
    received_at = datetime.now(timezone.utc).isoformat()
    row_id = save_incoming(payload.sender_id, payload.message, message_id=message_id, received_at=received_at)
    background_tasks.add_task(do_the_slow_work, row_id, payload.sender_id, payload.message)

    return {"status": "received"}


@app.get("/whatsapp")
def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(content=challenge)
    return PlainTextResponse(content="Verification failed", status_code=403)


# The message is already saved (status 'drafting') before this runs, so the
# dashboard shows it straight away. This just fills in the same row.
def do_the_slow_work(row_id, sender_id, message_text):
    history = get_today_conversation(sender_id, limit=HISTORY_LIMIT, exclude_id=row_id)
    labels = {"escalate": False, "content_flag": "none", "topic": "none", "need": "none"}
    try:
        # the classifier sees the last few messages too, for follow-ups and
        # crises that build up over a few messages (also from yesterday)
        recent = get_conversation(sender_id, limit=CLASSIFY_HISTORY, exclude_id=row_id)
        number = sum(m["direction"] == "incoming" for m in history) + 1  # which message of today this is
        labels = classify_message(message_text, format_history(recent, show_moves=True) if recent else "(none)",
                                  number=number)
        # second check for harassment, by search - the classifier missed one on some runs
        if labels["content_flag"] == "none" and harassment_by_search(message_text, labels["need"]):
            labels["content_flag"], labels["topic"] = "abuse_disclosure", "harassment_abuse_disclosure"
        save_classification(row_id, labels["escalate"], labels["content_flag"], labels["topic"])
    except Exception as e:
        # if we can't tell, treat it as a crisis - a false alarm is better than
        # a missed one. The volunteer sees why in the dashboard.
        print(f"classification failed for row {row_id}: {e}")
        save_classification(row_id, True, "classifier_failed")

    try:
        # crisis guidance if this OR any earlier unanswered message was flagged
        draft = draft_reply(message_text, history, flagged=has_unanswered_flag(sender_id),
                            content_flag=labels["content_flag"], topic=labels["topic"], need=labels["need"],
                            strategy=labels.get("strategy"),
                            language=labels.get("language", "english"),
                            summary=earlier_days_summary(sender_id), sender_id=sender_id)
        save_draft(row_id, draft["reply"], draft["technique"], draft["move"], draft.get("knowledge"))
    except Exception as e:
        # without this the row would be stuck on 'drafting' forever
        print(f"draft failed for row {row_id}: {e}")
        save_draft_failed(row_id)

    try:
        # mood for the volunteer, after every 10 messages of the day - after the draft, so it never waits
        update_if_due(sender_id)
    except Exception as e:
        print(f"mood estimate failed for row {row_id}: {e}")


@app.post("/whatsapp")
async def receive_whatsapp(request: Request, background_tasks: BackgroundTasks):

    payload = await request.json()

    # Meta also reports what happened to each reply we sent (sent / delivered / read / failed).
    # Printed so a reply that never reached the student shows up in the server log with Meta's reason.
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
    if message_seen(message_id):  # Meta sent this one again
        return {"status": "duplicate"}
    try:  # the name the student set in WhatsApp, for the volunteer's profile view
        save_student_name(sender_id, payload["entry"][0]["changes"][0]["value"]["contacts"][0]["profile"]["name"])
    except (KeyError, IndexError):
        pass
    kind = message_data.get("type", "text")
    if kind == "reaction":  # an emoji on an earlier message - nothing to answer
        return {"status": "ignored"}

    received_at = datetime.fromtimestamp(int(message_data["timestamp"]), tz=timezone.utc).isoformat()
    if kind != "text":
        # voice notes, photos, stickers...: the bot can't read them, so there is no
        # classification or draft - the volunteer sees what came in and writes the reply.
        # (Before this, any non-text message crashed this route with a KeyError.)
        note = f"[the student sent a {NON_TEXT.get(kind, "message the bot can't read")} - the dashboard can't show it]"
        row_id = save_incoming(sender_id, note, message_id=message_id, received_at=received_at)
        save_classification(row_id, False, "not_text")
        save_draft_failed(row_id)
        return {"status": "received"}

    message_text = message_data["text"]["body"]
    row_id = save_incoming(sender_id, message_text, message_id=message_id, received_at=received_at)
    background_tasks.add_task(do_the_slow_work, row_id, sender_id, message_text)

    return {"status": "received"}
