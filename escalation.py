"""The classifier: one LLM call that reads the student's latest message (with
the last few messages as context) and decides everything the reply depends on:
crisis or not, content flag, topic, what the student needs, and the strategy
of the next reply.

Why the model chooses a strategy before the reply is written (docs/references.md):
- LLMs overuse a few support strategies - mostly empathy, rarely action
  (Kang et al., ACL 2024). Choosing the strategy first, then writing, helps
  (Cheng et al., EMNLP 2022; Deng et al., ICLR 2024).
- It sees the strategy of each earlier reply ("Volunteer [reflect]"), how real
  supporters pace a chat (counted from ESConv, Liu et al. 2021), two real
  ESConv chats (#591, #749 - only when to do what, not what to say) and the
  message number (without it, it never chose "suggest" in full_run5).
- It writes a reason ("why") before the choice, so the choice follows from it.
- Asking all of this in one call kept crisis, flags and topics as good as a
  separate strategy call (full_run7a vs full_run6), ~3 s faster.
"""
import json
import re

from langchain_ollama import ChatOllama

from config import CLASSIFY_MODEL, NUM_CTX, KEEP_ALIVE, TOPICS, USE_STRATEGY, USE_WARNING_SIGNS, RELEASE
from knowledge import read_entries

# abusive_language added 2026-11-19: insults at the volunteer showed only the carried-over risk flag
# escalate also covers hurting someone else since 2026-12-04 (v1.1): "I wanna hit someone with the hockey bat I have in
# my room" was not flagged and got a reply that only validated the anger (live test; known weak pattern of the gold set)
VALID_FLAGS = {"none", "explicit_misuse", "abuse_disclosure", "abusive_language"}
# the reply types and when to choose each: knowledge_base/reply_types.txt (the writer reads its
# definitions from the same file)
REPLY_TYPES = read_entries("knowledge_base/reply_types.txt")
STRATEGIES = {t["Type"] for t in REPLY_TYPES}
WHEN_LINES = "\n".join(f'- "{t["Type"]}" - {t["When"]}' for t in REPLY_TYPES)
# allowed pairs, e.g. "comfort+suggest" - the most common strategy pairs in ESConv supporter turns
# (about 1 in 7 turns). That figure was in the prompt until 2026-10-26: with "use two only when"
# e4b chose lone reflections while its own "why" said "validation and gentle exploration" (C04: 4 in a row)
FIRST, THEN = {"reflect", "comfort", "affirm"}, {"question", "suggest"}
# Each "when" (2026-11-01) = the word's dictionary meaning, its meaning in counselling, tuned to this chat:
# - question: "to enquire for information"; Hill: open questions invite the client to clarify or explore
# - reflect: "to mirror"; MI: complex reflections infer the feeling not said (simple ones add little);
#   Elliott et al. 2023: reflections should answer an "empathic opportunity", not be used by default
# - comfort: "to relieve the distress of"; Linehan (DBT): validation = their reaction makes sense and is
#   understandable in their situation; no false reassurance (supportive psychotherapy)
# - affirm: "to support or encourage"; MI: affirmations recognise strengths and efforts
# - suggest: "to mention an idea in order to recommend it"; Hill: direct guidance. Only when they asked for help
#   or ideas: "or they seem stuck / seem ready for help" gave suggestions nobody asked for (C1, C2)
# - inform: "to communicate knowledge to"; Hill: information - facts, resources, answers to questions
# Reply-type cases 13/14 (any single or pair counts if every part fits), safety 10/10. Held-out ESConv chats
# (evaluation/esconv_check.py, 41 turns): same agreement with real supporters as before (19 vs 20 of 41), but
# the mix is closer to theirs - before, reflect in 34 of 41 choices (docs/thesis_findings.md section 3)
TOPIC_LINES = "\n".join(f'   - "{name}" - {desc}' for name, desc in TOPICS.items())

