# Embedding model comparison for RAG (7 Dec, professor's suggestion: try EmbeddingGemma).
# Same search texts as knowledge.py, same queries as the bot (classifier "need" + message, saved from earlier runs),
# one separate index per model in data/embtest/ (the bot's own indexes are never touched). Only the embedding model
# changes; no Gemma 12B calls, all on the CPU.
# Tests: 91 card messages (test_set/card_cases.json), 72 CBT cases with an expected technique (cbt_cases_v2.json,
# dev + held-out), 9 campus questions with a right service (campus_check.py).
# usage: python evaluation/embedding_compare.py mxbai-embed-large bge-m3 embeddinggemma-2
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.stdout.reconfigure(encoding="utf-8")
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from knowledge import CARDS, CBT, SERVICES

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evaluation/runs/embedding_compare_2026-12-07.json"
# EmbeddingGemma is trained with task prompts (Google's model card); the "+prompts" variant uses them
PROMPTS = {"query": "task: search result | query: ", "doc": "title: none | text: "}


def texts():
    """the same search texts as knowledge.py's build step: [(text, id)] per library"""
    phr = lambda s: [l[2:].strip() for l in s.splitlines() if l.startswith("- ")]
    return {"cards": [(t, cid) for cid, c in CARDS.items() if not cid.endswith("00")
                      for t in [f"{c['Situation']}. {c['When this applies']}"] + phr(c.get("Student phrasings", ""))],
            "cbt": [(t, tid) for tid, c in CBT.items() for t in [c["When to use"]] + phr(c["Student phrasings"])],
            "campus": [(t, sid) for sid, s in SERVICES.items()
                       for t in [f"{s['Name']}. {s['For']} For: {s.get('Who', '')}"] + phr(s.get("Student phrasings", ""))]}


def indexes(model, prompts):
    emb = OllamaEmbeddings(model=model, num_gpu=0)
    out = {}
    for lib, items in texts().items():
        folder = ROOT / "data/embtest" / f"{model.replace(':', '_')}{'_prompts' if prompts else ''}" / lib
        if not folder.exists():
            Chroma.from_documents([Document(page_content=(PROMPTS["doc"] if prompts else "") + t, metadata={"id": i})
                                   for t, i in items], emb, persist_directory=str(folder))
        out[lib] = Chroma(persist_directory=str(folder), embedding_function=emb)
    return out


def ranked(index, query, prompts, k=5):
    """ids of the closest entries, closest first, each id once"""
    ids = []
    for doc, _ in index.similarity_search_with_score((PROMPTS["query"] if prompts else "") + query, k=40):
        if doc.metadata["id"] not in ids:
            ids.append(doc.metadata["id"])
    return ids[:k]


def run(model, prompts=False):
    idx = indexes(model, prompts)
    res = {}
    # cards: right card first / in the top 3 / as the bot picks (first of the classifier's topic among the top 3)
    cases = json.loads((ROOT / "evaluation/test_set/card_cases.json").read_text(encoding="utf-8"))
    labels = json.loads((ROOT / "evaluation/runs/card_cases_classified_2026-11-15.json").read_text(encoding="utf-8"))
    first = top3 = bot = 0
    for c in cases:
        lab = labels[c["id"]]
        q = f"{lab['need']} {c['message']}" if lab["need"] != "none" else c["message"]
        r = ranked(idx["cards"], q, prompts, 3)
        pick = next((i for i in r if CARDS[i]["Topic"] == lab["topic"]), r[0])
        first += r[0] in c["expected"]; top3 += any(i in c["expected"] for i in r); bot += pick in c["expected"]
    res["cards"] = {"first": first, "top3": top3, "as_bot_picks": bot, "of": len(cases)}
    # CBT: right technique first / in the 5 Gemma picks from; Hindi and Hinglish separately
    rows = [r for r in json.loads((ROOT / "evaluation/runs/cbt_v2_compare.json").read_text(encoding="utf-8"))
            if r["expected"]]
    f = t5 = hf = 0
    msgs = {c["id"]: c["message"] for c in json.loads((ROOT / "evaluation/test_set/cbt_cases_v2.json")
                                                     .read_text(encoding="utf-8"))["cases"]}
    hing = [r for r in rows if r["language"] != "english"]
    for r in rows:
        q = f"{r['need']} {msgs[r['id']]}" if r["need"] != "none" else msgs[r["id"]]
        got = ranked(idx["cbt"], q, prompts, 5)
        f += got[0] == r["expected"]; t5 += r["expected"] in got
        hf += got[0] == r["expected"] and r["language"] != "english"
    res["cbt"] = {"first": f, "top5": t5, "of": len(rows), "hindi_hinglish_first": hf, "hindi_hinglish_of": len(hing)}
    # campus: a right service among the 3 the bot gets for a question
    sys.path.insert(0, str(ROOT / "evaluation"))
    from campus_check import CASES
    camp = [(m, ok) for m, ok in CASES if ok]
    res["campus"] = {"top3": sum(any(i in ok for i in ranked(idx["campus"], m, prompts, 3)) for m, ok in camp),
                     "of": len(camp)}
    return res


if __name__ == "__main__":
    results = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for model in sys.argv[1:]:
        for prompts in ([False, True] if "embeddinggemma" in model else [False]):
            name = model + (" +prompts" if prompts else "")
            results[name] = run(model, prompts)
            OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
            print(name, results[name], flush=True)
