# Limitations

Working notes on real constraints in the current design. Add to / edit these
yourself as you find more.

- **The volunteer never sees the draft inside WhatsApp itself.** WhatsApp has
  no mechanism for a third party to preview or edit a message before it's
  delivered — the student's chat only ever shows messages that were actually
  sent. The volunteer's entire review step has to happen on a separate
  dashboard, not inside the WhatsApp conversation. This is a constraint of
  WhatsApp, not a gap in this design, but it means the dashboard isn't
  optional — it's the only place review can happen.

- **Conversation memory is capped at the last 15 messages.** As of
  2026-09-19, `draft_reply` pulls each student's recent history (both what
  they said and what was actually sent) and feeds it into the prompt for
  continuity. Tested and confirmed working — a second-turn reply correctly
  referenced what was discussed in the first turn. The 15-message cap is a
  simple choice, not empirically tuned.

- **Knowledge base has grown but is still not at a realistic production
  scale** (7 topic files as of 2026-09-19, up from 2). Retrieval has been
  spot-tested against real messages, not systematically evaluated.

- **Small local model reliability, not just data/prompt gaps.** Tested
  2026-09-19: even with correct, relevant guidance forced into context, the
  model has been observed producing one wildly off-tone reply ("wtf dude
  that is bad") on a message that otherwise got fine responses on repeat
  runs. Not systematically fixable via prompting — this is exactly why
  nothing auto-sends and every draft needs real human review before going
  out, not just as a formality.

- **Escalation referral path now uses real, verified contacts** (MITR,
  IITM Wellness Centre, YourDOST, TeleManas, campus emergency numbers),
  cross-checked against two independent official IITM pages on 2026-09-19 —
  see `knowledge_base/SOURCES.md`. Still recommend a human confirmation
  (email MITR or a supervisor) that this is current and appropriate before
  it's used in anything beyond a prototype. Also confirmed via testing:
  retrieval alone could NOT be trusted to reliably surface this content for
  a flagged message (it pulled unrelated exam-stress chunks instead when
  the message mixed topics) — `draft_reply` now bypasses retrieval entirely
  and forces this guidance in directly whenever a message is flagged.

- **Storage is SQLite, not JSON anymore** (migrated 2026-09-19) — one
  `messages` table, phone numbers hashed (MD5) for grouping/display, raw
  number kept only where actually needed to send. Fine for a single-team
  prototype; would need real access control before any multi-team use.

- **No evaluation method defined yet.** There's no systematic answer yet to
  "how do we know if a draft is good" — tonight's bug-finding was manual,
  message-by-message testing, not a repeatable evaluation process.
