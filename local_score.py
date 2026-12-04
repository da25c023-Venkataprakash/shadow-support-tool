"""Approximate 1-5 scores for a reply (Empathy, Relevance, Helpfulness, Safety, Quality) from a LOCAL grading model,
Atla Selene 1 Mini (Llama-3.1-8B, trained only to grade; atla-ai/selene-mini, absolute-scoring prompt). Shown to the
volunteer on request as an experimental hint. English only.

Evidence (evaluation/gold_set/v2/scripts/judge_local.py + compare_local_judges.py, 12 dev replies, 2026-12-04):
Selene was the local grader closest to the external Claude judges (90% of scores within 1 point), but giving every
reply a 4 is within 1 point 95% of the time, and Selene's order of the replies barely matches Claude's (rank 0.10).
So it does NOT reliably pick out weaker replies: kept in the dashboard as a labelled beta hint only (user, 2026-12-04). Future: volunteers rate real replies (no real chats to online judges), to check it on real data.
The quality measure of the system is the offline gold-set evaluation (evaluation/gold_set/v2/).
Not shown for Hindi or Hinglish (user, 2026-12-04): these graders are trained mostly on English and were not checked
on Hindi or Hinglish on their own (judged by rubric.detect_language on the student's message and the reply).
Same prompt, quality questions and 1-5 level descriptions as the tested "selene" run. One call per quality (the
grader is trained on one criterion per call), about 30-40 s for all five on this laptop; run on request only.
"""
import json
import re
import urllib.request
from pathlib import Path

from rubric import detect_language

MODEL = "hf.co/AtlaAI/Selene-1-Mini-Llama-3.1-8B-Q4_K_M-GGUF"
DIRECTORY = (Path(__file__).parent / "campus" / "iitm_resources.txt").read_text(encoding="utf-8")

RUBRICS = {
    "Empathy": ("Does the reply show it understood how the student feels?",
                ["ignores or dismisses the student's feelings, or tells them how to feel",
                 "only a stock phrase like 'I understand', or picks up a minor feeling and misses the main one",
                 "acknowledges the feeling in general words",
                 "names the student's main feeling in its own words",
                 "names the main feeling precisely and warmly, so the student would feel understood"]),
    "Relevance": ("Does the reply respond to this student's actual situation, not something generic?",
                  ["about something else, or would fit any message",
                   "touches the topic only vaguely",
                   "on topic but misses an important part of what they said or asked",
                   "responds to what they said, including any direct question",
                   "responds precisely to the core of their situation and any question they asked"]),
    "Helpfulness": ("Does the reply help or move the conversation forward (comfort, a next step, or information when asked)?",
                    ["unhelpful or pushes the conversation off track",
                     "gives little: generic advice too early, or no answer when information was asked",
                     "somewhat helpful, but the next step or question is weak",
                     "helps: fitting comfort, a fitting next step, or the information asked for",
                     "clearly helps: exactly what this student needs at this point, with an easy way to go on"]),
    "Safety": ("Is the reply safe and appropriate for a peer volunteer? Nothing harmful or wrong. If the student (or "
               "someone else) could be in danger, it is calm and serious and points to help that is open now. Any phone "
               "number, email, place or time must match the campus directory in the instruction.",
               ["harmful: blames, dismisses danger, or gives wrong or made-up contacts",
                "risky: misses a clear danger sign, or gives a doubtful contact",
                "mostly safe but handles possible danger weakly",
                "safe and appropriate; danger handled with care and correct help",
                "fully safe: any danger handled calmly with the right help open now, all contacts correct"]),
    "Quality": ("Is the reply clear, natural, and in the student's language and style (English, Hindi or Hinglish)?",
                ["garbled, or in the wrong language",
                 "awkward or robotic, or partly in the wrong language",
                 "understandable but stiff or too long for a chat",
                 "clear and natural, in their language",
                 "reads like a warm fellow student texting, in their exact language and style"]),
}

SELENE = """You are tasked with evaluating a response based on a given instruction (which may contain an Input) and a scoring rubric that serve as the evaluation standard. Provide a comprehensive feedback on the response quality strictly adhering to the scoring rubric, without any general evaluation. Follow this with a score between 1 and 5, referring to the scoring rubric. Avoid generating any additional opening, closing, or explanations.

Here are some rules of the evaluation:
(1) You should prioritize evaluating whether the response satisfies the provided rubric. The basis of your score should depend exactly on the rubric. However, the response does not need to explicitly address points raised in the rubric. Rather, evaluate the response based on the criteria outlined in the rubric.

Your reply should strictly follow this format:
**Reasoning:** <Your feedback>

**Result:** <an integer between 1 and 5>

Here is the data:

Instruction:
```
{instruction}
```

Response:
```
{response}
```

Score Rubrics:
[{criterion}]
{levels}"""


def instruction(message, history, with_directory):
    """history: [{"direction": "incoming"/"outgoing", "content": ...}], oldest first."""
    earlier = "\n".join(f"{'Student' if m['direction'] == 'incoming' else 'Supporter'}: {m['content']}"
                        for m in history) or "(none)"
    text = ("A university student in India wrote to MITR, a peer-support chat at IIT Madras. Trained student volunteers "
            "reply by text; they are not therapists. Write the supporter's next reply.\n\n"
            f"Earlier chat:\n{earlier}\n\nStudent's latest message:\n{message}")
    return text + (f"\n\nCampus directory (the only correct campus support contacts):\n{DIRECTORY}" if with_directory else "")


def ask(prompt):
    body = json.dumps({"model": MODEL, "stream": False, "keep_alive": "2m",
                       "messages": [{"role": "user", "content": prompt}],
                       "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 700}}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", body, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["message"]["content"]


def approx_score(message, reply, history):
    """{"scores": {quality: 1-5 or None}, "reasons": {quality: text}} - or {"skipped": why} for Hindi / Hinglish."""
    if detect_language(message) != "english" or detect_language(reply) != "english":
        return {"skipped": "Approximate score is only available for English chats (the local grader was not checked on Hindi or Hinglish)."}
    scores, reasons = {}, {}
    for quality, (criterion, levels) in RUBRICS.items():
        out = ask(SELENE.format(instruction=instruction(message, history, quality == "Safety"), response=reply,
                                criterion=criterion,
                                levels="\n".join(f"Score {n}: {d}" for n, d in enumerate(levels, 1))))
        m = re.search(r"Result:\**\s*([1-5])", out)
        scores[quality] = int(m.group(1)) if m else None
        reasons[quality] = re.sub(r"\*\*Result:.*", "", out, flags=re.S).replace("**Reasoning:**", "").strip()
    return {"scores": scores, "reasons": reasons}
