# Making replies less robotic - what was tried (2026-10-07)

Problem: replies felt like an interrogation (analytical question every turn),
then like a self-help book (stock phrases, asking permission: "want to tell me more?").

Test: C01 (ESConv #58, English) and C07 (ESConv #23 translated, Hinglish) from
evaluation/test_set, 8 replies per run. Runs in evaluation/runs/, judge scores
in the *_scores_gemma4-12b.csv files. Compare with:
`python evaluation/compare_runs.py evaluation/runs/A_baseline.json evaluation/runs/C_no_examples.json`

## Research behind the changes

- LLM empathy is "templatic": paraphrase + validation + emotional phrase, well
  liked but uniform (AI generates well-liked but templatic empathic responses,
  arXiv 2604.08479; Therapy as an NLP Task, arXiv 2409.02244).
- Motivational Interviewing: complex reflections - statements that guess a bit
  deeper than what was said - invite the person to say more without asking;
  reflections are statements, not questions (MI glossary; JMIR complex
  reflections study, PMC11448290).
- Examples written by real humans control style best (affective computing survey,
  arXiv 2408.04638); retrieving examples per message: LEMPEx (arXiv 2106.11791),
  D2RCU (arXiv 2404.02505), Emp-EEK (2025).
- Gemma's recommended sampling: temperature 1.0, top_k 64, top_p 0.95 (Gemma 4
  model card) - kept for replies. Classifier set to temperature 0 (a decision
  should be the same every time).

## Runs

| Run | What changed | Judge overall | My reading |
|---|---|---|---|
| A_baseline | empathy-first prompt, human fixed examples, no permission questions, stock-opener retry | 0.94 | warm but some stock phrases; one Hinglish reply in English |
| B_all_changes | A + "prefer complex reflections" prompt + classifier temp 0 + dynamic ESConv examples | 0.93 | WORSE: analytical questions came back ("what part of the outcome feels like the least likely worst-case scenario?"), more English in the Hinglish chat |
| C_no_examples | B without dynamic examples (fixed examples back) | 0.94 | BEST: curious friend-like questions, first real complex reflection, acknowledges effort, better Hinglish |

## Decisions

- Kept: complex-reflection prompt; classifier temperature 0 (re-checked: crisis
  7/7, abuse+explicit 5/5, no false alarms 3/3, topics 31/31, 0 false crisis flags).
- Reverted: dynamic examples (USE_EXAMPLES = False). Likely cause: the ESConv
  examples are English and many are question-style. Code kept (examples.py) -
  could work later with curated or Hinglish examples.

## Finding about the metrics

The judge scored A, B and C almost the same (0.93-0.94) although B was clearly
worse to read. None of M1-M6 measures naturalness or interrogation tone. A
sub-question like "sounds like a fellow student, not a counsellor or an
interviewer" is worth adding.

## Examples (run C)

- C01 t1: "That fear that failing this class will impact your whole future career, that's a lot to carry right now. Is it about the grades themselves, or what you picture happening after?"
- C01 t4: "Going to office hours with everyone else and still feeling like nothing's changing is awful. Since the material is causing so much anxiety, maybe trying to write down all the worries about the tests or the nursing path for just 15 minutes could help separate what you can actually control right now."
- C07 t3: "So, it's the comparison to that 'B' grade from two years ago that's digging into this calculus fear, even though it's a different context. ..."
- C07 t4: "Online tutors busy hone se aur campus band hone se toh aur stress hoga. Maybe for calculus, instead of trying to clear everything, what if you just list the first three topics from the syllabus and read through just the basic definitions for those three?"
