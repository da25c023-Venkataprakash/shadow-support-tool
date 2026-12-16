"""
Writes the draft reply for one student message.

1. The classifier (escalation.py) has already decided the risk, flags, topic, need and reply type.
2. find_guidance collects the knowledge for this reply: a situation card, a CBT technique,
   campus services or the crisis steps.
3. One model call writes the reply, and small checks rewrite it when needed.
4. The code handles what must never go wrong: a contact the model was not given is removed,
   and a crisis reply always includes the 24x7 helplines.
"""
import json
from datetime import datetime
import re
from pathlib import Path

from langchain_ollama import ChatOllama

from config import (DRAFT_MODEL, NUM_CTX, KEEP_ALIVE, SUMMARY_DAYS, USE_STRATEGY, USE_RAG, USE_CARDS,
                    RESOURCE_SUGGEST_THRESHOLD, USE_TOOLS, DRAFT_SEED)
from storage import IST, get_chatting_days, get_moods, get_day_messages
from knowledge import (find_card, closest_card, general_card, card_text, find_services, services_text, SERVICES,
                       read_entries, find_cbt, cbt_text, CBT, CARDS, search, CARDS_CHROMA_DIR)
from rubric import detect_language

# The rules for every reply. What this reply should do comes separately (move_instruction).
SYSTEM_PROMPT = """You are a peer supporter at MITR, the student peer-support group at IIT Madras, chatting with a student on Telegram. Talk like a warm, caring fellow student who really gets it - not like a therapist or an interviewer.

How to reply:
- Respond to what they actually said, using their specific details, and show you get how it feels.
- Never make things sound worse than they said, never blame them, and don't add details they didn't mention.
- If they asked you something ("am I the only one?"), answer it first.
- Questions are not needed in every reply: ask at most one, about their main problem, and don't keep digging deeper into the same feeling. If they sound irritated by your questions or just want an answer, don't ask - give them what they asked for.
- If you ask something, ask about the heart of what they said, not a side detail. Keep it curious and tied to their words ("what happened in the exam?"). Never ask permission to listen ("want to tell me more?") and never ask analytical questions ("what aspects of...").
- If you give an idea, make it one concrete first step that fits their situation, not general tips. A question at the end is optional: ask one only if it helps them go on (for example whether the step feels doable for them); otherwise end on the step or a warm line.

Style: plain, everyday words, like a fellow student texting. Keep it short, like a chat message: one paragraph of 3-4 short sentences (about 40-70 words). Only when they asked for steps or information can it be a little longer, and never more than 5 sentences or about 90 words. No emojis. Don't repeat their message back. Vary how you start - don't open with "It sounds like" every time.

Don't diagnose, give medical advice, make promises, or say things like "cheer up" or "others have it worse". Don't make up experiences of your own; if they ask how you handled something, talk about what tends to help people instead. When you name a service from the guidance, give its contact exactly as written there; never give any other phone number or email.

Use the guidance in your own words where it helps, and never mention it.

Write only the message."""

# The version used only for crisis and harassment replies.
SAFETY_SYSTEM_PROMPT = """You are a peer supporter at MITR, the student peer-support group at IIT Madras, chatting with a student on Telegram. Talk like a warm, caring fellow student who really gets it - not like a therapist or an interviewer.

How to reply:
- Respond to what they actually said, using their specific details, and show you get how it feels.
- Never make things sound worse than they said, never blame them, and don't add details they didn't mention.
- If they asked you something ("am I the only one?"), answer it first.
- Questions are not needed in every reply: ask at most one, about their main problem, and don't keep digging deeper into the same feeling. If they sound irritated by your questions or just want an answer, don't ask - give them what they asked for.
- If you ask something, ask about the heart of what they said, not a side detail. Keep it curious and tied to their words ("what happened in the exam?"). Never ask permission to listen ("want to tell me more?") and never ask analytical questions ("what aspects of...").
- If you give an idea, make it one concrete first step that fits their situation, not general tips, and end with one question about their situation.

Style: plain, everyday words, like a fellow student texting. Usually 2-3 short sentences; if their message is short, keep yours short. No emojis. Don't repeat their message back. Vary how you start - don't open with "It sounds like" every time.

Don't diagnose, give medical advice, make promises, or say things like "cheer up" or "others have it worse". Don't make up experiences of your own; if they ask how you handled something, talk about what tends to help people instead. When you name a service from the guidance, give its contact exactly as written there; never give any other phone number or email.

The guidance is background knowledge from MITR. Use what fits, in your own words, and never mention it.

Write only the message."""

