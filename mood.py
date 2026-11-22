"""Mood tracker: the bot's estimate of how a student was feeling on a day they chatted,
for the volunteer only (dashboard) - the student never sees it.

One LLM call reads the student's own messages of that day and picks one of five moods
with a short reason. It is an estimate from text, not a measurement or a diagnosis, and
it does not replace the crisis flag. A volunteer can correct it on the dashboard; a
corrected mood is not estimated again.

When it runs:
- after every MOOD_EVERY student messages in a day (main.py, after the draft is saved,
  so the draft never waits for it)
- in the nightly job for everyone who chatted yesterday (summarize_day.py), so short
  chats get a mood too
By hand, for today:  python mood.py <sender_id>
"""
import json
import sys
from datetime import datetime

from langchain_ollama import ChatOllama

from config import DRAFT_MODEL, NUM_CTX, KEEP_ALIVE
from storage import IST, get_day_messages, save_mood

MOODS = ["very low", "low", "mixed", "okay", "good"]
MOOD_EVERY = 10  # student messages in a day between two estimates

MOOD_PROMPT = """Below are the messages one student sent to a peer-support chat in one day, oldest first. Messages can be in English, Hindi or Hinglish.

How was the student feeling over this day, going by what they wrote? Choose ONE mood:
- "very low" - hopeless, worthless, can't cope, or anything about self-harm or wanting to disappear
- "low" - sad, anxious, stressed, lonely, hurt or angry for most of the chat
- "mixed" - clearly both: upset about something but also some relief, hope or a plan
- "okay" - calm or neutral, or only asking for information
- "good" - relieved, hopeful, happy or thankful by the end
If the mood changed during the day, give more weight to the later messages.

Then give the reason in at most 15 words, in English, using only what the student wrote. Don't diagnose.

Respond with valid JSON only, exactly this format: {{"mood": "low", "reason": "..."}}

Messages:
{messages}"""


def estimate_mood(sender_id, day=None):
    """Estimates and saves the mood of that day (today if None). Returns (mood, reason),
    or None if the student sent nothing that day."""
    day = day or datetime.now(IST).date()
    messages = get_day_messages(sender_id, day)
    if not messages:
        return None
    llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                     keep_alive=KEEP_ALIVE, num_predict=120)
    result = json.loads(llm.invoke(MOOD_PROMPT.format(messages="\n".join(f"- {m}" for m in messages))).content)
    mood = result.get("mood") if result.get("mood") in MOODS else "mixed"
    reason = str(result.get("reason", "")).strip()
    save_mood(sender_id, day, mood, reason)
    return mood, reason


def update_if_due(sender_id):
    """Called after each draft: a new estimate after every MOOD_EVERY student messages today."""
    count = len(get_day_messages(sender_id, datetime.now(IST).date()))
    if count and count % MOOD_EVERY == 0:
        return estimate_mood(sender_id)
    return None


if __name__ == "__main__":
    print(estimate_mood(sys.argv[1]))
