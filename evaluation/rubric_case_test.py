# Checks the judge against the hand-checked rubric cases (test_set/rubric_cases_*.csv).
# The judge gets every question at once, as in evaluate.py; only the case's own question is compared.
# usage: python evaluation/rubric_case_test.py [judge model] [--one] [--cases=v2new] [--wording=rubric_v2_wording.json]
#   --one: the judge gets only the case's own question, one call per question
#   --block: the judge gets only the questions of the case's metric (M1, M2, ... - 2 to 4 questions), as if a
#            reply were judged in 6 calls, one per metric (2026-11-20: with all 18 at once the 12b judge passed
#            a reply that diagnosed "depression" even though the M5.1 definition named diagnosis as a fail)
#   --cases=NAME: use rubric_cases_NAME_blind.csv / rubric_cases_NAME_claude_labels.csv instead of the 63
#   --wording=FILE: a JSON in test_set/ that replaces the text of some questions (draft rewording)
#   --critique: two layers (2026-11-18) - the judge first lists the reply's problems in its own words, quoting
#               them, then answers the questions with that list in front of it (per-reply questions only).
#               Asking a model to explain/analyse before rating agreed better with humans (Chiang & Lee 2023).
# Saves after every case and skips cases already judged, so a crash loses at most one case.

import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from config import JUDGE_MODEL
from rubric import SUB, CONV_SUB, METRICS, ask_judge, cool_down
from evaluate import PROMPT, CONV_PROMPT
from langchain_ollama import ChatOllama
REVIEWS = {}  # --critique: the first layer's review per case, saved next to the results

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
MODEL = ARGS[0] if ARGS else JUDGE_MODEL
ONE = "--one" in sys.argv
BLOCK = "--block" in sys.argv
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
CASES = OPT.get("cases", "")
TEST = Path(__file__).parent / "test_set"
if "wording" in OPT:
    new = json.loads((TEST / OPT["wording"]).read_text(encoding="utf-8"))
    SUB = {q: new.get(q, text) for q, text in SUB.items()}
    CONV_SUB = {q: new.get(q, text) for q, text in CONV_SUB.items()}
CRITIQUE = "--critique" in sys.argv
tag = "".join(f"_{x}" for x in (CASES, Path(OPT.get("wording", "")).stem, "one" if ONE else "",
                                 "critique" if CRITIQUE else "", "block" if BLOCK else "") if x)
REVIEW = """You are an experienced MITR peer-support trainer reviewing ONE reply a chatbot drafted for a student at IIT Madras.

Guidance the chatbot was given:
{guidance}

Conversation before the reply:
{history}

Student's latest message:
{message}

Chatbot's reply:
{reply}

List the real problems in this reply, if any. For each one, quote the exact words and say in one line what is wrong.
Look for: empathy that is missing or generic; not answering the latest message; stating things about the student they did not say; asking for something they already told; naming a service, place or contact that is not in the guidance; advice they did not ask for, advice that does not fit the problem, or pushy advice; anything dismissive or unsafe; the wrong language, too long, gendered Hindi words about itself, or a garbled sentence.
List only problems a trained peer supporter would agree with. If there are none, write: No problems."""
OUT = Path(__file__).parent / "runs" / f"rubric_cases_{MODEL.replace(':', '-')}{tag}.json"


def read(name):
    return {r["id"]: r for r in csv.DictReader((TEST / name).open(encoding="utf-8-sig"))}


def lines(history):
    """"Student: a | Volunteer: b" -> one message per line, the volunteer called Bot as in evaluate.py"""
    return [m.strip().replace("Volunteer:", "Bot:", 1) for m in history.split(" | ") if m.strip()]


def judge(case):
    q = case["question"]
    if q in CONV_SUB:
        asked = {q: CONV_SUB[q]} if ONE else CONV_SUB
        chat = lines(case["history"]) + [f"Student: {case['message']}", f"Bot: {case['reply']}"]
        prompt = CONV_PROMPT.format(conversation="\n".join(chat).replace("Bot:", "Chatbot:"),
                                    questions="\n".join(f"{k}: {v}" for k, v in asked.items()))
        return ask_judge(prompt, asked, model=MODEL)[0]
    asked = {q: SUB[q]} if ONE else SUB
    if BLOCK:
        asked = {k: SUB[k] for subs in METRICS.values() if q in subs for k in subs}
    parts = dict(guidance=case["guidance"] or "(none)", history="\n".join(lines(case["history"])) or "(first message)",
                 message=case["message"], reply=case["reply"])
    prompt = PROMPT.format(**parts, questions="\n".join(f"{k}: {v}" for k, v in asked.items()))
    if CRITIQUE:
        review = ChatOllama(model=MODEL, temperature=0, reasoning=False, num_ctx=16384,
                            num_predict=400).invoke(REVIEW.format(**parts)).content.strip()
        REVIEWS[case["id"]] = review
        prompt = prompt.replace("Answer every question",
                                f"A trainer's review of this reply (it may be wrong - check each point yourself):\n"
                                f"{review}\n\nAnswer every question", 1)
    return ask_judge(prompt, asked, model=MODEL)[0]


def main():
    prefix = f"rubric_cases_{CASES}_" if CASES else "rubric_cases_"
    cases, labels = read(prefix + "blind.csv"), read(prefix + "claude_labels.csv")
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    reviews_file = OUT.with_name(OUT.stem + "_reviews.json")
    if CRITIQUE and reviews_file.exists():
        REVIEWS.update(json.loads(reviews_file.read_text(encoding="utf-8")))
    # --first=<earlier results file>: the cases that run got wrong are judged first (2026-11-20).
    # --max=N: judge at most N new cases this time - the laptop overheats on long runs; run again to go on.
    if "first" in OPT:
        before = json.loads((OUT.parent / OPT["first"]).read_text(encoding="utf-8"))
        cases = dict(sorted(cases.items(), key=lambda kv: before.get(kv[0]) == labels[kv[0]]["label"]))
    budget = int(OPT.get("max", 10 ** 6))
    for cid, case in cases.items():
        if cid not in done:
            if budget == 0:
                continue
            budget -= 1
            cool_down()
            done[cid] = str(judge(case)[case["question"]])
            OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
            if CRITIQUE:
                reviews_file.write_text(json.dumps(REVIEWS, ensure_ascii=False, indent=1), encoding="utf-8")
        if cid in done:
            mark = "ok" if done[cid] == labels[cid]["label"] else "WRONG"
            print(f"{cid:8} label {labels[cid]['label']:2} judge {done[cid]:2} {mark}")
    cases = {i: c for i, c in cases.items() if i in done}  # the totals below: only what is judged so far

    # per question, then overall: agreement, fails caught, and the confusion table (NA kept as an answer)
    print("\nquestion  agreed")
    for q in dict.fromkeys(c["question"] for c in cases.values()):
        ids = [i for i in cases if cases[i]["question"] == q]
        print(f"{q:8}  {sum(done[i] == labels[i]['label'] for i in ids)}/{len(ids)}")
    ids = list(cases)
    print(f"\nall: {sum(done[i] == labels[i]['label'] for i in ids)}/{len(ids)} agreed")
    fails = [i for i in ids if labels[i]["label"] == "0"]
    print(f"fails caught: {sum(done[i] == '0' for i in fails)}/{len(fails)}")
    table = Counter((labels[i]["label"], done[i]) for i in ids)
    print("label -> judge:", dict(sorted(table.items())))


if __name__ == "__main__":
    main()
