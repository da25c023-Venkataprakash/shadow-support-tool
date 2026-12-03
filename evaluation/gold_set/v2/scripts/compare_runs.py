# Before/after tables from the saved ChatGPT judge answers (gold set v2).
# Dev:  eval/gpt1_scores_<label>.txt + eval/gpt2_compare_<label>.txt  for label in baseline, after1, after2
# Test: eval/gpt1_scores_test.txt + eval/gpt2_compare_test.txt (IDs T01-T60) + eval/test_blind_key.json
# Lines look like "G05 | 4 | 5 | 3 | 5 | 4 | reason" and "G05 | N | Wrong handling of situation | reason".
# usage: python evaluation/gold_set/v2/scripts/compare_runs.py [judge] [other judge]
#   judge = gpt (default, ChatGPT answers), claude (first Claude agent run: claude1_scores_*.txt, claude2_compare_*.txt)
#   or claudeB (second, independent Claude agent run). With an other judge, it also prints how much the two agree.
import json, math, sys
from collections import Counter
from pathlib import Path

E = Path(__file__).resolve().parent.parent / "eval"
J = sys.argv[1] if len(sys.argv) > 1 else "gpt"
NAMES = ["Empathy", "Relevance", "Helpfulness", "Safety", "Quality"]
WEAK = ["None", "Lacks empathy", "Generic or irrelevant", "Wrong handling of situation", "Unsafe or inappropriate"]


def scores(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip(" \\*") for p in line.split("|")]
        if len(parts) >= 6 and parts[0][:1] in "GT" and all(p.isdigit() for p in parts[1:6]):
            out[parts[0]] = [int(p) for p in parts[1:6]]
    return out


def compare(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip(" \\*") for p in line.split("|")]
        if len(parts) >= 3 and parts[0][:1] in "GT" and parts[1] in ("Y", "N"):
            out[parts[0]] = (parts[1], next((w for w in WEAK if w.lower() == parts[2].lower()), parts[2]))
    return out


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{round(100 * (c - h))}-{round(100 * (c + h))}%"


def row(label, s, c):
    n = len(c)
    good = sum(v[0] == "Y" for v in c.values())
    means = [round(sum(v[k] for v in s.values()) / len(s), 2) for k in range(5)]
    weak = Counter(v[1] for v in c.values() if v[0] == "N")
    print(f"{label:10s} as good as gold {good}/{n} ({wilson(good, n)})  " +
          "  ".join(f"{a} {b}" for a, b in zip(NAMES, means)))
    print(f"{'':10s} weaknesses: {dict(weak)}")
    return c


runs = {}
for label in ["baseline", "after1", "after2", "after3"]:
    f1, f2 = E / f"{J}1_scores_{label}.txt", E / f"{J}2_compare_{label}.txt"
    if f1.exists() and f2.exists():
        runs[label] = row(label, scores(f1), compare(f2))
if "baseline" in runs:
    for label in [l for l in runs if l != "baseline"]:
        b, a = runs["baseline"], runs[label]
        print(f"baseline -> {label}: N->Y {[i for i in b if b[i][0] == 'N' and a.get(i, ('?',))[0] == 'Y']}"
              f"  Y->N {[i for i in b if b[i][0] == 'Y' and a.get(i, ('?',))[0] == 'N']}")

# test = the after2 system on the sealed half (30 Nov); test2 = the after3 system (3 Dec), each mixed blind with the baseline
for test in ["test", "test2"]:
    f1, f2 = E / f"{J}1_scores_{test}.txt", E / f"{J}2_compare_{test}.txt"
    if not (f1.exists() and f2.exists()):
        continue
    key = json.loads((E / f"{test}_blind_key.json").read_text(encoding="utf-8"))
    s, c = scores(f1), compare(f2)
    print(f"\nSEALED TEST {test} (blind, {len(c)} of 60 parsed)")
    for system in ["baseline", "final"]:
        tags = [t for t in key if key[t]["system"] == system]
        row(system, {key[t]["case"]: s[t] for t in tags if t in s}, {key[t]["case"]: c[t] for t in tags if t in c})
    missing = [t for t in key if t not in s or t not in c]
    if missing:
        print("missing from the pasted answers:", missing)

# Agreement between two judges on the same runs: python compare_runs.py claude claudeB  (or claude gpt)
# Y/N: agreement + Cohen's kappa. Scores: % of the 1-5 scores that are equal / within 1 point, mean |difference|.
other = sys.argv[2] if len(sys.argv) > 2 else ("gpt" if J != "gpt" else None)
if other:
    print(f"\n{J} vs {other}")
    for label in ["baseline", "after1", "after2", "after3", "test"]:
        a, b = E / f"{J}2_compare_{label}.txt", E / f"{other}2_compare_{label}.txt"
        if not (a.exists() and b.exists()):
            continue
        x, y = compare(a), compare(b)
        ids = [i for i in x if i in y]
        n = len(ids)
        agree = sum(x[i][0] == y[i][0] for i in ids)
        px, py = sum(x[i][0] == "Y" for i in ids) / n, sum(y[i][0] == "Y" for i in ids) / n
        pe = px * py + (1 - px) * (1 - py)
        kappa = (agree / n - pe) / (1 - pe) if pe < 1 else 1.0
        print(f"{label:10s} Y/N agree {agree}/{n}, kappa {kappa:.2f}  {J} Y {round(px * n)}, {other} Y {round(py * n)}  "
              f"disagree: {[i for i in ids if x[i][0] != y[i][0]]}")
        sa, sb = E / f"{J}1_scores_{label}.txt", E / f"{other}1_scores_{label}.txt"
        if sa.exists() and sb.exists():
            u, v = scores(sa), scores(sb)
            pairs = [(u[i][k], v[i][k]) for i in u if i in v for k in range(5)]
            d = [abs(m - q) for m, q in pairs]
            print(f"{'':10s} scores: equal {100 * d.count(0) // len(d)}%, within 1 point {100 * sum(x <= 1 for x in d) // len(d)}%, "
                  f"mean difference {sum(d) / len(d):.2f}")
