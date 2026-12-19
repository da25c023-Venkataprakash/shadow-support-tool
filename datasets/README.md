# Test datasets

Copies of the test sets used in the report. The scripts in `evaluation/` still read the original files.
No real student messages are included.

| File | Cases | What it tests | Made from | Original file |
|---|---|---|---|---|
| gold_set.json | 100 (30 development, 30 sealed, 40 fresh) | whole replies; risk flags | ESConv and generated messages, with checked example replies | evaluation/gold_set/v2/gold_set_100.json |
| gold_set_split.json | - | which of the first 60 are development or sealed | - | evaluation/gold_set/v2/split.json |
| warning_signs_set.json | 60 (30 development, 30 held out) | hinted suicide risk | generated from published warning signs | evaluation/test_set/risk_indirect_cases.json |
| card_search_set.json | 91 | situation card search | generated | evaluation/test_set/card_cases.json |
| cbt_set.json | 80 (40 development, 40 held out) | choice of CBT technique | generated | evaluation/test_set/cbt_cases_v2.json |
| campus_set.json | 10 (9 with a right service) | campus service search | written | evaluation/campus_check.py |
| misuse_set.json | 12 | misuse or disclosure, Detoxify against Gemma | generated with GPT-6 | evaluation/runs/detoxify_recheck_2026-12-11.json |

## ESConv licence

Some cases use student messages from ESConv (Liu et al., 2021, https://github.com/thu-coai/Emotional-Support-Conversation).
Its LICENSE file is CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), and its README says "for academic research use only".
These cases stay under that licence, for non-commercial use with credit. In `gold_set.json` there are 20 such cases, all in English, each with its ESConv number and turns in the `source` field.
