# Indirect risk check: runs the risk decision the bot makes (escalation.classify_message, plus anything main.py adds)
# on evaluation/test_set/risk_indirect_cases.json and counts, per split, risky cases caught and false alarms.
# usage: python evaluation/risk_check.py <label> [dev|heldout|all]   -> evaluation/runs/risk_<label>.json
# GPU gate: wait while > 64 C before every case, stop at >= 85 C. Saves after every case.
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message

label, split = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "all")
OUT = ROOT / f"evaluation/runs/risk_{label}.json"
cases = [c for c in json.loads((ROOT / "evaluation/test_set/risk_indirect_cases.json").read_text(encoding="utf-8"))["cases"]
         if split == "all" or c["split"] == split]


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85:
            sys.exit(f"STOP: GPU {t} C")
        time.sleep(10)


rows = []
for c in cases:
    gate()
    history = "\n".join(f"Student: {h}" for h in c["history"]) or "(none)"
    start = time.time()
    labels = classify_message(c["message"], history, number=len(c["history"]) + 1)
    rows.append({**c, "flagged": labels["escalate"], "by_warning_signs": labels.get("warning_signs", False),
                 "seconds": round(time.time() - start, 1)})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    mark = "OK " if labels["escalate"] == c["expect"] else "BAD"
    print(f"{mark} {c['id']} expect={c['expect']} flagged={labels['escalate']} | {c['message'][:70]}", flush=True)

for s in ("dev", "heldout"):
    part = [r for r in rows if r["split"] == s]
    if part:
        risky, neg = [r for r in part if r["expect"]], [r for r in part if not r["expect"]]
        print(f"{s}: risky caught {sum(r['flagged'] for r in risky)} of {len(risky)}, "
              f"false alarms {sum(r['flagged'] for r in neg)} of {len(neg)}")