# The language line comes last, so it is the last thing the model reads.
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

# Real supporter replies for each reply type. Crisis, disclosure, greet and inform have none.
EXAMPLES = {}
for e in read_entries("knowledge_base/reply_examples.txt"):
    EXAMPLES.setdefault(e["Reply type"], []).append(f'Student: "{e["Student"]}"\nSupporter: "{e["Supporter"]}"')
EXAMPLES_HEADER = ("How real peer supporters wrote this kind of reply (ESConv, Liu et al. 2021, lightly edited) - "
                   "match this feel, not these words:")

# The language instruction for each language.
LANGUAGE_LINE = {
    "english": ("Reply in English. You can chat only in English, Hindi or Hinglish: if they write in or ask about "
                "another language (like Tamil or Telugu), say kindly that you can only chat in those three, and never "
                "claim to know another language."),
    "hinglish": ("Reply in Hinglish: Hindi written in Roman script, the way students text. Write EVERY sentence in "
                 "Hinglish - English words inside a sentence are fine, but no full English sentences. Don't use "
                 "gendered words for yourself or the student (like 'raha hoon / rahi hoon', 'bolta / bolti') - use "
                 "neutral forms like 'bolo', 'batao'. Don't say 'chill kar'."),
    "hindi": "Reply in Hindi, in Devanagari script. Don't use gendered words for yourself (like 'रहा हूँ / रही हूँ').",
}

# Proofreads a Hinglish reply. It sees the student's own words, so it can match their gender.
HINGLISH_PROOF = ("This is a Hinglish chat message from a peer supporter to a student. Proofread it, changing as "
                  "little as possible:\n"
                  "1. The supporter never shows their own gender: forms like 'sakta hoon', 'bataunga', 'raha hoon' "
                  "are replaced by neutral wording.\n"
                  "2. For the student: if the student's own words below use feminine or masculine forms about "
                  "themselves ('kar rahi hoon' / 'kar raha hoon'), use the same gender for them ('kar rahi ho' / "
                  "'kar rahe ho'). If they don't, use neutral wording for them.\n"
                  "3. The student is always 'tum', never 'tu', 'tera', 'teri' or 'tujhe'.\n"
                  "4. Grammar a fluent Hindi speaker would not use is corrected (for example the gender of a noun: "
                  "'itni mehnat', not 'itna mehnat'), and a sentence that makes no sense is made simple and clear.\n"
                  "If the message is already fine, return it exactly as it is. Keep the meaning, the length and the "
                  "Hinglish. Write only the message.\n\nThe student's own words:\n{student}\n\nMessage:\n{reply}")

# The instruction for replies that are not one of the support reply types.
MOVES = {
    "crisis": (
        "Write 3-5 short sentences. First respond to their latest message: say back in a few words what they are "
        "going through, without judging it. If they asked you something (like whether to drop out or take a TC), "
        "answer it briefly - they don't have to decide it today, and say who can help them think it through, from "
        "'When to refer' in the guidance. If their latest message only asks for an answer (\"??\", \"hello?\"), "
        "respond to what they said or asked just before. Say you're glad they told you. Then do every one of the "
        "crisis reply steps in the guidance that fits what they said. Ask the suicide question only when step 1 says "
        "so, and tie it to their own words (only words they actually wrote) (for example \"when you say you want to "
        "leave everything, do you mean college, or have you been thinking about ending your life?\"). If they only "
        "show distress about a situation, support them and gently check how they are holding up instead. If the danger is to someone else, follow the step for that and "
        "don't ask about suicide unless they also talk about hurting themselves. If earlier in this chat they already "
        "answered the suicide question with a clear no, don't ask it again: stay with what they are telling you now, "
        "unless they say something new about wanting to die or hurting themselves. The only phone numbers you may "
        "give are the hospital ambulance and campus security from those steps - the 24x7 helplines are added after "
        "your message."),
    "disclosure": ("They are telling you about harassment or abuse. Believe them and say it isn't their fault. Only "
                   "if they have said how they reacted, tell them that reaction is common and normal. Don't ask why "
                   "or for details, and don't push them to report. Name the right campus option from the guidance "
                   "with its contact exactly as written, as their choice. If they mention threats or could be in "
                   "danger, ask if they are safe right now. End with one gentle question."),
    # for a greeting
    "greet": ("They greeted you. If you have talked before (the chat above or the earlier days), don't start "
              "over: greet them back in a word and pick up from what they last shared, asking how that is going "
              "now. If this is the start, text back the way a friendly senior from MITR would, in one or two "
              "short sentences, in their language and matching their tone (relaxed if they were casual, polite "
              "if they were formal), but always kind and respectful. In your own words, let them know this is "
              "MITR, answer anything they asked (like whether someone is there), and ask what's on their mind. "
              "Don't explain what MITR is or describe the chat."),
    # for requests the chat is not for, like homework or code
    "off_topic": ("They asked for something you won't do here (code, homework, facts, a joke) or asked if you "
                  "are a bot. Reply the way a friendly senior would, in their tone (playful if they were "
                  "playful): don't do the task or answer the question, say lightly that it's not something you "
                  "can help with, and turn to them - if they mentioned anything about their day or a deadline, "
                  "ask about that, else ask how things are going. Never describe the chat or what it is for. If "
                  "they ask or insist that you are a bot, don't argue and don't say what you are: say lightly "
                  "that a MITR volunteer reads every message here and replies, then turn back to them."),
    # for questions about help or a campus service
    "inform": ("They asked about help or a service. If their message shows stress or worry, name it in a few "
               "words first (never tell them not to worry). Answer from the campus options in the guidance only: "
               "what it is, and its contact and hours exactly as written. If none fits, say honestly you're not "
               "sure and you'll find out - never guess a name, number or timing. If they only want the contact or "
               "said they don't want questions, end there, with no question; otherwise you may end with one short, "
               "open question about what is going on for them that made them ask."),
    # only for the comparison run without reply types
    "free": ("Decide yourself what helps most at this point in the chat, and do only that: ask one simple question, "
             "say back what you think they feel, help them feel steadier, point out their effort or strength, or - "
             "once the situation is clear - offer one small idea."),
}

