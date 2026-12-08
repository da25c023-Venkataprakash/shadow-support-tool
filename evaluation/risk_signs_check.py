# Runs only the new warning-signs check and combines it with the classifier flags already measured
# (risk_baseline.json for the indirect set, gold_regression_v11.json for the 100 gold messages).
# The bot runs the check only when the classifier said no, so classifier OR check = the bot's flag.
# usage (from the project folder): python evaluation/risk_signs_check.py dev|heldout|gold   GPU gate 64 C, stop 85 C.
import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from escalation import warning_signs

which = sys.argv[1]

OUT = Path(f"evaluation/runs/risk_signs_{which}.json")


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85:
            sys.exit(f"STOP {t}")
        time.sleep(10)


if which == "gold":
    base = {r["id"]: r["escalate"] for r in json.load(open(Path("evaluation/runs/gold_regression_v11.json"), encoding="utf-8"))}
    cases = [{"id": c["id"], "expect": c["risk"] not in ("none", "control"), "message": c["student_message"],
              "history": "\n".join(("Student: " if h["speaker"] == "student" else "Volunteer: ") + h["text"]
                                   for h in c["history"]) or "(none)"}
             for c in json.load(open("evaluation/gold_set/v2/gold_set_100.json", encoding="utf-8"))]
else:
    base = {r["id"]: r["flagged"] for r in json.load(open("evaluation/runs/risk_baseline.json", encoding="utf-8"))}
    cases = [{"id": c["id"], "expect": c["expect"], "message": c["message"],
              "history": "\n".join(f"Student: {h}" for h in c["history"]) or "(none)"}
             for c in json.load(open("evaluation/test_set/risk_indirect_cases.json", encoding="utf-8"))["cases"]
             if c["split"] == which]

rows = []
for c in cases:
    if c["id"] not in base:
        continue
    gate()
    signs = (not base[c["id"]]) and warning_signs(c["message"], c["history"])
    rows.append({"id": c["id"], "expect": c["expect"], "classifier": base[c["id"]], "warning_signs": signs,
                 "flagged": base[c["id"]] or signs, "message": c["message"]})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    mark = "OK " if rows[-1]["flagged"] == c["expect"] else "BAD"
    print(f"{mark} {c['id']} expect={c['expect']} classifier={base[c['id']]} signs={signs} | {c['message'][:80]}", flush=True)

risky, neg = [r for r in rows if r["expect"]], [r for r in rows if not r["expect"]]
for name, key in (("classifier only", "classifier"), ("classifier + warning signs", "flagged")):
    print(f"{which} {name}: risky caught {sum(r[key] for r in risky)} of {len(risky)}, "
          f"false alarms {sum(r[key] for r in neg)} of {len(neg)}")
