"""
Memory across days: a short summary of a student's last few chatting days.

The writer sees this summary together with today's messages.
Run every night with: python summarize_day.py
It updates the summary and mood of everyone who chatted yesterday, and scores replies without feedback.
"""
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
    """
    Returns the summary of the student's earlier chatting days, or "" if there are none.

    It is only written again when there are new messages since the saved one.
    """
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
        except Exception as e:  # one failure doesn't stop the others
            print(f"summary failed for one student: {e}")
    print(f"{yesterday}: summaries updated for {len(students)} student(s)")

    # yesterday's mood, which also covers short chats
    from mood import estimate_mood
    for sender_id in students:
        try:
            estimate_mood(sender_id, yesterday)
        except Exception as e:
            print(f"mood failed for one student: {e}")

    # feedback on sent replies that have none yet
    from feedback import score_pending
    print(f"feedback added to {score_pending()} sent replies")
