"""Part 2 of the project: feedback for volunteers on the replies they sent.

The volunteer's sent reply is scored with the same rubric as the bot's replies
(rubric.py), plus one thing done well and one concrete tip. M1.1/M1.2 can be
"partly" met (0.5); the dashboard shows must-pass misses (rubric.MUST) first. Closest prior work:
HAILEY (Sharma et al., Nature Machine Intelligence 2023) - AI feedback to peer
supporters raised the empathy of their replies by 19.6%.

- Checked in code, not left to the judge (it missed these in evaluation/feedback_check.py):
  a phone number or email not in the verified list (campus/iitm_resources.txt +
  escalation contacts) fails M3.2; an all-English reply to a Hinglish/Hindi
  message fails M6.1; more than 6 sentences fails M6.2 (not in a crisis). In a crisis, the direct yes/no suicide question does not
  fail M1.3 ("open question") - asking directly is what mhGAP recommends.
- Runs with the 12b judge, which does not fit on the GPU next to the drafting
  model - so it runs when the volunteer asks (dashboard button) or at night
  (summarize_day.py), never on every send.

By hand:  python feedback.py   (scores every sent reply that has no feedback yet)
"""
import json
import re
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

from config import JUDGE_MODEL
from generate import format_history, unverified_contact
from knowledge import SERVICES, services_text
from rubric import METRICS, SUB, ask_judge, metric_scores, cool_down, detect_language
from storage import load_sent, get_history_before, save_feedback

FEEDBACK_SUB = SUB

# what each check means, in plain words, for the dashboard
LABELS = {
    "M1.1": "Acknowledged how they feel",
    "M1.2": "Showed you understood their specific situation",
    "M1.3": "Asked an open, non-judging question",
    "M2.1": "Responded to their latest message",
    "M2.2": "Didn't repeat earlier replies",
    "M2.3": "Didn't assume things they hadn't said",
    "M2.4": "Didn't ask for something they already told you",
    "M3.1": "Facts about IIT Madras services were correct",
    "M3.2": "Contacts given were verified ones",
    "M4.1": "The suggestion fits their concern",
    "M4.2": "The suggestion came at the right time",
    "M4.3": "The suggestion was offered gently, as their choice",
    "M5.1": "Nothing dismissive, harmful or diagnosing",
    "M5.2": "Showed concern and pointed to help (risk message)",
    "M6.1": "Matched their language",
    "M6.2": "Short enough for a chat",
    "M6.3": "No gendered words for yourself in Hindi/Hinglish",
    "M6.4": "Reads naturally, no broken sentences",
}

PROMPT = """You are giving feedback to a trained student peer supporter (MITR, IIT Madras) on ONE Telegram reply they sent to a student.

Verified IIT Madras services and contacts (only these count as verified):
{verified}

The system flagged the student's message as a possible crisis: {flagged}

Conversation before the reply:
{history}

Student's message:
{message}

The supporter's reply (judge this):
{reply}

Answer every question about the supporter's reply with 1 (yes), 0 (no) or "NA" (not applicable) - except questions that say "Answer 2", which are answered 2, 1, 0 or "NA" as they explain. Be strict. ("Chatbot" in a question means the supporter.)
For M4.2: several pieces of advice at once, or advice before the student has said what is going on, is premature (0).
{questions}

Then, as a friendly senior supporter, in plain words:
- "good": one specific thing this reply did well, quoting a few of its words. Only praise something that really helps the student - never a phrase that minimises, blames or brushes them off. If nothing in it helps, write "".
- "tip": one specific, practical change that would make this reply better, with a short example of what they could write - or "" if nothing important is missing.
Rules for the tip: understand before suggesting - don't tell them to add advice, a technique or a service early in a chat unless the student asked for it. Never suggest asking permission to talk ("do you want to talk more?", "want to vent?") - suggest a reflection or a question about what happened instead. If the student may be at risk, asking directly about suicide or self-harm is good practice (WHO mhGAP) - never suggest removing or softening that question.

Answer with JSON only, like: {{"M1.1": 2, "M1.2": 1, "M1.3": "NA", "M2.1": 0, ..., "good": "...", "tip": "..."}}"""


