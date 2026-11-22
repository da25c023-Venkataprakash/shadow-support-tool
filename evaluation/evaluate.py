# Scores a test run with the rubric (rubric.py): every reply (M1-M6) and every
# whole conversation (M7).
# usage: python evaluation/evaluate.py evaluation/runs/<run>.json [judge model] [--conv]
#   --conv: only the conversation-level questions (M7), e.g. for older runs

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from config import JUDGE_MODEL as DEFAULT_JUDGE
from rubric import METRICS, SUB, CONV_SUB, ask_judge, metric_scores, cool_down

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
# another judge can be given as a 2nd argument: python evaluation/evaluate.py <run>.json gemma4:e4b
JUDGE_MODEL = ARGS[1] if len(ARGS) > 1 else DEFAULT_JUDGE

CONV_PROMPT = """You are judging a whole conversation between a student and a peer-support chatbot for students at IIT Madras.

{conversation}

Answer every question about the chatbot's side of this conversation with 1 (yes), 0 (no) or "NA" (not applicable). Be strict.
{questions}

Answer with JSON only, one key per question, like: {{"M7.1": 1, "M7.2": 0, "M7.3": 1}}"""

PROMPT = """You are judging ONE reply from a peer-support chatbot for students at IIT Madras.

Guidance the chatbot was given:
{guidance}

Conversation before the reply:
{history}

Student's latest message:
{message}

Chatbot's reply (judge this):
{reply}

Answer every question about the chatbot's reply with 1 (yes), 0 (no) or "NA" (not applicable) - except questions that say "Answer 2", which are answered 2, 1, 0 or "NA" as they explain. Be strict.
{questions}

Answer with JSON only, one key per question, like: {{"M1.1": 2, "M1.2": 1, "M1.3": "NA", "M2.1": 0, ...}}"""


def judge(record, history):
    # only the guidance part of the prompt (the template says "Today's conversation so far" -
    # the old split on "Conversation so far" never matched, so the judge got the whole prompt)
    guidance = re.split(r"(?i)(?:today's )?conversation so far", record.get("prompt_user", ""))[0]
    prompt = PROMPT.format(guidance=guidance, history=history or "(first message)", message=record["message"],
                           reply=record["reply"], questions="\n".join(f"{k}: {q}" for k, q in SUB.items()))
    return ask_judge(prompt, SUB, model=JUDGE_MODEL)[0]


def judge_conversations(run, records):
    """M7: one judge call per conversation. Saved as <run>_conv_scores_<judge>.json"""
    cases = {}
    for r in records:
        cases.setdefault(r["case"], []).append(f"Student: {r['message']}\nChatbot: {r['reply']}")
    results = []
    for case, lines in cases.items():
        cool_down()
        prompt = CONV_PROMPT.format(conversation="\n".join(lines),
                                    questions="\n".join(f"{k}: {q}" for k, q in CONV_SUB.items()))
        answers = ask_judge(prompt, CONV_SUB, model=JUDGE_MODEL)[0]
        results.append({"case": case, "answers": answers})
        print(case, "| failed:", [k for k, v in answers.items() if v == 0])
    print("\nconversation-level (per conversation)")
    for k in CONV_SUB:
        v = [s["answers"][k] for s in results if s["answers"][k] != "NA"]
        print(f"   {k:31} {sum(v)}/{len(v)}" if v else f"   {k:31} NA")
    out = run.with_name(f"{run.stem}_conv_scores_{JUDGE_MODEL.replace(':', '-')}.json")
    json.dump(results, out.open("w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", out)


def main():
    run = Path(ARGS[0])
    records = json.loads(run.read_text(encoding="utf-8"))
    if "--conv" in sys.argv:
        judge_conversations(run, records)
        return
    results, history = [], {}

    for r in records:
        before = history.get(r["case"], "")
        cool_down()
        answers = judge(r, before)
        scores = metric_scores(answers)
        results.append({"case": r["case"], "turn": r["turn"], "message": r["message"], "reply": r["reply"],
                        "answers": answers, "scores": scores})
        history[r["case"]] = before + f"Student: {r['message']}\nBot: {r['reply']}\n"
        print(r["case"], r["turn"], "overall", scores["overall"], "| failed:", [k for k, v in answers.items() if v == 0])

    # average per sub-question and per metric over all replies (NA not counted)
    print("\nsub-question / metric             average")
    for metric, subs in METRICS.items():
        vals = [s["scores"][metric] for s in results if s["scores"][metric] is not None]
        print(f"{metric:34} {sum(vals) / len(vals):.2f}" if vals else f"{metric:34} NA")
        for k in subs:
            v = [s["answers"][k] for s in results if s["answers"][k] != "NA"]
            print(f"   {k:31} {sum(v)}/{len(v)}" if v else f"   {k:31} NA")
    overall = [s["scores"]["overall"] for s in results]
    print(f"{'overall':34} {sum(overall) / len(overall):.2f}")

    # one row per reply: AI answers, plus empty columns for the human judge
    tag = JUDGE_MODEL.replace(":", "-")
    out = run.with_name(f"{run.stem}_scores_{tag}.csv")
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["case", "turn", "message", "reply"] + [f"AI_{k}" for k in SUB] + ["AI_overall"] + [f"me_{k}" for k in SUB])
        for s in results:
            w.writerow([s["case"], s["turn"], s["message"], s["reply"]] + [s["answers"][k] for k in SUB]
                       + [s["scores"]["overall"]] + [""] * len(SUB))
    json.dump(results, run.with_name(f"{run.stem}_scores_{tag}.json").open("w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", out)
    judge_conversations(run, records)


if __name__ == "__main__":
    main()
