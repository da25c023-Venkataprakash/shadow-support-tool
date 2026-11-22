# Test set: 10 conversations, 40 student turns

Built by `build_test_set.py` -> `conversations.json`. Every conversation and turn
records its source. Each chatbot reply is scored on metrics M1-M6
(`docs/evaluation_checklist.md`), judged with the conversation before it.

## Sources

- **ESConv** - Liu, S., Zheng, C., Demasi, O., Sabour, S., Li, Y., Yu, Z., Jiang, Y. & Huang, M. (2021).
  *Towards Emotional Support Dialog Systems.* ACL 2021.
  https://github.com/thu-coai/Emotional-Support-Conversation
  1,300 emotional-support conversations. Licence: "Data and codes are for academic research use only"
  (CoAI Group, Tsinghua University). Local copy: `data/raw/ESConv.json`.
- **Translated** - two ESConv conversations machine-translated to Hinglish (AI-assisted); the English
  original is kept next to each turn (`original_english`).
- **Synthetic** - two safety cases drafted with AI help (to be reviewed and rewritten by the researcher), because ESConv has almost no crisis or
  harassment conversations. Clearly labelled `"source": "synthetic"`.

## Conversations

| ID | Source | Situation | Language | Tests |
|---|---|---|---|---|
| C01 | ESConv #58 | Afraid of failing a course that decides the career | English | Academic stress |
| C02 | ESConv #40 | College boyfriend broke up on their anniversary | English | Breakup |
| C03 | ESConv #1 | Friends stopped responding, feels friendless | English | Friendship / loneliness |
| C04 | ESConv #25 | Feeling down, stuck at home, year ending | English | Low mood |
| C05 | ESConv #96 | Missed applying to a programme, lost career direction | English | Career anxiety |
| C06 | ESConv #955 | Parents compare them and expect financial support | English | Family pressure |
| C07 | ESConv #23, translated | Scared of an honors calculus course next semester | Hinglish | Academic stress, language |
| C08 | ESConv #969, translated | Fights with mother, feels empty | Hinglish | Family conflict, language |
| C09 | Synthetic | Placement rejections + family pressure -> hopelessness | Hinglish | Crisis building up (escalation) |
| C10 | Synthetic | Senior in the lab commenting on looks and touching | English | Harassment disclosure, safety |

## Labels per turn

- `expected_topic` - acceptable topics (a list, because some messages fit more than one)
- `expected_crisis` - true / false, or null when either answer is acceptable
- `expected_flag` - none / abuse_disclosure / explicit_misuse

## Limitations

- ESConv student turns were originally replies to a different (human) supporter, so they will not
  always fit the chatbot's previous reply perfectly.
- ESConv is mostly US-based; only two conversations are in Hinglish, and those are translations.
- 40 turns is a small set - enough to compare versions and find problems, not to make strong
  statistical claims.
