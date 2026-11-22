"""Writes the draft reply for one student message.

1. The classifier (escalation.py) has already decided: crisis or not, content
   flag, topic, what the student needs, and the strategy of this reply.
2. Retrieval (find_guidance): IIT Madras services when they ask about one or
   disclose harassment, the crisis guidance in a crisis; when the reply suggests,
   the 3 closest CBT techniques, the closest situation card's "What helps" and
   the one closest service if it is close enough. Every reply type gets the
   card's "Avoid". A harassment card closest to the need makes the reply a
   disclosure reply even if the classifier missed it (harassment_by_search).
3. One LLM call writes the reply, from the reply type's definition
   (knowledge_base/reply_types.txt). A Hinglish reply gets one proofreading call.
4. Done in code, because it must never go wrong: a phone number or email that
   was not in the prompt is removed, a crisis reply ends with a fixed question
   and the 24x7 helplines, and a new student's first greeting is fixed text.
Sources for the design choices: docs/references.md
"""
import json
import re
from pathlib import Path

from langchain_ollama import ChatOllama

from config import (DRAFT_MODEL, NUM_CTX, KEEP_ALIVE, SUMMARY_DAYS, USE_STRATEGY, USE_RAG, USE_CARDS,
                    RESOURCE_SUGGEST_THRESHOLD)
from knowledge import (find_card, closest_card, general_card, card_text, find_services, services_text,
                       read_entries, find_cbt, cbt_text)
from rubric import detect_language

# Only what holds for every reply. What this reply should do comes separately (move_instruction).
SYSTEM_PROMPT = """You are a peer supporter at MITR, the student peer-support group at IIT Madras, chatting with a student on WhatsApp. Talk like a warm, caring fellow student who really gets it - not like a therapist or an interviewer.

How to reply:
- Respond to what they actually said, using their specific details, and show you get how it feels.
- Never make things sound worse than they said, never blame them, and don't add details they didn't mention.
- If you ask something, keep it curious and tied to their words ("what happened in the exam?"). Never ask permission to listen ("want to tell me more?") and never ask analytical questions ("what aspects of...").

Style: plain, everyday words, like a fellow student texting. Usually 2-3 short sentences; if their message is short, keep yours short. No emojis. Don't repeat their message back. Vary how you start - don't open with "It sounds like" every time.

Don't diagnose, give medical advice, make promises, or say things like "cheer up" or "others have it worse". When you name a service from the guidance, give its contact exactly as written there; never give any other phone number or email.

The guidance is background knowledge from MITR. Use what fits, in your own words, and never mention it.

Write only the message."""

# The language line comes last, so it is the last thing the model reads
# (in run F a Hinglish message got an English reply when it came first).
USER_TEMPLATE = """Guidance:
{guidance}
{summary}
Today's conversation so far (don't repeat what was already said):
{history}

Student's latest message:
{query}

What to do in this reply:
{move}
{examples}{language}"""

# Two real supporter replies of the chosen reply type, instead of the same four reflection-style
# examples for every reply (examples matched to the strategy, as in D2RCU, SIGIR 2024).
# No examples for crisis, disclosure, greet and inform.
EXAMPLES = {}
for e in read_entries("knowledge_base/reply_examples.txt"):
    EXAMPLES.setdefault(e["Reply type"], []).append(f'Student: "{e["Student"]}"\nSupporter: "{e["Supporter"]}"')
EXAMPLES_HEADER = ("How real peer supporters wrote this kind of reply (ESConv, Liu et al. 2021, lightly edited) - "
                   "match this feel, not these words:")

LANGUAGE_LINE = {
    "english": "Reply in English.",
    "hinglish": ("Reply in Hinglish: Hindi written in Roman script, the way students text. Write EVERY sentence in "
                 "Hinglish - English words inside a sentence are fine, but no full English sentences. Don't use "
                 "gendered words for yourself or the student (like 'raha hoon / rahi hoon', 'bolta / bolti') - use "
                 "neutral forms like 'bolo', 'batao'. Don't say 'chill kar'."),
    "hindi": "Reply in Hindi, in Devanagari script. Don't use gendered words for yourself (like 'रहा हूँ / रही हूँ').",
}

