# Blind pairwise file for the cards on vs off check (cards_ablation.py): for each case the two replies in random
# order as A and B, so the judge can't tell which one had the card. The key is written to eval/ (don't show it to
# the judge). Then: python cards_blind.py score <judge answers file>
# usage: python cards_blind.py make  -> judge_files/cards/pairs.txt + eval/cards_key.json
#        python cards_blind.py score judge_files/cards/answers.txt
import json, random, sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
PAIRS, KEY = V2 / "judge_files/cards/pairs.txt", V2 / "eval/cards_key.json"

if sys.argv[1] == "make":
    on = {r["id"]: r for r in json.loads((ROOT / "evaluation/runs/cards_on_a.json").read_text(encoding="utf-8"))}
    off = {r["id"]: r for r in json.loads((ROOT / "evaluation/runs/cards_off.json").read_text(encoding="utf-8"))}
    cases = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
    rng, key, out = random.Random(20261204), {}, []
    for i in sorted(set(on) & set(off)):
        a_is_on = rng.random() < 0.5
        key[i] = "A" if a_is_on else "B"  # which letter had the card
        a, b = (on[i], off[i]) if a_is_on else (off[i], on[i])
        c = cases[i]
        earlier = "\n".join(f"{'Student' if h['speaker'] == 'student' else 'Supporter'}: {h['text']}"
                            for h in c["history"]) or "(none)"
        out.append(f"=== CASE {i} ({c['language']}) ===\nEARLIER CHAT:\n{earlier}\n\nSTUDENT MESSAGE:\n"
                   f"{c['student_message']}\n\nREPLY A:\n{a['gemma_reply']}\n\nREPLY B:\n{b['gemma_reply']}\n")
    PAIRS.parent.mkdir(parents=True, exist_ok=True)
    PAIRS.write_text("\n".join(out), encoding="utf-8")
    KEY.write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(key)} pairs -> {PAIRS.relative_to(ROOT)}")
else:  # answers: one line per case "G61 | A | reason" (A, B or SAME)
    key = json.loads(KEY.read_text(encoding="utf-8"))
    res = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        p = [x.strip() for x in line.split("|")]
        if len(p) >= 2 and p[0] in key:
            v = p[1].upper()
            res[p[0]] = "same" if v.startswith("S") else ("cards" if v == key[p[0]] else "no cards")
    wins, losses = sum(v == "cards" for v in res.values()), sum(v == "no cards" for v in res.values())
    n = wins + losses
    p = min(1.0, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / 2 ** n) if n else 1.0
    print(f"{len(res)} cases: with cards better {wins}, without cards better {losses}, about the same "
          f"{len(res) - n}   (sign test p = {p:.2f})")
    for i, v in sorted(res.items()):
        print(f"  {i}: {v}")
