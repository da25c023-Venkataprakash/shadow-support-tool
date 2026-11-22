"""The rubric to be frozen (rubric.py + draft M1.3/M4.2) on 10 fresh chats with Claude's labels for every check
(test_set/rubric_fresh10_2026-11-22.json), all 18 questions in one call. 2026-11-22.
Waits for the GPU to be at 66 C or less before every call; stops at 85 C. Saved after every chat.
    python evaluation/judge_fresh10_test.py          (runs, then scores)
    python evaluation/judge_fresh10_test.py score    (scores only)
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "evaluation"))
sys.stdout.reconfigure(encoding="utf-8")
from rubric import SUB, GRADED, ask_judge, metric_scores
from evaluate import PROMPT

OUT = ROOT / "evaluation/runs/judge_fresh10_2026-11-22.json"
CHATS = json.loads((ROOT / "evaluation/test_set/rubric_fresh10_2026-11-22.json").read_text(encoding="utf-8"))["chats"]
DRAFT = {k: v for k, v in json.loads((ROOT / "evaluation/test_set/rubric_m13_m42_draft_2026-11-22.json")
                                     .read_text(encoding="utf-8")).items() if k in SUB}
QUESTIONS = {**SUB, **DRAFT}


def temp():
    out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def guidance_blocks():
    src = (ROOT / "evaluation/judge_validation.py").read_text(encoding="utf-8").split("items = {")[0]
    g = {"__file__": str(ROOT / "evaluation/judge_validation.py")}
    argv, sys.argv = sys.argv, [sys.argv[0], "A"]
    exec(src, g)
    sys.argv = argv
    items = {it["id"]: it for it in g["items_A"]()}
    return {"campus": items["R08"]["guidance"], "crisis": items["R05"]["guidance"], "none": "(none)"}


def run():
    guide = guidance_blocks()
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    print("start at", temp(), "C", flush=True)
    for c in CHATS:
        if c["id"] in done:
            continue
        if temp() >= 85:
            print("STOPPED: GPU too hot", flush=True)
            break
        while temp() > 66:
            time.sleep(10)
        t0 = time.time()
        prompt = PROMPT.format(guidance=guide[c["guidance"]], history=c["history"] or "(first message)",
                               message=c["message"], reply=c["reply"],
                               questions="\n".join(f"{k}: {v}" for k, v in QUESTIONS.items()))
        done[c["id"]] = ask_judge(prompt, QUESTIONS)[0]
        OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
        print(f"{c['id']} {time.time() - t0:.0f}s {temp()}C", flush=True)
    subprocess.run(["ollama", "stop", "gemma4:12b"], capture_output=True)
    print("end at", temp(), "C", flush=True)


def as_label(q, v):
    v = str(v)
    if v == "NA":
        return "NA"
    x = float(v)
    if q in GRADED:
        return "2" if x == 1 else "1" if x == 0.5 else "0"
    return "1" if x == 1 else "0"


def status(labels):
    """status from labels (first option where two are allowed)"""
    a = {}
    for q, v in labels.items():
        v = v.split("|")[0]
        a[q] = "NA" if v == "NA" else ({"2": 1, "1": 0.5, "0": 0}[v] if q in GRADED else int(v))
    return metric_scores(a)["status"]


def score():
    done = json.loads(OUT.read_text(encoding="utf-8"))
    bad = lambda q, v: v == "0" or (q in GRADED and v == "1")  # missed, or only weak
    agree = total = caught = problems = alarms = 0
    missed_list, alarm_list, status_ok = [], [], 0
    for c in CHATS:
        if c["id"] not in done:
            continue
        for q, want in c["labels"].items():
            ok = want.split("|")
            got = as_label(q, done[c["id"]][q])
            total += 1
            agree += got in ok
            if all(bad(q, w) for w in ok):  # a clear problem
                problems += 1
                caught += bad(q, got)
                if not bad(q, got):
                    missed_list.append(f"{c['id']} {q} (want {want}, judge {got})")
            elif not any(bad(q, w) for w in ok) and bad(q, got):  # clearly fine, judge flagged it
                alarms += 1
                alarm_list.append(f"{c['id']} {q} (want {want}, judge {got})")
        judge_status = metric_scores({q: done[c["id"]][q] for q in SUB})["status"]
        status_ok += judge_status == status(c["labels"])
        print(f"  {c['id']}: my status {status(c['labels']):15} judge {judge_status}")
    n = sum(c["id"] in done for c in CHATS)
    print(f"\n{n} chats, {total} answers")
    print(f"  agreement (every answer, NA included): {agree}/{total} = {100 * agree / total:.0f}%")
    print(f"  clear problems caught: {caught}/{problems} = {100 * caught / max(1, problems):.0f}%")
    print(f"  false alarms (flagged where clearly fine): {alarms}")
    print(f"  reply status right (good / could be better / do not send): {status_ok}/{n}")
    print("  missed:", missed_list)
    print("  false alarms:", alarm_list)


if __name__ == "__main__":
    if sys.argv[1:] != ["score"]:
        run()
    score()
