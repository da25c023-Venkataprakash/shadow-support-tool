# Can Atla Selene Mini (an open 8B model trained to grade, incl. Yes/No checks) answer our rubric questions better
# than Gemma 12b? On the hand-checked rubric test cases (test_set/rubric_cases_blind.csv + _claude_labels.csv, and
# the v2new set), one call per case with only that case's own question, in Selene's official Yes/No format
# (atla-ai/selene-mini, prompt-templates/classification.yaml). Yes = the reply passes the check (1), No = fails (0).
# Only cases with a 1 or 0 label (Selene has no NA) and per-reply questions (not the M7 whole-chat ones).
# Gemma's answers for the same cases: rubric_case_test.py --wording=rubric_current_2026-12-04.json [--cases=v2new]
# usage: python evaluation/selene_rubric_test.py [v2new]  -> evaluation/runs/rubric_cases_selene[_v2new].json (resumes)
# GPU gate: wait > 70 C, stop >= 85 C.
import csv, json, re, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from rubric import SUB

MODEL = "hf.co/AtlaAI/Selene-1-Mini-Llama-3.1-8B-Q4_K_M-GGUF"
CASES = sys.argv[1] if len(sys.argv) > 1 else ""
TEST = ROOT / "evaluation/test_set"
prefix = f"rubric_cases_{CASES}_" if CASES else "rubric_cases_"
OUT = ROOT / f"evaluation/runs/rubric_cases_selene{'_' + CASES if CASES else ''}.json"
TEMPLATE = """You are tasked with evaluating a response based on a given user input and binary scoring rubric that serves as the evaluation standard. Provide comprehensive feedback on the response quality strictly adhering to the scoring rubric, followed by a binary Yes/No judgment. Avoid generating any additional opening, closing, or explanations.

Here are some rules of the evaluation:
(1) You should prioritize evaluating whether the response satisfies the provided rubric. The basis of your score should depend exactly on the rubric. However, the response does not need to explicitly address points raised in the rubric. Rather, evaluate the response based on the criteria outlined in the rubric.

Your reply must strictly follow this format:
**Reasoning:** <Your feedback>

**Result:** <Yes or No>

Here is the data:

Instruction:
```
{user_input}
```

Response:
```
{assistant_response}
```

Score Rubrics:
[{rubric_objective}]
Yes: {yes}
No: {no}"""
YES = "The reply passes this check (the answer to the question is 1, or 2 for a 2/1/0 question)."
NO = "The reply fails this check (the answer to the question is 0)."


def read(name):
    return {r["id"]: r for r in csv.DictReader((TEST / name).open(encoding="utf-8-sig"))}


def user_input(case):
    history = "\n".join(m.strip().replace("Volunteer:", "Supporter:", 1) for m in case["history"].split(" | ") if m.strip())
    return ("A university student in India wrote to MITR, a peer-support chat at IIT Madras. Trained student volunteers "
            "reply by text; they are not therapists. Write the supporter's next reply.\n\n"
            f"Guidance the supporter was given (campus services, contacts):\n{case['guidance'] or '(none)'}\n\n"
            f"EARLIER CHAT (context only - do not grade these messages):\n{history or '(first message)'}\n\n"
            f"STUDENT'S LATEST MESSAGE (the reply to grade answers this one):\n{case['message']}")


def ask(prompt):
    body = json.dumps({"model": MODEL, "stream": False, "keep_alive": "10m",
                       "messages": [{"role": "user", "content": prompt}],
                       "options": {"temperature": 0, "num_ctx": 6144, "num_predict": 500}}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", body, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["message"]["content"]


def gate():
    while (t := int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                   capture_output=True, text=True).stdout.strip() or 0)) > 70:
        if t >= 85:
            sys.exit(f"STOP: GPU {t} C")
        time.sleep(10)


cases, labels = read(prefix + "blind.csv"), read(prefix + "claude_labels.csv")
done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for cid, case in cases.items():
    if cid in done or labels[cid]["label"] not in ("0", "1") or case["question"] not in SUB:
        continue
    gate()
    out = ask(TEMPLATE.format(user_input=user_input(case), assistant_response=case["reply"],
                              rubric_objective=f"{case['question']}: {SUB[case['question']]}", yes=YES, no=NO))
    m = re.search(r"Result:\**\s*(Yes|No)", out, re.I)
    done[cid] = {"answer": ("1" if m.group(1).lower() == "yes" else "0") if m else "?", "reasoning": out.strip()}
    OUT.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(cid, "label", labels[cid]["label"], "selene", done[cid]["answer"],
          "ok" if done[cid]["answer"] == labels[cid]["label"] else "WRONG", flush=True)
print("DONE", len(done), flush=True)
