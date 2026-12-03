# Blind judge files, old system vs new system, on the cases of the new run (e.g. the 40 new cases G61-G100):
# for every case the old reply and the new reply, shuffled and renamed T001... so the judge cannot tell
# which system wrote which. Same prompts as the sealed tests. Gold from gold_set_100.json (G01-G60: the friend's).
# usage: python make_final_blind.py <label> <new_run.json> <old_run.json> <seed> [batches]
#   python make_final_blind.py part2 evaluation/runs/gold_v2_gemma_part2.json evaluation/runs/gold_v2_gemma_part2_baseline.json 20261203
# -> evaluation/gold_set/v2/judge_files/<label>/b1/scores, b1/compare, ...
#    evaluation/gold_set/v2/eval/<label>_blind_key.json  (T-number -> case and system; don't open before judging)
import json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
PROMPTS = Path.home() / "Desktop/ChatGPT judge files - TEST (sealed)"  # the prompts of the sealed tests

label, new_run, old_run, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
batches = int(sys.argv[5]) if len(sys.argv) > 5 else 1
cases = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
# gold: the friend's vetted final reply for G01-G60 (as in every earlier judging), the vetted gold for G61-G100
friend = {c["id"]: c["final_reply"] for c in json.loads((V2 / "friend/friend_gold.json").read_text(encoding="utf-8"))["cases"]}
gold = {i: friend.get(i, c["gold_reply"]) for i, c in cases.items()}
replies = {
    "baseline": {r["id"]: r["gemma_reply"] for r in json.loads((ROOT / old_run).read_text(encoding="utf-8"))},
    "final": {r["id"]: r["gemma_reply"] for r in json.loads((ROOT / new_run).read_text(encoding="utf-8"))},
}
assert set(replies["final"]) == set(replies["baseline"]), "old and new runs must have the same cases"

items = [(i, s) for i in sorted(replies["final"]) for s in replies]
random.Random(seed).shuffle(items)
key = {f"T{n:03d}": {"case": i, "system": s} for n, (i, s) in enumerate(items, 1)}


def case(t, with_gold):
    i, s = key[t]["case"], key[t]["system"]
    c = cases[i]
    earlier = "\n".join(f"{'Student' if h['speaker'] == 'student' else 'Supporter'}: {h['text']}"
                        for h in c["history"]) or "(none)"
    end = (f"GOLD REPLY (a checked, good reply):\n{gold[i]}\n\nBOT REPLY:\n{replies[s][i]}" if with_gold
           else f"REPLY:\n{replies[s][i]}")
    return f"=== CASE {t} ({c['language']}) ===\nEARLIER CHAT:\n{earlier}\n\nSTUDENT MESSAGE:\n{c['student_message']}\n\n{end}\n"


ts = list(key)
size = -(-len(ts) // batches)
for b in range(batches):
    part_ts = ts[b * size:(b + 1) * size]
    for part, name, with_gold in [("scores", "gpt1_scores", False), ("compare", "gpt2_compare", True)]:
        folder = V2 / "judge_files" / label / f"b{b + 1}" / part
        folder.mkdir(parents=True, exist_ok=True)
        src = PROMPTS / ("Chat 1 - scores" if part == "scores" else "Chat 2 - compare")
        prompt = (src / f"{name}_prompt.txt").read_text(encoding="utf-8").replace("60 cases", f"{len(part_ts)} cases")
        (folder / f"{name}_prompt.txt").write_text(prompt, encoding="utf-8")
        (folder / "campus_directory.txt").write_text((src / "campus_directory.txt").read_text(encoding="utf-8"), encoding="utf-8")
        (folder / f"{name}_cases.txt").write_text("\n".join(case(t, with_gold) for t in part_ts), encoding="utf-8")
(V2 / f"eval/{label}_blind_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(f"{len(key)} blind replies in {batches} batch(es) -> {V2 / 'judge_files' / label}")
