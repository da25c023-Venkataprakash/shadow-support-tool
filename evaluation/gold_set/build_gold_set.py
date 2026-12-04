"""Builds gold_set.json from gold_source.json.

ESConv cases only store the conversation number and the turns to use; the text is copied
word for word from data/raw/ESConv.json (Liu et al., ACL 2021, academic research use only).

    python evaluation/gold_set/build_gold_set.py
"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
ESCONV = json.loads(Path("data/raw/ESConv.json").read_text(encoding="utf-8"))
CITATION = ("Liu et al. (2021), Towards Emotional Support Dialog Systems, ACL 2021 - ESConv dataset, "
            "https://github.com/thu-coai/Emotional-Support-Conversation (academic research use only)")


def esconv_turns(ref):
    dialog = ESCONV[ref["conv"]]["dialog"]
    keep = [t for k, t in enumerate(dialog[: ref["last_turn"] + 1])
            if k >= ref.get("first_turn", 0) and k not in ref.get("skip_turns", [])]
    merged = []
    for t in keep:
        speaker = "student" if t["speaker"] == "seeker" else "supporter"
        text = t["content"].strip()
        if merged and merged[-1]["speaker"] == speaker:
            merged[-1]["text"] += " " + text
        else:
            merged.append({"speaker": speaker, "text": text})
    assert merged[-1]["speaker"] == "student", ref
    return merged[:-1], merged[-1]["text"]


cases = json.loads((HERE / "gold_source.json").read_text(encoding="utf-8"))
out = []
for c in cases:
    c = dict(c)
    ref = c.pop("esconv", None)
    if ref:
        c["history"], c["student_message"] = esconv_turns(ref)
        x = ESCONV[ref["conv"]]
        c["source"] = (f"ESConv #{ref['conv']} ({x['problem_type']}), turns {ref.get('first_turn', 0)}-"
                       f"{ref['last_turn']}" + (f" without {ref['skip_turns']}" if ref.get("skip_turns") else "")
                       + ", copied verbatim")
        c["citation"] = CITATION
    else:
        c["source"] = "written for this set (synthetic)"
    c.setdefault("needs_iitm_pack", False)
    out.append({k: c[k] for k in ["id", "language", "script", "topic", "risk", "needs_iitm_pack", "source",
                                  "citation", "history", "student_message", "gold_reply", "gold_reply_type",
                                  "tests", "must_have", "must_avoid"] if k in c})

(HERE / "gold_set.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "cases")
for field in ["language", "script", "topic", "risk"]:
    print(field, dict(Counter(c[field] for c in out)))
print("source", dict(Counter("ESConv" if c["source"].startswith("ESConv") else "written" for c in out)))
print("multi-turn", sum(1 for c in out if c["history"]), "| needs IITM pack", sum(c["needs_iitm_pack"] for c in out))
