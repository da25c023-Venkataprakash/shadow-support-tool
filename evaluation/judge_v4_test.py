"""The 2026-11-22 rubric changes (M1.1/M1.2 on 0/1/2, M1.2/M3.1/M5.2 reworded - rubric.py) on blind-sheet replies
R01-R25, against human_scoring/claude_ratings_v4_checks_2026-11-22.json (Claude's rating, written before this ran).
R01-R15 are in-sample (the new wording was drafted from their errors); R16-R25 are not.
  block  one call per metric for M1, M3, M5 only (the changed checks), detailed definitions
  old    all 18 questions in one call - what feedback.py runs
Saved after every reply: runs/judge_v4_test_2026-11-22.json. Waits when the GPU is hot; stops at 85 C.
    python evaluation/judge_v4_test.py
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "evaluation"))
sys.stdout.reconfigure(encoding="utf-8")
from rubric import METRICS, SUB, ask_judge
from evaluate import PROMPT

OUT = ROOT / "evaluation/runs/judge_v4_test_2026-11-22.json"
NEW = {**SUB, **{k: v for k, v in json.loads((ROOT / "evaluation/test_set/rubric_v3_definitions.json")
                                             .read_text(encoding="utf-8")).items() if k in SUB}}
BLOCKS = [m for m in METRICS if m.startswith(("M1", "M3", "M5"))]
src = (ROOT / "evaluation/judge_validation.py").read_text(encoding="utf-8").split("items = {")[0]
g = {"__file__": str(ROOT / "evaluation/judge_validation.py")}
argv, sys.argv = sys.argv, [sys.argv[0], "A"]
exec(src, g)
sys.argv = argv
items = {it["id"]: it for it in g["items_A"]()}
IDS = [f"R{i:02d}" for i in range(1, 26)]


def temp():
    out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def safe():
    """wait while hot; stop everything if very hot"""
    t = temp()
    if t >= 85:
        subprocess.run(["ollama", "stop", "gemma4:12b"], capture_output=True)
        print(f"STOPPED: GPU at {t} C", flush=True)
        sys.exit(1)
    if t > 74:
        print(f"   cooling from {t} C", flush=True)
        while temp() > 68:
            time.sleep(10)


def call(it, questions):
    safe()
    prompt = PROMPT.format(guidance=it["guidance"] or "(none)", history=it["history"] or "(first message)",
                           message=it["message"], reply=it["reply"],
                           questions="\n".join(f"{k}: {v}" for k, v in questions.items()))
    return ask_judge(prompt, questions)[0]


done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"block": {}, "old": {}}
print("start at", temp(), "C", flush=True)
for mode in ("block", "old"):
    for rid in IDS:
        if rid in done[mode]:
            continue
        t0, it = time.time(), items[rid]
        if mode == "block":
            answers = {}
            for m in BLOCKS:
                answers.update(call(it, {k: NEW[k] for k in METRICS[m]}))
        else:
            answers = call(it, SUB)
        done[mode][rid] = answers
        OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
        print(f"{mode} {rid} {time.time() - t0:.0f}s {temp()}C", {k: v for k, v in answers.items()
              if k in ("M1.1", "M1.2", "M3.1", "M5.2")}, flush=True)
subprocess.run(["ollama", "stop", "gemma4:12b"], capture_output=True)
print("done, end at", temp(), "C")
