# Can the rubric judge (feedback.score_reply, Gemma 12b) work as a CRITIC of the bot's own drafts?
# Scores every reply of one dev run with the rubric and saves the answers + tip, so they can be compared
# with the agent judges' verdicts (eval/claude2_compare_<label>.txt, eval/claudeB2_compare_<label>.txt).
# usage: python critic_check.py <label> [<definitions.json> <tag>]   e.g. after3  -> evaluation/gold_set/v2/eval/critic_<label>.json (resumes)
#   with a definitions file (e.g. evaluation/test_set/rubric_v5_m1.json) its questions replace the rubric ones
#   -> eval/critic_<label>_<tag>.json, to compare old and new wording on the same replies
# GPU gate: wait while > 64 C before every call, stop at >= 85 C.
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import feedback
from feedback import score_reply

label = sys.argv[1]
V2 = ROOT / "evaluation/gold_set/v2"
gold = {c["id"]: c for c in json.loads((V2 / "gold_set_v2.json").read_text(encoding="utf-8"))}
run = json.loads((ROOT / f"evaluation/runs/gold_v2_gemma_{label}.json").read_text(encoding="utf-8"))
OUT = V2 / f"eval/critic_{label}.json"
if len(sys.argv) > 3:
    new = {k: v for k, v in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")).items() if k in feedback.SUB}
    feedback.FEEDBACK_SUB = {**feedback.SUB, **new}  # same questions and order, only these definitions changed
    OUT = V2 / f"eval/critic_{label}_{sys.argv[3]}.json"
    print("new definitions for", sorted(new), flush=True)
rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85:
            sys.exit(f"STOP: GPU {t} C")
        time.sleep(10)


for r in run:
    if r["id"] in rows:
        continue
    c = gold[r["id"]]
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c["history"]]
    gate()
    s = score_reply(c["student_message"], r["gemma_reply"], history, flagged=bool(r["classifier"].get("escalate")))
    rows[r["id"]] = {"answers": s["answers"], "tip": s["tip"], "notes": s["notes"]}
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    zeros = [k for k, v in s["answers"].items() if v == 0]
    print(r["id"], "fails:", zeros, "| tip:", s["tip"][:100], flush=True)
print("DONE", len(rows), flush=True)
