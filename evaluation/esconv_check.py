"""Held-out check of the reply type on real ESConv chats (Liu et al. 2021) - chats never used to write or
tune the classifier prompt. For each student turn the classifier's reply type is compared with the strategy
the real supporter used next. ESConv's strategy is one good option, not the only one, and its labels are
noisy - so this is compared with always giving the same answer (e.g. "reflect+question"), not read as a
score on its own. Recreated 2026-11-01 (esconv_match.py was lost with the session scratchpad).

    python evaluation/esconv_check.py <label> [--chats 12] [--seed 1]

Results are written after every message (evaluation/runs/esconv_<label>.json).
"""
import argparse
import collections
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message
from config import CLASSIFY_HISTORY

# ESConv strategy -> our reply types that do the same job (Self-disclosure and Others have none)
MAP = {"Question": {"question"}, "Reflection of feelings": {"reflect"}, "Restatement or Paraphrasing": {"reflect"},
       "Affirmation and Reassurance": {"comfort", "affirm"}, "Providing Suggestions": {"suggest"},
       "Information": {"suggest", "inform"}}
# chats used for the test cases (reply_type_cases.json) and the two example chats in the classifier prompt
USED = {13, 84, 224, 476, 591, 749, 791, 829, 838, 868, 988, 1266}
CONSTANTS = ["reflect+question", "comfort+question", "comfort+suggest", "reflect+suggest", "question", "suggest"]

parser = argparse.ArgumentParser()
parser.add_argument("label")
parser.add_argument("--chats", type=int, default=12)
parser.add_argument("--seed", type=int, default=1)
args = parser.parse_args()
out_path = ROOT / "evaluation" / "runs" / f"esconv_{args.label}.json"
rows = []

data = json.loads((ROOT / "data" / "raw" / "ESConv.json").read_text(encoding="utf-8"))
chosen = random.Random(args.seed).sample([i for i in range(len(data)) if i not in USED], args.chats)


def turns(dialog):
    """Consecutive messages of the same speaker joined into one turn: (speaker, text, strategies)."""
    out = []
    for m in dialog:
        s = m["annotation"].get("strategy")
        if out and out[-1][0] == m["speaker"]:
            out[-1][1] += " " + m["content"].strip()
            out[-1][2] += [s] if s else []
        else:
            out.append([m["speaker"], m["content"].strip(), [s] if s else []])
    return out


def ours(strategies):
    """Our label for a real supporter turn, shown to the classifier as "Volunteer [..]"."""
    found = [t for s in strategies for t in sorted(MAP.get(s, ()))]
    return found[0] if found else None


for conv in chosen:
    t = turns(data[conv]["dialog"])
    seeker_turns = [i for i, x in enumerate(t) if x[0] == "seeker" and i + 1 < len(t)][1:5]  # 2nd-5th student turn
    for n, i in enumerate(seeker_turns, start=2):
        real = set().union(*[MAP.get(s, set()) for s in t[i + 1][2]])
        if not real:
            continue
        lines = [f"Student: {x[1]}" if x[0] == "seeker" else
                 f"Volunteer{f' [{ours(x[2])}]' if ours(x[2]) else ''}: {x[1]}" for x in t[:i]][-CLASSIFY_HISTORY:]
        r = classify_message(t[i][1], "\n".join(lines) or "(none)", number=n)
        match = any(p in real for p in r["strategy"].split("+"))
        rows.append({"conv": conv, "turn": n, "message": t[i][1], "real_strategy": t[i + 1][2], "real": sorted(real),
                     "chosen": r["strategy"], "match": match, "why": r["why"]})
        out_path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"#{conv} t{n} real {'/'.join(t[i + 1][2]):40s} ours {r['strategy']:18s} {'match' if match else '-'}",
              flush=True)

print(f"\nours: {sum(r['match'] for r in rows)} of {len(rows)} share a part with the real supporter")
for c in CONSTANTS:
    print(f"  always {c:18s} {sum(any(p in r['real'] for p in c.split('+')) for r in rows)}")
print("real supporter:", dict(collections.Counter(p for r in rows for p in r["real"])))
print("ours:          ", dict(collections.Counter(p for r in rows for p in r["chosen"].split("+"))))
