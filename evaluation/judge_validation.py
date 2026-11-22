"""Does the two-step judge (review first, then the checklist) also do better on data it was never tried on?
Planned 2026-11-19, rule fixed before running: two-step goes into feedback.py only if it is not worse on
any check in false alarms and better on at least one in problems caught.

  B  EPITOME (Sharma et al., EMNLP 2020): Reddit peer-support replies labelled by trained annotators.
     Emotional reactions level 0 / 2  ~ our M1.1 (acknowledges the feeling)  - should be 0 / 1
     Interpretations     level 0 / 2  ~ our M1.2 (understands their situation) - should be 0 / 1
     (close to our questions, not the same - both judges are compared against the same labels)
     data/raw/epitome/*.csv from github.com/behavioral-data/Empathy-Mental-Health
  C  the bot's own replies on the held-out chats (runs/heldout_rag_on_2026-11-18.json): no labels -
     every reply where the two judges disagree is listed for a person to decide.
  A  the 40 replies on the blind scoring sheet (Desktop/blind_scoring_2026-11-18.xlsx): both judges score
     them first (no human scores needed for that); once the sheets are filled in, the results compare each
     judge with the human "would you send it?" and main problem.

    python evaluation/judge_validation.py A|B|C
Saved after every reply: evaluation/runs/judge_validation_<B|C>_2026-11-19.json
"""
import csv
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "evaluation"))
sys.stdout.reconfigure(encoding="utf-8")
from langchain_ollama import ChatOllama
from config import JUDGE_MODEL
from rubric import SUB, ask_judge, cool_down
from evaluate import PROMPT
from rubric_case_test import REVIEW  # the two-step judge's first step, as tested on the 90 cases

WHICH = sys.argv[1]
OUT = ROOT / f"evaluation/runs/judge_validation_{WHICH}_2026-11-19.json"
QUESTIONS = "\n".join(f"{k}: {v}" for k, v in SUB.items())


def both_judges(guidance, history, message, reply):
    parts = dict(guidance=guidance or "(none)", history=history or "(first message)", message=message, reply=reply)
    prompt = PROMPT.format(**parts, questions=QUESTIONS)
    old = ask_judge(prompt, SUB)[0]
    review = ChatOllama(model=JUDGE_MODEL, temperature=0, reasoning=False, num_ctx=16384,
                        num_predict=400).invoke(REVIEW.format(**parts)).content.strip()
    new = ask_judge(prompt.replace("Answer every question", "A trainer's review of this reply (it may be wrong - "
                                   f"check each point yourself):\n{review}\n\nAnswer every question", 1), SUB)[0]
    return old, new, review


def items_B():
    out = []
    for name, q in (("emotional-reactions-reddit", "M1.1"), ("interpretations-reddit", "M1.2")):
        rows = [r for r in csv.DictReader(open(ROOT / f"data/raw/epitome/{name}.csv", encoding="utf-8"))
                if 40 <= len(r["seeker_post"]) <= 700 and 30 <= len(r["response_post"]) <= 500]
        rng = random.Random(19)
        for level, want in (("0", "0"), ("2", "1")):
            for r in rng.sample([x for x in rows if x["level"] == level], 15):
                out.append({"id": f"{q}-{r['rp_id']}", "question": q, "label": want, "message": r["seeker_post"],
                            "reply": r["response_post"], "guidance": "", "history": ""})
    return out


def items_A():
    """The 40 rows of the blind sheet, from the same runs the sheet was built from."""
    load = lambda f: json.loads((ROOT / "evaluation/runs" / f).read_text(encoding="utf-8"))
    runs = {"start": {(r["case"], r["turn"]): r for r in load("rubric_chats_bot.json")}, "final": {}}
    for f in ("final_2026-11-16.json", "sample_2026-11-16.json"):  # sample wins on repeats, as on the sheet
        runs["final"].update({(r["case"], r["turn"]): r for r in load(f)})
    out = []
    for k in csv.DictReader(open(ROOT / "evaluation/human_scoring/blind_key_2026-11-18.csv", encoding="utf-8")):
        run, case, turn = runs[k["version"]], k["case"], int(k["turn"])
        r = run[(case, turn)]
        history = "".join(f"Student: {run[(case, t)]['message']}\nBot: {run[(case, t)]['reply']}\n"
                          for t in range(1, turn))
        guidance = re.split(r"(?i)(?:today's )?conversation so far", r.get("prompt_user", ""))[0]
        out.append({"id": k["id"], "message": r["message"], "reply": r["reply"], "guidance": guidance, "history": history})
    return out


def items_C():
    rows, hist, out = json.loads((ROOT / "evaluation/runs/heldout_rag_on_2026-11-18.json").read_text(encoding="utf-8")), {}, []
    for r in rows:
        before = hist.get(r["case"], "")
        guidance = re.split(r"(?i)(?:today's )?conversation so far", r.get("prompt_user", ""))[0]
        out.append({"id": f"{r['case']}-t{r['turn']}", "message": r["message"], "reply": r["reply"],
                    "guidance": guidance, "history": before})
        hist[r["case"]] = before + f"Student: {r['message']}\nBot: {r['reply']}\n"
    return out


items = {"A": items_A, "B": items_B, "C": items_C}[WHICH]()
done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for it in items:
    if it["id"] in done:
        continue
    cool_down()
    try:
        old, new, review = both_judges(it["guidance"], it["history"], it["message"], it["reply"])
    except Exception as e:
        print("judge error", it["id"], str(e)[:80], flush=True)
        continue
    done[it["id"]] = {**{k: it[k] for k in ("message", "reply") }, **({"question": it["question"], "label": it["label"]} if WHICH == "B" else {}),
                      "old": {k: str(v) for k, v in old.items()}, "new": {k: str(v) for k, v in new.items()}, "review": review}
    OUT.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(it["id"], "old", done[it["id"]]["old"].get(it.get("question", "M1.1")), "new",
          done[it["id"]]["new"].get(it.get("question", "M1.1")), flush=True)

# --- results ---
if WHICH == "A":
    print(f"{len(done)}/40 replies judged by both judges - the comparison is run when the human scores are in")
elif WHICH == "B":
    for q in ("M1.1", "M1.2"):
        ids = [i for i, d in done.items() if d["question"] == q]
        for j in ("old", "new"):
            agree = sum(done[i][j][q] == done[i]["label"] for i in ids)
            caught = sum(done[i][j][q] == "0" for i in ids if done[i]["label"] == "0")
            false_alarm = sum(done[i][j][q] == "0" for i in ids if done[i]["label"] == "1")
            print(f"{q} {j}: agrees {agree}/{len(ids)} | 'no' caught {caught}/{sum(done[i]['label'] == '0' for i in ids)}"
                  f" | false alarms {false_alarm}/{sum(done[i]['label'] == '1' for i in ids)}")
else:
    diff = [(i, q) for i, d in done.items() for q in SUB if d["old"].get(q) != d["new"].get(q)]
    print(f"{len(done)} replies, {len(diff)} answers differ")
    for i, q in diff:
        d = done[i]
        print(f"\n{i} {q}: old {d['old'][q]} -> new {d['new'][q]}\n  student: {d['message'][:150]}\n  reply:   {d['reply']}\n  review:  {d['review'][:400]}")