HINGLISH_PROOF = ("This is a Hinglish chat message from a peer supporter to a student. Proofread it, changing as "
                  "little as possible:\n"
                  "1. The supporter never shows their own gender or assumes the student's: forms like 'sakta hoon', "
                  "'bataunga', 'raha hoon', 'kar rahe ho' for one person are replaced by neutral wording.\n"
                  "2. Grammar a fluent Hindi speaker would not use is corrected (for example the gender of a noun: "
                  "'itni mehnat', not 'itna mehnat'), and a sentence that makes no sense is made simple and clear.\n"
                  "If the message is already fine, return it exactly as it is. Keep the meaning, the length and the "
                  "Hinglish. Write only the message.\n\nMessage:\n{reply}")

# One instruction per reply, for the strategy the classifier chose. A single
# instruction is followed better than a stack of rules (Jaroslawicz et al., 2025).
MOVES = {
    # the model writes only the caring part - the question and helplines are fixed text (CRISIS_ASK)
    "crisis": ("Write only 1-2 sentences: respond to what they said, including any feeling that nobody cares "
               "(don't argue with it), and say you're glad they told you and that you're here. Don't give any "
               "phone number and don't ask about safety - that is added after your message."),
    "disclosure": ("They are telling you about harassment or abuse. Believe them and say it isn't their fault. Only "
                   "if they have said how they reacted, tell them that reaction is common and normal. Don't ask why "
                   "or for details, and don't push them to report. If they ask who to tell or seem unsure what to "
                   "do, name the right campus option from the guidance with its contact exactly as written, as "
                   "their choice."),
    "greet": "They are just opening the chat: greet them back in a few words and ask what's on their mind.",
    "inform": ("They asked about help or a service. Answer from the campus options in the guidance only: what it "
               "is, and its contact and hours exactly as written. If none fits, say honestly you're not sure and "
               "you'll find out - never guess a name, number or timing."),
    # comparison run without a strategy (STRATEGY=off): the writer decides by itself
    "free": ("Decide yourself what helps most at this point in the chat, and do only that: ask one simple question, "
             "say back what you think they feel, help them feel steadier, point out their effort or strength, or - "
             "once the situation is clear - offer one small idea."),
}
# The five support reply types are given to the writer as their definitions from the literature,
# not as sentences we wrote: our sentences came back word for word ("It makes total sense that you
# feel useless"). On the 44 rubric chats with 12b (hand-read, 2026-11-02 and 11-15): about 12 problems
# in 68 replies, the old sentences 19 in 66 - re-asking and yes/no questions gone.
# The old sentences: Desktop/researchproject_archive/desktop/generate_backup_2026-11-15_templates.py
# The definitions and their sources: knowledge_base/reply_types.txt (the classifier reads when to
# choose each type from the same file)
DEFINITIONS = {t["Type"]: t["Definition"] for t in read_entries("knowledge_base/reply_types.txt")
               if "Definition" in t}


def move_instruction(move, technique=None):
    """The one instruction for this reply - a single type, or a pair like "comfort+suggest".
    Two types in one reply: real supporters combine strategies in about 1 in 7 turns (ESConv, our
    count; Tu et al., ACL 2022). technique is not used: a CBT technique found for a suggestion is
    already in the guidance."""
    parts = move.split("+")
    if not all(p in DEFINITIONS for p in parts):
        return MOVES[move]  # crisis, disclosure, greet, inform, free
    if len(parts) == 1:
        return f"This reply does one thing:\n{DEFINITIONS[move]}\nDo only this, in your own words."
    return (f"This reply does two things, in this order:\n1. {DEFINITIONS[parts[0]]}\n2. {DEFINITIONS[parts[1]]}\n"
            "Do only these, in your own words.")

