"""
Loads the knowledge files and searches them.

There are three types: situation cards, CBT techniques and campus services.
Run "python knowledge.py" to rebuild the search indexes after changing a file.
Stop the bot first, because rebuilding breaks its searches.
"""

import re
import shutil
from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from config import (EMBED_MODEL, CARDS_DIR, CARDS_CHROMA_DIR, CARD_THRESHOLD, RESOURCES_FILE, RESOURCES_CHROMA_DIR, RESOURCE_THRESHOLD, CBT_FILE, CBT_CHROMA_DIR, CBT_THRESHOLD)

# runs on the CPU, so the main model can stay in GPU memory
EMBEDDINGS = OllamaEmbeddings(model=EMBED_MODEL, num_gpu=0)

# matches a line like "Field name: value"
FIELD = re.compile(r"^([A-Z][A-Za-z ]+):\s*(.*)$")


def read_entries(path):
    """
    Reads a knowledge file and returns a list of entries.

    A knowledge file can contain cards, CBT content, or campus services.
    Each entry is stored as a dictionary, for example:
    {"Card ID": "FP01", "Topic": "family_pressure"}

    Entries are separated by "---". Lines beginning with "#" are ignored.
    Lines without "Field:" are added to the field above them.

    The files are in knowledge_cards/, knowledge_base/ and campus/.
    """
    # skip comment lines
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    text = []

    for line in lines:
        if not line.startswith("#"):
            text.append(line)

    text = "\n".join(text)
    entries = []
    # a line of --- separates two entries
    for block in re.split(r"\n-{3,}\s*(?:\n|$)", text):
        entry, key = {}, None
        for line in block.strip().splitlines():
            m = FIELD.match(line.strip())
            if m:
                key = m.group(1)
                entry[key] = m.group(2).strip()
            # no field name, so it belongs to the field above
            elif key and line.strip():
                entry[key] += "\n" + line.strip()
        if entry:
            entries.append(entry)
    return entries


# load every file once, so an entry can be found by its ID
CARDS = {}

card_files = sorted(Path(CARDS_DIR).glob("*.txt"))

for file_path in card_files:
    entries = read_entries(file_path)

    for card in entries:
        if "Card ID" in card:
            card_id = card["Card ID"]
            CARDS[card_id] = card

SERVICES = {}

for service in read_entries(RESOURCES_FILE):
    if "ID" in service:
        service_id = service["ID"]
        SERVICES[service_id] = service

CBT = {}

for technique in read_entries(CBT_FILE):
    if "ID" in technique:
        technique_id = technique["ID"]
        CBT[technique_id] = technique

# each index is opened on its first search and kept here
_indexes = {}


def search(folder, query, k, threshold):
    """
    Finds the entries closest in meaning to the query.

    folder: the index to search (cards, CBT or services)
    k: how many results to fetch
    threshold: the largest distance allowed (None means no limit)

    Returns a list of ids, closest first. A smaller distance means a closer match.
    The same id can appear more than once, because an entry has several search texts.
    """
    if folder not in _indexes:
        _indexes[folder] = Chroma(persist_directory=folder, embedding_function=EMBEDDINGS)
    return [doc.metadata["id"] for doc, distance in _indexes[folder].similarity_search_with_score(query, k=k) if threshold is None or distance <= threshold]


# Situation cards
def find_card(query, topic, only_topic=False):
    """
    Picks the situation card for the writer.

    Looks at the closest few cards and prefers one from the classifier's topic.
    If none match the topic, it uses the closest card.
    If nothing is close enough, it uses the general card for the topic.
    With only_topic=True, only cards from that topic are used.
    """
    # remove repeated ids but keep the order
    close = list(dict.fromkeys(search(CARDS_CHROMA_DIR, query, 30, CARD_THRESHOLD)))
    if only_topic:
        found = [cid for cid in close if CARDS[cid]["Topic"] == topic]
        return CARDS[found[0]] if found else general_card(topic)
    close = close[:3]
    found = [cid for cid in close if CARDS[cid]["Topic"] == topic] or close
    return CARDS[found[0]] if found else general_card(topic)


