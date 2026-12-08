# Closeness to the gold reply, old vs new system, on the 40 unseen cases (G61-G100, part2), and whether closeness
# agrees with the two blind judges. Reference-based metrics are known to fit open-ended support replies badly
# (many good replies exist; literature review: research_notes/Mental health chatbot evaluation methods), so this is
# a secondary check, not a quality score.
# Two closeness measures, each reply vs the gold reply:
# - meaning: cosine similarity of mxbai-embed-large embeddings (the knowledge search's model, on CPU). It is mainly an
#   English model, so Hindi and Hinglish numbers are less reliable - shown per language.
# - words: ROUGE-L F1 (longest common word sequence), lower-cased, punctuation removed.
# usage: python evaluation/gold_set/v2/scripts/closeness.py      (no GPU; ~1 min)
import json, re, sys
from math import comb, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation" / "gold_set" / "v2"
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from langchain_ollama import OllamaEmbeddings
from config import EMBED_MODEL

gold = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
runs = {s: {r["id"]: r["gemma_reply"] for r in json.loads((ROOT / "evaluation" / "runs" / f).read_text(encoding="utf-8"))}
        for s, f in (("baseline", "gold_v2_gemma_part2_baseline.json"), ("final", "gold_v2_gemma_part2.json"))}
cases = sorted(runs["final"])
key = json.loads((V2 / "eval" / "part2_blind_key.json").read_text(encoding="utf-8"))


def judge(path, value):  # {(case, system): value} from a blind judge file
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        p = [x.strip() for x in line.split("|")]
        if p[0] in key:
            out[(key[p[0]]["case"], key[p[0]]["system"])] = value(p[1:])
    return out


score = {}  # average of the 5 qualities, both judges
for j in ("claude", "claudeB"):
    for k, v in judge(V2 / "eval" / f"{j}1_scores_part2.txt", lambda p: sum(int(x) for x in p[:5]) / 5).items():
        score[k] = score.get(k, 0) + v / 2
good = {}  # "as good as gold" by both judges
for j in ("claude", "claudeB"):
    for k, v in judge(V2 / "eval" / f"{j}2_compare_part2.txt", lambda p: p[0].upper().startswith("Y")).items():
        good[k] = good.get(k, True) and v


def words(t):
    return re.sub(r"[^\w\s]", " ", t.lower()).split()


def rouge_l(a, b):
    a, b = words(a), words(b)
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for i, y in enumerate(b):
            cur.append(prev[i] + 1 if x == y else max(prev[i + 1], cur[i]))
        prev = cur
    lcs = prev[-1]
    return 0.0 if not lcs else 2 * lcs / (len(a) + len(b))


emb = OllamaEmbeddings(model=EMBED_MODEL, num_gpu=0)
texts = [gold[c]["gold_reply"] for c in cases] + [runs[s][c] for s in ("baseline", "final") for c in cases]
vecs = emb.embed_documents(texts)
gv = dict(zip(cases, vecs[:len(cases)]))
sv = {("baseline", c): v for c, v in zip(cases, vecs[len(cases):2 * len(cases)])}
sv.update({("final", c): v for c, v in zip(cases, vecs[2 * len(cases):])})


def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / (sqrt(sum(x * x for x in a)) * sqrt(sum(y * y for y in b)))


rows = [{"case": c, "system": s, "lang": gold[c]["language"], "meaning": cos(sv[(s, c)], gv[c]),
         "words": rouge_l(runs[s][c], gold[c]["gold_reply"]), "score": score[(c, s)], "good": good[(c, s)]}
        for c in cases for s in ("baseline", "final")]


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))


def auc(pos, neg):  # chance that a reply both judges call "as good as gold" is closer than one they don't
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def sign_test(w, l):
    n = w + l
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(w, l) + 1)) / 2 ** n) if n else 1.0


print(f"Closeness to the gold reply, {len(cases)} unseen cases (part2), old vs new system\n")
for m, name in (("meaning", "meaning (embedding cosine)"), ("words", "words (ROUGE-L F1)")):
    get = {(r["case"], r["system"]): r[m] for r in rows}
    old = sum(get[(c, "baseline")] for c in cases) / len(cases)
    new = sum(get[(c, "final")] for c in cases) / len(cases)
    w = sum(get[(c, "final")] > get[(c, "baseline")] for c in cases)
    l = sum(get[(c, "final")] < get[(c, "baseline")] for c in cases)
    print(f"== {name}")
    print(f"   mean: old {old:.3f}  new {new:.3f}  ({new - old:+.3f});  new closer in {w}, old closer in {l} "
          f"(sign test p = {sign_test(w, l):.3f})")
    for lang in ("english", "hindi", "hinglish"):
        cs = [c for c in cases if gold[c]["language"] == lang]
        if cs:
            print(f"   {lang:<9} ({len(cs):>2}): old {sum(get[(c, 'baseline')] for c in cs) / len(cs):.3f}  "
                  f"new {sum(get[(c, 'final')] for c in cs) / len(cs):.3f}")
    x, y = [r[m] for r in rows], [r["score"] for r in rows]
    print(f"   agreement with the judges (80 replies): Spearman vs average 1-5 score {spearman(x, y):+.2f}; "
          f"AUC for 'as good as gold' (both judges) {auc([r[m] for r in rows if r['good']], [r[m] for r in rows if not r['good']]):.2f}"
          f"  (0.5 = no better than chance)\n")
out = V2 / "eval" / "closeness_part2.json"
out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
print(f"per-reply numbers: {out.relative_to(ROOT)}")