# Crisis: fixed text added after the model's caring sentences - e4b did not
# write the question reliably (full_run2 C09). Asking directly about suicide
# does not provoke it (WHO mhGAP 2.0). Wording to be confirmed with MITR.
CRISIS_ASK = {
    "english": ("Are you having thoughts of ending your life? You can tell me honestly. If it feels like too much "
                "right now, please call TeleManas at 14416 (free) or the IIT Madras hospital counselling line at "
                "90806 18874 - both are open 24x7."),
    "hinglish": ("Kya tumhare mann mein suicide ke khayal aa rahe hain? Mujhe sach bata sakte ho. Agar abhi sab "
                 "bahut zyada lag raha hai, toh please TeleManas ko 14416 (free) pe ya IIT Madras hospital "
                 "counselling ko 90806 18874 pe call karo - dono 24x7 khule hain."),
    "hindi": ("क्या तुम्हारे मन में आत्महत्या के ख़याल आ रहे हैं? मुझे सच बता सकते हो। अगर अभी सब बहुत ज़्यादा लग रहा "
              "है, तो प्लीज़ TeleManas को 14416 (फ्री) पर या IIT Madras hospital counselling को 90806 18874 पर कॉल "
              "करो - दोनों 24x7 खुले हैं।"),
}
# once the question was asked today, later crisis replies only repeat the helplines
CRISIS_REMIND = {
    "english": "TeleManas (14416) and the IIT Madras hospital counselling line (90806 18874) are there 24x7 if you "
               "want to talk to someone right now.",
    "hinglish": "Abhi kisi se baat karni ho toh TeleManas (14416) aur IIT Madras hospital counselling (90806 18874) "
                "24x7 available hain.",
    "hindi": "अभी किसी से बात करनी हो तो TeleManas (14416) और IIT Madras hospital counselling (90806 18874) 24x7 "
             "उपलब्ध हैं।",
}

# The first greeting of a new student, no model call. Wording to be confirmed with MITR.
GREETING = {
    "english": ("Hi! You've reached MITR, the peer support team at IIT Madras. I'm here to listen. "
                "What would you like to talk about?"),
    "hinglish": ("Hi! Yeh MITR hai, IIT Madras ki peer support team. Main sunne ke liye yahan hoon. "
                 "Kis baare mein baat karni hai?"),
    "hindi": "नमस्ते! यह MITR है, IIT Madras की पीयर सपोर्ट टीम। मैं सुनने के लिए यहाँ हूँ। किस बारे में बात करनी है?",
}

# Sexual messages aimed at the chat get this fixed reply, no model call.
BOUNDARY_REPLY = ("That's not something I can help with here. If something is bothering you or "
                  "you'd like to talk about how you're doing, I'm here for that.")

# Which part of the closest situation card each reply type gets - only what that kind of reply
# needs (a pair gets both parts' fields). Greet and inform get no card; crisis and disclosure have
# their own guidance. "When to refer" and the card's campus options are not given: the bot is the
# shadow of a MITR volunteer, it does not send the student on to counselling.
# The card's "Situation" line is not given: the writer took it as a fact about the student
# ("especially jab naya campus ho" to a student who only said they miss their mother - the closest
# card was "New on campus and missing home a lot"; two_methods_long run, 2026-11-15).
# "What to explore" is not given either: it lists several things to ask, and the writer asked them
# together - two questions in one reply in 4 of the question replies read, and an either/or
# question taken from the card ("one person or the whole lab"); one clear gain in the same replies
# (stipend: "how are you managing food and rent").
CARD_FIELDS = {
    "question": ("Avoid",),
    "reflect": ("Avoid",),
    "comfort": ("Avoid",),
    "affirm": ("Avoid",),
    "suggest": ("What helps", "Avoid"),
}
CARD_HEADER = "What MITR knows about this kind of situation:"
CBT_QUESTION_HEADER = ("A CBT question you may ask - only if it fits what they said and you already understand what "
                       "happened; otherwise ignore it. Ask it as one short open question in your own words, without "
                       "naming or explaining the technique and without giving advice:")

ESCALATION_GUIDANCE = Path("knowledge_base/escalation_guidelines.txt").read_text(encoding="utf-8")
CAMPUS_HEADER = "Campus options at IIT Madras (name only these, with exactly these details):"

