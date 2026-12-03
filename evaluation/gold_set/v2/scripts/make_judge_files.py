# Builds the two judge folders (scores without gold, compare with gold) for any run of the gold set v2,
# in exactly the format the ChatGPT judge and the Claude agent judges were given.
# usage: python make_judge_files.py <label> <run.json> [<run2.json> ...]
#   Later run files replace earlier ones case by case, e.g. a full dev run plus a re-draft of 4 cases:
#   python make_judge_files.py after3 evaluation/runs/gold_v2_gemma_after2.json evaluation/runs/gold_v2_fix13_inform_followup.json
# -> evaluation/gold_set/v2/judge_files/<label>/scores/ and compare/  (prompt, cases, campus_directory.txt)
# The judge's answers then go to eval/<judge>1_scores_<label>.txt and eval/<judge>2_compare_<label>.txt.
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
PROMPTS = Path.home() / "Desktop/ChatGPT judge files - AFTER2 (dev)"  # the 30-case dev prompts used so far

label, runs = sys.argv[1], sys.argv[2:]
gold = {c["id"]: c for c in json.loads((V2 / "gold_set_v2.json").read_text(encoding="utf-8"))}
friend = {c["id"]: c["final_reply"] for c in json.loads((V2 / "friend/friend_gold.json").read_text(encoding="utf-8"))["cases"]}
test = set(json.loads((V2 / "split.json").read_text(encoding="utf-8"))["test"])
bot = {}
for run in runs:
    bot.update({r["id"]: r["gemma_reply"] for r in json.loads((ROOT / run).read_text(encoding="utf-8"))})
assert not test & set(bot), "test-half case in the run - the sealed test is not judged with this script"
ids = sorted(bot)


def case(i, with_gold):
    c = gold[i]
    earlier = "\n".join(f"{'Student' if t['speaker'] == 'student' else 'Supporter'}: {t['text']}"
                        for t in c["history"]) or "(none)"
    end = (f"GOLD REPLY (a checked, good reply):\n{friend[i]}\n\nBOT REPLY:\n{bot[i]}" if with_gold
           else f"REPLY:\n{bot[i]}")
    return f"=== CASE {i} ({c['language']}) ===\nEARLIER CHAT:\n{earlier}\n\nSTUDENT MESSAGE:\n{c['student_message']}\n\n{end}\n"


out = V2 / "judge_files" / label
for part, name, with_gold in [("scores", "gpt1_scores", False), ("compare", "gpt2_compare", True)]:
    folder = out / part
    folder.mkdir(parents=True, exist_ok=True)
    src = PROMPTS / ("Chat 1 - scores" if part == "scores" else "Chat 2 - compare")
    prompt = (src / f"{name}_prompt.txt").read_text(encoding="utf-8").replace("30 cases", f"{len(ids)} cases")
    (folder / f"{name}_prompt.txt").write_text(prompt, encoding="utf-8")
    (folder / f"{name}_cases.txt").write_text("\n".join(case(i, with_gold) for i in ids), encoding="utf-8")
    shutil.copy(src / "campus_directory.txt", folder / "campus_directory.txt")
print(f"{len(ids)} cases -> {out}")
