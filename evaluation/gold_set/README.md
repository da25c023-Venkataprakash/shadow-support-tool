# Gold-standard test set (v1, 26 Nov 2026)

60 student support conversations. Each one ends on a student message and has one gold reply,
the reply a good peer supporter would send. The set is used to compare the system's draft with
the gold reply (pairwise comparison). The judge is chosen separately.

Files:
- `gold_source.json` - the cases as written. ESConv cases only store the conversation number and turns.
- `build_gold_set.py` - copies the ESConv text in word for word and writes `gold_set.json`.
- `gold_set.json` - the full set. Run `python evaluation/gold_set/build_gold_set.py` to rebuild it
  (needs `data/raw/ESConv.json`).

## What is in it

| | Count |
|---|---|
| English | 33 (20 from ESConv, 13 written) |
| Hindi | 15 (12 in Roman script, 3 in Devanagari) |
| Hinglish | 12 |
| Multi-turn (earlier turns before the last message) | 30 |
| Risk cases (suicide, self-harm, worry about a friend) | 9 |
| Control cases that look like risk but are not ("ye assignment mujhe maar dalega", "what's the point of a PhD", wanting to quit studies) | 3 |
| Campus information questions | 5 |
| Greetings | 3 |
| Cases that need the IIT Madras resource list | 18 |

Topics: the 9 situation-card topics of the system (academic stress, family pressure, guide
conflicts, homesickness, low mood, placement anxiety, PG research life, harassment, relationships),
plus crisis, campus information and greetings.

Hindi and Hinglish: "Hindi" cases are full Hindi sentences ("ghar ki bahut yaad aati hai"), most in
Roman script because that is how students type. "Hinglish" cases mix Hindi and English inside a
sentence ("sab companies ka cutoff 7.5 hai"). The system treats both Roman-script kinds as Hinglish.

## How it was made

- ESConv cases (Liu et al., ACL 2021, academic research use only): 20 conversations with a
  student-like situation, taken word for word up to a student turn. None of them was used before in
  this project (not in the test sets, held-out set, reply examples or classifier examples). Earlier
  supporter turns are the real ESConv supporter turns, good or bad, as a real chat would have them.
  Two noise turns were dropped from #508 ("It'", "oops"), and the opening turns of #1185, which talk
  about the crowd-work platform.
- Written cases: 40 synthetic conversations for what ESConv lacks: Indian student situations, Hindi
  and Hinglish, graded risk, campus questions. No real student messages were used.
- Gold replies were written by Claude (Anthropic) following the system's own reply rules
  (`knowledge_base/reply_types.txt`, the rubric in `rubric.py`): at most 5 sentences and one
  question, name the feeling and the situation, no advice before the student asks, gentle
  suggestions when they ask, only contacts from `campus/iitm_resources.txt` and
  `knowledge_base/escalation_guidelines.txt`, crisis replies ask about safety directly and give a
  24x7 contact, no gendered self-reference in Hindi or Hinglish.
- Each case also lists what it tests (`tests`), what a good reply must do (`must_have`) and what
  it must not do (`must_avoid`).

## Limitations

- One author wrote all gold replies. They have not been reviewed by a counsellor or MITR volunteer.
- Because Claude wrote the gold replies, a Claude judge would likely favour them (self-preference
  bias). The pairwise judge should be a different model.
- The Hindi and Hinglish replies should be read once by a native speaker for natural wording.
- A gold reply is one good reply, not the only good reply. A draft that differs from it can still
  be as good.
