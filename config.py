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
# 6 = the last 3 exchanges, so it can see if the last replies all used the same strategy.
CLASSIFY_HISTORY = 6
# Switches for comparison runs only - both on in normal use.
#   STRATEGY=off: the classifier doesn't choose a strategy, the writer decides (full_run7b)
#   RAG=off:      no situation card, technique or campus options in the prompt
# e.g. in PowerShell: $env:RAG="off"; python evaluation/run_conversations.py no_rag
USE_STRATEGY = os.environ.get("STRATEGY", "on") != "off"
USE_RAG = os.environ.get("RAG", "on") != "off"
#   CARDS=off:    the writer doesn't get the situation card (campus services and CBT stay)
USE_CARDS = os.environ.get("CARDS", "on") != "off"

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
