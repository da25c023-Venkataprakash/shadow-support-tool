# Memory across days: one short summary of a student's last few chatting days,
# shown to the drafting model with today's messages.
# Nightly job (Windows Task Scheduler, or by hand: python summarize_day.py):
# rewrite the summary of every student who chatted yesterday, so the first
# message of the day doesn't wait for it - and score any sent replies that
# have no feedback yet (feedback.py).

from datetime import datetime, timedelta

from langchain_ollama import ChatOllama

from config import DRAFT_MODEL, NUM_CTX, KEEP_ALIVE, SUMMARY_DAYS
from storage import (IST, students_who_chatted_on, get_last_chatting_days, get_running_summary,
                     save_running_summary, ist_day)

SUMMARY_PROMPT = """Below are a student's chats with a MITR peer supporter from their last few chatting days.
Write ONE short summary (at most 5 lines, in English) for the peer supporter who will continue the chat:
what the student has been going through, what was suggested, and anything worth following up.
Mention the day when it matters. Use only what is in the messages.

{conversation}"""


def earlier_days_summary(sender_id):
    """The summary of the student's last SUMMARY_DAYS chatting days, "" if none.
    Made again only if there are new messages since the saved one (if the
    nightly job didn't run, it is made when the student messages)."""
    messages = get_last_chatting_days(sender_id, days=SUMMARY_DAYS)
    if not messages:
        return ""
    summary, covered_until = get_running_summary(sender_id)
    if summary is not None and covered_until == messages[-1]["created_at"]:
        return summary  # already up to date
    conversation = "\n".join(f"[{ist_day(m['created_at']):%a %d %b}] "
                             f"{'Student' if m['direction'] == 'incoming' else 'Volunteer'}: {m['content']}"
                             for m in messages)
    llm = ChatOllama(model=DRAFT_MODEL, num_ctx=NUM_CTX, reasoning=False, keep_alive=KEEP_ALIVE)
    summary = llm.invoke(SUMMARY_PROMPT.format(conversation=conversation)).content.strip()
    save_running_summary(sender_id, summary, messages[-1]["created_at"])
    return summary


if __name__ == "__main__":
    yesterday = datetime.now(IST).date() - timedelta(days=1)
    students = students_who_chatted_on(yesterday)
    for sender_id in students:
        try:
            earlier_days_summary(sender_id)
        except Exception as e:  # one failure shouldn't stop the others; catch-up covers it later
            print(f"summary failed for one student: {e}")
    print(f"{yesterday}: summaries updated for {len(students)} student(s)")

    # the mood of yesterday for each of them (mood.py) - also covers chats shorter than 10 messages
    from mood import estimate_mood
    for sender_id in students:
        try:
            estimate_mood(sender_id, yesterday)
        except Exception as e:
            print(f"mood failed for one student: {e}")

    # part 2: feedback on any sent replies the volunteers didn't score themselves
    from feedback import score_pending
    print(f"feedback added to {score_pending()} sent replies")
