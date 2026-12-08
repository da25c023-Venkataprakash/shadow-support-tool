# Situation cards on vs off (4 Dec, after the freeze, measuring only): Gemma drafts for the 40 unseen cases (G61-G100)
# with the current code, cards on or off (env CARDS=off, config.USE_CARDS). Run 3 times: on, off, on again (noise
# control: two runs of the same system differ too, because drafts are sampled). Also saves whether a card reached the
# writer. usage: [CARDS=off] python cards_ablation.py <label>   -> evaluation/runs/cards_<label>.json
# Otherwise the same steps as gold_part2.py:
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
from config import USE_CARDS
from generate import draft_reply, format_history, CARD_HEADER

GOLD = ROOT / "evaluation/gold_set/v2/part2/cases_part2.json"  # the 40 Part 2 cases (fresh test, never tuned on)
OUT = ROOT / f"evaluation/runs/cards_{sys.argv[1]}.json"
OK_TEMP, STOP_TEMP = 64, 85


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
# only the cases whose reply type gets a card (question, reflect, comfort, affirm, suggest - generate.CARD_FIELDS),
# from the frozen part2 run (the classifier runs at temperature 0, so the reply type repeats). Crisis, disclosure,
# inform, greet and off-topic replies get no card in any run. ~100 s per case with the GPU cooling gate.
from generate import CARD_FIELDS
FROZEN = json.loads((ROOT / "evaluation/runs/gold_v2_gemma_part2.json").read_text(encoding="utf-8"))
with_card = {r["id"] for r in FROZEN if any(m in CARD_FIELDS for m in r["move"].split("+"))}
cases = [c for c in cases if c["id"] in with_card]
print(f"{len(cases)} cases get a card", flush=True)
# "compare till now": with ONLY set, a later run does just the cases the first run has finished so far
if sys.argv[1] != "on_a" and os.environ.get("ONLY") == "done":
    done_first = {r["id"] for r in json.loads((ROOT / "evaluation/runs/cards_on_a.json").read_text(encoding="utf-8"))}
    cases = [c for c in cases if c["id"] in done_first]
rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
done = {r["id"] for r in rows}
for c in cases:
    if c["id"] in done:
        continue
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c["history"]]
    recent = history[-CLASSIFY_HISTORY:]
    number = sum(m["direction"] == "incoming" for m in history) + 1
    start = time.time()
    t0 = gate()
    first = {r["id"]: r["classifier"] for r in json.loads((ROOT / "evaluation/runs/cards_on_a.json").read_text(
        encoding="utf-8"))} if sys.argv[1] != "on_a" else {}
    if c["id"] in first:  # later runs reuse the first run's labels: only the card differs, and it is faster
        labels = first[c["id"]]
    else:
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
                 "gemma_reply": d["reply"], "cards": USE_CARDS, "card_given": CARD_HEADER in d["prompt"], "seconds": round(time.time() - start, 1),
                 "gpu_temp_before": [t0, t1], "gpu_temp_after": temp()})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{c['id']} [{d['move']}] {rows[-1]['seconds']}s GPU {t0}/{t1}->{rows[-1]['gpu_temp_after']} C | "
          f"{d['reply'][:80]}", flush=True)
print(f"DONE {len(rows)} cases -> {OUT}", flush=True)
