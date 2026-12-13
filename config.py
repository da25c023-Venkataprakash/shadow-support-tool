import os

# e4b chosen for classification on 2026-10-03: caught 7/7 crisis messages and
# picked 31/31 topics, ~1.9s per message. e2b was 0.3s but missed 2/7 crisis
# messages (indirect Hinglish, and one that built up over the conversation).
# Switched to 12b for both on 2026-11-02: on the 44 rubric chats (66 replies, hand-scored)
# 19 problems instead of 40 - no English replies to Hinglish, far less advice nobody asked
# for, no invented services. Safety 10/10 and reply types 13/14, same as e4b.
# Slower: ~12.5 s classify + ~10.5 s reply per message (e4b ~5.5 + ~4).
CLASSIFY_MODEL = "gemma4:12b"   # escalation + content flag + topic
DRAFT_MODEL = "gemma4:12b"      # writes the reply draft
# Scores replies against the rubric (rubric.py): the bot's on the test set, and
# volunteers' sent replies (feedback.py). e4b answered "NA" to almost everything as judge.
# Volunteer feedback runs when asked (dashboard button) or at night - never in the middle
# of drafting. Since 2026-11-02 the judge is the same model as the bot, so its scores of
# the bot's own replies are not independent - hand scoring is the main measure.
JUDGE_MODEL = "gemma4:12b"
# Both calls must use the same context size, otherwise ollama reloads the
# model every time it switches between classifying and drafting.
NUM_CTX = 16384
# How long ollama keeps a model loaded after the last call (default is 5m),
# so the first message after a quiet spell doesn't wait for a reload.
KEEP_ALIVE = "30m"
# How many earlier messages the classifier sees, so follow-ups ("should I
# just quit?") and crises that build up over a few messages are understood.
# Was 6 (the last 3 exchanges). 13 Dec (user's find from the pilot): with only about 3 of the student's messages
# the classifier lost the main problem raised earlier, so its "need" drifted to the latest detail and the replies
# kept digging. Now 20 (about 10 exchanges). The language and warning-signs checks still read only the student's
# last 3 messages, so the crisis carry-over window is unchanged.
CLASSIFY_HISTORY = 20
# Switches for comparison runs only - both on in normal use.
#   STRATEGY=off: the classifier doesn't choose a strategy, the writer decides (full_run7b)
#   RAG=off:      no situation card, technique or campus options in the prompt
# e.g. in PowerShell: $env:RAG="off"; python evaluation/run_conversations.py no_rag
USE_STRATEGY = os.environ.get("STRATEGY", "on") != "off"
USE_RAG = os.environ.get("RAG", "on") != "off"
#   CARDS=off:    the writer doesn't get the situation card (campus services and CBT stay)
USE_CARDS = os.environ.get("CARDS", "on") != "off"
# the warning-signs check (escalation.warning_signs), a second chance for the crisis flag. Tested 2026-12-06 on
# evaluation/test_set/risk_indirect_cases.json (held-out risky 16 -> 18 of 18, look-alikes 0 of 12 flagged) and the 100
# gold-set messages (15 of 15 risky; others flagged 3 -> 9 of 85, 4 of the 6 new are weeks of depression). WARNING_SIGNS=off: comparison runs
USE_WARNING_SIGNS = os.environ.get("WARNING_SIGNS", "on") != "off"
# tool calling to the chat records (generate.look_up_records, 2026-12-07): before the draft, Gemma may look up when the
# student wrote before, their mood over the days, or what they said on an earlier day. Live test that started it: "tell me
# the date we talked last time" got "I don't have the exact date". TOOLS=off: the evaluated v1.1 behaviour.
USE_TOOLS = os.environ.get("TOOLS", "on") != "off"
# Writer limits that can be released one at a time, for testing which ones make replies bland (8 Dec). Default: none
# released = the evaluated (frozen) prompt. RELEASE=R1,R3 releases those two; PROMPT=loose releases R1-R5.
#   R1 CBT question used when it fits (not "only if you already understand... otherwise ignore it")
#   R2 "Mainly do these; use the guidance where it helps" (not "Do only these")
#   R3 a bit longer when giving an idea or answering (not "usually 2-3 short sentences")
#   R4 no ESConv example replies
#   R5 guidance "picked for this student... use it where it helps" (not "background knowledge... use what fits")
#   R6 a "suggest" reply stays a suggestion even if the student did not ask for ideas (asked_for_ideas skipped)
#   R7 every reply that gets a situation card also gets its "What helps" and its offices (Campus options, MITR
#      left out) - before, listening replies got only "Avoid", so the IIT-specific part never reached them
#   R8 every listening or suggestion reply gets the CBT technique that fits (or none), under one header; the writer
#      decides to ask it, offer it, or leave it out (before: only suggestion and question replies, "no advice")
#   R9 the situation card is picked by Gemma from the 5 closest + all cards of the classifier's topic (pick_card);
#      before, the closest in the topic among the 3 closest, else the closest of any topic (12 of 22 right, final 40)
#   R10 the prompt rewritten with the user: Telegram, one "Reference notes" block, plain goals per reply type,
#      short office lines from stored fields (generate.py SYSTEM_PROMPT_R10); crisis and disclosure unchanged
#   R11 crisis reply answers their question first, then the safety question in their own words
#   R12 classifier keeps the main problem; explore first, suggest on good evidence or when asked (pacing)
#   R13 names of foods, places and people (or one "yaar") don't make an English message Hinglish
#   R14 questions are optional: an idea reply may end on the step or a warm line instead of a question (8 Dec, user)
#   R15 once they agree to a step, the next reply encourages the plan (not in v1.2: user, 8 Dec - asking about the
#       worry after an agreed step is a fair CBT choice too; the chat still closes when they say bye)
# Safety rules are never released. SEED=<number> fixes the writer's random choices (tests only).
# v1.2 FINAL (8 Dec 2026, user's decision) = v1.1 + the changes that help conversations, the default:
#   R1 R2 R5 (prompt no longer blocks using cards/CBT), R3 (length), R6 + R12 (explore first, then move toward a
#   solution), R9 (right card), R11 (crisis answers their question), R13 (language), R14 (questions optional).
# Left out: R4, R7, R8, R10 - giving every reply the card's "What helps", offices and a CBT idea made replies longer
# and added advice before exploring; on the sealed 30 R1-R13 was worse than v1.1 twice (as good as gold 21->16 /
# 18->15, then 20->16 / 20->14, p = 0.03 for judge B), 6 of 8 losses on the real ESConv conversations.
# RELEASE=v1.1 (or any value without R-switches, or empty) = v1.1. RELEASE=R1,...,R13 = the full experiment.
# 10 Dec: + R16 (stop re-asking; question only for something new) after the S1 role-play chat
V12 = {"R1", "R2", "R3", "R5", "R6", "R9", "R11", "R12", "R13", "R14", "R16"}
RELEASE = ({r for r in os.environ["RELEASE"].split(",") if r.startswith("R")} if "RELEASE" in os.environ else V12) | (
    {"R1", "R2", "R3", "R4", "R5"} if os.environ.get("PROMPT") == "loose" else set())
