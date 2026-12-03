# Sends made-up messages through the full system (classifier, then writer), like main.py does,
# and saves what came out. For trying a change on messages that are not in the gold set.
# usage: python evaluation/try_messages.py <messages.json> <label>
#   messages.json: [{"id": "g1", "history": [{"speaker": "student" | "supporter", "text": "..."}], "message": "..."}]
#   -> evaluation/runs/try_<label>.json
# GPU gate: wait while > 64 C before every call, stop at >= 85 C.
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from config import CLASSIFY_HISTORY, HISTORY_LIMIT
from escalation import classify_message
from generate import draft_reply, format_history


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85:
            sys.exit(f"STOP: GPU {t} C")
        time.sleep(10)


cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = ROOT / f"evaluation/runs/try_{sys.argv[2]}.json"
rows = []
for c in cases:
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in c.get("history", [])]
    recent = history[-CLASSIFY_HISTORY:]
    gate()
    labels = classify_message(c["message"], format_history(recent, show_moves=True) if recent else "(none)",
                              number=sum(m["direction"] == "incoming" for m in history) + 1)
    gate()
    d = draft_reply(c["message"], history[-HISTORY_LIMIT:], flagged=labels["escalate"],
                    content_flag=labels["content_flag"], topic=labels["topic"], need=labels["need"],
                    strategy=labels.get("strategy"), language=labels.get("language", "english"))
    rows.append({"id": c["id"], "message": c["message"], "labels": labels, "move": d["move"], "reply": d["reply"]})
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"--- {c['id']} [{d['move']}] topic={labels['topic']} flag={labels['escalate']}\n"
          f"STUDENT: {c['message']}\nBOT:     {d['reply']}\n", flush=True)
