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

from config import CLASSIFY_MODEL, NUM_CTX, KEEP_ALIVE, TOPICS, USE_STRATEGY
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
   - "abusive_language" - the student insults, swears at or threatens the supporter or this chat, in any language (also Hinglish abuse). Swearing about their own situation ("this exam is so f***ing hard") is "none"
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
POSITION = (" (the student's message number {number} in this chat - in ESConv the middle of a chat, where "
            "suggestions become most common, starts around the 4th reply)")
JSON_PLAIN = '{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", "language": "english"}'
JSON_WITH_STRATEGY = ('{"escalate": "no", "content_flag": "none", "topic": "none", "need": "none", '
                      '"language": "english", "why": "...", "strategy": "question"}')
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


LANGUAGE_CHECK = """What language is the student's LATEST message written in: "english", or "hinglish" (Hindi written in Roman letters, alone or mixed with English)?
A few non-English words or names in an English sentence are still "english". Only if the latest message is too short to tell (like "ok", "haan", "hmm"), go by their earlier messages. If the student said they don't understand Hindi or asked for English, answer "english".
Respond with valid JSON only: {{"language": "english"}} or {{"language": "hinglish"}}

Student's earlier messages (only for a message too short to tell):
{messages}

Student's latest message: {latest}"""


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
    # small models sometimes put a value in the wrong field - anything not allowed is reset
    return {
        "language": language,
        "escalate": result.get("escalate") == "yes",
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
