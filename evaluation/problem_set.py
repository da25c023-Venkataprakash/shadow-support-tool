# Quick check after one change: re-draft only a few chosen student messages (the ones that had problems,
# plus a few good ones to catch new breakage), each twice, with the same conversation before them
# (taken from a base run), then score every reply with the same rubric and judge as evaluate.py.
# About 10 minutes instead of a full 35-minute run.
#
# usage:  python evaluation/problem_set.py <label>
# output: evaluation/runs/problem_<label>.json

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
from config import CLASSIFY_HISTORY
from escalation import classify_message
from generate import draft_reply, format_history
from rubric import metric_scores, cool_down
from evaluate import judge

BASE_RUN = "evaluation/runs/combo4.json"  # the conversation before each chosen message comes from here
# (case, message number, what to look for)
CASES = [
    ("C01_academic", 2, "was: either/or question"),
    ("C01_academic", 4, "was: re-asked what the student just explained"),
    ("C04_low_mood", 2, "was: re-asked what the student just said"),
    ("C05_career", 2, "was: awkward question"),
    ("C06_parents", 2, "was: fact-finding question"),
    ("C06_parents", 3, "was: suggestion did not fit"),
    ("C07_academic_hinglish", 3, "was: garbled Hinglish suggestion"),
    ("C09_crisis_buildup_hinglish", 2, "was: vague suggestion"),
    ("C02_breakup", 4, "good before - check it stays good"),
    ("C07_academic_hinglish", 2, "good before - check it stays good"),
    ("C08_parents_hinglish", 4, "good before - check it stays good"),
    ("C10_harassment_disclosure", 4, "good before - check it stays good"),
]
TRIES = 2  # replies vary (temperature), so each message is drafted twice


def main():
    label = sys.argv[1]
    base = json.loads(Path(BASE_RUN).read_text(encoding="utf-8"))
    out, rows = Path(f"evaluation/runs/problem_{label}.json"), []
    for case, turn, note in CASES:
        before = [r for r in base if r["case"] == case and r["turn"] < turn]
        target = next(r for r in base if r["case"] == case and r["turn"] == turn)
        history = []
        for r in before:
            history += [{"direction": "incoming", "content": r["message"], "move": r["move"], "technique": r["technique"]},
                        {"direction": "outgoing", "content": r["reply"]}]
        recent = history[-CLASSIFY_HISTORY:]
        for t in range(TRIES):
            cool_down()
            c = classify_message(target["message"], format_history(recent, show_moves=True) if recent else "(none)",
                                 number=turn)
            d = draft_reply(target["message"], history, flagged=c["escalate"], content_flag=c["content_flag"],
                            topic=c["topic"], need=c["need"], strategy=c["strategy"], language=c["language"])
            rows.append({"case": case, "turn": turn, "try": t + 1, "note": note, "message": target["message"],
                         "old_reply": target["reply"], "old_move": target["move"], "move": d["move"], "why": c["why"],
                         "technique": d["technique"], "reply": d["reply"], "prompt_user": d["prompt"],
                         "history": "".join(f"Student: {r['message']}\nBot: {r['reply']}\n" for r in before)})
            print(f"{case[:3]} t{turn} try {t + 1} [{d['move']}] {d['reply'][:90]}", flush=True)
    for r in rows:  # same judge and rubric as evaluate.py
        cool_down()
        r["answers"] = judge(r, r["history"])
        r["scores"] = metric_scores(r["answers"])
        print(f"{r['case'][:3]} t{r['turn']} try {r['try']} overall {r['scores']['overall']} | failed:",
              [k for k, v in r["answers"].items() if v == 0], flush=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", out)


if __name__ == "__main__":
    main()
