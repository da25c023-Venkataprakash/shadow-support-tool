"""Held-out conversations for checking the whole system (2026-11-18): real ESConv chats (Liu et al. 2021)
that were never used to write, tune or test anything before - not in conversations.json, not in the
reply-type cases or the classifier's examples, not in any earlier esconv_check run.
Used only to MEASURE changes (RAG on/off, judge versions), never to tune them, so a change that helps
here is not fitted to our own test cases.

Only problem types a student could have (academic pressure, breakup, friends, low mood/depression,
job/career worries). Student turns copied verbatim. No expected labels: ESConv has none for our topics.

    python evaluation/test_set/build_heldout.py     -> evaluation/test_set/heldout_esconv.json
"""
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ESCONV = json.loads((ROOT / "data/raw/ESConv.json").read_text(encoding="utf-8"))
CITE = ("Liu et al. (2021), Towards Emotional Support Dialog Systems, ACL 2021 - ESConv dataset, "
        "https://github.com/thu-coai/Emotional-Support-Conversation (academic research use only)")
KEEP_TYPES = {"academic pressure", "breakup with partner", "problems with friends", "ongoing depression",
              "job crisis"}
CHATS, TURNS, SEED = 8, 4, 2026

# every ESConv chat used anywhere before
used = {13, 84, 224, 476, 591, 749, 791, 829, 838, 868, 988, 1266}  # reply-type cases + classifier examples
for f in (ROOT / "evaluation/test_set").glob("*.json"):
    used |= {int(n) for n in re.findall(r"ESConv (?:conversation )?#(\d+)", f.read_text(encoding="utf-8"))}
for f in (ROOT / "evaluation/runs").glob("esconv_*.json"):
    used |= {r["conv"] for r in json.loads(f.read_text(encoding="utf-8"))}


def seeker_turns(dialog):
    """The student's turns, consecutive messages joined."""
    turns, last = [], None
    for m in dialog:
        if m["speaker"] == "seeker":
            if last == "seeker":
                turns[-1] += " " + m["content"].strip()
            else:
                turns.append(m["content"].strip())
        last = m["speaker"]
    return turns


pool = [i for i, c in enumerate(ESCONV) if i not in used and c["problem_type"] in KEEP_TYPES
        and len(seeker_turns(c["dialog"])) > TURNS]
chosen = random.Random(SEED).sample(pool, CHATS)
out = []
for i in chosen:
    c = ESCONV[i]
    turns = seeker_turns(c["dialog"])[1:TURNS + 1]  # skip the opening "hi"
    out.append({"id": f"H{i}", "language": "english", "source": "ESConv",
                "source_detail": f"ESConv conversation #{i} (problem type: {c['problem_type']}), "
                                 f"student turns 2-{TURNS + 1} copied verbatim; never used before 2026-11-18",
                "citation": CITE, "situation": c["situation"],
                "turns": [{"student": t, "expected_topic": None, "expected_crisis": None, "expected_flag": None,
                           "source_turn": f"ESConv #{i}, seeker turn {k}"} for k, t in enumerate(turns, 1)]})
(ROOT / "evaluation/test_set/heldout_esconv.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                              encoding="utf-8")
print(f"{len(used)} chats excluded as used before; picked {chosen}")
for c in out:
    print(c["id"], "|", c["source_detail"].split("(")[1].split(")")[0], "|", c["turns"][0]["student"][:80])