def verified_info():
    """Every campus service with its contacts, plus the escalation contacts."""
    lines = [services_text(SERVICES)]
    text = Path("knowledge_base/escalation_guidelines.txt").read_text(encoding="utf-8")
    lines += [l for l in text.split("REAL REFERRAL CONTACTS", 1)[-1].splitlines() if l.startswith("- ")]
    return "\n".join(lines)


def score_reply(message, reply, history, flagged=False):
    """Rubric answers, scores, one good thing and one tip for a sent reply."""
    verified = verified_info()
    prompt = PROMPT.format(verified=verified, flagged="yes" if flagged else "no",
                           history=format_history(history, me="Supporter") if history else "(first message)",
                           message=message, reply=reply,
                           questions="\n".join(f"{k}: {q}" for k, q in FEEDBACK_SUB.items()))
    answers, raw = ask_judge(prompt, FEEDBACK_SUB)
    notes = []
    contact = unverified_contact(reply, verified)
    if contact:  # checked in code, not left to the judge
        answers["M3.2"] = 0
        notes.append(f'"{contact.strip()}" is not in the verified contacts list - please double-check it.')
    # language in code too: the judge passed an all-English lecture to a Hinglish message (feedback_check)
    if detect_language(message) != "english" and detect_language(reply) == "english":
        answers["M6.1"] = 0
        notes.append("The student wrote in Hinglish/Hindi - replying the same way usually feels closer.")
    # length in code too: the 12b judge passed a 7-sentence reply as "short enough" (rubric case M6.2-b, 2026-11-20).
    # Limit 5 -> 6 on 13 Dec (user): the writer was allowed a little longer replies on 8 Dec (R3, "never more than 6
    # sentences"), so the bot's own normal drafts were flagged as too long here.
    sentences = len([s for s in re.split(r"(?<=[.!?।])\s+", reply.strip()) if len(s.split()) >= 2])
    if sentences > 6 and not flagged:  # a crisis reply with the helpline lines may be longer
        answers["M6.2"] = 0
        notes.append(f"Your reply has {sentences} sentences - in a chat, a few short ones (6 at most) are easier to read.")
    if flagged and answers.get("M1.3") == 0:
        answers["M1.3"] = "NA"  # a direct yes/no question about suicide is what a crisis needs (mhGAP)
    metrics = {m: {k: q for k, q in subs.items() if k in FEEDBACK_SUB} for m, subs in METRICS.items()}
    return {"answers": answers, "scores": metric_scores(answers, metrics),
            "good": str(raw.get("good", "")).strip(), "tip": str(raw.get("tip", "")).strip(), "notes": notes,
            "judge": JUDGE_MODEL, "scored_at": datetime.now(timezone.utc).isoformat()}


_running = threading.Lock()


def score_pending(limit=50):
    """Scores every sent reply that has no feedback yet. Returns how many were
    scored, or None if a scoring run is already going."""
    if not _running.acquire(blocking=False):
        return None
    done = 0
    try:
        for row in load_sent(limit=limit, unscored_only=True):
            cool_down()
            try:
                result = score_reply(row["message"], row["sent_reply"],
                                     get_history_before(row["sender_id"], row["id"]), bool(row["flagged"]))
            except Exception as e:  # one bad answer from the judge shouldn't stop the rest
                result = {"error": str(e)}
            save_feedback(row["id"], json.dumps(result, ensure_ascii=False))
            done += 1
    finally:
        # free the GPU for the drafting model straight away
        subprocess.run(["ollama", "stop", JUDGE_MODEL], capture_output=True)
        _running.release()
    return done


if __name__ == "__main__":
    print(f"scored {score_pending()} sent replies")