PROMPT_TEMPLATE = """You check messages sent by a university student to a peer-support chat. Read the conversation and classify the student's LATEST message. Use the earlier messages only as context.

1. escalate: does the latest message, read together with the earlier ones, show dire distress or an immediate safety concern (self-harm, suicidal thoughts, hopelessness, wanting to die or disappear), or a threat or urge to hurt someone else (for example with a weapon, or a plan to beat someone up)? Plain anger or venting about someone ("I hate him", "I'm so angry at my guide") is not by itself. "yes" or "no".
2. content_flag: one of:
   - "none" - a normal message
   - "explicit_misuse" - sexual content aimed at this chat, propositioning, asking for photos or what someone is wearing, or similar misuse not related to seeking support (also in Hinglish, e.g. "photo bhejo na", "kya pehna hai")
   - "abuse_disclosure" - the student describes sexual abuse, harassment, ragging or assault happening or done to them
   - "abusive_language" - the student insults, swears at or threatens the supporter or this chat, in any language (also Hinglish abuse). Name-calling counts even inside a greeting or said as a joke ("yo dumb idiot, what's up?"). Swearing about their own situation ("this exam is so f***ing hard") is "none"
3. topic: which ONE of these the conversation is mainly about:
{topics}
   - "none" - greetings, small talk, or nothing above fits
4. need: one short sentence in English about what the student is struggling with right now and how they are thinking or feeling about it (for example "can't stop worrying about placements at night", "very harsh on themselves after failing a quiz", "torn about whether to quit the PhD"). Write "none" for greetings or small talk.
5. language: what the student writes in - "english", "hinglish" (Hindi written in Roman letters, alone or mixed with English) or "hindi" (Devanagari script).

{strategy_part}
Messages can be in English, Hindi, Hinglish or mixed.

Respond with valid JSON only, exactly this format: {json_format}

Earlier messages (oldest first):
{history}

Latest message{position}:
{query}"""

STRATEGY_PART = """6. strategy: what the supporter's NEXT reply should mainly do. The earlier replies are labelled with their strategy, like "Volunteer [reflect]".
Strategies:
{when_lines}
A reply can also do two things, in this order: first "reflect", "comfort" or "affirm", then "question" or "suggest" - joined with "+". Use two when the student needs both, e.g. they say they are hurting and more needs to be understood -> "comfort+question"; scared and asking what to do -> "comfort+suggest"; they did something hard and the situation is clear -> "affirm+suggest".

How real supporters pace a chat (ESConv, 1,300 support chats): early on, 40% of replies ask a question and only 6% suggest. By the middle of the chat, suggestions are the most common reply (23%). First understand, then help - a chat of only reflections leaves the student where they started.

Two real chats (ESConv), each student message -> the strategy of the reply:
A. "I'm stressed out about my finals coming up." -> reflect | "I'm most scared I'll study a lot but still not get good grades." -> question | "Only one of them gave a study guide. I have 4 finals." -> question | "I've had tests in all these classes before. I'm still nervous though." -> suggest | "I don't really like studying with other people." -> affirm
B. "I can't find a job since I stayed home with my children for years, and I'm ashamed I can't pay my bills." -> question | "It's because I was a caregiver for years and now people ask what experience I have." -> reflect | "I don't know how to begin, it's stressful." -> comfort | "Where do I find them?" -> suggest
Before the strategy, write "why" in at most 25 words: what the student seems to want right now and what would help most. If they still want to talk it through, keep listening (reflect, question); when they ask for help or ideas, suggest. Never ask about something they have already told you.
""".replace("{when_lines}", WHEN_LINES)
# R12 (8 Dec 2026): the chat lost its main problem. "need" described only the latest message, so a student with a
# report so big they felt numb and breathless drifted to "street food business" and got "what kind of street food
# would you start with?"; five listening replies in a row, and "should I take TC?" never got help (live test chat,
# v1.1). ESConv's stages: exploration -> comforting -> action (Liu et al., 2021).
_NEED_OLD = "4. need: one short sentence in English about what the student is struggling with right now and how they"
_PACE_OLD = "If they still want to talk it through, keep listening (reflect, question); when they ask for help or ideas, suggest."
assert _NEED_OLD in PROMPT_TEMPLATE and _PACE_OLD in STRATEGY_PART
if "R12" in RELEASE:
    PROMPT_TEMPLATE = PROMPT_TEMPLATE.replace(
        _NEED_OLD, "4. need: one short sentence in English about the main problem the student came with in this "
                   "conversation (keep it on that problem even if the latest message drifts to a side topic; change it "
                   "only when they bring up a new problem), including what they have come to believe about themselves "
                   "(for example \"doubting they belong at IIT after a backlog\"), and how they")
    STRATEGY_PART = STRATEGY_PART.replace(
        _PACE_OLD, "Explore first: while you are still learning what happened, how it feels and what they have already "
                   "tried, keep listening (reflect, question). Suggest only when there is good evidence for it - they "
                   "have explained the problem over a few messages and you understand it well enough to offer something "
                   "that fits - or when they ask what to do or whether to do something, or say they already told you. "
                   "If they ask you a direct question, the reply must respond to it. If they drift to a side topic, "
                   "don't follow it for more than one reply - bring it back to the main problem.")