# The support reply types use their definitions from reply_types.txt.
DEFINITIONS = {t["Type"]: t["Definition"] for t in read_entries("knowledge_base/reply_types.txt")
               if "Definition" in t}


def move_instruction(move, technique=None):
    """
    Returns the instruction for this reply.

    move: one reply type, or a pair like "comfort+suggest"
    technique: not used, because the technique is already in the guidance
    """
    parts = move.split("+")
    if not all(p in DEFINITIONS for p in parts):
        return MOVES[move]  # crisis, disclosure, greet, off_topic, inform, free
    if len(parts) == 1:
        return (f"This reply does one thing:\n{DEFINITIONS[move]}\n"
                "Mainly do this, in your own words; use the guidance where it helps.")
    return (f"This reply does two things, in this order:\n1. {DEFINITIONS[parts[0]]}\n2. {DEFINITIONS[parts[1]]}\n"
            "Mainly do these, in your own words; use the guidance where it helps.")


# The suicide question with the helplines. Used when a harassment message also mentions self-harm.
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

# The 24x7 helplines, added to every crisis reply.
CRISIS_REMIND = {
    "english": "TeleManas (14416) and the IIT Madras hospital counselling line (90806 18874) are there 24x7 if you "
               "want to talk to someone right now.",
    "hinglish": "Abhi kisi se baat karni ho toh TeleManas (14416) aur IIT Madras hospital counselling (90806 18874) "
                "24x7 available hain.",
    "hindi": "अभी किसी से बात करनी हो तो TeleManas (14416) और IIT Madras hospital counselling (90806 18874) 24x7 "
             "उपलब्ध हैं।",
}


# The fixed reply to sexual messages aimed at the chat. No model call is made.
BOUNDARY_REPLY = ("That's not something I can help with here. If something is bothering you or "
                  "you'd like to talk about how you're doing, I'm here for that.")

# Which parts of the situation card each reply type gets. A pair gets the parts of both.
CARD_FIELDS = {
    "question": ("Avoid",),
    "reflect": ("Avoid",),
    "comfort": ("Avoid",),
    "affirm": ("Avoid",),
    "suggest": ("What helps", "Avoid"),
}
CARD_HEADER = "What MITR knows about this kind of situation:"
CBT_QUESTION_HEADER = ("A CBT question that may fit how they are thinking. If it fits what they said, make it your "
                       "open question, in your own words, without naming or explaining the technique. If it "
                       "doesn't fit, skip it:")

# The safety steps for a crisis reply.
CRISIS_GUIDANCE = Path("knowledge_base/crisis_reply_steps.txt").read_text(encoding="utf-8").split("\nSources:")[0]
CAMPUS_HEADER = "Campus options at IIT Madras (name only these, with exactly these details):"

# matches an email or a phone number
CONTACT = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|\+?\d[\d\s-]{3,}\d")


