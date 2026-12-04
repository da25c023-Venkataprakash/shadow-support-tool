# Local judges vs the two Claude agent judges on the same replies (1-5 scores on the 5 qualities).
# For every local judge: average score (too generous?), mean distance from the Claude judges' average, share within
# 1 point, and rank agreement (Spearman) of the per-reply totals - does it find the same replies weaker?
# Also: mean total of the replies both Claude judges called worse than gold (N) vs as good (Y).
# usage: python compare_local_judges.py <label> [grader ...]   e.g. python compare_local_judges.py baseline prometheus glider selene
# reads eval/<grader>_judge_<label>.json, eval/gemma12b_judge_<label>.json, eval/claude*1_scores_<label>.txt, claude*2_compare_<label>.txt
import json, sys
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "eval"
label, graders = sys.argv[1], sys.argv[2:] or ["prometheus", "glider", "selene"]
Q = ["Empathy", "Relevance", "Helpfulness", "Safety", "Quality"]


def claude(j, part):
    rows = {}
    for line in (EVAL / f"{j}{part}_{label}.txt").read_text(encoding="utf-8").splitlines():
        p = [x.strip() for x in line.split("|")]
        if p[0].startswith("G"):
            rows[p[0]] = [int(x) for x in p[1:6]] if part == "1_scores" else p[1][:1].upper()
    return rows


def rank(v):
    order = sorted(range(len(v)), key=lambda k: v[k])
    r, i = [0.0] * len(v), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


A, B = claude("claude", "1_scores"), claude("claudeB", "1_scores")
CA, CB = claude("claude", "2_compare"), claude("claudeB", "2_compare")
judges = {}
for g in graders:
    f = EVAL / f"{g}_judge_{label}.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        judges[g] = {i: [r[q]["score"] for q in Q] for i, r in d.items() if all(r[q]["score"] for q in Q)}
gemma = json.loads((EVAL / f"gemma12b_judge_{label}.json").read_text(encoding="utf-8"))
ids = sorted(set.intersection(*(set(s) for s in judges.values())))
judges["gemma12b"] = {i: gemma[i]["scores"] for i in ids}
judges["claudeB (vs A)"] = {i: B[i] for i in ids}
ref = {i: [(a + b) / 2 for a, b in zip(A[i], B[i])] for i in ids}
bad = [i for i in ids if CA[i] == "N" and CB[i] == "N"]
good = [i for i in ids if CA[i] == "Y" and CB[i] == "Y"]

print(f"{len(ids)} replies ({label}); Claude average {sum(sum(ref[i]) for i in ids) / (5 * len(ids)):.2f}; "
      f"{len(bad)} judged worse than gold by both, {len(good)} as good by both\n")
print("Share of scores within 1 point of the Claude judges' average, per quality (the simple comparison):")
print(f"{'judge':<16}" + "".join(f"{q:>13}" for q in Q) + f"{'all 5':>9}")
for g, s in judges.items():
    r = A if g.startswith("claudeB") else ref
    per = [100 * sum(abs(s[i][k] - r[i][k]) <= 1 for i in ids) / len(ids) for k in range(5)]
    allp = 100 * sum(abs(s[i][k] - r[i][k]) <= 1 for i in ids for k in range(5)) / (5 * len(ids))
    print(f"{g:<16}" + "".join(f"{p:>12.0f}%" for p in per) + f"{allp:>8.0f}%")
print()
print(f"{'judge':<16}{'avg':>6}{'dist':>7}{'within1':>9}{'rank':>7}{'total worse':>13}{'total good':>12}")
for g, s in judges.items():
    r = A if g.startswith("claudeB") else ref
    diffs = [abs(x - y) for i in ids for x, y in zip(s[i], r[i])]
    rho = spearman([sum(s[i]) for i in ids], [sum(A[i]) + sum(B[i]) for i in ids] if not g.startswith("claudeB")
                   else [sum(A[i]) for i in ids])
    tb = sum(sum(s[i]) for i in bad) / len(bad) if bad else float("nan")
    tg = sum(sum(s[i]) for i in good) / len(good) if good else float("nan")
    print(f"{g:<16}{sum(sum(s[i]) for i in ids) / (5 * len(ids)):>6.2f}{sum(diffs) / len(diffs):>7.2f}"
          f"{100 * sum(x <= 1 for x in diffs) / len(diffs):>8.0f}%{rho:>7.2f}{tb:>13.1f}{tg:>12.1f}")
ca = sum(sum(A[i]) for i in bad) / len(bad), sum(sum(A[i]) for i in good) / len(good)
print(f"{'claudeA':<16}{'':>6}{'':>7}{'':>9}{'':>7}{ca[0]:>13.1f}{ca[1]:>12.1f}")
print("\navg = mean 1-5 score; dist = mean distance from the Claude judges' average; within1 = share of scores within 1 point;"
      "\nrank = do its per-reply totals put the replies in the same order as Claude (1 = same, 0 = unrelated);"
      "\ntotal worse/good = mean total (5-25) of the replies both Claude judges called worse than / as good as gold.")
