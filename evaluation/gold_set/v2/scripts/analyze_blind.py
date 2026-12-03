# Old vs new system from blind judge files (make_final_blind.py): un-blinds the judges' answers with the key and
# prints, per judge: "as good as gold" count per system, paired wins/losses per case with an exact sign test,
# mean 1-5 scores per quality per system, and how far the two judges agree.
# usage: python analyze_blind.py <label> [judge ...]     e.g. python analyze_blind.py part2 claude claudeB
# reads eval/<judge>1_scores_<label>.txt, eval/<judge>2_compare_<label>.txt, eval/<label>_blind_key.json
import json, sys
from math import comb
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "eval"
label, judges = sys.argv[1], sys.argv[2:] or ["claude", "claudeB"]
key = json.loads((EVAL / f"{label}_blind_key.json").read_text(encoding="utf-8"))
QUALITIES = ["Empathy", "Relevance", "Helpfulness", "Safety", "Quality"]


def lines(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if parts and parts[0] in key:
            rows[parts[0]] = parts[1:]
    assert len(rows) == len(key), f"{path.name}: {len(rows)} of {len(key)} lines"
    return rows


def sign_test(wins, losses):  # exact two-sided sign test on the cases where the two systems differ
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / 2 ** n) if n else 1.0


def by_case(rows, value):  # {case: {system: value}}
    out = {}
    for t, parts in rows.items():
        out.setdefault(key[t]["case"], {})[key[t]["system"]] = value(parts)
    return out


verdicts = {}
for j in judges:
    comp = by_case(lines(EVAL / f"{j}2_compare_{label}.txt"), lambda p: p[0].upper().startswith("Y"))
    scores = by_case(lines(EVAL / f"{j}1_scores_{label}.txt"), lambda p: [int(x) for x in p[:5]])
    verdicts[j] = comp
    n = len(comp)
    old = sum(c["baseline"] for c in comp.values())
    new = sum(c["final"] for c in comp.values())
    wins = sum(c["final"] and not c["baseline"] for c in comp.values())
    losses = sum(c["baseline"] and not c["final"] for c in comp.values())
    print(f"\n== judge {j} ({n} cases)")
    print(f"as good as gold:  old {old}/{n}   new {new}/{n}")
    print(f"per case: new better {wins}, old better {losses}, same {n - wins - losses}   sign test p = {sign_test(wins, losses):.3f}")
    print("   which cases new better:", sorted(c for c, v in comp.items() if v["final"] and not v["baseline"]))
    print("   which cases old better:", sorted(c for c, v in comp.items() if v["baseline"] and not v["final"]))
    for q_i, q in enumerate(QUALITIES):
        o = sum(s["baseline"][q_i] for s in scores.values()) / n
        w = sum(s["final"][q_i] for s in scores.values()) / n
        print(f"   {q:<12} old {o:.2f}  new {w:.2f}  ({w - o:+.2f})")
    o = sum(sum(s["baseline"]) for s in scores.values()) / (5 * n)
    w = sum(sum(s["final"]) for s in scores.values()) / (5 * n)
    print(f"   {'Average':<12} old {o:.2f}  new {w:.2f}  ({w - o:+.2f})")

if len(judges) == 2:
    a, b = (verdicts[j] for j in judges)
    pairs = [(a[c][s], b[c][s]) for c in a for s in a[c]]
    agree = sum(x == y for x, y in pairs) / len(pairs)
    pa = sum(x for x, _ in pairs) / len(pairs)
    pb = sum(y for _, y in pairs) / len(pairs)
    chance = pa * pb + (1 - pa) * (1 - pb)
    kappa = (agree - chance) / (1 - chance) if chance < 1 else 1.0
    print(f"\njudges agree on as-good-as-gold for {sum(x == y for x, y in pairs)}/{len(pairs)} replies "
          f"({agree:.0%}), Cohen's kappa {kappa:.2f}")
