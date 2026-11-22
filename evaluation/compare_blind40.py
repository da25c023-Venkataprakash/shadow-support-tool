"""Old judge vs block judge on the 40 blind-sheet replies, against a blind rating with our rubric (2026-11-20).

Rating: human_scoring/claude_ratings_blind40_2026-11-20.json (Claude, for now; the user's own ratings later,
same format). For each reply the rating lists the rubric checks it fails.
  caught       a check the rater failed that the judge also failed
  missed       a check the rater failed that the judge passed (or said NA)
  false alarm  a check the judge failed that the rater did not
Also per reply: does the judge find any problem in the replies the rater found a problem in, and none in the
clean ones?
    python evaluation/compare_blind40.py [ratings file]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
RATINGS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evaluation/human_scoring/claude_ratings_blind40_2026-11-20.json"
rated = {k: v for k, v in json.loads(RATINGS.read_text(encoding="utf-8")).items() if not k.startswith("_")}
old = {k: v["old"] for k, v in json.loads((ROOT / "evaluation/runs/judge_validation_A_2026-11-19.json")
                                          .read_text(encoding="utf-8")).items()}
block_file = ROOT / "evaluation/runs/judge_block_A_2026-11-20.json"
block = json.loads(block_file.read_text(encoding="utf-8")) if block_file.exists() else {}
ids = [i for i in rated if i in old and i in block]
print(f"{len(ids)} replies judged by both and rated\n")

for name, judge in (("old", old), ("block", block)):
    caught = missed = 0
    alarms = Counter()
    for i in ids:
        want = set(rated[i]["fails"])
        got = {k for k, v in judge[i].items() if v == "0" and not k.startswith("M7")}
        caught += len(want & got)
        missed += len(want - got)
        alarms.update(got - want)
    bad = [i for i in ids if rated[i]["fails"]]
    clean = [i for i in ids if not rated[i]["fails"]]
    flagged = lambda i: any(v == "0" for k, v in judge[i].items() if not k.startswith("M7"))
    print(f"{name:6} checks caught {caught}/{caught + missed} | false alarms {sum(alarms.values())} "
          f"({', '.join(f'{k} x{n}' for k, n in alarms.most_common())})")
    print(f"       replies with a problem flagged {sum(flagged(i) for i in bad)}/{len(bad)} | clean replies "
          f"left clean {sum(not flagged(i) for i in clean)}/{len(clean)}\n")

print("per reply (rater's fails | old's fails | block's fails):")
for i in ids:
    f = lambda j: sorted(k for k, v in j[i].items() if v == "0" and not k.startswith("M7"))
    print(f"  {i}: {rated[i]['fails']} | {f(old)} | {f(block)}")