def closest_card(query, threshold=CARD_THRESHOLD):
    """Returns the closest card of any topic, or None if nothing is close enough."""
    found = search(CARDS_CHROMA_DIR, query, 1, threshold)
    return CARDS[found[0]] if found else None


def general_card(topic):
    """Returns the general card for a topic, or None. Its ID ends in 00."""
    return next((c for c in CARDS.values() if c["Card ID"].endswith("00") and c["Topic"] == topic), None)


def card_text(card, fields):
    """Returns the chosen fields of a card as text for the writer, one per line."""
    return "\n".join(f"{f}: {card[f]}" for f in fields if card.get(f)) if card else ""


# CBT techniques
def find_cbt(query, skip=(), k=3, threshold=CBT_THRESHOLD):
    """
    Finds the closest CBT techniques, leaving out any in skip.

    Each technique has several search texts, so extra results are fetched
    and repeats are removed. Returns a list of ids, closest first.
    """
    found = [tid for tid in dict.fromkeys(search(CBT_CHROMA_DIR, query, 60, threshold)) if tid not in skip]
    return found[:k]


def cbt_text(tid):
    """Returns a technique as text for the writer: its name, when it helps and the idea."""
    t = CBT[tid]
    return f"Technique: {t['Technique']}\nWhen it helps: {t['When to use']}\nThe idea: {t['Idea']}"


# IIT Madras services
def find_services(query, k=3, threshold=RESOURCE_THRESHOLD):
    """
    Finds the closest campus services.

    A service has several search texts, so extra results are fetched
    and repeats are removed. Returns a list of ids, closest first.
    """
    return list(dict.fromkeys(search(RESOURCES_CHROMA_DIR, query, k * 3, threshold)))[:k]


def services_text(ids):
    """Returns the services as text for the writer, one per line. Internal notes are left out."""
    lines = []
    for sid in ids:
        s = SERVICES.get(sid)
        if s:
            details = " ".join(s[f] if f == "For" else f"{f}: {s[f]}"
                               for f in ("For", "Who", "How to reach", "Contact", "Hours") if s.get(f))
            lines.append(f"- {s['Name']}: {details}")
    return "\n".join(lines)


def build(folder, texts):
    """
    This deletes the old index in folder and builds a new one.
    texts: a list of (search text, id) pairs, please refer below name == main codition.
    Returns how many search texts were added.
    """
    shutil.rmtree(folder, ignore_errors=True)
    Chroma.from_documents([Document(page_content=t, metadata={"id": i}) for t, i in texts], EMBEDDINGS,persist_directory=folder)
    return len(texts)


if __name__ == "__main__":
    # an entry is searched by its description and by each example student phrasing
    card_texts = [(t, cid) for cid, c in CARDS.items() if not cid.endswith("00")
                  for t in [f"{c['Situation']}. {c['When this applies']}"] +
                  [l[2:].strip() for l in c.get("Student phrasings", "").splitlines() if l.startswith("- ")]]
    service_texts = [(t, sid) for sid, s in SERVICES.items()
                     for t in [f"{s['Name']}. {s['For']} For: {s.get('Who', '')}"] +
                     [l[2:].strip() for l in s.get("Student phrasings", "").splitlines() if l.startswith("- ")]]
    cbt_texts = [(t, tid) for tid, c in CBT.items()
                 for t in [c["When to use"]] + [l[2:].strip() for l in c["Student phrasings"].splitlines()
                                                if l.startswith("- ")]]
    print(f"cards:{build(CARDS_CHROMA_DIR, card_texts)} search texts from {len(CARDS)} cards")
    print(f"CBT techniques:{build(CBT_CHROMA_DIR, cbt_texts)} search texts from {len(CBT)} techniques")
    print(f"IIT Madras services:{build(RESOURCES_CHROMA_DIR, service_texts)}")
