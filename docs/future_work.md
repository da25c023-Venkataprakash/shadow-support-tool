# Future Work

Pieces deliberately deferred, not forgotten. Add to / edit these yourself.

- **Real WhatsApp Business API integration**, replacing the current POST
  endpoint stand-in.
- **Conversation history** — once WhatsApp is connected and real multi-turn
  conversations exist, retrieval and drafting will need to take prior turns
  into account, not treat every message as the first one.
- **Volunteer dashboard**, built in Streamlit, reading/writing the same
  storage the backend uses.
- **Real storage** (likely SQLite) if JSON stops being enough — keyed by
  sender, holding messages, drafts, flags, and volunteer decisions.
- **Real escalation referral path**, replacing the placeholder org name in
  the knowledge base with the actual institute process, confirmed with a
  supervisor.
- **Evaluation methodology** — how to actually measure whether grounded
  drafts are better than ungrounded ones, and by what metric.
- **Personalization** — TODO, fill in what you mean by this once it's
  clearer to you.
- **Real multilingual support (Hindi/Tinglish).** Generation already handles
  it reasonably (Gemma replied fluently in Hindi in testing, and the prompt
  now explicitly instructs it to match the student's language). Retrieval
  does not — `mxbai-embed-large` failed to rank the correct chunk for a Hindi
  query in testing (see limitations.md). Two options to evaluate, not yet
  decided: (1) swap to a multilingual embedding model (`bge-m3` is the
  candidate) so Hindi queries can match the existing English knowledge base
  directly, or (2) translate non-English source documents into English before
  indexing, or translate incoming non-English queries into English before
  retrieval, keeping everything else single-language. Either way, translation
  (if used) should run through the local Gemma model, not an external API —
  keeps the whole pipeline offline, consistent with the rest of the design.
  Deprioritized behind getting the English-only pipeline solid first.
