"""Block judge on the 40 blind-sheet replies (2026-11-20): one call per metric (M1 ... M6) with the detailed
definitions (test_set/rubric_v3_definitions.json). The old judge's answers for the same 40 are already in
runs/judge_validation_A_2026-11-19.json ("old"). Compared with the blind ratings in human_scoring/.

    python evaluation/judge_block_A.py [--max=N]      (N replies this time; run again to go on)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "evaluation"))
sys.stdout.reconfigure(encoding="utf-8")
from rubric import METRICS, SUB, ask_judge, cool_down
from evaluate import PROMPT

MAX = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--max=")), 10 ** 6))
OUT = ROOT / "evaluation/runs/judge_block_A_2026-11-20.json"
NEW = {**SUB, **{k: v for k, v in json.loads((ROOT / "evaluation/test_set/rubric_v3_definitions.json")
                                             .read_text(encoding="utf-8")).items() if k in SUB}}
# the 40 replies with their chat and guidance, as judge_validation.py builds them (the blind key + the runs)
src = (ROOT / "evaluation/judge_validation.py").read_text(encoding="utf-8").split("items = {")[0]
g = {"__file__": str(ROOT / "evaluation/judge_validation.py")}
argv, sys.argv = sys.argv, [sys.argv[0], "A"]
exec(src, g)
sys.argv = argv
items = {it["id"]: it for it in g["items_A"]()}

done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for rid, it in items.items():
    if rid in done or MAX == 0:
        continue
    MAX -= 1
    answers = {}
    for subs in METRICS.values():
        cool_down()
        asked = {k: NEW[k] for k in subs}
        prompt = PROMPT.format(guidance=it["guidance"] or "(none)", history=it["history"] or "(first message)",
                               message=it["message"], reply=it["reply"],
                               questions="\n".join(f"{k}: {v}" for k, v in asked.items()))
        answers.update({k: str(v) for k, v in ask_judge(prompt, asked)[0].items()})
    done[rid] = answers
    OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
    print(rid, "fails:", [k for k, v in answers.items() if v == "0"], flush=True)
print(f"{len(done)}/{len(items)} replies judged")