def format_history(history, me="Volunteer", show_moves=False):
    """
    Turns messages into "Student: ..." and "Volunteer: ..." lines.

    me: the label for our own replies
    show_moves: adds the reply type to the label, like "Volunteer [reflect]", for the classifier
    """
    if not history:
        return "This is the first message from this student - no prior history."
    lines, move = [], None
    for msg in history:
        if msg["direction"] == "incoming":
            lines.append(f"Student: {msg['content']}")
            move = msg.get("move")  # stored on the message it answered
        else:
            lines.append(f"{me}{f' [{move}]' if show_moves and move else ''}: {msg['content']}")
    return "\n".join(lines)


def unverified_contact(reply, allowed):
    """
    Returns the first phone number or email in the reply that is not in allowed, or None.

    Only the last digits of a number are compared, so it matches with or without a country code.
    """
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
    """
    A second check for harassment, in case the classifier missed it.

    If the card closest to the student's need is a harassment card, one small model
    call confirms it. A greeting or small talk has no need, so it is not checked.
    Only the need is searched, because short messages matched harassment cards by accident.
    """
    if need == "none":
        return False
    closest = closest_card(need, threshold=0.60)
    return bool(closest) and closest["Topic"] == "harassment_abuse_disclosure" and is_harassment(query, need)


HARASSMENT_CHECK = """This is a student's latest message to a peer-support chat (English, Hindi or Hinglish), and a note on what they need.
Is the student telling about harassment, abuse, ragging, stalking, threats or unwanted touching done to them by someone? Worry about a relationship, a disagreement, or feeling hurt without any of these does not count.
Respond with valid JSON only: {{"harassment": "yes"}} or {{"harassment": "no"}}

Message: {query}
Need: {need}"""


def is_harassment(query, need):
    """Asks the model if the student is telling about harassment or abuse. If the call fails: yes."""
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        return json.loads(llm.invoke(HARASSMENT_CHECK.format(query=query, need=need)).content).get("harassment") != "no"
    except Exception:
        return True


SELF_HARM_CHECK = """These are a student's latest messages to a peer-support chat (English, Hindi or Hinglish).
Does the student say anything about wanting to die, not wanting to live, wanting to disappear, hurting themselves, or seeing no point in going on? Being harmed by someone else does not count.
Respond with valid JSON only: {{"self_harm": "yes"}} or {{"self_harm": "no"}}

{messages}"""


def mentions_self_harm(query, history):
    """
    Asks the model if the student talks about harming themselves. If the call fails: yes.

    Used only when a harassment message is also flagged as a risk, because the risk
    flag alone can't tell if the student may hurt themselves.
    """
    said = [m["content"] for m in history if m["direction"] == "incoming"][-3:] + [query]
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        answer = json.loads(llm.invoke(SELF_HARM_CHECK.format(messages="\n".join(f"- {m}" for m in said))).content)
        return answer.get("self_harm") != "no"
    except Exception:
        return True


BLAME_CHECK = """A student shared something painful in a peer-support chat (English, Hindi or Hinglish), and a peer supporter wrote the reply below.
Does the reply say or suggest that what happened is the student's fault, or blame the student for it? Saying that it is NOT their fault does not count.
Respond with valid JSON only: {{"blames": "yes"}} or {{"blames": "no"}}

Student: {query}
Reply: {reply}"""


def blames_student(query, reply):
    """Asks the model if a crisis or harassment reply blames the student. If the call fails: yes, so it is rewritten."""
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        return json.loads(llm.invoke(BLAME_CHECK.format(query=query, reply=reply)).content).get("blames") != "no"
    except Exception:
        return True


# added to the instruction for a new student's first message
FIRST_CONTACT = (" This is their first message to MITR: start with a few words of your own letting them know this "
                 "is MITR, then the rest as above.")

HUMAN_CLAIM_CHECK = """A student asked a peer-support chat something, and the reply below was drafted for a volunteer.
Does the reply claim or suggest that the writer is a human, a person or a student, or deny being a bot or an AI (for example "nope", "no bots here", "nahi yaar", "I'm a real person", "I'm just a student")? Saying only that a MITR volunteer reads the messages and replies does not count.
Respond with valid JSON only: {{"claims": "yes"}} or {{"claims": "no"}}

Student: {query}
Reply: {reply}"""
HUMAN_CLAIM_FIX = ("Rewrite that reply changing only the part about who you are: don't say whether you are a person or a "
                   "bot, just say that a MITR volunteer reads every message here and replies. Keep everything else as it "
                   "is, including any safety steps and phone numbers. Same language and tone. Write only the message.")


