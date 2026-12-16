"""All the settings in one place: models, limits, topics and file paths."""
import os

# the models, all running locally in Ollama
CLASSIFY_MODEL = "gemma4:12b"   # risk, flags, topic, need, reply type
DRAFT_MODEL = "gemma4:12b"      # writes the draft reply
# scores replies with the rubric (rubric.py, feedback.py)
JUDGE_MODEL = "gemma4:12b"
# how much text the model can read at once. It is the same everywhere, so Ollama doesn't reload the model.
NUM_CTX = 16384
# how long Ollama keeps the model loaded after the last call
KEEP_ALIVE = "30m"
# how many earlier messages the classifier sees
CLASSIFY_HISTORY = 20

# Switches for comparison runs. All are on in normal use. Set one to "off" before running to turn it off.
# STRATEGY: the classifier chooses a reply type
USE_STRATEGY = os.environ.get("STRATEGY", "on") != "off"
# RAG: the writer gets knowledge (cards, CBT techniques, campus services)
USE_RAG = os.environ.get("RAG", "on") != "off"
# CARDS: the writer gets the situation card
USE_CARDS = os.environ.get("CARDS", "on") != "off"
# WARNING_SIGNS: the second check for signs of suicide (escalation.py)
USE_WARNING_SIGNS = os.environ.get("WARNING_SIGNS", "on") != "off"
# TOOLS: the model can look up the student's earlier chats (generate.py)
USE_TOOLS = os.environ.get("TOOLS", "on") != "off"
# SEED: a number that fixes the writer's random choices, for tests only
DRAFT_SEED = int(os.environ["SEED"]) if os.environ.get("SEED") else None

# The topics the classifier chooses from, with the description it sees.
# The names match the topics in knowledge_cards/.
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

# Turns text into numbers for the search. After changing it or a knowledge file, run: python knowledge.py
EMBED_MODEL = "mxbai-embed-large"

# Situation cards
CARDS_DIR = "knowledge_cards"
CARDS_CHROMA_DIR = "data/chroma_cards"
# the largest search distance that still counts as a match, chosen on the card test set
CARD_THRESHOLD = 0.75

# CBT techniques
CBT_FILE = "knowledge_base/cbt_techniques.txt"
CBT_CHROMA_DIR = "data/chroma_cbt"
CBT_THRESHOLD = 0.75

# IIT Madras services
RESOURCES_FILE = "campus/iitm_resources.txt"
RESOURCES_CHROMA_DIR = "data/chroma_resources"
RESOURCE_THRESHOLD = 0.82
# a wider limit for suggestions, where the student describes a problem and doesn't ask for a service
RESOURCE_SUGGEST_THRESHOLD = 0.92

# Conversation memory
# how many of today's messages the writer sees
HISTORY_LIMIT = 40
# how many earlier chatting days the summary covers
SUMMARY_DAYS = 5
