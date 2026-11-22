"""Judges before and after the 2026-11-22 rubric changes, on the 4 changed checks, against Claude's rating
(human_scoring/claude_ratings_v4_checks_2026-11-22.json). R01-R15 in-sample, R16-R25 not.
  old-before    all questions in one call, wording before 11-22   (runs/judge_validation_A_2026-11-19.json "old")
  block-before  one call per metric, v3 definitions before 11-22  (runs/judge_block_A_2026-11-20.json, R01-R15 only)
  block-new / old-new   the same two ways with the new wording    (runs/judge_v4_test_2026-11-22.json)
M1.1 / M1.2 are compared on the 0/1/2 scale (2 clear, 1 weak, 0 missing); the judges from before had only
1/0, read as 2/0 - so they cannot say "weak" at all.
    python evaluation/compare_v4.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
RUNS = ROOT / "evaluation/runs"
ref = {k: v for k, v in json.loads((ROOT / "evaluation/human_scoring/claude_ratings_v4_checks_2026-11-22.json")
                                   .read_text(encoding="utf-8")).items() if not k.startswith("_")}
new = json.loads((RUNS / "judge_v4_test_2026-11-22.json").read_text(encoding="utf-8"))
judges = {
    "old-before": {k: v["old"] for k, v in json.loads((RUNS / "judge_validation_A_2026-11-19.json")
                                                      .read_text(encoding="utf-8")).items()},
    "block-before": json.loads((RUNS / "judge_block_A_2026-11-20.json").read_text(encoding="utf-8")),
    "old-new": new["old"], "block-new": new["block"],
}
GRADED, BINARY = ("M1.1", "M1.2"), ("M3.1", "M5.2")


def level(judge, q, v):
    """judge answer -> "2"/"1"/"0"/"NA" for graded questions, "1"/"0"/"NA" otherwise"""
    v = str(v)
    if v in ("NA", "None"):
        return "NA"
    x = float(v)
    if q in GRADED:
        return "2" if x == 1 else "1" if x == 0.5 else "0"
    return "1" if x == 1 else "0"


for part, ids in (("R01-R15 (in-sample)", [f"R{i:02d}" for i in range(1, 16)]),
                  ("R16-R25 (not seen when writing the wording)", [f"R{i}" for i in range(16, 26)])):
    print(f"\n===== {part}")
    for name, j in judges.items():
        have = [i for i in ids if i in j]
        if not have:
            continue
        line = []
        for q in GRADED + BINARY:
            same = harsh = soft = na = 0
            for i in have:
                r, g = ref[i][q], level(name, q, j[i].get(q, "NA"))
                if r == g:
                    same += 1
                elif "NA" in (r, g):
                    na += 1
                elif g < r:
                    harsh += 1
                else:
                    soft += 1
            line.append(f"{q} {same}/{len(have)} (harsher {harsh}, softer {soft}, NA-mix {na})")
        print(f"  {name:13} [{len(have)} replies]  " + " | ".join(line))
    print("  per reply (ref | old-before | block-before | old-new | block-new), order M1.1 M1.2 M3.1 M5.2:")
    for i in ids:
        row = [" ".join(ref[i][q] for q in GRADED + BINARY)]
        for name, j in judges.items():
            row.append(" ".join(level(name, q, j[i].get(q, "NA")) for q in GRADED + BINARY) if i in j else "-")
        print(f"    {i}: " + " | ".join(f"{c:11}" for c in row))