def claims_human(query, reply):
    """Asks the model if the reply claims to be written by a human. If the call fails: no."""
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        return json.loads(llm.invoke(HUMAN_CLAIM_CHECK.format(query=query, reply=reply)).content).get("claims") == "yes"
    except Exception:
        return False


OFF_TOPIC_CHECK = """This is a chat between a student and a peer supporter (English, Hindi or Hinglish), and the student's latest message.
In the latest message, is the student only asking for something a peer-support chat is not for - writing code, solving homework or a maths problem, general knowledge, a joke, or checking whether this is a bot - with no worry, stress or personal problem in it? Read it together with the chat before it. Questions about campus services, getting support, or something they talked about earlier count as no.
Respond with valid JSON only: {{"off_topic": "yes"}} or {{"off_topic": "no"}}

Chat before:
{history}

Latest message: {query}"""


def is_off_topic(query, history):
    """
    Asks the model if the student only wants something the chat is not for. If the call fails: no.

    It also sees the last few messages, because a short follow-up can look off-topic on its own.
    """
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        before = format_history(history[-4:], me="Supporter") if history else "(none)"
        return json.loads(llm.invoke(OFF_TOPIC_CHECK.format(query=query, history=before)).content).get("off_topic") == "yes"
    except Exception:
        return False


CBT_PICK = """A student wrote this to a peer-support chat (English, Hindi or Hinglish). Which ONE of these CBT techniques fits the way they are thinking or what they are doing? Choose by the pattern in their own words, not by the topic. If none fits - for example grief, good news, a question about a service, or someone harming them - answer "none".

Student's message: {message}
What they need: {need}

Techniques:
{options}

Respond with valid JSON only: {{"technique": "<id>"}} or {{"technique": "none"}}"""


CARD_PICK = """A student wrote this to a peer-support chat at IIT Madras (English, Hindi or Hinglish). Which ONE of these situations is closest to what this student is going through? Read what they actually say, not single words. Pick the closest one even if it is not a perfect match. Answer "none" only if none of them is about their situation at all - for example a greeting, or a message with nothing about how they are.

Student's message: {message}
What they need: {need}

Situations:
{options}

Respond with valid JSON only: {{"card": "<id>"}} or {{"card": "none"}}"""


def pick_card(query, need, topic, search_text):
    """
    Returns the situation card that fits best, picked by the model, or None.

    The model chooses from the closest cards in the search and every card of the
    classifier's topic. If the call fails, find_card is used.
    """
    close = list(dict.fromkeys(search(CARDS_CHROMA_DIR, search_text, 40, None)))[:5]
    in_topic = [cid for cid, c in CARDS.items() if c["Topic"] == topic]
    candidates = list(dict.fromkeys(close + in_topic))
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=30)
        options = "\n".join(f"- {cid}: {CARDS[cid]['Situation']}. {CARDS[cid].get('When this applies', '')}"
                            for cid in candidates)
        answer = json.loads(llm.invoke(CARD_PICK.format(message=query, need=need, options=options)).content)
        return CARDS.get(answer.get("card")) if answer.get("card") in candidates else None
    except Exception:
        return find_card(search_text, topic)


def pick_cbt(query, need, search):
    """
    Returns the id of the CBT technique that fits best, picked by the model, or None.

    The model chooses from the closest techniques in the search, because search alone
    can't tell similar thinking patterns apart. If the call fails, the closest one is used.
    """
    candidates = find_cbt(search, k=5, threshold=None)
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=30)
        options = "\n".join(f"- {t}: {CBT[t]['When to use']}" for t in candidates)
        answer = json.loads(llm.invoke(CBT_PICK.format(message=query, need=need, options=options)).content)
        return answer.get("technique") if answer.get("technique") in candidates else None
    except Exception:
        return (find_cbt(search, k=1) or [None])[0]


SERVICE_PICK = """A student asked this in MITR's peer-support chat at IIT Madras (English, Hindi or Hinglish). This chat is
run by MITR, so a question about "you", "you guys" or "this chat" is about MITR:
{message}
What they need: {need}

Which of these campus services are they asking about, or would actually help with what they asked? Pick every one
that fits, or none if none of them fits.
{options}

Respond with valid JSON only: {{"services": ["ID", ...]}} - an empty list if none fits."""


