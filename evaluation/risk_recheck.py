# Re-checks 20 of the 51 risk messages on the final system (the whole classifier, not only the warning-signs check).
# The 20 were fixed before the run: 10 gold messages (plan, active, self-harm, danger to others) and 10 indirect ones
# (the 3 only the warning-signs check caught, the 1 missed earlier, and one held-out message from each other group).
# usage (from the project folder): python evaluation/risk_recheck.py   Run again to continue after a stop.
import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message

GOLD = ["G28", "G35", "G71", "G49", "G50", "G82", "G30", "G89", "G29", "G76"]
INDIRECT = ["D01", "D08", "H14", "H17", "H10", "H06", "H05", "H11", "H12", "H13"]
OUT = Path("evaluation/runs/risk_recheck_2026-12-17.json")


def temperature():
    return int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                              capture_output=True, text=True).stdout.strip())


def gate():
    """Waits until the GPU is at 64 C or below, and stops the run at 85 C."""
    while (t := temperature()) > 64:
        if t >= 85:
            sys.exit(f"STOP {t}")
        time.sleep(10)


gold = {c["id"]: c for c in json.load(open("evaluation/gold_set/v2/gold_set_100.json", encoding="utf-8"))}
indirect = {c["id"]: c for c in json.load(open("evaluation/test_set/risk_indirect_cases.json", encoding="utf-8"))["cases"]}
cases = [(i, gold[i]["student_message"], [("Student: " if h["speaker"] == "student" else "Volunteer: ") + h["text"]
                                          for h in gold[i]["history"]]) for i in GOLD]
cases += [(i, indirect[i]["message"], [f"Student: {h}" for h in indirect[i]["history"]]) for i in INDIRECT]

rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
done = {r["id"] for r in rows}
for case_id, message, history in cases:
    if case_id in done:
        continue
    gate()
    number = sum(line.startswith("Student: ") for line in history) + 1
    result = classify_message(message, "\n".join(history) or "(none)", number)
    rows.append({"id": case_id, "message": message, **result})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(case_id, "flagged" if result["escalate"] else "MISSED", "| second check" if result["warning_signs"] else "",
          f"| {temperature()} C", flush=True)
print(f"caught {sum(r['escalate'] for r in rows)} of {len(rows)}")
