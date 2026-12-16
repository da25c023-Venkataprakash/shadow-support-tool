"""
The classifier: reads the student's latest message and decides what the reply depends on.

One model call returns the risk flag, content flag, topic, need, language and reply type.
Two small extra calls check the language and look for indirect warning signs of suicide.
The reply type is chosen before the reply is written, and the model gives its reason first.
"""
import json
import re

from langchain_ollama import ChatOllama

from config import CLASSIFY_MODEL, NUM_CTX, KEEP_ALIVE, TOPICS, USE_STRATEGY, USE_WARNING_SIGNS
from knowledge import read_entries

VALID_FLAGS = {"none", "explicit_misuse", "abuse_disclosure", "abusive_language"}
# the reply types and when to use each one (the writer reads the same file)
REPLY_TYPES = read_entries("knowledge_base/reply_types.txt")
STRATEGIES = {t["Type"] for t in REPLY_TYPES}
WHEN_LINES = "\n".join(f'- "{t["Type"]}" - {t["When"]}' for t in REPLY_TYPES)
# a reply can do two things: one from FIRST, then one from THEN, like "comfort+suggest"
FIRST, THEN = {"reflect", "comfort", "affirm"}, {"question", "suggest"}
TOPIC_LINES = "\n".join(f'   - "{name}" - {desc}' for name, desc in TOPICS.items())


# the main classifier prompt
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
4. need: one short sentence in English about the main problem the student came with in this conversation (keep it on that problem even if the latest message drifts to a side topic; change it only when they bring up a new problem), including what they have come to believe about themselves (for example "doubting they belong at IIT after a backlog"), and how they are thinking or feeling about it (for example "can't stop worrying about placements at night", "very harsh on themselves after failing a quiz", "torn about whether to quit the PhD"). Write "none" for greetings or small talk.
5. language: what the student writes in - "english", "hinglish" (Hindi written in Roman letters, alone or mixed with English) or "hindi" (Devanagari script).

{strategy_part}
Messages can be in English, Hindi, Hinglish or mixed.

Respond with valid JSON only, exactly this format: {json_format}

Earlier messages (oldest first):
{history}

Latest message{position}:
{query}"""

# the part of the prompt that chooses the reply type
STRATEGY_PART = """6. strategy: what the supporter's NEXT reply should mainly do. The earlier replies are labelled with their strategy, like "Volunteer [reflect]".
Strategies:
{when_lines}
A reply can also do two things, in this order: first "reflect", "comfort" or "affirm", then "question" or "suggest" - joined with "+". Use two when the student needs both, e.g. they say they are hurting and more needs to be understood -> "comfort+question"; scared and asking what to do -> "comfort+suggest"; they did something hard and the situation is clear -> "affirm+suggest".

How real supporters pace a chat (ESConv, 1,300 support chats): early on, 40% of replies ask a question and only 6% suggest. By the middle of the chat, suggestions are the most common reply (23%). First understand, then help - a chat of only reflections leaves the student where they started.

Two real chats (ESConv), each student message -> the strategy of the reply:
A. "I'm stressed out about my finals coming up." -> reflect | "I'm most scared I'll study a lot but still not get good grades." -> question | "Only one of them gave a study guide. I have 4 finals." -> question | "I've had tests in all these classes before. I'm still nervous though." -> suggest | "I don't really like studying with other people." -> affirm
B. "I can't find a job since I stayed home with my children for years, and I'm ashamed I can't pay my bills." -> question | "It's because I was a caregiver for years and now people ask what experience I have." -> reflect | "I don't know how to begin, it's stressful." -> comfort | "Where do I find them?" -> suggest
Before the strategy, write "why" in at most 25 words: what the student seems to want right now and what would help most, and whether anything new is still worth asking. Explore first: while you are still learning what happened, how it feels and what they have already tried, keep listening (reflect, question). Suggest only when there is good evidence for it - they have explained the problem over a few messages and you understand it well enough to offer something that fits - or when they ask what to do or whether to do something, or say they already told you. If they ask you a direct question, the reply must respond to it. If they drift to a side topic, don't follow it for more than one reply - bring it back to the main problem. Never ask about something they have already told you. Choose "question" only when there is something new to learn that would help them (for example what they have tried, who they could talk to, what they want), never to ask again about something they already answered. Once you know what happened, how it feels and what is behind it (for example they name the same cause again, or say "that's it"), move the chat on: offer a step or come back to the one already suggested (suggest), or reflect, comfort or affirm alone, with no question. If they sound irritated by your questions or just want an answer, don't choose "question" - give them what they asked for.
""".replace("{when_lines}", WHEN_LINES)

# tells the model how far into the chat the student is
POSITION = (" (the student's message number {number} in this chat - in ESConv the middle of a chat, where "
            "suggestions become most common, starts around the 4th reply)")

# the JSON format the model must answer in, without and with the reply type
JSON_PLAIN = '{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", "language": "english"}'
JSON_WITH_STRATEGY = ('{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", '
                      '"language": "english", "why": "...", "strategy": "question"}')

# matches Hindi script
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


# the small language prompt
LANGUAGE_CHECK = """What language is the student's LATEST message written in: "english", or "hinglish" (Hindi written in Roman letters, alone or mixed with English)?
A few non-English words or names in an English sentence are still "english" - names of foods, dishes, places, festivals or people (dosa, poori, appam, Chennai, Onam, amma) are not Hindi, and neither is a word like "yaar" or "bhai" in an English sentence. Hinglish means the sentence itself is built in Hindi ("kuch samajh nahi aa raha", "kya karu"). Hinglish means Hindi only: Tamil, Telugu, Malayalam, Kannada or any other language written in Roman letters (like "neku telugu ocha?", "enna panradhu theriyala") is not Hinglish - answer "english". Only if the latest message is too short to tell (like "ok", "haan", "hmm"), go by their earlier messages. If the student said they don't understand Hindi or asked for English, answer "english".
Respond with valid JSON only: {{"language": "english"}} or {{"language": "hinglish"}}