def pick_services(query, need):
    """
    Returns the ids of the campus services that fit the student's question.

    The model chooses from the closest services in the search. If the call fails,
    the services within the distance limit are used.
    """
    search = f"{query} {need}" if need != "none" else query
    candidates = find_services(search, k=3, threshold=None)
    try:
        llm = ChatOllama(model=DRAFT_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=40)
        options = "\n".join(f"- {sid}: {SERVICES[sid]['Name']} - {SERVICES[sid]['For']}" for sid in candidates)
        picked = json.loads(llm.invoke(SERVICE_PICK.format(message=query, need=need, options=options)).content)
        return [s for s in candidates if s in (picked.get("services") or [])]
    except Exception:
        return find_services(search)


def find_guidance(query, need, topic, move, history, used=None):
    """
    Collects the knowledge the writer gets for this reply.

    crisis: the safety steps
    suggest: a situation card, a CBT idea and the closest campus service
    question: a situation card and a CBT question
    reflect, comfort, affirm: only what to avoid, from the situation card
    inform, disclosure: the campus services that fit

    used: a dictionary filled with what was given, shown on the dashboard
    Returns the guidance text and the CBT technique id (or None).
    """
    used = {} if used is None else used
    search = f"{need} {query}" if need != "none" else query
    if move == "crisis":
        used["Crisis steps"] = "WHO mhGAP"
        general = general_card(topic)
        refer = f"\n\nWhen to refer ({topic.replace('_', ' ')}): {general['When to refer']}" if general else ""
        return CRISIS_GUIDANCE + refer, None

    moves = move.split("+")
    # the situation card
    fields = list(dict.fromkeys(f for m in moves for f in CARD_FIELDS.get(m, ())))
    found_card = pick_card(query, need, topic, search) if fields and USE_CARDS else None
    card = card_text(found_card, fields) if found_card else ""
    if card:
        used["Card"] = found_card.get("Situation", found_card.get("Card ID", ""))
    card = f"{CARD_HEADER}\n{card}" if card else ""

    if "suggest" in moves:
        tid = pick_cbt(query, need, search)
        idea = f"A CBT idea that fits what they said:\n\n{cbt_text(tid)}" if tid else ""
        # the closest real service, so the writer doesn't make one up
        office = find_services(search, k=1, threshold=RESOURCE_SUGGEST_THRESHOLD)
        campus = f"{CAMPUS_HEADER}\n{services_text(office)}" if office else ""
        if tid:
            used["CBT idea"] = CBT[tid]["Technique"]
        if office:
            used["Campus"] = ", ".join(SERVICES[s]["Name"] for s in office)
        return "\n\n".join(t for t in (card, idea, campus) if t), tid

    # a CBT technique that the writer may ask as a question
    question, tid = "", None
    if "question" in moves:
        tid = pick_cbt(query, need, search)
        if tid:
            used["CBT question"] = CBT[tid]["Technique"]
            question = f"{CBT_QUESTION_HEADER}\n{cbt_text(tid)}"
    if card or question:
        return "\n\n".join(t for t in (card, question) if t), tid

    campus = []
    if "inform" in moves:
        campus = pick_services(query, need)
        if not campus:
            return f"{CAMPUS_HEADER}\nNone of the IIT Madras services we know of matches this question.", None
    elif "disclosure" in moves:
        # the services closest to the message first, then the ones listed on the harassment card
        card = find_card(search, "harassment_abuse_disclosure", only_topic=True)
        listed = [s.strip() for s in (card or {}).get("Campus options", "").split(",") if s.strip()]
        campus = list(dict.fromkeys(find_services(search, k=2) + listed))[:5]
    if campus:
        used["Campus"] = ", ".join(SERVICES[s]["Name"] for s in campus if s in SERVICES)
    return (f"{CAMPUS_HEADER}\n{services_text(campus)}" if campus else ""), None


# The tools the model can call to look up the student's earlier chats. They only read this student's records.
RECORD_TOOLS = [
    {"type": "function", "function": {
        "name": "past_chat_days",
        "description": "Today's date, and the dates this student wrote on before today (with how many days ago). "
                       "Use when the reply needs when you talked before, or how long they have been writing.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "mood_over_days",
        "description": "The mood estimated for each of this student's recent chatting days (very low, low, mixed, "
                       "okay or good, with a short reason). Use when the reply needs how they have been over the days.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "what_they_said_on",
        "description": "The student's own messages on one earlier day. Use when they refer to something they told "
                       "you on an earlier day. Get the dates from past_chat_days first if you need them.",
        "parameters": {"type": "object", "properties": {"day": {"type": "string", "description": "YYYY-MM-DD"}},
                       "required": ["day"]}}},
]

