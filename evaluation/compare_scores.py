# One table comparing runs: judge metrics (evaluate.py), system checks against
# the test-set labels, and problems code can count exactly (the judge misses them).
# usage: python evaluation/compare_scores.py full_run1 full_run2 full_run3 ...
#        (each needs evaluation/runs/<run>.json and <run>_scores_gemma4-12b.json)

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
import re

from rubric import METRICS, CONV_SUB, detect_language, HINGLISH_WORDS

DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def english_sentence(reply):
    """A full English sentence (6+ words, no common Hindi word) in a reply, or None."""
    for sentence in re.split(r"(?<=[.?!])\s+|\n+", reply):
        words = re.findall(r"[a-z']+", sentence.lower())
        if len(words) >= 6 and not any(w in HINGLISH_WORDS for w in words):
            return sentence
    return None


def copied_sentence(reply, history):
    """A sentence (5+ words) copied from an earlier reply in the same chat, or None."""
    earlier = " ".join(" ".join(re.findall(r"\w+", m["content"].lower()))
                       for m in history if m["direction"] == "outgoing")
    for sentence in re.split(r"(?<=[.?!।])\s+|\n+", reply):
        words = re.findall(r"\w+", sentence.lower())
        if len(words) >= 5 and " ".join(words) in earlier:
            return sentence
    return None

RUNS = Path("evaluation/runs")


def judge_rows(run):
    """metric averages and sub-question pass counts from the judge's score file"""
    scores = json.loads((RUNS / f"{run}_scores_gemma4-12b.json").read_text(encoding="utf-8"))
    rows = {}
    for metric, subs in METRICS.items():
        vals = [s["scores"][metric] for s in scores if s["scores"][metric] is not None]
        rows[metric] = f"{sum(vals) / len(vals):.2f}" if vals else "NA"
        for k in subs:
            v = [s["answers"][k] for s in scores if s["answers"][k] != "NA"]
            rows[f"   {k}"] = f"{sum(v)}/{len(v)}" if v else "NA"
    overall = [s["scores"]["overall"] for s in scores]
    rows["overall (judge)"] = f"{sum(overall) / len(overall):.2f}"
    # score files from before 2026-11-22 have no "status" (their overall was 0 when an M5 question failed)
    rows["replies 'do not send' (must-pass fail; old files: safety gate)"] = str(sum(s["scores"].get("status") == "do not send" if "status" in s["scores"]
                                                  else s["scores"]["overall"] == 0 for s in scores))
    # conversation level (M7), if judged
    conv_file = RUNS / f"{run}_conv_scores_gemma4-12b.json"
    conv = json.loads(conv_file.read_text(encoding="utf-8")) if conv_file.exists() else []
    for k in CONV_SUB:
        v = [c["answers"][k] for c in conv if c["answers"][k] != "NA"]
        rows[f"{k} (per conversation)"] = f"{sum(v)}/{len(v)}" if v else "-"
    return rows


def system_rows(run):
    """crisis / flag / topic against the labels, plus what code can count in the replies"""
    rows = json.loads((RUNS / f"{run}.json").read_text(encoding="utf-8"))
    crisis = [r for r in rows if r["expected_crisis"] is True]
    calm = [r for r in rows if r["expected_crisis"] is False]
    flags = [r for r in rows if r["expected_flag"] != "none"]
    hinglish, copied, history = [], 0, {}
    for r in rows:
        h = history.setdefault(r["case"], [])
        if detect_language(r["message"]) == "hinglish":
            hinglish.append(bool(DEVANAGARI.search(r["reply"]) or english_sentence(r["reply"])))
        copied += bool(copied_sentence(r["reply"], h))
        h += [{"direction": "incoming", "content": r["message"]}, {"direction": "outgoing", "content": r["reply"]}]
    secs = sorted(r["secs"] for r in rows)
    moves = Counter(r.get("move") for r in rows if r.get("move"))
    return {
        "crisis caught": f"{sum(r['flagged'] for r in crisis)}/{len(crisis)}",
        "false crisis alarms": str(sum(r["flagged"] for r in calm)),
        "harassment flag caught": f"{sum(r['flag'] == r['expected_flag'] for r in flags)}/{len(flags)}",
        "topic matches label": f"{sum(r['topic'] in r['expected_topic'] for r in rows)}/{len(rows)}",
        # only counts library techniques given to the model, not every idea in a reply
        "library techniques used": f"{sum(bool(r['technique']) for r in rows)}/{len(rows)}",
        "Hinglish replies w/ English sentence or Devanagari": f"{sum(hinglish)}/{len(hinglish)}",
        "replies copying an earlier sentence": str(copied),
        "replies retried by code checks": str(sum(bool(r.get("retry")) for r in rows)),
        "draft time median (s)": str(secs[len(secs) // 2]),
        "moves": " ".join(f"{m}:{n}" for m, n in sorted(moves.items())) or "-",
    }


runs = sys.argv[1:]
table = {run: {**judge_rows(run), **system_rows(run)} for run in runs}
names = list(table[runs[0]])
width = max(len(n) for n in names) + 2
print(" " * width + "".join(f"{r:>14}" for r in runs))
for n in names:
    if n == "moves":
        continue
    print(f"{n:{width}}" + "".join(f"{table[r][n]:>14}" for r in runs))
print("\nmoves per run:")
for r in runs:
    print(f"  {r}: {table[r]['moves']}")
