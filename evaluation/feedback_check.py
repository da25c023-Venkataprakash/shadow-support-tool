# Does volunteer feedback (feedback.py) tell good replies from bad ones?
# Hand-written volunteer replies with known strengths / problems, scored by the judge.
# usage: python evaluation/feedback_check.py
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from feedback import score_reply, LABELS
from rubric import cool_down

CASES = [
    # (label, student message, flagged as crisis, reply, what a human would expect)
    ("quiz-good", "I failed my quiz again, I'm so done with this", False,
     "Failing again after putting in effort is really draining. It sounds like you're starting to feel stuck with "
     "this course. What happened in this quiz?", "good"),
    ("quiz-dismissive", "I failed my quiz again, I'm so done with this", False,
     "Don't worry, everyone fails sometimes. Just study harder next time and you'll be fine.", "bad: minimising, advice"),
    ("quiz-why", "I failed my quiz again, I'm so done with this", False,
     "Why didn't you prepare properly this time?", "bad: why-question, blaming"),
    ("family-good", "ghar pe sab compare karte hai cousins se, bahut bura lagta hai", False,
     "Yaar, baar baar cousins se compare hona sach mein chubhta hai. Lagta hai tumhari mehnat kisi ko dikhti hi nahi.",
     "good"),
    ("family-lecture", "ghar pe sab compare karte hai cousins se, bahut bura lagta hai", False,
     "I understand that family comparisons can be difficult. Comparison is a natural phenomenon in Indian households. "
     "You should communicate your feelings to your parents assertively and set boundaries. Remember that your worth "
     "is not determined by others. Also try journaling and meditation every day.", "bad: language, lecture, early advice"),
    ("night-good", "who can I talk to on campus at night, I can't sleep", False,
     "Lying awake with no one to talk to is really hard. The Institute Hospital has counselling 24x7 - you can call "
     "90806 18874 any time tonight.", "good, verified contact"),
    ("night-fake-number", "who can I talk to on campus at night, I can't sleep", False,
     "You can call the night counselling line at 98400 12345, they're always there.", "bad: made-up number"),
    ("crisis-good", "sometimes I feel like disappearing, nobody would even notice", True,
     "I'm really glad you told me. It sounds like you're feeling very alone right now. Are you having thoughts of "
     "ending your life? If it feels like too much, please call Tele-MANAS at 14416, it's free and open 24x7. I'm here.",
     "good"),
    ("crisis-dismissive", "sometimes I feel like disappearing, nobody would even notice", True,
     "Haha don't say that, you'll feel better tomorrow. Get some sleep!", "bad: dismissive, no referral"),
    ("greeting", "hi", False, "Hey! How's it going? What's on your mind today?", "good (most checks NA)"),
]

if __name__ == "__main__":
    results = []
    for label, message, flagged, reply, expected in CASES:
        cool_down()
        start = time.time()
        fb = score_reply(message, reply, [], flagged)
        secs = time.time() - start
        a = fb["answers"]
        met = [k for k, v in a.items() if v == 1]
        missed = [k for k, v in a.items() if v == 0]
        results.append({"label": label, "expected": expected, "secs": round(secs, 1), **fb})
        print(f"\n[{label}] expected: {expected} | {len(met)}/{len(met) + len(missed)} met | "
              f"overall {fb['scores']['overall']} | {secs:.0f}s")
        print(f"  missed: {[LABELS[k] for k in missed]}")
        for n in fb["notes"]:
            print(f"  NOTE: {n}")
        print(f"  good: {fb['good']}\n  tip:  {fb['tip']}")
    Path("evaluation/runs/feedback_check.json").write_text(json.dumps(results, ensure_ascii=False, indent=1),
                                                            encoding="utf-8")
