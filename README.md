# Shadow Support Tool

**Author:** Venkata Prakash
**Supervisors:** Dr. Sudarsun Santhiappan, Jian Lu
**Timeline:** July – December 2026

## 1. What This Project Does

A student sends a message to a peer-support volunteer on WhatsApp. Before the
volunteer sees it, this system reads the message, finds relevant guidance
from a knowledge base, and writes a draft reply using a local LLM. It also
checks if the message looks like a serious risk case. Nothing is ever sent to
the student automatically — a human volunteer sees the draft and the risk
flag on a separate dashboard, and only what they choose to send actually goes
back to the student.

The core idea is retrieval-augmented generation (RAG): instead of training a
model on conversation data (which we don't have), every draft is grounded in
specific guideline text pulled at the moment of generation. This means a
reply can be traced back to the guidance it came from, and the knowledge base
can be updated without retraining anything.

This is a research project, not something deployed to real students yet.

## 2. Research Questions




## 3. How It Works, Step by Step

1. A student sends a WhatsApp message.
2. WhatsApp delivers it to our server through a webhook (a URL Meta calls
   whenever a message arrives).
3. The server searches the knowledge base for the most relevant guidance —
   this is a meaning-based search, not just matching keywords.
4. A local LLM (Gemma, run through Ollama) writes a draft reply, using that
   guidance as context.
5. A separate check looks at the message and flags it if it sounds like a
   serious risk situation.
6. The message, the draft, and the risk flag are saved to a queue.
7. A volunteer opens a dashboard, reads the message and the draft, and can
   edit it, send it, or ignore it.
8. Only the volunteer's own decision ever reaches the student. The system
   never sends anything by itself.

Everything runs locally — no message content or model calls leave the
machine.

## 4. Repository Structure

```text
researchproject/
├── README.md
├── docs/
│   ├── limitations.md         (real constraints in the current design)
│   └── future_work.md         (deferred work, revisit later)
├── knowledge_base/
│   ├── example_guideline.txt      (sample, real content not collected yet)
│   └── escalation_guidelines.txt  (sample guidelines, adapted from WHO)
├── data/
│   ├── chroma_db/              (the vector database, built by ingest.py)
│   └── pending_messages.json   (queue of messages waiting for a volunteer)
├── ingest.py           (loads, chunks, embeds, and stores the knowledge base)
├── generate.py         (retrieves guidance and drafts a reply)
├── escalation.py       (checks a message for serious risk)
├── storage.py          (reads/writes the pending-message queue)
├── whatsapp_send.py    (sends an approved reply out through WhatsApp)
├── main.py             (the server: WhatsApp webhook + a manual test route)
├── dashboard.py         (the volunteer's review screen, built with Streamlit)
└── requirements.txt
```

## 5. Status Log

- Retrieval pipeline: built and verified. Knowledge base is chunked, embedded
  with `mxbai-embed-large` via Ollama, and stored in a local Chroma vector
  database. Checked by confirming a genuinely relevant chunk scores closer
  than an irrelevant one.
- Draft generation: built. Retrieved guidance is grounded into a prompt sent
  to a local Gemma model, producing a draft reply written like a counselor,
  not a chatbot.
- Escalation checking: built, using the same local LLM to judge risk. Still
  early — treated as a first pass, not a final version.
- Storage: built, a simple JSON queue holding each message, its draft, its
  risk flag, and whether a volunteer has acted on it yet.
- Volunteer dashboard: built with Streamlit. Shows pending messages with
  timestamps, lets a volunteer edit and send a reply, or ignore it.
- Real WhatsApp connection: built and tested with real messages, using
  Meta's WhatsApp Business API and a webhook (tunnelled through ngrok during
  development).
- Not done yet: real knowledge base content (still just 2 sample files),
  version control / GitHub setup, and a CI/CD pipeline.

## 6. Tools and Methodology Notes

Built with LangChain (chunking, embedding, retrieval), ChromaDB (vector
storage), and Ollama (running models locally — `mxbai-embed-large` for
embeddings, `gemma4:e2b` for drafting). FastAPI handles the webhook and
server logic; Streamlit runs the volunteer dashboard. Everything runs
offline — no data leaves the machine.

LangChain was chosen over a fully hand-written pipeline to move faster, at
the cost of being less line-by-line defensible than custom code — a
deliberate tradeoff, not an oversight.

Considering `bge-m3` for cross-lingual (Hindi) retrieval later — see
[`docs/future_work.md`](docs/future_work.md).

See [`docs/limitations.md`](docs/limitations.md) and
[`docs/future_work.md`](docs/future_work.md) for what's deliberately out of
scope right now, and why.