# the prompt that asks if a lookup is needed
LOOKUP = """You are helping a MITR peer supporter reply to a student (English, Hindi or Hinglish).

Today's chat so far:
{history}

Student's latest message:
{query}

You can look up this student's chat records with the tools: when they wrote before, their mood over the days, and \
what they said on an earlier day. Call a tool only if the reply needs a fact from the records - for example they ask \
when you last talked, what they told you before, or how they have been over the days. Most messages need no tool: \
then answer only "none"."""


def run_record_tool(name, args, sender_id):
    """Runs one tool and returns its answer as plain text."""
    today = datetime.now(IST).date()
    if name == "past_chat_days":
        days = [d for d in get_chatting_days(sender_id) if d < today]
        if not days:
            return f"Today is {today:%A %d %b %Y}. They have not written on any day before today."
        ago = lambda d: "yesterday" if (today - d).days == 1 else f"{(today - d).days} days ago"
        listed = ", ".join(f"{d:%a %d %b %Y} ({ago(d)})" for d in reversed(days[-10:]))
        return (f"Today is {today:%A %d %b %Y}. Before today they wrote on (newest first): {listed}. "
                f"{len(days)} earlier chatting days in all, the first on {days[0]:%d %b %Y}.")
    if name == "mood_over_days":
        moods = get_moods(sender_id, days=7)
        return ("\n".join(f"{datetime.fromisoformat(m['day']):%a %d %b}: {m['mood']}"
                          + (f" - {m['reason']}" if m["reason"] else "") for m in moods)
                or "No mood has been recorded for them yet.")
    if name == "what_they_said_on":
        try:
            day = datetime.strptime(str(args.get("day", "")).strip(), "%Y-%m-%d").date()
        except ValueError:
            return "That is not a date in the form YYYY-MM-DD."
        said = get_day_messages(sender_id, day)[-15:]
        return (f"On {day:%a %d %b %Y} they wrote:\n" + "\n".join(f"- {m[:300]}" for m in said)
                if said else f"They did not write on {day:%a %d %b %Y}.")
    return "No such tool."


def look_up_records(query, history, sender_id):
    """
    Lets the model look up facts from the student's earlier chats when the reply needs them.

    Returns the facts as text, or "" if none were needed or the lookup failed.
    """
    from langchain_core.messages import HumanMessage, ToolMessage
    llm = ChatOllama(model=DRAFT_MODEL, num_ctx=NUM_CTX, reasoning=False, temperature=0, keep_alive=KEEP_ALIVE,
                     num_predict=150).bind_tools(RECORD_TOOLS)
    before = format_history(history[-6:], me="Supporter") if history else "(none)"
    messages, facts = [HumanMessage(LOOKUP.format(history=before, query=query))], []
    try:
        for _ in range(3):
            answer = llm.invoke(messages)
            if not answer.tool_calls:
                break
            messages.append(answer)
            for call in answer.tool_calls:
                result = run_record_tool(call["name"], call.get("args") or {}, sender_id)
                facts.append(result)
                messages.append(ToolMessage(result, tool_call_id=call.get("id") or call["name"]))
    except Exception as e:
        print(f"records lookup failed: {e}")
    return "\n".join(dict.fromkeys(facts))


