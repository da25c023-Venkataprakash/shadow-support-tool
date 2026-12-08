"""CBT techniques: is the right one found, and does the reply use it?

1. Retrieval (default): the classifier writes the "need" for each case in test_set/cbt_cases.json, then
   the CBT index is searched with need + message, as in generate.py. Shows the closest 3 with distances,
   so the threshold (config.CBT_THRESHOLD) can be set from them, and whether the right one is among the
   3 closest (the writer gets those 3).
2. Writer (--write CA1,BA2,...): the same messages as a "suggest" reply, once with the CBT techniques and
   once without (the plain IDEA), to read side by side - which technique was used is read by hand.

    python evaluation/cbt_test.py <label>
    python evaluation/cbt_test.py <label> --write CA1,AN2,BA2,TS2,WT1,PS1,SF2,MR2

Results are written after every message (evaluation/runs/cbt_<label>.json) - the laptop has switched off
mid-run before.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import generate
from escalation import classify_message
from knowledge import search
from config import CBT_CHROMA_DIR, CBT_THRESHOLD

parser = argparse.ArgumentParser()
parser.add_argument("label")
parser.add_argument("--write", default="", help="case ids to draft replies for (with and without CBT)")
# v2 (2026-12-06): test_set/cbt_cases_v2.json has dev and held-out cases for 18 techniques; --index searches another
# folder (a test index built by scratchpad, so the running bot's index is never rebuilt under it)
parser.add_argument("--cases", default="cbt_cases.json")
parser.add_argument("--split", default="all", help="dev, heldout or all (v2 file only)")
parser.add_argument("--index", default=CBT_CHROMA_DIR)
args = parser.parse_args()
out_path = ROOT / "evaluation" / "runs" / f"cbt_{args.label}.json"
out = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {"retrieval": [], "write": []}


def save():
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def closest(query, k=3):
    """[(technique id, distance)] closest first, one per technique, no threshold."""
    from knowledge import _indexes  # opened by search()
    search(args.index, query, 1, 2.0)
    found = {}
    for doc, d in _indexes[args.index].similarity_search_with_score(query, k=30):
        found.setdefault(doc.metadata["id"], round(d, 3))
    return list(found.items())[:k]


cases = json.loads((ROOT / "evaluation" / "test_set" / args.cases).read_text(encoding="utf-8"))
cases = [c for c in (cases["cases"] if isinstance(cases, dict) else cases) if args.split in ("all", c.get("split"))]
done = {r["id"]: r for r in out["retrieval"]}

# 1. retrieval (the classifier's need is kept, so a rerun after a crash only does the missing cases)
for c in cases:
    if c["id"] in done:
        continue
    history = "\n".join(f"{who}: {text}" for who, text in c["history"]) or "(none)"
    r = classify_message(c["message"], history, number=sum(w == "Student" for w, _ in c["history"]) + 1)
    query = f"{r['need']} {c['message']}" if r["need"] != "none" else c["message"]
    top = closest(query)
    chosen = top[0][0] if top and top[0][1] <= CBT_THRESHOLD else None
    row = {"id": c["id"], "expected": c["expected"], "need": r["need"], "strategy": r["strategy"],
           "escalate": r["escalate"], "top3": top, "chosen": chosen, "ok": chosen == c["expected"]}
    out["retrieval"].append(row)
    done[c["id"]] = row
    save()
    print(f"{c['id']:4s} expected {str(c['expected']):24s} top {top[0][0]:24s} {top[0][1]:.3f} "
          f"{'ok' if row['ok'] else 'WRONG'} | need: {r['need']}", flush=True)
ids = {c["id"] for c in cases}
rows = [r for r in out["retrieval"] if r["id"] in ids]
print(f"\nright technique first: {sum(r['top3'][0][0] == r['expected'] for r in rows if r['expected'])} of "
      f"{sum(1 for r in rows if r['expected'])}; with threshold {CBT_THRESHOLD}: {sum(r['ok'] for r in rows)} of "
      f"{len(rows)} (incl. 'none' cases)\n")


def as_history(c):
    """The case's history in the writer's format."""
    return [{"direction": "incoming" if who == "Student" else "outgoing", "content": text, "move": None}
            for who, text in c["history"]]


print(f"right one among the 3 closest: {sum(r['expected'] in [t for t, _ in r['top3']] for r in rows if r['expected'])}"
      f" of {sum(1 for r in rows if r['expected'])}\n")

# 2. writer, with and without the technique
real_find_cbt = generate.find_cbt
for cid in [x for x in args.write.split(",") if x]:
    c = next(x for x in cases if x["id"] == cid)
    hist = as_history(c)
    need = done[cid]["need"]
    row = {"id": cid, "message": c["message"], "need": need}
    for name, finder in (("with_cbt", real_find_cbt), ("without", lambda *a, **k: [])):
        generate.find_cbt = finder
        d = generate.draft_reply(c["message"], hist, need=need, strategy="suggest", language=c["language"])
        row[name] = {"technique": d["technique"], "reply": d["reply"]}
        print(f"{cid} {name:8s} [{d['technique']}] {d['reply']}", flush=True)
    generate.find_cbt = real_find_cbt
    out["write"] = [w for w in out["write"] if w["id"] != cid] + [row]
    save()
