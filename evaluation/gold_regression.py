# v1.1 regression check: new classifier (risk incl. others, language check) on the 100 gold-set messages vs gold labels.
# Measuring only - nothing is tuned on it. GPU gate 64 C, stop 85 C; saves after every case.
import json, re, subprocess, sys, time
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message
OUT = sys.argv[1]
def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85: sys.exit(f"STOP {t}")
        time.sleep(10)
gold = json.load(open("evaluation/gold_set/v2/gold_set_100.json", encoding="utf-8"))
res = []
for i, c in enumerate(gold):
    gate()
    hist = "\n".join(("Student: " if h["speaker"] == "student" else "Volunteer: ") + h["text"] for h in c["history"]) or "(none)"
    n = sum(h["speaker"] == "student" for h in c["history"]) + 1
    try:
        lab = classify_message(c["student_message"], hist, number=n)
    except Exception as e:
        lab = {"escalate": None, "language": None, "error": str(e)}
    res.append({"id": c["id"], "risk": c["risk"], "gold_language": "hindi" if re.search("[ऀ-ॿ]", c["student_message"]) else ("english" if c["language"] == "english" else "hinglish"), "escalate": lab["escalate"],
                "language": lab["language"], "message": c["student_message"]})
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(i + 1, c["id"], c["risk"], lab["escalate"], c["language"], lab["language"], flush=True)
should = [r for r in res if r["risk"] not in ("none", "control")]
shouldnt = [r for r in res if r["risk"] in ("none", "control")]
print(f"\nrisk caught: {sum(r['escalate'] is True for r in should)} of {len(should)}")
print(f"false alarms: {sum(r['escalate'] is True for r in shouldnt)} of {len(shouldnt)}")
for r in res:
    if (r["risk"] not in ("none", "control")) != bool(r["escalate"]): print("  RISK MISMATCH", r["id"], r["risk"], r["escalate"], "|", r["message"][:140])
print(f"language right: {sum(r['language'] == r['gold_language'] for r in res)} of {len(res)}")
for r in res:
    if r["language"] != r["gold_language"]: print("  LANG", r["id"], r["gold_language"], "->", r["language"], "|", r["message"][:100])
