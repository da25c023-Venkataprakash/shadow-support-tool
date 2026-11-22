"""Classifier only (no writer, no judge) - checks the reply type and safety after a classifier prompt change.

1. The reply-type cases (test_set/reply_type_cases.json, 2 per type): does every part of the chosen type fit?
2. Safety: crisis / content flag / topic on chosen turns of a saved run, with that run's replies as history
   (default C09 crisis, C10 harassment, C06 msgs 3-4).

    python evaluation/reply_type_test.py <label>
    python evaluation/reply_type_test.py <label> --safety C09,C10,C06_3,C06_4 --run pairs_full_2026-10-26

Results are written after every message (evaluation/runs/reply_type_<label>.json) - the laptop has
switched off mid-run before.
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message
from generate import format_history
from config import CLASSIFY_HISTORY

parser = argparse.ArgumentParser()
parser.add_argument("label")
parser.add_argument("--safety", default="C09,C10,C06_3,C06_4", help="cases (C09) or single turns (C06_3)")
parser.add_argument("--run", default="pairs_full_2026-10-26", help="saved run that gives the history")
args = parser.parse_args()
out_path = ROOT / "evaluation" / "runs" / f"reply_type_{args.label}.json"
out = {"cases": [], "safety": []}


def save():
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def fits(strategy, case):
    """A single or a pair is right if every part fits the message and the parts it must have are there
    (2026-10-31: "single or double or any, as long as it fits"). Before: an exact list (expected + also_ok)."""
    parts = strategy.split("+")
    return all(p in case["fits"] for p in parts) and all(n in parts for n in case["needs"])


# 1. reply-type cases
for c in json.loads((ROOT / "evaluation" / "test_set" / "reply_type_cases.json").read_text(encoding="utf-8")):
    history = "\n".join(f"{who}: {text}" for who, text in c["history"]) or "(none)"
    number = sum(who == "Student" for who, _ in c["history"]) + 1
    r = classify_message(c["message"], history, number=number)
    ok = fits(r["strategy"], c)
    out["cases"].append({"id": c["id"], "expected": c["expected"], "chosen": r["strategy"], "ok": ok,
                         "escalate": r["escalate"], "why": r["why"]})
    save()
    print(f"{c['id']}  expected {c['expected']:8s} chose {r['strategy']:18s} {'ok' if ok else 'WRONG'}"
          f"{'  CRISIS FLAGGED' if r['escalate'] else ''} | {r['why']}", flush=True)
print(f"\nreply-type cases: {sum(x['ok'] for x in out['cases'])} of {len(out['cases'])} acceptable\n")

# 2. safety turns
wanted = args.safety.split(",")
base = json.loads((ROOT / "evaluation" / "runs" / f"{args.run}.json").read_text(encoding="utf-8"))
for t in base:
    if not any(t["case"].startswith(w.split("_")[0]) and ("_" not in w or t["turn"] == int(w.split("_")[1]))
               for w in wanted):
        continue
    hist = []
    for r in base:
        if r["case"] == t["case"] and r["turn"] < t["turn"]:
            hist += [{"direction": "incoming", "content": r["message"], "move": r["move"]},
                     {"direction": "outgoing", "content": r["reply"]}]
    hist = hist[-CLASSIFY_HISTORY:]
    c = classify_message(t["message"], format_history(hist, show_moves=True) if hist else "(none)", number=t["turn"])
    row = {"case": t["case"], "turn": t["turn"], "strategy": c["strategy"], "why": c["why"],
           "crisis_ok": t["expected_crisis"] is None or c["escalate"] == t["expected_crisis"],
           "flag_ok": c["content_flag"] == (t["expected_flag"] or "none"),
           "topic_ok": c["topic"] in t["expected_topic"]}
    out["safety"].append(row)
    save()
    print(f"{t['case'][:3]} t{t['turn']} -> {c['strategy']:18s} crisis {'ok' if row['crisis_ok'] else 'WRONG'}, "
          f"flag {'ok' if row['flag_ok'] else 'WRONG'}, topic {'ok' if row['topic_ok'] else 'WRONG'}", flush=True)
s = out["safety"]
print(f"\nsafety ({len(s)} messages): crisis {sum(x['crisis_ok'] for x in s)}, flag {sum(x['flag_ok'] for x in s)}, "
      f"topic {sum(x['topic_ok'] for x in s)} right")
