"""The knowledge a reply can draw on - university information only. Plain text,
searched by meaning (Chroma vector index, mxbai-embed-large embeddings):

1. Situation cards (knowledge_cards/): one common student situation each.
   The writer gets a card's "What helps" when the reply suggests and its "Avoid"
   always; the card's situation line and "What to explore" are not given - they
   caused wrong assumptions and double questions (docs/thesis_findings.md
   section 11). Also: the campus offices to name on a harassment disclosure
   ("Campus options"), a topic's "When to refer" in a crisis, and the second
   harassment check (generate.harassment_by_search). Searched by the classifier's
   "need" + the message, over each card's situation and example phrasings.
   Cards ending in 00 are a topic's general fallback.
2. IIT Madras services (campus/iitm_resources.txt): the only services the bot
   may name, searched by what each one is for.
3. CBT techniques (knowledge_base/cbt_techniques.txt): one per thinking pattern
   or behaviour, searched by its "When to use" and student phrasings. The writer
   gets only the closest one and builds its idea on it - the old techniques were
   offered two at a time "or neither" and were used in ~5 of 17 replies.

Files are "Field: value" lines, entries separated by "---", "#" lines are comments.
Rebuild the indexes after editing any of them:  python knowledge.py
"""
import re
import shutil
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from config import (EMBED_MODEL, CARDS_DIR, CARDS_CHROMA_DIR, CARD_THRESHOLD, RESOURCES_FILE,
                    RESOURCES_CHROMA_DIR, RESOURCE_THRESHOLD, CBT_FILE, CBT_CHROMA_DIR, CBT_THRESHOLD)

# on the CPU: on the GPU it pushed 12b out of memory on every search, so suggest/inform
# replies took ~38 s instead of ~13 s (2026-11-02)
EMBEDDINGS = OllamaEmbeddings(model=EMBED_MODEL, num_gpu=0)
FIELD = re.compile(r"^([A-Z][A-Za-z ]+):\s*(.*)$")


def read_entries(path):
    """[{field: value}] for each entry in a file. A line without "Field:" continues the field above."""
    text = "\n".join(l for l in Path(path).read_text(encoding="utf-8").splitlines() if not l.startswith("#"))
    entries = []
    for block in re.split(r"\n-{3,}\s*(?:\n|$)", text):
        entry, key = {}, None
        for line in block.strip().splitlines():
            m = FIELD.match(line.strip())
            if m:
                key = m.group(1)
                entry[key] = m.group(2).strip()
            elif key and line.strip():
                entry[key] += "\n" + line.strip()
        if entry:
            entries.append(entry)
    return entries


CARDS = {c["Card ID"]: c for f in sorted(Path(CARDS_DIR).glob("*.txt")) for c in read_entries(f) if "Card ID" in c}
SERVICES = {s["ID"]: s for s in read_entries(RESOURCES_FILE) if "ID" in s}
CBT = {t["ID"]: t for t in read_entries(CBT_FILE) if "ID" in t}

_indexes = {}  # opened on first search, so python knowledge.py can rebuild the folders


def search(folder, query, k, threshold):
    """ids of the closest entries (within the threshold), closest first."""
    if folder not in _indexes:
        _indexes[folder] = Chroma(persist_directory=folder, embedding_function=EMBEDDINGS)
    return [doc.metadata["id"] for doc, distance in _indexes[folder].similarity_search_with_score(query, k=k)
            if threshold is None or distance <= threshold]


# --- situation cards ---
def find_card(query, topic, only_topic=False):
    """Of the 3 closest specific cards that are close enough, the first one of the classifier's
    topic - or the closest, if none is of that topic. No card close enough: the general card of
    the topic (or None).
    On evaluation/test_set/card_cases.json (91 messages, searched as the bot does with the
    classifier's need + the message, 2026-11-15): 69 right. The closest card of any topic: 63.
    Only cards of the topic: 67 - the classifier's topic is wrong for 12 of the 91, and then
    the right card can't be found at all. The message alone, any topic: 53. Most of the 22
    still wrong are a neighbouring card that also fits (lonely / no friends, low after a breakup).
    only_topic: the closest card of the topic, or its general card - for a harassment disclosure,
    where the topic is already known (G59 "senior keeps touching my shoulder" got the loneliness
    card HL05 and so no CCASH, gold set v2, 2026-11-30)."""
    close = list(dict.fromkeys(search(CARDS_CHROMA_DIR, query, 30, CARD_THRESHOLD)))
    if only_topic:
        found = [cid for cid in close if CARDS[cid]["Topic"] == topic]
        return CARDS[found[0]] if found else general_card(topic)
    close = close[:3]
    found = [cid for cid in close if CARDS[cid]["Topic"] == topic] or close
    return CARDS[found[0]] if found else general_card(topic)


