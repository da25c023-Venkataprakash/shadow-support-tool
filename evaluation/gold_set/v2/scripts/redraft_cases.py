# Re-draft chosen gold v2 cases with the CURRENT generate.py, reusing the baseline's classifier labels,
# so only the writer change differs (the classifier is not deterministic even at temp 0).
# usage: python redraft_cases.py <label> G28 G30 ...   -> evaluation/runs/gold_v2_<label>.json
# GPU gate: wait while > 64 C before every call, stop at >= 85 C. Saves after every case.
import json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(r"C:\Users\venka\Desktop\researchproject")
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(ROOT)
from config import HISTORY_LIMIT, DRAFT_MODEL
from generate import draft_reply

label, ids = sys.argv[1], sys.argv[2:]
GOLD = {c["id"]: c for c in json.loads((ROOT / "evaluation/gold_set/v2/gold_set_v2.json").read_text(encoding="utf-8"))}
BASE = {r["id"]: r for r in json.loads((ROOT / "evaluation/runs/gold_v2_gemma_baseline.json").read_text(encoding="utf-8"))}
TEST = set(json.loads((ROOT / "evaluation/gold_set/v2/split.json").read_text(encoding="utf-8"))["test"])
OUT = ROOT / f"evaluation/runs/gold_v2_{label}.json"
OK_TEMP, STOP_TEMP = 64, 85
assert not TEST & set(ids), "test-half case given - not allowed while tuning"


def temp():
    return int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                              capture_output=True, text=True).stdout.strip() or 0)


def gate():
    t = temp()
    while t > OK_TEMP:
        if t >= STOP_TEMP:
            print(f"STOP: GPU {t} C", flush=True)
            sys.exit(2)
        time.sleep(10)
        t = temp()
    return t


rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
done = {r["id"] for r in rows}
for i in ids:
    if i in done:
        continue
    c, lab = GOLD[i], BASE[i]["classifier"]
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c["history"]]
    t0, start = gate(), time.time()
    d = draft_reply(c["student_message"], history[-HISTORY_LIMIT:], flagged=lab["escalate"],
                    content_flag=lab["content_flag"], topic=lab["topic"], need=lab["need"],
                    strategy=lab.get("strategy"), language=lab.get("language") or "english")
    rows.append({"id": i, "model": DRAFT_MODEL, "student_message": c["student_message"], "move": d["move"],
                 "baseline_reply": BASE[i]["gemma_reply"], "gemma_reply": d["reply"],
                 "seconds": round(time.time() - start, 1), "gpu_temp_before": t0, "gpu_temp_after": temp()})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{i} [{d['move']}] {rows[-1]['seconds']}s GPU {t0}->{rows[-1]['gpu_temp_after']} C", flush=True)
print(f"DONE {len(rows)} -> {OUT}", flush=True)