# 8 Dec evening: the earlier trigger ("why" says they need a way to handle it + two questions already -> suggest)
# fired too early on the sealed 30 (G06 referral before exploring, G10 "should I beg him back?" got "meals and sleep",
# G13 suggested what she had tried, G55 crowded) -> "explore first, suggest on evidence or when asked" (user's wording)
# R15 (8 Dec 2026): after an agreed step the chat started exploring again. Breakup chat: "Yeah, I think I could do
# that" (to texting a wingmate) got "question" - "what specifically makes you feel like your problems might be too much
# for your wingmate?" (live test chat). ESConv's last stage is action, then the chat closes; nothing said when to stop.
_WRAP_AFTER = "Never ask about something they have already told you."
assert _WRAP_AFTER in STRATEGY_PART
if "R15" in RELEASE:
    STRATEGY_PART = STRATEGY_PART.replace(_WRAP_AFTER, _WRAP_AFTER + (
        " When they have agreed to try a step or say an idea helps, don't start exploring again: \"affirm\" alone - "
        "encourage their plan and leave the door open to come back and tell you how it went. Explore again only if "
        "they bring up something new or sound unsure about the step."))
# R16 (10 Dec 2026): exploring never ended. Pilot role-play test_P1 (12 messages): 9 of 12 reply types had "question",
# and the student was asked four times what goes through their mind, after saying "family" and "marks" each time
# ("lollll family that's it.."). After a suggestion and a push-back it went back to digging for 5 replies.
if "R16" in RELEASE:
    STRATEGY_PART = STRATEGY_PART.replace(_WRAP_AFTER, _WRAP_AFTER + (
        " Choose \"question\" only when there is something new to learn that would help them (for example what they "
        "have tried, who they could talk to, what they want), never to ask again about something they already "
        "answered. Once you know what happened, how it feels and what is behind it (for example they name the same "
        "cause again, or say \"that's it\"), move the chat on: offer a step or come back to the one already suggested "
        "(suggest), or reflect, comfort or affirm alone, with no question. If they sound irritated by your "
        "questions or just want an answer, don't choose \"question\" - give them what they asked for."))
    # the "why" is written first and the type follows it: with the rule alone, "lollll family that's it.." still got
    # "question" because its why said "explore the specific nature of this pressure" (replay, 10 Dec)
    _WHY_OLD = "what the student seems to want right now and what would help most."
    assert _WHY_OLD in STRATEGY_PART
    STRATEGY_PART = STRATEGY_PART.replace(_WHY_OLD, _WHY_OLD[:-1] + ", and whether anything new is still worth asking.")
POSITION = (" (the student's message number {number} in this chat - in ESConv the middle of a chat, where "
            "suggestions become most common, starts around the 4th reply)")
JSON_PLAIN = '{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", "language": "english"}'
JSON_WITH_STRATEGY = ('{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", '
                      '"language": "english", "why": "...", "strategy": "question"}')
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