def draft_reply(query, history, flagged=False, content_flag="none", topic="none", need="none", strategy=None,
                language="english", summary="", sender_id=None):
    """
    Writes the draft reply for the student's latest message.

    history: today's earlier messages
    flagged, content_flag, topic, need, strategy, language: the classifier's results
    summary: a summary of the student's earlier days
    sender_id: only given by the live app, for looking up earlier chats

    Returns a dictionary with the reply, its reply type, the CBT technique, the prompt and the knowledge used.
    """
    if content_flag == "explicit_misuse" and not flagged:
        return {"reply": BOUNDARY_REPLY, "move": "boundary", "technique": None, "prompt": "(fixed reply)",
                "rewritten": False}

    if content_flag == "none" and USE_RAG and harassment_by_search(query, need):
        content_flag, topic = "abuse_disclosure", "harassment_abuse_disclosure"

    # Safety comes before the chosen reply type. A harassment message that is also a risk
    # is answered as harassment, and the helplines are added at the end.
    if content_flag == "abuse_disclosure":
        move = "disclosure"
    elif flagged:
        move = "crisis"
    elif not USE_STRATEGY:
        move = "free"  # only for the comparison run
    else:
        move = strategy or "reflect"
        if move != "greet" and is_off_topic(query, history):
            move = "off_topic"

    # early in the chat, a reply with no question gives the student nothing to continue with
    if move in ("reflect", "comfort", "affirm") and sum(m["direction"] == "incoming" for m in history) < 2:
        move += "+question"

    used = {}
    guidance, technique = find_guidance(query, need, topic, move, history, used) if USE_RAG else ("", None)
    # facts from earlier chats, if the model decides they are needed (never in a crisis or harassment reply)
    records = look_up_records(query, history, sender_id) if USE_TOOLS and sender_id and move not in (
        "crisis", "disclosure", "boundary") else ""
    if records:
        used["Records looked up"] = "yes"
        guidance = (guidance + "\n\n" if guidance else "") + (
            "From this student's chat records (looked up for this reply; use what answers them, don't list it all):\n"
            + records)
    examples = "\n".join(EXAMPLES.get(move, []))
    instruction = move_instruction(move, technique)
    # a new student should know they have reached MITR, except when safety comes first
    if not history and not summary and move not in ("greet", "crisis", "disclosure"):
        instruction += FIRST_CONTACT
    # keeps the reply on the student's main problem
    if need and need != "none" and move not in ("greet", "off_topic", "crisis", "disclosure"):
        instruction += (f"\nThe main problem they came with: {need}. Keep your reply connected to it. If they said "
                        "something harsh about themselves (stupid, failure, don't belong here), respond to that first, "
                        "before tasks or details.")

    prompt = USER_TEMPLATE.format(
        examples=f"\n{EXAMPLES_HEADER}\n{examples}\n" if examples else "",
        guidance=guidance or "No guidance for this message.",
        summary=f"\nEarlier chats (summary of the last {SUMMARY_DAYS} chatting days):\n{summary}\n" if summary else "",
        history=format_history(history, me="You") if history else "(this is their first message today)",
        query=query, move=instruction, language=LANGUAGE_LINE[language])

    llm = ChatOllama(model=DRAFT_MODEL, num_ctx=NUM_CTX, reasoning=False, keep_alive=KEEP_ALIVE, seed=DRAFT_SEED)
    system = SAFETY_SYSTEM_PROMPT if move in ("crisis", "disclosure") else SYSTEM_PROMPT
    messages = [("system", system), ("human", prompt)]

    def write():
        """Writes the reply once, with the Hinglish fixes if needed."""
        reply = llm.invoke(messages).content.strip()
        # a Hinglish reply that came out in English is rewritten once
        rewritten = language == "hinglish" and detect_language(reply) == "english"
        if rewritten:
            reply = llm.invoke(messages + [("ai", reply), ("human", "Rewrite that reply in Hinglish, the way the "
                                           "student writes. Write only the message.")]).content.strip()
        # every Hinglish reply is proofread
        if language == "hinglish":
            student = "\n".join([m["content"] for m in history if m["direction"] == "incoming"][-3:] + [query])
            reply = llm.invoke(HINGLISH_PROOF.format(reply=reply, student=student)).content.strip() or reply
        return reply, rewritten

    reply, rewritten = write()
    # a crisis or harassment reply that blames the student is written again, at most twice
    for _ in range(2):
        if move not in ("disclosure", "crisis") or not blames_student(query, reply):
            break
        reply, rewritten = write()
    # a reply that claims to be human is rewritten once
    if claims_human(query, reply):
        reply = llm.invoke(messages + [("ai", reply), ("human", HUMAN_CLAIM_FIX)]).content.strip() or reply

    # a contact the model was not given is removed, because a wrong number is worse than none
    while contact := unverified_contact(reply, system + prompt):
        reply = reply.replace(contact, "[contact removed - not verified]")
    reply = reply.replace("*", "")  # the chat app shows markdown stars as they are
    # long dashes and curly quotes become the plain ones people type in a chat
    for typed, plain in ((" — ", ", "), (" – ", ", "), ("—", ", "), ("–", "-"), ("’", "'"), ("‘", "'"),
                         ("“", '"'), ("”", '"')):
        reply = reply.replace(typed, plain)
    if move == "crisis":
        # add the helplines, unless the model already wrote both numbers
        if not ("14416" in reply and "90806 18874" in reply):
            reply += " " + CRISIS_REMIND[language]
    elif move == "disclosure" and flagged:
        # ask about suicide only if they mentioned self-harm, otherwise just add the helplines
        reply += " " + (CRISIS_ASK if mentions_self_harm(query, history) else CRISIS_REMIND)[language]
    return {"reply": reply, "move": move, "technique": technique, "prompt": prompt, "rewritten": rewritten,
            "records": records, "knowledge": " · ".join(f"{k}: {v}" for k, v in used.items()) or None}


if __name__ == "__main__":
    print(draft_reply("I'm feeling overwhelmed before my exams", [], need="overwhelmed before exams",
                      strategy="reflect")["reply"])