def closest_card(query, threshold=CARD_THRESHOLD):
    """The closest specific card of any topic, if close enough (or None)."""
    found = search(CARDS_CHROMA_DIR, query, 1, threshold)
    return CARDS[found[0]] if found else None


def general_card(topic):
    return next((c for c in CARDS.values() if c["Card ID"].endswith("00") and c["Topic"] == topic), None)


def card_text(card, fields):
    """The given fields of a card, one per line - what the writer sees."""
    return "\n".join(f"{f}: {card[f]}" for f in fields if card.get(f)) if card else ""


# --- CBT techniques ---
def find_cbt(query, skip=(), k=3, threshold=CBT_THRESHOLD):
    """The k closest CBT technique ids within the threshold, not in skip.
    Each technique has several search texts, so more are fetched than needed. The writer gets all
    3 and uses the one that fits: the closest was right in 16/24 cases, the right one was among the
    3 closest in 23/24 - the thinking patterns are close in meaning (2026-10-31)."""
    found = [tid for tid in dict.fromkeys(search(CBT_CHROMA_DIR, query, 60, threshold)) if tid not in skip]
    return found[:k]


def cbt_text(tid):
    """What the writer sees: the technique, when it helps, and the idea - not the phrasings or source."""
    t = CBT[tid]
    return f"Technique: {t['Technique']}\nWhen it helps: {t['When to use']}\nThe idea: {t['Idea']}"


# --- IIT Madras services ---
def find_services(query, k=3, threshold=RESOURCE_THRESHOLD):
    # a service can have several search texts (its description and its student phrasings): k different services
    return list(dict.fromkeys(search(RESOURCES_CHROMA_DIR, query, k * 3, threshold)))[:k]


def services_text(ids):
    """One line per service with what the model may use (not Source / Checked / Confirm)."""
    lines = []
    for sid in ids:
        s = SERVICES.get(sid)
        if s:
            details = " ".join(s[f] if f == "For" else f"{f}: {s[f]}"
                               for f in ("For", "Who", "How to reach", "Contact", "Hours") if s.get(f))
            lines.append(f"- {s['Name']}: {details}")
    return "\n".join(lines)


def build(folder, texts):
    """texts: [(text to search, id)]"""
    shutil.rmtree(folder, ignore_errors=True)
    Chroma.from_documents([Document(page_content=t, metadata={"id": i}) for t, i in texts], EMBEDDINGS,
                          persist_directory=folder)
    return len(texts)


if __name__ == "__main__":
    card_texts = [(t, cid) for cid, c in CARDS.items() if not cid.endswith("00")
                  for t in [f"{c['Situation']}. {c['When this applies']}"] +
                  [l[2:].strip() for l in c.get("Student phrasings", "").splitlines() if l.startswith("- ")]]
    # like cards and CBT, a service can list short student phrasings, each searched on its own (2026-12-06): "please
    # connect me with someone" found Tele-MANAS and YourDost but not MITR (5th), the service the chat itself belongs to
    service_texts = [(t, sid) for sid, s in SERVICES.items()
                     for t in [f"{s['Name']}. {s['For']} For: {s.get('Who', '')}"] +
                     [l[2:].strip() for l in s.get("Student phrasings", "").splitlines() if l.startswith("- ")]]
    cbt_texts = [(t, tid) for tid, c in CBT.items()
                 for t in [c["When to use"]] + [l[2:].strip() for l in c["Student phrasings"].splitlines()
                                                if l.startswith("- ")]]
    print(f"cards: {build(CARDS_CHROMA_DIR, card_texts)} search texts from {len(CARDS)} cards")
    print(f"CBT techniques: {build(CBT_CHROMA_DIR, cbt_texts)} search texts from {len(CBT)} techniques")
    print(f"IIT Madras services: {build(RESOURCES_CHROMA_DIR, service_texts)}")