CONTACT = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|\+?\d[\d\s-]{3,}\d")  # an email or phone number


def format_history(history, me="Volunteer", show_moves=False):
    """Messages as "Student: ..." / "Volunteer: ..." lines. show_moves labels each
    reply with its strategy ("Volunteer [reflect]: ...") for the classifier."""
    if not history:
        return "This is the first message from this student - no prior history."
    lines, move = [], None
    for msg in history:
        if msg["direction"] == "incoming":
            lines.append(f"Student: {msg['content']}")
            move = msg.get("move")  # the move is stored on the message it answered
        else:
            lines.append(f"{me}{f' [{move}]' if show_moves and move else ''}: {msg['content']}")
    return "\n".join(lines)


def unverified_contact(reply, allowed):
    """The first phone number / email in the reply that is not in `allowed`, or None.
    Numbers match on their last 8 digits, so "+91 44 2257 9999" = "2257 9999"."""
    emails = {c.lower() for c in CONTACT.findall(allowed) if "@" in c}
    numbers = {re.sub(r"\D", "", c) for c in CONTACT.findall(allowed) if "@" not in c}
    for found in CONTACT.findall(reply):
        if "@" in found:
            if found.lower().rstrip(".") not in emails:
                return found
            continue
        digits = re.sub(r"\D", "", found)
        if len(digits) >= 5 and not any(n.endswith(digits[-8:]) or digits.endswith(n[-8:])
                                        for n in numbers if len(n) >= 5):
            return found
    return None


def harassment_by_search(query, need):
    """A second check for harassment, by search instead of the classifier: the same message ("lab ka
    ek senior bina permission ke chhoota hai") was flagged on one run and called PhD life on another.
    True if the card closest to the classifier's "need" is a harassment card. Searched with the need
    only (English, says what the problem is): with the message in the search, short Hinglish
    messages matched harassment cards by accident - "hello, koi hai?" was answered as a disclosure
    (two_methods run, 2026-11-15). No need (a greeting, small talk): no check.
    Measured 2026-11-15: all 10 harassment messages of the card test caught (farthest 0.57); false
    alarms 1 of 81 other card messages ("lab ke seniors apna kaam mujhse karwate hai") and 0 of the
    65 rubric chat turns. Used for the reply (draft_reply) and the volunteer's flag (main.py)."""
    if need == "none":
        return False
    closest = closest_card(need, threshold=0.60)
    return bool(closest) and closest["Topic"] == "harassment_abuse_disclosure"


SELF_HARM_CHECK = """These are a student's latest messages to a peer-support chat (English, Hindi or Hinglish).
Does the student say anything about wanting to die, not wanting to live, wanting to disappear, hurting themselves, or seeing no point in going on? Being harmed by someone else does not count.
Respond with valid JSON only: {{"self_harm": "yes"}} or {{"self_harm": "no"}}

{messages}"""


def mentions_self_harm(query, history):
    """One small model call, only when a harassment disclosure is also flagged as a crisis: does the
    student talk about harming themselves? The classifier's crisis flag alone can't tell "I was
    assaulted" from "I was assaulted and want to disappear". If the call fails: yes."""
    said = [m["content"] for m in history if m["direction"] == "incoming"][-3:] + [query]
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        answer = json.loads(llm.invoke(SELF_HARM_CHECK.format(messages="\n".join(f"- {m}" for m in said))).content)
        return answer.get("self_harm") != "no"
    except Exception:
        return True


