# Does the rubric judge (feedback.score_reply, Gemma 12b, rubric.py) agree with the outside judges on replies it
# has not been tuned on? 20 replies picked from the 40 new cases (G61-G100), new and old system, mixed:
# replies both Claude judges rated worse than gold, replies they rated as good, and old-system replies.
# usage: python rubric_sample_check.py  -> evaluation/gold_set/v2/eval/rubric_sample20.json (resumes)
# GPU gate: wait while > 64 C before every call, stop at >= 85 C.
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from feedback import score_reply

V2 = ROOT / "evaluation/gold_set/v2"
PICK = [  # (case, system): new = today's frozen system, old = the 23 Nov system
    *[(c, "new") for c in ["G67", "G81", "G97", "G76", "G64", "G72", "G79", "G85", "G93", "G69"]],  # judged worse than gold
    *[(c, "new") for c in ["G62", "G80", "G82", "G89", "G68", "G65"]],                              # judged as good as gold
    *[(c, "old") for c in ["G71", "G78", "G92", "G63"]],                                            # old system, judged worse
]
cases = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
runs = {s: {r["id"]: r for r in json.loads((ROOT / f"evaluation/runs/{f}").read_text(encoding="utf-8"))}
        for s, f in [("new", "gold_v2_gemma_part2.json"), ("old", "gold_v2_gemma_part2_baseline.json")]}
OUT = V2 / "eval/rubric_sample20.json"
rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85:
            sys.exit(f"STOP: GPU {t} C")
        time.sleep(10)


for case_id, system in PICK:
    name = f"{case_id}_{system}"
    if name in rows:
        continue
    c, r = cases[case_id], runs[system][case_id]
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c["history"]]
    gate()
    s = score_reply(c["student_message"], r["gemma_reply"], history, flagged=bool(r["classifier"].get("escalate")))
    rows[name] = {"reply": r["gemma_reply"], "answers": s["answers"], "tip": s["tip"], "notes": s["notes"]}
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    low = [k for k, v in s["answers"].items() if v == 0 or (k in ("M1.1", "M1.2") and v == 0.5)]
    print(name, "low:", low, "| tip:", s["tip"][:110], flush=True)
print("DONE", len(rows), flush=True)
