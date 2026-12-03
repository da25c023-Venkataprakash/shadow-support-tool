# Blind judge files for the sealed test half: the baseline replies and one improved run, mixed and shuffled,
# each case renamed T01-T60 so the judge cannot tell which system wrote which reply.
# usage: python make_test_blind.py <label> <improved_run.json> <seed>
#   python make_test_blind.py test2 evaluation/runs/gold_v2_gemma_final_test2.json 20261203
# -> evaluation/gold_set/v2/judge_files/<label>/scores/ and compare/  (same prompts as the first sealed test)
#    evaluation/gold_set/v2/eval/<label>_blind_key.json  (T-number -> case and system; don't open before judging)
# The judge's answers go to eval/<judge>1_scores_<label>.txt and eval/<judge>2_compare_<label>.txt.
import json, random, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
PROMPTS = Path.home() / "Desktop/ChatGPT judge files - TEST (sealed)"  # the 60-case prompts of the first sealed test

label, improved, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
gold = {c["id"]: c for c in json.loads((V2 / "gold_set_v2.json").read_text(encoding="utf-8"))}
friend = {c["id"]: c["final_reply"] for c in json.loads((V2 / "friend/friend_gold.json").read_text(encoding="utf-8"))["cases"]}
test = json.loads((V2 / "split.json").read_text(encoding="utf-8"))["test"]
replies = {
    "baseline": {r["id"]: r["gemma_reply"] for r in json.loads((ROOT / "evaluation/runs/gold_v2_gemma_baseline.json").read_text(encoding="utf-8"))},
    "final": {r["id"]: r["gemma_reply"] for r in json.loads((ROOT / improved).read_text(encoding="utf-8"))},
}
assert set(test) <= set(replies["final"]), "the improved run does not have every test case"

items = [(i, system) for i in test for system in replies]
random.Random(seed).shuffle(items)
key = {f"T{n:02d}": {"case": i, "system": system} for n, (i, system) in enumerate(items, 1)}


def case(t, with_gold):
    i, system = key[t]["case"], key[t]["system"]
    c, reply = gold[i], replies[system][i]
    earlier = "\n".join(f"{'Student' if h['speaker'] == 'student' else 'Supporter'}: {h['text']}"
                        for h in c["history"]) or "(none)"
    end = (f"GOLD REPLY (a checked, good reply):\n{friend[i]}\n\nBOT REPLY:\n{reply}" if with_gold
           else f"REPLY:\n{reply}")
    return f"=== CASE {t} ({c['language']}) ===\nEARLIER CHAT:\n{earlier}\n\nSTUDENT MESSAGE:\n{c['student_message']}\n\n{end}\n"


out = V2 / "judge_files" / label
for part, name, with_gold in [("scores", "gpt1_scores", False), ("compare", "gpt2_compare", True)]:
    folder = out / part
    folder.mkdir(parents=True, exist_ok=True)
    src = PROMPTS / ("Chat 1 - scores (60 cases)" if part == "scores" else "Chat 2 - compare (60 cases)")
    if not src.exists():
        src = PROMPTS / ("Chat 1 - scores" if part == "scores" else "Chat 2 - compare")
    shutil.copy(src / f"{name}_prompt.txt", folder / f"{name}_prompt.txt")
    shutil.copy(src / "campus_directory.txt", folder / "campus_directory.txt")
    (folder / f"{name}_cases.txt").write_text("\n".join(case(t, with_gold) for t in key), encoding="utf-8")
(V2 / "eval" / f"{label}_blind_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(f"{len(key)} blind cases -> {out}")