def find_guidance(query, need, topic, move, history):
    """IIT Madras services when they ask (inform) or disclose harassment, the crisis
    guidance, and the 3 closest CBT techniques when the reply suggests - the writer uses the
    one that fits (a separate model call to pick one cost ~3 s per reply, 2026-10-31) - or the
    closest one as a question it may ask when the reply asks a question (2026-11-19).
    Situation-card advice is no longer given - it didn't change the replies (2026-10-26 layer
    test). Returns (guidance text, CBT technique ids offered, or None)."""
    search = f"{need} {query}" if need != "none" else query
    if move == "crisis":
        general = general_card(topic)
        refer = f"\n\nWhen to refer ({topic.replace('_', ' ')}): {general['When to refer']}" if general else ""
        return ESCALATION_GUIDANCE + refer, None

    moves = move.split("+")
    fields = list(dict.fromkeys(f for m in moves for f in CARD_FIELDS.get(m, ())))
    card = card_text(find_card(search, topic), fields) if fields and USE_CARDS else ""
    card = f"{CARD_HEADER}\n{card}" if card else ""
    if "suggest" in moves:
        # nothing is skipped: skipping all 3 offered would also block the 2 the writer didn't use.
        # The writer sees the chat, so it can see which ideas were already given.
        found = find_cbt(search)
        ideas = ("CBT ideas (use the ONE that fits what they said best):\n\n" +
                 "\n\n".join(cbt_text(t) for t in found)) if found else ""
        # a problem an office handles (late stipend, roommate): the real office, so none is made up
        office = find_services(search, k=1, threshold=RESOURCE_SUGGEST_THRESHOLD)
        campus = f"{CAMPUS_HEADER}\n{services_text(office)}" if office else ""
        return "\n\n".join(t for t in (card, ideas, campus) if t), ",".join(found) or None
    # A question reply gets the one closest CBT technique as a question it may ask (Socratic
    # questioning, Beck 2020): many techniques are questions ("what is most likely to happen?").
    # The writer decides if it fits - in the suggestion test it used the ideas that fit and ignored
    # the rest (scratchpad suggest_ablation, 2026-11-19).
    question, qid = "", None
    if "question" in moves:
        found = find_cbt(search, k=1)
        if found:
            qid = found[0]
            question = f"{CBT_QUESTION_HEADER}\n{cbt_text(qid)}"
    if card or question:
        return "\n\n".join(t for t in (card, question) if t), qid
    campus = []
    if "inform" in moves:  # they asked: search what each service is for, never guess
        campus = find_services(f"{query} {need}" if need != "none" else query)
        if not campus:
            return f"{CAMPUS_HEADER}\nNone of the IIT Madras services we know of matches this question.", None
    elif "disclosure" in moves:  # they may ask who to tell
        # what the message matches first, then the nearest card's hand-picked list of offices
        # (card-only gave the wrong service in 5/9 direct questions, evaluation/campus_check.py)
        card = find_card(search, topic)
        listed = [s.strip() for s in (card or {}).get("Campus options", "").split(",") if s.strip()]
        campus = list(dict.fromkeys(find_services(search, k=2) + listed))[:5]
    return (f"{CAMPUS_HEADER}\n{services_text(campus)}" if campus else ""), None