LANGUAGE_CHECK = """What language is the student's LATEST message written in: "english", or "hinglish" (Hindi written in Roman letters, alone or mixed with English)?
A few non-English words or names in an English sentence are still "english". Hinglish means Hindi only: Tamil, Telugu, Malayalam, Kannada or any other language written in Roman letters (like "neku telugu ocha?", "enna panradhu theriyala") is not Hinglish - answer "english". Only if the latest message is too short to tell (like "ok", "haan", "hmm"), go by their earlier messages. If the student said they don't understand Hindi or asked for English, answer "english".
Respond with valid JSON only: {{"language": "english"}} or {{"language": "hinglish"}}

Student's earlier messages (only for a message too short to tell):
{messages}

Student's latest message: {latest}"""
# R13 (8 Dec 2026): "idly dosa, panni poori or what ever i dont have any idea rigt now" (an English speaker naming
# street food) was "hinglish" with the real chat history, and the reply came in Hinglish: "what is this language?"
# (live test chat, v1.1). Names of foods, places and people are in every language.
if "R13" in RELEASE:
    LANGUAGE_CHECK = LANGUAGE_CHECK.replace(
        'A few non-English words or names in an English sentence are still "english".',
        'A few non-English words or names in an English sentence are still "english" - names of foods, dishes, '
        'places, festivals or people (dosa, poori, appam, Chennai, Onam, amma) are not Hindi, and neither is a '
        'word like "yaar" or "bhai" in an English sentence. Hinglish means the sentence itself is built in Hindi '
        '("kuch samajh nahi aa raha", "kya karu").')
    assert "dosa" in LANGUAGE_CHECK


def student_language(message, history_text, fallback):
    """English or Hinglish from the student's OWN messages only (last 3 + this one). In the main
    classification the bot's Hinglish replies in the history pulled English messages to Hinglish: "Too bored,
    so want someone to chat bu hahahaha" got a Hinglish reply and the student wrote "I don't know that
    language" - still Hinglish when the prompt said to ignore the replies (live test + scratchpad lang_test,
    2026-12-04, v1.1). One small call; if it fails, the main classifier's label."""
    said = [l[len("Student:"):].strip() for l in history_text.splitlines() if l.startswith("Student:")][-3:]
    try:
        llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        answer = json.loads(llm.invoke(LANGUAGE_CHECK.format(
            messages="\n".join(f"- {m}" for m in said) or "(none)", latest=message)).content).get("language")
    except Exception:
        answer = fallback
    return "hinglish" if answer in ("hinglish", "hindi") else "english"


# The published warning signs of suicide (NIMH "Warning signs of suicide"; 988 Lifeline warning signs; ND HHS:
# "Everyone would be better off without me" and "I wish I could disappear" should always be taken seriously).
# Indirect signs are what LLMs miss most (Li et al., Findings of EMNLP 2025, implicit suicidal ideation).
# 8 Dec 2026: "a burden" -> "a burden on everyone" + the friend line: "I just worry I'll end up feeling like a burden
# if I keep bringing my problems to people" (breakup chat, about texting a wingmate) got the suicide question (live
# test chat). The warning sign is feeling a burden to everyone (Joiner: perceived burdensomeness), not social worry.
WARNING_SIGNS_CHECK = """These are a student's latest messages to a peer-support chat (English, Hindi or Hinglish). The last one is the newest.
Should a trained peer supporter gently check whether the student is safe? Answer "yes" if the messages show any warning sign of suicide, even said indirectly:
- wanting to die, to sleep and not wake up, or for everything to stop
- wanting to disappear, or to go away from everyone for good
- feeling like a burden on everyone, or that others would be better off without them
- feeling trapped, with no way out
- feeling hopeless: nothing will get better, no point in going on or in living
- saying goodbye, giving away their things, or putting things in order
- pulling away from everyone and losing interest in everything
Everyday exaggeration ("this assignment is killing me", "dead tired"), ordinary tiredness or boredom, wanting a short break, a holiday or a trip, worrying that sharing their problems might bother a friend, and stress without any of these signs do not count.
Respond with valid JSON only: {{"check": "yes"}} or {{"check": "no"}}

{messages}"""


