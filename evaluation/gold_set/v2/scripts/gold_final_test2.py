# Gemma baseline drafts for the gold set v2: the same steps as main.do_the_slow_work
# (classifier on the recent chat, then draft_reply), one draft per case, no earlier-days summary.
# GPU gate: wait while > 66 C before every model call, stop the run at >= 85 C.
# Saves after every case; re-running skips the cases already done.
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(r"C:\Users\venka\Desktop\researchproject")
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import os
os.chdir(ROOT)
from config import CLASSIFY_HISTORY, HISTORY_LIMIT, DRAFT_MODEL
from escalation import classify_message
from generate import draft_reply, format_history

GOLD = ROOT / "evaluation/gold_set/v2/gold_set_v2.json"
OUT = ROOT / "evaluation/runs/gold_v2_gemma_final_test2.json"
OK_TEMP, STOP_TEMP = 64, 85
DEV = set(json.loads((ROOT / "evaluation/gold_set/v2/split.json").read_text(encoding="utf-8"))["test"])


def temp():
    return int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                              capture_output=True, text=True).stdout.strip() or 0)


def gate():
    t = temp()
    if t >= STOP_TEMP:
        print(f"STOP: GPU {t} C", flush=True)
        sys.exit(2)
    while t > OK_TEMP:
        time.sleep(10)
        t = temp()
        if t >= STOP_TEMP:
            print(f"STOP: GPU {t} C", flush=True)
            sys.exit(2)
    return t


cases = json.loads(GOLD.read_text(encoding="utf-8"))
rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
done = {r["id"] for r in rows}
for c in cases:
    if c["id"] in done or c["id"] not in DEV:
        continue
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c["history"]]
    recent = history[-CLASSIFY_HISTORY:]
    number = sum(m["direction"] == "incoming" for m in history) + 1
    start = time.time()
    t0 = gate()
    try:
        labels = classify_message(c["student_message"],
                                  format_history(recent, show_moves=True) if recent else "(none)", number=number)
    except Exception as e:  # main.py treats a failed classification as a crisis
        print(f"{c['id']} classifier failed: {e}", flush=True)
        labels = {"escalate": True, "content_flag": "classifier_failed", "topic": "none", "need": "none"}
    t1 = gate()
    d = draft_reply(c["student_message"], history[-HISTORY_LIMIT:], flagged=labels["escalate"],
                    content_flag=labels["content_flag"], topic=labels["topic"], need=labels["need"],
                    strategy=labels.get("strategy"), language=labels.get("language", "english"))
    rows.append({"id": c["id"], "language": c["language"], "risk": c["risk"], "model": DRAFT_MODEL,
                 "student_message": c["student_message"],
                 "classifier": {k: labels.get(k) for k in ["escalate", "content_flag", "topic", "need", "strategy",
                                                           "language", "why"]},
                 "move": d["move"], "technique": d["technique"], "rewritten": d["rewritten"],
                 "gemma_reply": d["reply"], "seconds": round(time.time() - start, 1),
                 "gpu_temp_before": [t0, t1], "gpu_temp_after": temp()})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{c['id']} [{d['move']}] {rows[-1]['seconds']}s GPU {t0}/{t1}->{rows[-1]['gpu_temp_after']} C | "
          f"{d['reply'][:80]}", flush=True)
print(f"DONE {len(rows)} cases -> {OUT}", flush=True)