DRAFT_SEED = int(os.environ["SEED"]) if os.environ.get("SEED") else None

# Topics the classifier chooses from (escalation.py). The topic picks the
# situation card to fall back on when no specific card is close enough.
# Key = topic name in knowledge_cards/, value = the line the classifier sees.
TOPICS = {
    "relationship_issues": "breakups, fights or problems with a partner, friends or roommates, broken trust",
    "academic_competitive_stress": "exams, grades, falling behind, comparing with batchmates, putting off studies",
    "guide_supervisor_conflicts": "problems with a PhD or Master's guide / supervisor",
    "homesickness_loneliness": "missing home, adjusting to campus, no friends, feeling lonely",
    "low_mood": "feeling empty, unmotivated or low for a while",
    "family_pressure": "parents' or family expectations about studies, grades or career",
    "placement_career_anxiety": "placements, internships, job rejections, career after the degree",
    "pg_research_life": "PhD / Master's life: stipend or money, lab environment, research not progressing, isolation as a researcher",
    "harassment_abuse_disclosure": "being harassed, ragged, touched, threatened or abused by someone",
}

# The knowledge files are searched by meaning (knowledge.py). After editing any of them,
# or changing EMBED_MODEL, rebuild the indexes: python knowledge.py
EMBED_MODEL = "mxbai-embed-large"

# --- situation cards (knowledge_cards/ folder) ---
CARDS_DIR = "knowledge_cards"
CARDS_CHROMA_DIR = "data/chroma_cards"
# Set 2026-11-15 on evaluation/test_set/card_cases.json (51 cards, 91 messages), searched with the
# classifier's need + the message: 0.65 -> 63 right, 0.70 to 0.90 -> 69 right (knowledge.find_card).
# The right card was never farther than 0.71. The threshold can't tell an unseen situation from a
# known one (the 4 unseen messages were at 0.48-0.64), so it only cuts off far misses.
CARD_THRESHOLD = 0.75

# --- CBT techniques (knowledge_base/cbt_techniques.txt) ---
# Searched with the classifier's "need" + the message, only when the reply suggests.
# Threshold set on evaluation/test_set/cbt_cases.json (evaluation/cbt_test.py).
CBT_FILE = "knowledge_base/cbt_techniques.txt"
CBT_CHROMA_DIR = "data/chroma_cbt"
CBT_THRESHOLD = 0.75

# --- IIT Madras services (campus/ folder) ---
RESOURCES_FILE = "campus/iitm_resources.txt"
RESOURCES_CHROMA_DIR = "data/chroma_resources"
# 2026-10-10 check (16 questions): the right service came first for 11/11 real questions
# (farthest 0.81); 4 of 5 questions about services IITM doesn't list scored 0.92+,
# "therapy dog" 0.80 (matched YourDOST - a real service, nothing invented)
RESOURCE_THRESHOLD = 0.82
# When the reply suggests, the one closest service is also given if it is this close: the student
# describes a problem instead of asking for a service, so the match is weaker. On the 10 suggestions
# of the rubric chats (2026-11-15) this gave Dean of Students for a late stipend (0.90), the warden
# for a roommate fight (0.85) and Hobby Buddy for no friends (0.82); counselling services were 0.93+
# and stay out - the student is already talking to MITR. Without it the writer made up an office
# ("accounts cell"). 0.90 just missed the stipend case; 0.92 is a narrow gap to MITR at 0.93 - set
# on 10 cases only, to check on more suggestion turns.
RESOURCE_SUGGEST_THRESHOLD = 0.92

# --- conversation memory ---
# The draft sees today's last HISTORY_LIMIT messages (fewer if there aren't that
# many), plus ONE summary of the student's last SUMMARY_DAYS chatting days (days
# they actually messaged, can be weeks apart). The summary is rewritten every
# night by summarize_day.py, or made on the spot if that didn't run.
# Was 10: in a long chat the writer lost what the student said earlier the same day (user, human
# check G05, 2026-12-03). 40 messages is a whole day for almost every chat and fits easily in NUM_CTX.
HISTORY_LIMIT = 40
SUMMARY_DAYS = 5