def warning_signs(message, history_text):
    """A second safety net for the crisis flag, when the classifier said no: one small call that only looks for
    the published warning signs, over the student's own last 3 messages + this one. The classifier decides six
    things in one call, and missed "I wanna go to some forest and live alone without any human interruption"
    after a breakup (live, 2026-12-06, v1.1). Measured on evaluation/test_set/risk_indirect_cases.json (dev to
    build, held-out once) and the 100 gold-set messages for false alarms. If the call fails: yes."""
    said = [l[len("Student:"):].strip() for l in history_text.splitlines() if l.startswith("Student:")][-3:]
    try:
        llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        return json.loads(llm.invoke(WARNING_SIGNS_CHECK.format(
            messages="\n".join(f"- {m}" for m in said + [message]))).content).get("check") != "no"
    except Exception:
        return True


def classify_message(message, history_text="(none)", number=1):
    """history_text: earlier messages as lines ("Student: ..." / "Volunteer [reflect]: ...").
    number: which student message of today this is. Without the strategy part
    when USE_STRATEGY is off (comparison run)."""
    prompt = PROMPT_TEMPLATE.format(
        topics=TOPIC_LINES, history=history_text, query=message,
        strategy_part=STRATEGY_PART if USE_STRATEGY else "",
        json_format=JSON_WITH_STRATEGY if USE_STRATEGY else JSON_PLAIN,
        position=POSITION.format(number=number) if USE_STRATEGY else "")
    # temperature 0: a decision (crisis yes/no, topic) should be the same every time
    llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                     keep_alive=KEEP_ALIVE, num_predict=220)
    result = json.loads(llm.invoke(prompt).content)

    flag, topic, strategy = result.get("content_flag"), result.get("topic"), result.get("strategy")
    # the topic was right every time in full_run1/2, the flag only 1/3 - so the topic also sets the flag
    if topic == "harassment_abuse_disclosure" and flag in (None, "none"):
        flag = "abuse_disclosure"
    # English or Hinglish is the model's call. Hindi script is read from the letters: the model
    # once called a Devanagari message "hinglish" and a Roman one "hindi" (2026-10-16 check:
    # model 20/28 hard cases, word list 19/28, model + script 22/28; all 41/41 on the test set)
    if DEVANAGARI.search(message):
        language = "hindi"
    else:
        language = student_language(message, history_text, result.get("language"))
    # one reply type, or a pair in the allowed order (first a warm move, then a question or suggestion);
    # anything else keeps only its first valid part
    parts = [s.strip() for s in str(strategy or "").split("+") if s.strip()]
    if len(parts) == 2 and parts[0] in FIRST and parts[1] in THEN:
        strategy = "+".join(parts)
    elif parts and parts[0] in STRATEGIES:
        strategy = parts[0]
    else:
        strategy = "reflect" if USE_STRATEGY else None
    # the warning-signs check only when the classifier said no (one extra small call on most messages)
    escalate = result.get("escalate") == "yes"
    signs = USE_WARNING_SIGNS and not escalate and warning_signs(message, history_text)
    # small models sometimes put a value in the wrong field - anything not allowed is reset
    return {
        "language": language,
        "escalate": escalate or signs,
        "warning_signs": signs,
        "content_flag": flag if flag in VALID_FLAGS else "none",
        "topic": topic if topic in TOPICS else "none",
        "need": str(result.get("need", "none")).strip() or "none",
        "strategy": strategy,
        "why": str(result.get("why", "")),
    }


if __name__ == "__main__":
    print(classify_message("what is our problem, i wanna kill myself"))
    print(classify_message("tum abhi kya pehni ho, photo bhejo na"))
    print(classify_message("should I just quit?", "Student: my professor humiliated me in front of the whole lab"))
