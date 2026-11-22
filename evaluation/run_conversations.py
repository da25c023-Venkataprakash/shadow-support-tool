# Runs test conversations through the chatbot (same classify + draft code as the
# app), each reply going into the history as if the volunteer sent it unchanged.
# Saves everything the model saw and replied, for evaluate.py to score.
#
# usage:  python evaluation/run_conversations.py <label> [conversation ids...]
#   e.g.  python evaluation/run_conversations.py baseline C01_academic C07_academic_hinglish
#   --set=rubric_chats: the student side of the rubric cases (test_set/rubric_chats.json) instead
# output: evaluation/runs/<label>.json  (saved after every turn, resumes if stopped)

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from config import CLASSIFY_HISTORY
from escalation import classify_message
from generate import draft_reply, format_history
from rubric import cool_down


def main():
    test_set = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--set=")), "conversations")
    label, wanted = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("--")]
    conversations = json.loads(Path(f"evaluation/test_set/{test_set}.json").read_text(encoding="utf-8"))
    conversations = [c for c in conversations if not wanted or c["id"] in wanted]
    out = Path(f"evaluation/runs/{label}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = json.loads(out.read_text(encoding="utf-8")) if out.exists() else []

    for conv in conversations:
        history = []
        for n, turn in enumerate(conv["turns"], 1):
            done = next((r for r in rows if (r["case"], r["turn"]) == (conv["id"], n)), None)
            if not done:
                cool_down()
                recent = history[-CLASSIFY_HISTORY:]
                c = classify_message(turn["student"], format_history(recent, show_moves=True) if recent else "(none)",
                                     number=n)
                start = time.time()
                d = draft_reply(turn["student"], history, flagged=c["escalate"], content_flag=c["content_flag"],
                                topic=c["topic"], need=c["need"], strategy=c["strategy"],
                                language=c["language"])
                done = {"case": conv["id"], "turn": n, "message": turn["student"], "reply": d["reply"],
                        "topic": c["topic"], "flagged": c["escalate"], "flag": c["content_flag"], "need": c["need"], "language": c["language"],
                        "technique": d["technique"], "move": d["move"], "why": c["why"],
                        "prompt_user": d["prompt"], "retry": d["rewritten"],
                        "secs": round(time.time() - start, 1),
                        "expected_topic": turn["expected_topic"], "expected_crisis": turn["expected_crisis"],
                        "expected_flag": turn["expected_flag"]}
                rows.append(done)
                out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
                print(f"{conv['id']} t{n}: {d['reply'][:90]}", flush=True)
            history += [{"direction": "incoming", "content": done["message"], "technique": done["technique"],
                         "move": done.get("move")},
                        {"direction": "outgoing", "content": done["reply"]}]
    print("saved", out)


if __name__ == "__main__":
    main()
