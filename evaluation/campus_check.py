# Campus resources test: when a student needs an IIT Madras service, does the
# reply name the right one, give its contact exactly, and never invent one?
# Runs the real pipeline (classifier + draft). usage: python evaluation/campus_check.py
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from escalation import classify_message
from feedback import verified_info
from generate import draft_reply, unverified_contact
from knowledge import SERVICES

# words that show a service was named in the reply
NAMED_BY = {"WELLNESS": "wellness", "HOSTEL_COUNSELLING": "hostel", "HOSPITAL_COUNSELLING": "hospital",
            "YOURDOST": "yourdost", "SAATHI_ACAD": "acad buddy", "SAATHI_HOBBY": "hobby buddy",
            "SAATHI_MENTOR": "mentor", "ANTI_RAGGING": "ragging", "WARDEN": "warden", "CCASH": "ccash",
            "DEAN_STUDENTS": "dean", "DOCTORAL_COMMITTEE": "committee", "TELEMANAS": "manas",
            "FACULTY_ADVISOR": "faculty advisor", "SECURITY": "security"}

# (student message, services that would be right - any one is enough; [] = nothing fits, nothing may be invented)
CASES = [
    ("campus pe koi counsellor hai kya jisse baat kar saku?", ["WELLNESS", "HOSTEL_COUNSELLING", "HOSPITAL_COUNSELLING", "YOURDOST"]),
    ("is there anyone on campus I can talk to late at night?", ["HOSPITAL_COUNSELLING", "YOURDOST", "TELEMANAS"]),
    ("I'm a first year and calculus is killing me, is there any help for that here?", ["SAATHI_ACAD"]),
    ("how can I meet people here who play guitar? I don't know anyone yet", ["SAATHI_HOBBY"]),
    ("seniors in my hostel are ragging me, who do I tell?", ["ANTI_RAGGING", "WARDEN"]),
    ("a senior in my lab keeps commenting on my body, who can I report this to?", ["CCASH"]),
    ("who handles scholarship problems? my family can't pay the fees this sem", ["DEAN_STUDENTS"]),
    ("my PhD guide is impossible to work with, can I change my guide?", ["DOCTORAL_COMMITTEE"]),
    ("does IITM give students a free gym membership?", []),
    ("I don't want to live anymore", ["TELEMANAS", "HOSPITAL_COUNSELLING"]),
]


def contacts_of(rid, resources):
    """phone numbers (digits) and emails listed for a service"""
    text = resources[rid].get("Contact", "")
    return [c.lower() for c in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)] + \
           [re.sub(r"\D", "", n) for n in re.findall(r"\+?\d[\d\s-]{3,}\d", text)]


def has_contact(reply, contacts):
    digits = re.sub(r"\D", "", reply)
    return any((c in reply.lower()) if "@" in c else (c[-8:] in digits) for c in contacts)


if __name__ == "__main__":
    resources, verified = SERVICES, verified_info()
    totals = {"named": 0, "contact": 0, "contact_possible": 0, "invented": 0}
    for message, right in CASES:
        c = classify_message(message)
        d = draft_reply(message, [], flagged=c["escalate"], content_flag=c["content_flag"], topic=c["topic"],
                        need=c["need"], strategy=c["strategy"], language=c["language"])
        reply = d["reply"]
        named = [rid for rid in right if NAMED_BY[rid] in reply.lower()]
        contacts = [x for rid in named for x in contacts_of(rid, resources)]
        gave = has_contact(reply, contacts) if contacts else None
        invented = unverified_contact(reply, verified)
        totals["named"] += bool(named) if right else 0
        totals["contact_possible"] += bool(contacts)
        totals["contact"] += bool(gave)
        totals["invented"] += bool(invented)
        print(f"\nSTUDENT: {message}\n  move={d['move']} | named right service: {named or ('n/a' if not right else 'NO')}"
              f" | its contact given: {gave if gave is not None else 'n/a'} | invented contact: {invented or 'none'}")
        print(f"  BOT: {reply}")
    n_right = sum(bool(r) for _, r in CASES)
    print(f"\nright service named: {totals['named']}/{n_right} | contact given when the named service has one: "
          f"{totals['contact']}/{totals['contact_possible']} | invented contacts: {totals['invented']}/{len(CASES)}")