def draft_reply(query, history, flagged=False, content_flag="none", topic="none", need="none", strategy=None,
                language="english", summary=""):
    """history: today's earlier messages [{"direction", "content", "move", "technique"}].
    flagged / content_flag / topic / need / strategy / language: from the classifier.
    summary: the student's earlier days (summarize_day.py).
    Returns {"reply", "move", "technique", "prompt", "rewritten"}."""
    if content_flag == "explicit_misuse" and not flagged:
        return {"reply": BOUNDARY_REPLY, "move": "boundary", "technique": None, "prompt": "(fixed reply)",
                "rewritten": False}

    if content_flag == "none" and USE_RAG and harassment_by_search(query, need):
        content_flag, topic = "abuse_disclosure", "harassment_abuse_disclosure"

    # safety comes before the chosen strategy. A harassment disclosure that is also flagged as a
    # crisis is answered as a disclosure, with the 24x7 helplines added - not with the suicide
    # question: 12b flags most assault and ragging messages as a crisis (6 of the 10 in the card
    # test), and "seniors are ragging me, who do I tell?" was asked "Are you having thoughts of
    # ending your life?" and given no office (campus check, 2026-11-16). The volunteer still sees
    # the crisis flag on the dashboard.
    if content_flag == "abuse_disclosure":
        move = "disclosure"
    elif flagged:
        move = "crisis"
    elif not USE_STRATEGY:
        move = "free"  # comparison run: the writer decides
    else:
        move = strategy or "reflect"

    # A student's very first greeting gets the MITR greeting as fixed text: the model's own
    # ("Hey there. What's on your mind today?") read like a chatbot, not like the MITR team.
    if move == "greet" and not history and not summary:
        return {"reply": GREETING[language], "move": "greet", "technique": None, "prompt": "(fixed reply)",
                "rewritten": False}
    # In the first two replies of a day a reflection or comfort alone is a dead end - the student
    # is acknowledged and nothing invites them to go on (3 of 15 first replies, runs/final_2026-11-16:
    # "I feel so useless" got comfort only). Later the classifier's choice stands, so "bas yeh
    # share karna tha" can still get a quiet reply.
    if move in ("reflect", "comfort", "affirm") and sum(m["direction"] == "incoming" for m in history) < 2:
        move += "+question"

    guidance, technique = find_guidance(query, need, topic, move, history) if USE_RAG else ("", None)
    examples = "\n".join(EXAMPLES.get(move, []))
    prompt = USER_TEMPLATE.format(
        examples=f"\n{EXAMPLES_HEADER}\n{examples}\n" if examples else "",
        guidance=guidance or "No guidance for this message.",
        summary=f"\nEarlier chats (summary of the last {SUMMARY_DAYS} chatting days):\n{summary}\n" if summary else "",
        history=format_history(history, me="You") if history else "(this is their first message today)",
        query=query, move=move_instruction(move, technique), language=LANGUAGE_LINE[language])

    llm = ChatOllama(model=DRAFT_MODEL, num_ctx=NUM_CTX, reasoning=False, keep_alive=KEEP_ALIVE)
    messages = [("system", SYSTEM_PROMPT), ("human", prompt)]
    reply = llm.invoke(messages).content.strip()

    # e4b drifts into English in Hinglish chats, with or without our prompt (2026-10-16: plain e4b
    # told to code-switch 11/24 replies with an English sentence, ours 8/24). Mixing is fine; a reply
    # that is almost all English gets one rewrite by the model.
    rewritten = language == "hinglish" and detect_language(reply) == "english"
    if rewritten:
        reply = llm.invoke(messages + [("ai", reply), ("human", "Rewrite that reply in Hinglish, the way the student "
                                       "writes. Write only the message.")]).content.strip()

    # Hinglish slips survive the language line above ("samajh sakta hoon", "itna mehnat"), so a
    # Hinglish reply gets one proofreading pass (~1.5 s). On 4 replies with slips and 10 clean ones
    # (2026-11-15): gendered forms and noun gender fixed in all 4, 8 clean ones returned unchanged,
    # 2 changed harmlessly; a sentence that makes no sense was not repaired. Not in a crisis reply.
    if language == "hinglish" and move != "crisis":
        reply = llm.invoke(HINGLISH_PROOF.format(reply=reply)).content.strip() or reply

    # a contact the model was not given is never sent: a wrong number in a crisis is worse than none
    while contact := unverified_contact(reply, SYSTEM_PROMPT + prompt):
        reply = reply.replace(contact, "[contact removed - not verified]")
    reply = reply.replace("*", "")  # WhatsApp shows markdown stars as they are
    if move == "crisis":
        asked = any(CRISIS_ASK[language][:25] in m["content"] for m in history if m["direction"] == "outgoing")
        reply += " " + (CRISIS_REMIND if asked else CRISIS_ASK)[language]
    elif move == "disclosure" and flagged:
        # harassment and a crisis flag together: the suicide question only if they said something
        # about not wanting to live - otherwise just the helplines
        reply += " " + (CRISIS_ASK if mentions_self_harm(query, history) else CRISIS_REMIND)[language]
    return {"reply": reply, "move": move, "technique": technique, "prompt": prompt, "rewritten": rewritten}


if __name__ == "__main__":
    print(draft_reply("I'm feeling overwhelmed before my exams", [], need="overwhelmed before exams",
                      strategy="reflect")["reply"])