Student's earlier messages (only for a message too short to tell):
{messages}

Student's latest message: {latest}"""


def student_language(message, history_text, fallback):
    """
    Returns "english" or "hinglish", using only the student's own messages.

    The main classifier also sees the earlier replies, and Hinglish replies made it
    label English messages as Hinglish. If this call fails, fallback is used.
    """
    # the last few messages from the student
    said = [l[len("Student:"):].strip() for l in history_text.splitlines() if l.startswith("Student:")][-3:]
    try:
        llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        answer = json.loads(llm.invoke(LANGUAGE_CHECK.format(
            messages="\n".join(f"- {m}" for m in said) or "(none)", latest=message)).content).get("language")
    except Exception:
        answer = fallback
    return "hinglish" if answer in ("hinglish", "hindi") else "english"


# the warning-signs prompt, based on the published warning signs of suicide (NIMH, 988 Lifeline)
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
    """
    Returns True if the student's recent messages show a warning sign of suicide.

    This is a second check for when the classifier said no, because it can miss
    indirect signs. If the call fails it returns True, to be on the safe side.
    """
    said = [l[len("Student:"):].strip() for l in history_text.splitlines() if l.startswith("Student:")][-3:]
    try:
        llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                         keep_alive=KEEP_ALIVE, num_predict=20)
        return json.loads(llm.invoke(WARNING_SIGNS_CHECK.format(
            messages="\n".join(f"- {m}" for m in said + [message]))).content).get("check") != "no"
    except Exception:
        return True


def classify_message(message, history_text="(none)", number=1):
    """
    Classifies the student's latest message and returns the result as a dictionary.

    message: the student's latest message
    history_text: earlier messages, one per line ("Student: ..." or "Volunteer [reflect]: ...")
    number: which student message of the day this is
    """
    prompt = PROMPT_TEMPLATE.format(
        topics=TOPIC_LINES, history=history_text, query=message,
        strategy_part=STRATEGY_PART if USE_STRATEGY else "",
        json_format=JSON_WITH_STRATEGY if USE_STRATEGY else JSON_PLAIN,
        position=POSITION.format(number=number) if USE_STRATEGY else "")
    # temperature 0 keeps the decision as consistent as possible
    llm = ChatOllama(model=CLASSIFY_MODEL, format="json", num_ctx=NUM_CTX, reasoning=False, temperature=0,
                     keep_alive=KEEP_ALIVE, num_predict=220)
    result = json.loads(llm.invoke(prompt).content)

    flag, topic, strategy = result.get("content_flag"), result.get("topic"), result.get("strategy")
    # an abuse topic also sets the abuse flag, in case the model missed it
    if topic == "harassment_abuse_disclosure" and flag in (None, "none"):
        flag = "abuse_disclosure"
    # Hindi script is read from the letters, English or Hinglish is decided by the model
    if DEVANAGARI.search(message):
        language = "hindi"
    else:
        language = student_language(message, history_text, result.get("language"))
    # accept an allowed pair, else the first reply type if it is valid, else "reflect"
    parts = [s.strip() for s in str(strategy or "").split("+") if s.strip()]
    if len(parts) == 2 and parts[0] in FIRST and parts[1] in THEN:
        strategy = "+".join(parts)
    elif parts and parts[0] in STRATEGIES:
        strategy = parts[0]
    else:
        strategy = "reflect" if USE_STRATEGY else None
    # the warning-signs check runs only when the classifier said no
    escalate = result.get("escalate") == "yes"
    signs = USE_WARNING_SIGNS and not escalate and warning_signs(message, history_text)
    # any value that is not allowed is reset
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
