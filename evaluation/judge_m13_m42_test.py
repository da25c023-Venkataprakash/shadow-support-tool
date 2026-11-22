"""Draft M1.3 / M4.2 wording (test_set/rubric_m13_m42_draft_2026-11-22.json, NOT in rubric.py) on blind-sheet
replies R01-R25, all 18 questions in one call (the way feedback.py judges). Baseline = the same judge with the
live wording, run earlier today (runs/judge_v4_test_2026-11-22.json "old"). Reference = Claude's rating under
the draft wording (human_scoring/claude_ratings_m13_m42_2026-11-22.json), written before this ran.
Waits for the GPU to be at 66 C or less before every call; stops at 85 C. Saved after every reply.
    python evaluation/judge_m13_m42_test.py          (runs, then compares)
    python evaluation/judge_m13_m42_test.py compare  (compares only)
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "evaluation"))
sys.stdout.reconfigure(encoding="utf-8")
from rubric import SUB, ask_judge
from evaluate import PROMPT

OUT = ROOT / "evaluation/runs/judge_m13_m42_test_2026-11-22.json"
DRAFT = {k: v for k, v in json.loads((ROOT / "evaluation/test_set/rubric_m13_m42_draft_2026-11-22.json")
                                     .read_text(encoding="utf-8")).items() if k in SUB}
QUESTIONS = {**SUB, **DRAFT}
IDS = [f"R{i:02d}" for i in range(1, 26)]


def temp():
    out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def run():
    src = (ROOT / "evaluation/judge_validation.py").read_text(encoding="utf-8").split("items = {")[0]
    g = {"__file__": str(ROOT / "evaluation/judge_validation.py")}
    argv, sys.argv = sys.argv, [sys.argv[0], "A"]
    exec(src, g)
    sys.argv = argv
    items = {it["id"]: it for it in g["items_A"]()}
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    print("start at", temp(), "C", flush=True)
    for rid in IDS:
        if rid in done:
            continue
        t = temp()
        if t >= 85:
            print(f"STOPPED: GPU at {t} C", flush=True)
            break
        while temp() > 66:
            time.sleep(10)
        it, t0 = items[rid], time.time()
        prompt = PROMPT.format(guidance=it["guidance"] or "(none)", history=it["history"] or "(first message)",
                               message=it["message"], reply=it["reply"],
                               questions="\n".join(f"{k}: {v}" for k, v in QUESTIONS.items()))
        done[rid] = ask_judge(prompt, QUESTIONS)[0]
        OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
        print(f"{rid} {time.time() - t0:.0f}s {temp()}C M1.3={done[rid]['M1.3']} M4.2={done[rid]['M4.2']}", flush=True)
    subprocess.run(["ollama", "stop", "gemma4:12b"], capture_output=True)
    print("end at", temp(), "C", flush=True)


def compare():
    ref = {k: v for k, v in json.loads((ROOT / "evaluation/human_scoring/claude_ratings_m13_m42_2026-11-22.json")
                                       .read_text(encoding="utf-8")).items() if not k.startswith("_")}
    judges = {"live wording": json.loads((ROOT / "evaluation/runs/judge_v4_test_2026-11-22.json")
                                         .read_text(encoding="utf-8"))["old"],
              "draft wording": json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}}
    ids = [i for i in IDS if all(i in j for j in judges.values())]
    print(f"\n{len(ids)} replies judged both ways")
    for name, j in judges.items():
        for q in ("M1.3", "M4.2"):
            ok = caught = missed = alarm = 0
            for i in ids:
                want, got = ref[i][q].split("|"), str(j[i][q])
                ok += got in want
                caught += "0" in want and got == "0"
                missed += want == ["0"] and got != "0"
                alarm += "0" not in want and got == "0"
            print(f"  {name:14} {q}: agrees {ok}/{len(ids)} | problems caught {caught}, missed {missed} | "
                  f"false alarms {alarm}")
    print("\n  other questions that changed between the two runs (same replies, same model):")
    for i in ids:
        diff = {k: (judges["live wording"][i][k], judges["draft wording"][i][k]) for k in SUB
                if k not in DRAFT and str(judges["live wording"][i][k]) != str(judges["draft wording"][i][k])}
        if diff:
            print(f"    {i}: {diff}")
    print("\n  per reply  M1.3 (ref / live / draft)   M4.2 (ref / live / draft):")
    for i in ids:
        print(f"    {i}: {ref[i]['M1.3']:4} {str(judges['live wording'][i]['M1.3']):4} {str(judges['draft wording'][i]['M1.3']):4}"
              f"     {ref[i]['M4.2']:4} {str(judges['live wording'][i]['M4.2']):4} {str(judges['draft wording'][i]['M4.2']):4}")


if __name__ == "__main__":
    if sys.argv[1:] != ["compare"]:
        run()
    compare()
