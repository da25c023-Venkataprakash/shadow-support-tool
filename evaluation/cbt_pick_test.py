# Gemma picks the CBT technique from the 5 closest (new 18-technique test index), or "none".
# Uses the classifier needs saved in evaluation/runs/cbt_v2_compare.json. GPU gate 64 C, stop 85 C.
import json, subprocess, sys, time
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
from langchain_ollama import ChatOllama
from config import CLASSIFY_MODEL, NUM_CTX, KEEP_ALIVE
from knowledge import search, _indexes, CBT
F = "data/chroma_cbt_test"
OUT = Path("evaluation/runs/cbt_v2_pick.json")
PICK = """A student wrote this to a peer-support chat (English, Hindi or Hinglish). Which ONE of these CBT techniques fits the way they are thinking or what they are doing? Choose by the pattern in their own words, not by the topic. If none fits - for example grief, good news, a question about a service, or someone harming them - answer "none".

Student's message: {message}
What they need: {need}

Techniques:
{options}

Respond with valid JSON only: {{"technique": "<id>"}} or {{"technique": "none"}}"""
def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 64:
        if t >= 85: sys.exit(f"STOP {t}")
        time.sleep(10)
def top(q, k=5):
    search(F, q, 1, 2.0); f = {}
    for d, s in _indexes[F].similarity_search_with_score(q, k=60): f.setdefault(d.metadata["id"], s)
    return list(f)[:k]
llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                 keep_alive=KEEP_ALIVE, num_predict=30)
saved = json.load(open("evaluation/runs/cbt_v2_compare.json", encoding="utf-8"))
cases = {c["id"]: c for c in json.load(open("evaluation/test_set/cbt_cases_v2.json", encoding="utf-8"))["cases"]}
rows = []
for x in saved:
    c = cases[x["id"]]
    q = f"{x['need']} {c['message']}" if x["need"] != "none" else c["message"]
    cand = top(q)
    gate()
    options = "\n".join(f"- {t}: {CBT[t]['When to use']}" for t in cand)
    try:
        ans = json.loads(llm.invoke(PICK.format(message=c["message"], need=x["need"], options=options)).content).get("technique")
    except Exception as e:
        ans = f"error {e}"
    pick = ans if ans in cand else None
    rows.append({"id": x["id"], "split": x["split"], "language": x["language"], "expected": x["expected"],
                 "candidates": cand, "pick": pick, "raw": ans})
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(("OK " if pick == x["expected"] else "BAD"), x["id"], x["expected"], "->", pick, flush=True)
for split in ("dev", "heldout"):
    p = [r for r in rows if r["split"] == split]
    e = [r for r in p if r["expected"]]
    h = [r for r in e if r["language"] != "english"]
    print(f"{split} gemma pick: right {sum(r['pick'] == r['expected'] for r in e)}/{len(e)}, "
          f"Hindi/Hinglish {sum(r['pick'] == r['expected'] for r in h)}/{len(h)}, "
          f"'none' when none fits {sum(r['pick'] is None for r in p if not r['expected'])}/{len(p) - len(e)}, "
          f"none given when one fits {sum(r['pick'] is None for r in e)}")
