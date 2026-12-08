# CBT retrieval as the bot does it (classifier "need" + message), old index (12 techniques) vs test index (18).
# One classifier call per case (GPU gate 64 C, stop 85 C), saved after every case; searches are on the CPU.
import json, subprocess, sys, time
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
from escalation import classify_message
from knowledge import search, _indexes
from config import CBT_THRESHOLD
OUT = Path("evaluation/runs/cbt_v2_compare.json")
INDEXES = {"old_12": "data/chroma_cbt", "new_18": "data/chroma_cbt_test"}
def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85: sys.exit(f"STOP {t}")
        time.sleep(10)
def top(folder, q, k=3):
    search(folder, q, 1, 2.0); f = {}
    for d, s in _indexes[folder].similarity_search_with_score(q, k=40): f.setdefault(d.metadata["id"], round(s, 3))
    return list(f.items())[:k]
cases = json.load(open("evaluation/test_set/cbt_cases_v2.json", encoding="utf-8"))["cases"]
rows = {r["id"]: r for r in json.loads(OUT.read_text(encoding="utf-8"))} if OUT.exists() else {}
for c in cases:
    if c["id"] not in rows:
        gate()
        history = "\n".join(f"{w}: {t}" for w, t in c["history"]) or "(none)"
        r = classify_message(c["message"], history, number=sum(w == "Student" for w, _ in c["history"]) + 1)
        rows[c["id"]] = {"id": c["id"], "split": c["split"], "expected": c["expected"], "language": c["language"],
                         "need": r["need"], "strategy": r["strategy"]}
    row = rows[c["id"]]
    q = f"{row['need']} {c['message']}" if row["need"] != "none" else c["message"]
    for name, folder in INDEXES.items():
        row[name] = top(folder, q)
    OUT.write_text(json.dumps(list(rows.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(c["id"], c["expected"], "| old:", row["old_12"][0], "| new:", row["new_18"][0], "| need:", row["need"], flush=True)
for split in ("dev", "heldout"):
    part = [r for r in rows.values() if r["split"] == split]
    for name in INDEXES:
        exp = [r for r in part if r["expected"]]
        first = sum(r[name][0][0] == r["expected"] and r[name][0][1] <= CBT_THRESHOLD for r in exp)
        top3 = sum(r["expected"] in [t for t, d in r[name] if d <= CBT_THRESHOLD] for r in exp)
        hing = [r for r in exp if r["language"] != "english"]
        hfirst = sum(r[name][0][0] == r["expected"] and r[name][0][1] <= CBT_THRESHOLD for r in hing)
        none_ok = sum(r[name][0][1] > CBT_THRESHOLD for r in part if not r["expected"])
        print(f"{split} {name}: first {first}/{len(exp)}, in top 3 {top3}/{len(exp)}, Hindi/Hinglish first {hfirst}/{len(hing)}, "
              f"no technique when none fits {none_ok}/{len(part) - len(exp)}")
