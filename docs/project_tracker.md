# Project Tracker

Last updated: 2026-09-19 (evening)

One place to track status and plans so we don't have to re-explain everything
every time a new chat session starts. Update this as things change — add to
it, don't just leave it stale.

## Done So Far

- Retrieval pipeline (chunk / embed / store knowledge base) — built, verified.
- Draft generation (RAG + local Gemma model) — built, heavily hardened
  tonight (see "Prompt bugs fixed" below).
- Escalation check on the student's incoming message — built, LLM-based.
- Storage — migrated from JSON to **SQLite** (`data/conversations.db`), one
  `messages` table, phone numbers hashed (MD5) for grouping/display, raw
  number kept only where actually needed to send.
- **Conversation memory — built and tested.** `draft_reply` now pulls each
  student's last 15 messages (both directions) and feeds them into the
  prompt. Confirmed with a real two-turn test: reply 2 correctly referenced
  what was discussed in reply 1.
- Streamlit volunteer dashboard — grouped by sender (dropdown), always shows
  flag status, records what was actually sent (not just the original
  draft), surfaces real WhatsApp send errors instead of silently swallowing
  them.
- Real WhatsApp Business API connection (webhook + ngrok tunnel) — built and
  tested with real messages. Send path currently blocked on an expired
  access token — needs regenerating (tomorrow, per plan).
- `view_table.py` / `view_db.py` — quick ways to inspect the SQLite data
  (terminal dump / Streamlit table view).
- README rewritten to reflect current state.
- Knowledge base: **10 topic files** as of tonight — `exam_stress.txt`,
  `homesickness_loneliness.txt`, `anxiety.txt`, `procrastination.txt`,
  `burnout.txt`, `relationship_issues.txt`, `academic_competitive_stress.txt`,
  `guide_supervisor_conflicts.txt`, plus `escalation_guidelines.txt` and
  `general_techniques.txt` (the latter still needs a full-text redo).
  `SOURCES.md` tracks every citation separately from the embedded guidance
  text, with verification notes (each batch spot-checked against the real
  pages, not just trusted).
- **Real MITR/escalation contacts researched and verified** against two
  independent official IITM pages: MITR (mitr@iitm.ac.in, +91-44-2257-4248),
  IITM Wellness Centre, YourDOST, TeleManas (14416), campus emergency
  numbers. Replaces the old placeholder.
- `culture_shock.txt` was added then removed — not needed for our use cases.

## Prompt bugs found and fixed tonight (2026-09-19) — worth remembering why

Found via real message testing, each one verified fixed by re-testing the
exact failing message, not assumed:

1. **Hallucinated crisis number (988, a US line).** Root cause: no real
   Indian crisis contacts existed anywhere, AND retrieval was proven
   unreliable for crisis messages that also mention another topic (pulled
   exam-stress chunks instead). Fix: real contacts added to
   `escalation_guidelines.txt`; `draft_reply` now bypasses retrieval
   entirely and forces that file's content in directly whenever
   `escalation.py` flags a message. Tested 3/3 clean vs. 3/3 hallucinated
   before.
2. **Generic replies that never named the actual situation.** Fix: made the
   "reflect specifics" instruction concrete with a worked example instead of
   an abstract description.
3. **Replies ignoring a direct question, ending on passive language like
   "sit with these feelings."** Root cause: an instruction said "supportive
   words *or* a next step" (the "or" let it skip giving direction), and "no
   invented advice" + zero guidance on some topics meant it had nothing
   practical it was allowed to say. Fix: made a concrete next step
   mandatory with a safe universal fallback (name a real person to talk
   to), required direct questions to be answered, banned passive phrasing.
4. Restored an explicit "only use the guidance if it's actually relevant"
   instruction that got dropped during an earlier edit.
5. Added explicit boundaries (no clinical claims, no medical advice, no
   fake confidentiality guarantees), "ask don't assume" for ambiguous
   messages, and a repeated-visit rule that uses the new conversation
   history to notice when the same issue keeps coming up unresolved.

**Throughline: none of tonight's bugs were actually RAG/retrieval bugs.**
Retrieval worked correctly every time it was actually checked. Every real
bug was either missing knowledge base content or a genuinely flawed prompt
instruction — confirmed by testing, not assumed either way.

**Known, not fully fixable:** the small local model (`gemma4:e2b`) produced
one wildly off-tone reply ("wtf dude that is bad") on an otherwise-fine
message. Not systematically fixable via prompting — logged in
`docs/limitations.md` as the reason human review before sending isn't
optional.

## Still Open

1. Regenerate the WhatsApp access token (expired) and re-test a real send.
2. Git + GitHub setup (init, connect the existing remote repo, first commit).
3. CI/CD pipeline (confirm scope with professor first).
4. Personally rewrite `main.py` and `storage.py` yourself — currently
   written by the AI assistant, flagged to redo for full viva defensibility.
5. `general_techniques.txt` still needs the full-text redo (built from a
   lossy summary, not full source text like the others).
6. Real evaluation pass across topics — systematic, not one-off testing.

## Backlog / Ideas (not scheduled yet — don't lose track of these)

- **Reply-side safety flags.** Escalation checking only looks at the
  student's incoming message, not the drafted/edited reply itself.
- **Topic-tiered non-generative routing for depression specifically.**
  Crisis-adjacent language already bypasses generation (see fix #1 above).
  Depression as a *topic* (not just crisis language) may need the same
  treatment — deliberately not added as a plain knowledge_base file yet
  because of this open question.
- **Unanswered messages pile up as separate drafts (found 2026-10-03).** If
  a student sends a second message before the volunteer sends the first
  reply, each message gets its own draft, made without knowing the other
  reply. Volunteer can end up sending two replies that don't fit together.
  Ideas: mark the older draft as outdated and make one new draft that
  answers all unanswered messages, or only draft once the student stops
  typing for a bit.
- **Multilingual cross-retrieval** (`bge-m3` candidate) for Hindi queries.
- **Professor's rubric-checking feature** — a separate mode where the
  volunteer writes a reply and the LLM checks it against a rubric (not
  designed yet).
- **Real escalation referral path** — now has real contacts (see Done So
  Far), but still recommend a human confirmation (MITR/supervisor) before
  relying on it beyond a prototype.
- Remaining topics not in current scope, per your explicit calls: family
  pressure, placement/career anxiety as a dedicated topic (partially
  covered via `academic_competitive_stress.txt`), social anxiety,
  perfectionism, financial stress, sleep, group project conflict.

## Known Limitations (see `docs/limitations.md` for full detail)

- Small local model occasionally produces an off-tone reply regardless of
  prompt quality — human review is the actual safety net, not optional.
- Knowledge base still not at a realistic production scale; most citations
  spot-checked (sample-verified), not exhaustively checked.
- No systematic evaluation method defined yet.
