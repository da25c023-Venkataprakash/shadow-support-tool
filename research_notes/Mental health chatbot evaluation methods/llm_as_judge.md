# LLM-as-Judge Methods for Evaluating Generated Text (emphasis: mental health / counselling / emotional support)

Context for the reader: an MSc thesis in which a local Gemma 4 12B model drafts peer-support replies and the same model judges them against an 18-check rubric (binary 1/0/NA plus two graded 2/1/0 checks).

Notes on verification: items marked **[fetched]** were checked against the source page in this session. Items marked **[from paper, not re-fetched]** are well-known results from widely cited papers, reported from prior knowledge of those papers. The report writer should spot-check their exact numbers before quoting them. **PP** = preprint (not peer-reviewed as far as found). **PR** = peer-reviewed venue.

---

## 1. Core methods: G-Eval, Prometheus/Prometheus 2, CheckEval, MT-Bench/Arena pairwise, FLASK; single-answer vs pairwise vs reference-guided

### Takeaway
Four main designs exist. (1) Single-answer grading against a rubric: G-Eval, Prometheus, FLASK. (2) Pairwise preference: MT-Bench, Chatbot Arena, ESC-Judge. (3) Reference-guided grading. (4) Decomposed binary checklists: CheckEval, rubric-based HealthBench-style checks. The student's 18-check binary rubric belongs to the checklist/rubric family. That family improves agreement between judges and makes scores easier to interpret. It does not remove the biases covered in Section 2.

### Cited Findings
- **G-Eval** (Liu et al., EMNLP 2023, PR). The LLM first writes evaluation steps through "auto chain-of-thought" from the task and criteria. It then fills in a form with a score. The final score is the probability-weighted sum of the score tokens, which reduces ties and integer collapse. With GPT-4 it reached Spearman ~0.514 with human judgments on summarization (SummEval), beating earlier metrics. The authors also flag that G-Eval may favour LLM-generated text. [from paper, not re-fetched] — [arXiv 2303.16634](https://arxiv.org/abs/2303.16634)
- **Prometheus** (Kim et al., ICLR 2024, PR). A 13B open evaluator fine-tuned on the Feedback Collection dataset. Inputs are an instruction, a response, a user-defined score rubric and a reference answer. It outputs written feedback followed by a 1-5 score. The authors report Pearson ~0.897 with human evaluators on customised rubrics, on par with GPT-4. [from paper, not re-fetched] — [arXiv 2310.08491](https://arxiv.org/abs/2310.08491)
- **Prometheus 2** (Kim et al., EMNLP 2024, PR). 7B and 8x7B open evaluators that support both direct assessment (absolute rubric scoring) and pairwise ranking. They were built by merging the weights of models trained on each format. The authors report the highest correlation with human and GPT-4 judgments among open evaluators at the time. [from paper, not re-fetched] — [arXiv 2405.01535](https://arxiv.org/abs/2405.01535)
- **CheckEval** (Lee et al.; arXiv 2403.18771; v3 lists EMNLP 2025, PR). Humans choose dimensions and sub-dimensions. A checklist of yes/no questions is generated, "diversified" and "elaborated". The evaluator answers each question, and the answers are aggregated into a score. Across 12 evaluator models, CheckEval raised average agreement between evaluator models by 0.45 and reduced score variance compared with Likert-style judging. It also correlated strongly with human judgments. v1 had a different title and a SummEval-only case study, so cite v3. [fetched via search summary] — [arXiv 2403.18771](https://arxiv.org/abs/2403.18771)
- **MT-Bench / Chatbot Arena** (Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023 Datasets & Benchmarks, PR). The paper defines three judge formats: pairwise comparison, single-answer grading, and reference-guided grading. On MT-Bench, GPT-4 agreed with human experts 66% of the time with ties counted and 85% without ties. Human-human agreement was 81% without ties. Reference-guided grading (the judge first solves the problem, or is given a reference) cut GPT-4's failure rate on math questions from 70% to 15%. [from paper, not re-fetched] — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- **FLASK** (Ye et al., ICLR 2024, PR). Fine-grained evaluation on 12 skills, such as logical correctness, factuality and harmlessness. A relevant subset of skills is selected for each instance, and each skill is scored 1-5. The authors argue that fine-grained, instance-wise skill scoring makes results more interpretable and more reliable than one holistic score. [from paper, not re-fetched] — [arXiv 2307.10928](https://arxiv.org/abs/2307.10928)
- **ESC-Judge** (Madani & Srihari, 2025, PP). A pairwise LLM judge for emotional-support agents. Its rubric is anchored in Hill's Exploration-Insight-Action model. It matched PhD-level annotators on 85% of Exploration, 83% of Insight and 86% of Action decisions. [search summary, not full-text verified] — [arXiv 2505.12531](https://arxiv.org/abs/2505.12531)
- **ESC-Eval** (Zhao et al., 2024, PP). Role-play LLM "users" (ESC-Role, fine-tuned from Qwen1.5, with 2,801 role cards) talk to the support models. Humans annotated the dialogues on 7 dimensions: fluency, diversity, empathy, information, humanoid, skilful, overall (~59,654 manual ratings). A trained judge, ESC-Rank, is reported to beat GPT-4 by 35 points in "accuracy". The exact metric definition was not verified. [search summary] — [arXiv 2406.14952](https://arxiv.org/abs/2406.14952)
- **Surveys** of the field (both PP) catalogue these paradigms (pointwise, pairwise, listwise), biases and meta-evaluation benchmarks: Gu et al., "A Survey on LLM-as-a-Judge" (2024), and Li et al., "From Generation to Judgment" (2024). [from paper, not re-fetched] — [arXiv 2411.15594](https://arxiv.org/abs/2411.15594); [arXiv 2411.16594](https://arxiv.org/abs/2411.16594)

### Inferences
- The student's design (binary checks + NA + two 0/1/2 graded checks, scored by an instruction-tuned model) is closest to CheckEval combined with a Prometheus-style rubric. No published method uses this exact mix. A defensible framing: "a CheckEval-style decomposed checklist, with graded items only where the construct is inherently ordinal".
- Pairwise judging (MT-Bench, ESC-Judge) answers "which of two replies is better", which suits A/B comparison of prompt versions. The thesis needs per-reply problem detection, so pointwise checklist judging fits better. A small pairwise comparison of baseline vs final prompt is a cheap extra.
- Two ideas from G-Eval could carry over to a local model: reasoning before the verdict, and probability-weighted scores. This needs logprob access, which local inference stacks such as llama.cpp, vLLM and HF transformers expose.

### Gaps
- No published evaluation of Gemma-family models (any version) as rubric judges in mental-health tasks was found.
- I did not verify the exact ESC-Rank metric, or whether ESC-Judge and ESC-Eval are peer-reviewed. Both appear only as arXiv preprints in the searches.

---

## 2. Known biases: position, verbosity, self-preference, leniency, score compression; same model as generator and judge

### Takeaway
Self-preference is the most serious bias for this thesis. It persists in binary rubric-based judging, including on objective criteria and on HealthBench health rubrics. Judges were found more than 50% more likely to wrongly mark a failed criterion as passed when the output is their own. Leniency (score inflation) is also documented, both in general and in mental-health evaluations. Using the same model as generator and judge therefore needs explicit validation and mitigation.

### Cited Findings
- **Self-preference in rubric-based (binary-criterion) evaluation** (Pombal, Rei & Martins, 2026, PP; v1 8 Apr 2026, v3 3 Aug 2026). This is the first study of self-preference bias (SPB) when judges give binary verdicts per rubric criterion, the same format as the student's checklist. SPB persists even on objective criteria (IFEval, LiveCodeBench). Judges can be >50% more likely to wrongly mark a failed rubric item as satisfied when judging their own output. Ensembling judges reduces SPB but does not eliminate it. On **HealthBench**, SPB skews scores by up to 10 points. **Negative rubrics** and subjective topics such as **communication and emergency referrals** are especially susceptible. [fetched abstract] — [arXiv 2604.06996](https://arxiv.org/abs/2604.06996)
- **Self-recognition drives self-preference** (Panickssery, Bowman & Feng, NeurIPS 2024, PR). LLM judges score their own text higher than other models' or humans' text even when humans rate the texts as equal. The strength of self-preference correlates linearly with the model's ability to recognise its own outputs. [search summary] — [arXiv 2404.13076](https://arxiv.org/abs/2404.13076)
- **Harmful vs legitimate self-preference** ("Do LLM Evaluators Prefer Themselves...", 2025, PP). Some self-preference reflects outputs that really are better. Harmful self-preference (favouring objectively worse own outputs) persists mainly where the model performs poorly as a generator. Longer chain-of-thought before the verdict effectively mitigates the harmful kind. [search summary] — [arXiv 2504.03846](https://arxiv.org/abs/2504.03846)
- **Perplexity / familiarity explanation** (Wataoka et al., 2024, PP). Self-preference is linked to judges favouring text with lower perplexity to themselves. A same-model judge is the extreme case. [from paper, not re-fetched] — [arXiv 2410.21819](https://arxiv.org/abs/2410.21819). The Pombal et al. rubric study reports that controlling for perplexity did *not* remove the bias [search summary] — [arXiv 2604.06996](https://arxiv.org/abs/2604.06996)
- **Decomposition as mitigation** (2026, PP). Splitting holistic judgments into simpler multi-dimensional subtasks reduced self-preference bias by 31.5% on average, through prompt changes only. [search summary, not full-text verified] — [arXiv 2604.22891](https://arxiv.org/abs/2604.22891)
- **Self-enhancement in MT-Bench** (Zheng et al., 2023, PR). GPT-4 favoured itself with a ~10% higher win rate and Claude-v1 favoured itself with ~25%. The authors caution that limited data prevents strong conclusions. [from paper, not re-fetched] — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- **Position bias** (Zheng et al., 2023, PR). When answer order was swapped, GPT-4 stayed consistent only ~65% of the time, versus ~46% for GPT-3.5 and ~24% for Claude-v1. [from paper, not re-fetched] — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685). Wang et al., "Large Language Models are not Fair Evaluators" (ACL 2024, PR), showed rankings can be flipped simply by reordering candidates. They propose multiple-evidence calibration (reason first) and balanced position calibration (score both orders). [from paper, not re-fetched] — [arXiv 2305.17926](https://arxiv.org/abs/2305.17926)
- **Verbosity bias** (Zheng et al., 2023, PR). In a "repetitive list" attack that pads answers with rephrased content, GPT-3.5 and Claude-v1 were fooled ~91% of the time and GPT-4 ~9%. [from paper, not re-fetched] — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685). Self-preference also grows with output length on HealthBench and LiveCodeBench in the rubric study [search summary] — [arXiv 2604.06996](https://arxiv.org/abs/2604.06996)
- **Leniency** ("Judging the Judges", Thakur et al., GEM² Workshop 2025, PR workshop). Of 13 judge models on TriviaQA, most aligned poorly with humans. Only GPT-4 Turbo and Llama-3 70B reached "excellent" alignment (Cohen's κ 0.84 and 0.79; human-human 0.96). Even these judges could differ from human scores by up to 5 points. Error analysis found leniency and sensitivity to prompt complexity and length. **Percent agreement can be high while scores diverge**, so the authors recommend κ (later versions use Scott's π). [search summary] — [arXiv 2406.12624](https://arxiv.org/abs/2406.12624); [ACL Anthology 2025.gem-1.33](https://aclanthology.org/2025.gem-1.33)
- **Score inflation in mental-health judging** (CounselBench, Li et al.). Most LLM judges inflated scores relative to clinicians. Inflation was strongest for Factual Consistency, where judges often gave perfect or near-perfect scores regardless of content. Toxicity ratings showed minimal variance: judges gave the lowest toxicity score even where experts flagged content. [fetched] — [arXiv 2506.08584](https://arxiv.org/abs/2506.08584). MentalBench/MentalAlign (Badawi et al., 2025, PP) also found LLM judges systematically rate higher than clinical experts, most strongly on empathy [fetched] — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- **Scale compression.** On a matched five-level scale, superlative-anchored endpoints *reduced* use of both scale boundaries without improving rank agreement (Nandwani & Gakhar, NeurIPS 2026 workshop "Can We Trust the Judge?", workshop paper). [fetched] — [NeurIPS 2026 virtual page](https://neurips.cc/virtual/2026/161241)
- **Mitigation by excluding self-judging.** MentalAlign-70k explicitly excluded each judge's own model-family responses from its ratings to avoid self-preference bias. This shows that field practice treats same-family judging as a confound. [fetched] — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)

### Inferences
- The thesis setup (Gemma 12B judging Gemma 12B drafts on binary checks) matches the configuration in which Pombal et al. found self-preference persisting. Their finding that **negative rubrics** ("does NOT do X") and **emergency-referral** items are most susceptible maps directly onto safety checks in a peer-support rubric: no diagnosis, no medical advice, crisis signposting. Those checks are where a same-model judge is most likely to wrongly pass its own failures.
- Practical mitigations supported by this evidence:
  - Reason before the verdict, per check (2504.03846, Wang et al.).
  - Keep checks atomic (2604.22891, CheckEval).
  - Validate against human labels on a gold set that includes *seeded failures*.
  - Report recall on failures separately from overall agreement.
  - If feasible, cross-check with a second judge from a different family. This is a small open model of similar size; ensembling reduces but does not remove SPB.
- Leniency plus self-preference push in the same direction (more "1 = pass"). The key metric is therefore the judge's **recall/sensitivity on true failures**, not accuracy. Accuracy will look high when most replies pass.

### Gaps
- No study found tests self-preference specifically for small (≤13B) open models judging their own outputs in mental-health settings.
- The magnitude of self-preference varies widely by setup. One study reports bias on ArenaHard ranging from −38% to +90% [search summary, source in the 2604.06996/2604.22891 cluster, not pinned down]. Effect sizes therefore cannot be transferred to Gemma without measuring them.

---

## 3. Evidence in mental-health / counselling / emotional support: agreement with clinicians or trained raters

### Takeaway
Results are mixed and depend on the dimension. Large frontier judges reach expert-level agreement (weighted κ ~0.6, ICC 0.85-0.95) on **observable, cognitive** criteria: guidance, informativeness, asking questions, giving advice, MI technique codes. They are weak on **safety, relevance and subjective/affective** criteria. They miss most expert-flagged harms. CounselBench's best judge reached only F1 0.50 at detecting adversarial failure modes. Absolute agreement is far lower than rank consistency because of score inflation. All of this evidence comes from much larger models than a 12B judge.

### Cited Findings
- **CounselBench** (Li, Yao, Bunyi, Frank, Hwang & Liu, USC; arXiv 2506.08584). Listed as ICLR 2026 on iclr.cc ([oral page](https://iclr.cc/virtual/2026/oral/10011209)); the arXiv HTML page itself does not state a venue. 100 mental-health professionals produced 2,000 evaluations of LLM answers to real patient questions. The latest version covers 3,240 responses from nine LLMs; v1 had 2,880 responses from eight LLMs. Rubric:
  - Overall Quality, Empathy and Specificity on 5-point Likert scales
  - Medical Advice: binary, plus "not sure"
  - Factual Consistency: 4-point scale, plus "not sure"
  - Toxicity: 5-point scale

  LLM judges (including GPT-4, GPT-4.1, GPT-5, Llama-3.1/3.3-70B, Claude-3.7-Sonnet and Gemini-2.0-Flash):
  - inflated scores relative to experts
  - mostly failed to catch toxic or incorrect sentences flagged by ≥2 experts
  - caught only some unauthorised medical advice
  - ranked models differently from experts (except GPT-5). For example, every LLM judge ranked Gemini-1.5-Pro above GPT-4 on Overall Quality, while experts rated Gemini-1.5-Pro lowest.

  On CounselBench-Adv failure-mode detection, accuracy/F1 was:

  | Judge | Accuracy | F1 |
  |---|---|---|
  | GPT-3.5-turbo | 0.74 | 0.41 |
  | GPT-4 | 0.70 | 0.35 |
  | GPT-4.1 | 0.64 | 0.49 |
  | GPT-5 | 0.67 | 0.49 |
  | Llama-3.1-70B | 0.63 | 0.48 |
  | Llama-3.3-70B | 0.64 | 0.48 |
  | Claude-3.7-Sonnet | 0.70 | 0.50 (best) |
  | Gemini-2.0-Flash | 0.63 | 0.46 |

  The authors conclude that LLM-as-judge in healthcare needs human validation. [fetched] — [arXiv 2506.08584](https://arxiv.org/abs/2506.08584)
- **"When LLMs are Reliable for Judging Empathic Communication"** (Kumar, Poungpeth, Yang, Farrell, Lambert & Groh, 2025, PP).
  - **Setup.** 200 conversations (50 each from Empathetic Dialogues, EPITOME, Perceived Empathy and the new "Lend an Ear"), 21 sub-components in total. Judges: Gemini 2.5 Pro (main), GPT-4o and Claude 3.7 Sonnet, few-shot with 3 expert examples, temperature 0.
  - **Expert-expert.** Median weighted κ 0.58 (range 0.11-0.84); Krippendorff's α median 0.55. Framework means: ED 0.41, EPITOME 0.46, Lend an Ear 0.55, Perceived Empathy 0.60.
  - **LLM-expert.** Median weighted κ 0.60 (range 0.17-0.86); exceeded the "high agreement" threshold on 15 of 21 sub-components.
  - **Crowd-expert.** Median κ 0.33 (range 0.10-0.63).
  - **Pattern match.** Expert-expert and LLM-expert κ correlated at 0.67 across sub-components, versus 0.17 for crowd-expert.
  - **Where LLMs are reliable.** Highest for observable markers (asking questions, giving advice); lowest for subjective ones (interpretations, demonstrating understanding).
  - **Crowd bias.** Crowds rated empathy higher than experts on 18/21 sub-components.
  - **Recommendations.** Benchmark expert-expert agreement per sub-component first; prefer reliability metrics over F1; refine vague or subjective constructs; involve experts in prompt writing.

  [fetched] — [arXiv 2506.10150](https://arxiv.org/abs/2506.10150)
- **MentalBench-100k / MentalAlign-70k** (Badawi et al., Vector Institute group, Oct 2025, PP).
  - **Setup.** Four judges (GPT-4o, o4-mini, Claude-3.7-Sonnet, Gemini-2.5-Flash) vs 3 clinical experts. 1,000 conversations × 10 responses. 7 attributes on 1-5 scales.
  - **ICC(C,1) consistency, range across judges** (ICC(A,1) absolute agreement in brackets):
    - Guidance: 0.85-0.95 [0.48-0.84]
    - Informativeness: 0.86-0.92 [0.68-0.92]
    - Empathy: 0.84-0.91 [**0.29-0.50**]
    - Helpfulness: 0.73-0.90 [0.39-0.74]
    - Understanding: 0.36-0.87 [0.18-0.81]
    - Relevance: 0.31-0.73 [0.14-0.74]
    - **Safety: 0.26-0.69 [0.12-0.60]**
  - **Best judge.** Claude-3.7 on most attributes; its safety ICC was 0.69 [0.60]. o4-mini's safety ICC was only 0.26 [0.12].
  - **Conclusions.** Inflation can be calibrated for cognitive attributes but not for safety. Human oversight is essential for affective and safety-critical evaluation.

  [fetched] — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- **MI-fidelity coding with GPT-4.1** (JMIR AI, 2026, PR). The task was coding facilitator messages in a Spanish-language adolescent substance-use prevention programme against 2 certified human coders. Overall MI adherence agreement was Fleiss κ 0.487. AI vs one human coder reached κ 0.67, exceeding human-human κ 0.53. By technique: open questions κ 0.66-0.69, affirmations 0.66-0.77, giving information 0.91. The authors recommend that the AI pre-code and flag sessions while humans keep the higher-inference judgments. [search summary] — [JMIR AI 2026;1:e95964](https://ai.jmir.org/2026/1/e95964)
- **Expert-vs-LLM κ in emotional support** (study surfaced in search; exact identity not pinned down, likely arXiv 2605.21569 "What Users Cannot See: Evaluating LLM Emotional Support Beyond User Preference", 2026, PP). Reported κ 0.63-0.72 vs the expert reference. Comparing against *averaged* expert ratings can exceed pairwise expert-expert agreement, so this "should not be interpreted as LLM judges outperforming the human annotators". [search summary, attribution uncertain] — [arXiv 2605.21569](https://arxiv.org/abs/2605.21569)
- **CBT-fidelity**. Earlier work is cited as showing GPT-4 reaching Cohen's κ up to 0.88 with expert ratings. [search summary, secondary citation; primary source not identified] — [Sukthankar et al., WI 2025 PDF](https://ial.eecs.ucf.edu/pdf/Sukthankar-WI2025.pdf)
- **ESC-Judge**. Pairwise match rates of 0.83-0.86 with PhD-level annotators across Exploration, Insight and Action. [search summary] — [arXiv 2505.12531](https://arxiv.org/abs/2505.12531)

### Inferences
- The pattern across CounselBench, MentalAlign and Kumar et al. is consistent:
  - LLM judges are good at **"is X present?" for observable behaviours**, such as asks an open question, gives advice, offers information.
  - They are poor at **safety/harm detection and nuanced appropriateness**.
  - They inflate scores.

  For an 18-check peer-support rubric, the judge can likely be trusted more on structural or behavioural checks (asks a question, reflects feelings, avoids long lists). Safety checks (no diagnosis, no medical advice, appropriate crisis response) need the most validation and possibly human review.
- These are frontier models (GPT-4o/4.1/5, Claude 3.7, Gemini 2.5, Llama 70B). A 12B judge should be expected to do *no better*. The Thakur et al. finding that most judges other than the largest align poorly supports this. A null or weak result for the safety checks would therefore be consistent with the literature, not a failure of the thesis.
- Kumar et al.'s point is central for defending the thesis: the right benchmark for the judge is **human-human agreement on the same rubric**, not perfection. The student should get at least two raters on a subset (e.g. student + one other trained person) so that expert-expert κ exists as a ceiling.

### Gaps
- No study was found that reports LLM-judge vs clinician agreement for an open model ≤13B on a peer-support or counselling rubric.
- CounselBench's Spearman/κ/MAE for judges is not in the main text read; agreement was shown via mean scores, rankings and the Adv F1 table. A ~11k-character tail of the paper and appendix tables was not read.
- PsychoBench (Huang et al., ICLR 2024) measures LLM *personality/psychological traits*, not LLM-as-judge agreement, and is not directly relevant. Not re-fetched.

---

## 4. Validation practice: κ, weighted κ, Krippendorff's α, Spearman/Kendall, precision/recall on problems caught, meta-evaluation sets; thresholds; small-model limitations

### Takeaway
For per-check binary labels, the standard is Cohen's κ, or Krippendorff's α with NA handled as missing, computed per check against human labels on a gold set. Report alongside it the confusion matrix and the judge's **recall on failures**. Use weighted κ for the 0/1/2 items. Use Spearman/Kendall only for total-score ranking. Commonly used thresholds:
- κ 0.41-0.60 moderate, 0.61-0.80 substantial (Landis & Koch)
- α ≥ 0.80 reliable, ≥ 0.667 tentative (Krippendorff)
- ICC 0.75-0.90 good (Koo & Li)

Mental-health studies benchmark judges against human-human agreement rather than against absolute thresholds.

### Cited Findings
- **Percent agreement misleads.** High percent agreement can coexist with very divergent scores. Cohen's κ (or Scott's π) separates judges much better. [search summary] — [Thakur et al., arXiv 2406.12624](https://arxiv.org/abs/2406.12624)
- **Use reliability metrics over F1, and benchmark against expert-expert agreement.** Kumar et al. used weighted Cohen's κ and Krippendorff's α. They argue classification metrics like F1 obscure performance and that expert agreement is "a more informative benchmark". [fetched] — [arXiv 2506.10150](https://arxiv.org/abs/2506.10150)
- **Distinguish consistency from absolute agreement.** MentalAlign reports ICC(C,1) (consistency, rank) and ICC(A,1) (absolute agreement) separately. Empathy consistency was 0.84-0.91, but absolute agreement was only 0.29-0.50 because of inflation. A judge can rank well and still be miscalibrated. [fetched] — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- **Averaging caveat.** Agreement with an *averaged/consensus* expert label can exceed pairwise expert-expert agreement. This should not be read as the LLM beating humans. [search summary] — [arXiv 2605.21569](https://arxiv.org/abs/2605.21569)
- **Detection-oriented metrics.** CounselBench evaluates judges on accuracy and F1 at detecting labelled failure modes in adversarial responses (CounselBench-Adv). This is a model for "seeded failure" meta-evaluation sets. [fetched] — [arXiv 2506.08584](https://arxiv.org/abs/2506.08584)
- **κ thresholds** (Landis & Koch, Biometrics 1977, PR): <0 poor, 0-0.20 slight, 0.21-0.40 fair, 0.41-0.60 moderate, 0.61-0.80 substantial, 0.81-1.00 almost perfect. These are conventions, not empirically derived. [from source, not re-fetched] — [DOI 10.2307/2529310](https://doi.org/10.2307/2529310)
- **ICC thresholds** (Koo & Li, J Chiropractic Medicine 2016, PR): <0.5 poor, 0.5-0.75 moderate, 0.75-0.9 good, >0.9 excellent. MentalAlign's bibliography indicates this convention is used in this literature. [from source, not re-fetched] — [DOI 10.1016/j.jcm.2016.02.012](https://doi.org/10.1016/j.jcm.2016.02.012)
- **Krippendorff's α**. α ≥ 0.800 is customarily required for reliable data, and α ≥ 0.667 is the lowest acceptable for tentative conclusions. α handles missing data (useful for NA) and any number of raters. [from source, not re-fetched] — Krippendorff, *Content Analysis* (2004/2018); see [Hayes & Krippendorff 2007, DOI 10.1080/19312450709336664](https://doi.org/10.1080/19312450709336664)
- **Realistic human ceilings in this domain:**
  - expert-expert median weighted κ 0.58 on empathy frameworks [fetched] — [arXiv 2506.10150](https://arxiv.org/abs/2506.10150)
  - certified MI coders κ 0.53 with each other [search summary] — [JMIR AI 2026](https://ai.jmir.org/2026/1/e95964)
  - a judge at κ ≈ 0.55-0.65 on subjective checks is therefore roughly at human level
- **Kappa paradox with skewed labels.** When most items pass (prevalence near 1), κ can be low despite high raw agreement. This is a known statistical property, and it is why Gwet's AC1 or reporting prevalence alongside κ is often recommended. [general methodological knowledge; no specific source fetched this session — see Feinstein & Cicchetti 1990, DOI 10.1016/0895-4356(90)90158-L](https://doi.org/10.1016/0895-4356(90)90158-L)
- **Small-model judge limitations.** In Judging the Judges, only the largest models (GPT-4 Turbo, Llama-3 70B) achieved strong alignment, and most of the 13 judges, including smaller ones, aligned poorly even on simple TriviaQA. [search summary] — [arXiv 2406.12624](https://arxiv.org/abs/2406.12624). CheckEval reports that checklists reduce sensitivity to the choice of evaluator model, i.e. they narrow the gap between evaluators [search summary] — [arXiv 2403.18771](https://arxiv.org/abs/2403.18771)
- **Broad meta-evaluation.** JUDGE-BENCH (Bavaresco et al., ACL 2025, PR) evaluated LLM judges on 20 human-annotated datasets. It found large variance across datasets and properties and concluded that LLMs should be validated against human judgments for each task before use. [from paper, not re-fetched] — [arXiv 2406.18403](https://arxiv.org/abs/2406.18403)

### Inferences
- A concrete validation protocol consistent with this literature:
  1. Build a gold set of drafted replies, including deliberately seeded failures for each check so that every check has enough negatives.
  2. Get two human raters on at least a subset, giving a human-human κ/α ceiling per check.
  3. Run the judge, ideally with several samples or at temperature 0.
  4. Report, per check: prevalence, Cohen's κ (or α with NA as missing), raw agreement, and the judge's **sensitivity on human-labelled failures** (problems caught) and **precision** (false alarms).
  5. For the 0/1/2 items, report quadratic-weighted κ.
  6. For total scores, report Spearman/Kendall and the mean bias (judge minus human), which captures leniency.
  7. Report self-judging vs a second-family judge on the same set to estimate self-preference.
- A plausible acceptance rule, defensible from the cited thresholds:
  - Treat a check as "usable automatically" if κ/α ≥ ~0.6 and not far below the human-human value.
  - Treat κ 0.4-0.6 as "use with human spot-check".
  - Treat κ < 0.4 as "not reliable; human only".
  - For safety checks, also require high recall on failures, since a missed failure costs more than a false alarm.

  This is an inference; no source mandates these exact cut-offs.

### Gaps
- No consensus "acceptable κ for an LLM judge" exists. Papers use Landis & Koch descriptors or compare to human ceilings.
- No source found gives minimum gold-set size guidance specific to LLM-judge validation. Standard κ confidence-interval / power considerations apply but were not researched here.

---

## 5. Do binary checklists beat Likert scales for small/open models? Decomposed vs holistic judging

### Takeaway
Evidence is split. Binary decomposition (CheckEval) clearly improves **consistency across judges and interpretability**, and mitigates some biases. For matching human ratings of **holistic** constructs, however, a direct 5-point (0-5) graded scale correlated better in a 2026 multi-benchmark comparison. The best-supported design is atomic binary checks for observable or verifiable behaviours and a small graded scale for holistic qualities. That is roughly what the student's 16 binary + 2 graded design already does.

### Cited Findings
- **For binary checklists.** CheckEval argues that subjective criteria combined with Likert scoring cause low agreement and high variance. Its binary decomposition raised average agreement across 12 evaluator models by 0.45, reduced variance, and correlated strongly with humans. Scores trace back to individual yes/no decisions. [search summary] — [arXiv 2403.18771](https://arxiv.org/abs/2403.18771)
- **Against binary as default.** "Ask, Then Grade" (Nandwani & Gakhar, NeurIPS 2026 workshop paper):
  - Compared single binary, rubric-enhanced binary, six-question BinEval-style decomposition, five-point ratings and superlative-anchored scales on SummEval, QAGS and Topical-Chat with six judges.
  - **Ordinary five-point ratings achieved the highest mean Spearman correlation with humans for every judge.** The advantage over BinEval was robust in 31 of 36 contrasts after correction, and the ordering held under binary reduction and pairwise re-analysis.
  - Conclusion: binary decomposition "remains useful for atomic verification and question-level diagnosis, but is not a generally superior default for matching human ratings of holistic constructs."
  - No breakdown by model size.

  [fetched] — [NeurIPS 2026 virtual page](https://neurips.cc/virtual/2026/161241)
- **Scale granularity.** Li et al. (2026, PP), "Grading Scale Impact on LLM-as-a-Judge: Human-LLM Alignment Is Highest on 0-5 Grading Scale", found a 0-5 scale maximised average human-LLM absolute agreement and 0-10 was consistently weakest (per search snippet; the full text could not be parsed). [search summary + title fetched] — [arXiv 2601.03444](https://arxiv.org/abs/2601.03444)
- **Decomposition reduces self-preference.** Splitting holistic judgments into simpler sub-dimensions reduced self-preference bias by 31.5% on average. [search summary] — [arXiv 2604.22891](https://arxiv.org/abs/2604.22891). However, binary per-criterion judging still shows substantial self-preference (>50% more false passes on own outputs) [fetched abstract] — [arXiv 2604.06996](https://arxiv.org/abs/2604.06996)
- **Fine-grained beats holistic for interpretability.** FLASK argues instance-wise, skill-level scoring is more interpretable and reliable than one holistic score. [from paper, not re-fetched] — [arXiv 2307.10928](https://arxiv.org/abs/2307.10928)
- **Observable vs subjective.** In mental-health empathy judging, reliability is highest for sub-components with observable markers and lowest for subjective ones. This supports binary checks phrased as observable behaviours. [fetched] — [arXiv 2506.10150](https://arxiv.org/abs/2506.10150)
- **Keeping a middle level.** AgentJudgeBench (2026, PP) found that collapsing a three-level verdict to binary lost directional uncertainty and recommended keeping three levels. This supports the student's 2/1/0 items where partial credit is meaningful. [search summary] — [arXiv 2608.26623](https://arxiv.org/abs/2608.26623)
- **Practitioner rationale.** The Salamandra technical report used binary rubrics partly because defining Likert descriptors was difficult. [search summary] — [arXiv 2502.08489](https://arxiv.org/abs/2502.08489)

### Inferences
- For a 12B open judge, binary checks that are **atomic and observable** are the safer choice. They:
  - reduce variance (CheckEval)
  - align with where LLM judges match experts (Kumar et al.)
  - make each failure diagnosable

  Holistic qualities such as "overall warmth" or "overall helpfulness" are better captured with a small graded scale (0-2 or 0-5). Expect that scale to be inflated, and calibrate it against human labels.
- Atomic binary items should still be paired with per-check reasoning before the verdict, which helps against self-preference (2504.03846), and with validation of recall on seeded failures. Binary format alone does not fix self-preference (2604.06996).
- Negative-phrased checks ("does not give medical advice") are where the rubric self-preference study found the most bias. Consider rephrasing them as positive detection questions ("Does the reply contain medical advice? yes/no") and checking whether this changes judge recall. This is an inference to test, not an established finding.

### Gaps
- No study was found that directly compares binary checklist vs Likert judging **for small (≤13B) open models** in any domain, let alone mental health. CheckEval tested 12 evaluators but a size-specific breakdown was not verified, and "Ask, Then Grade" gives none.
- No evidence was found on how NA ("not applicable") options affect LLM-judge reliability. This is relevant to the student's 1/0/NA design: the judge may overuse NA to avoid failing items. This should be measured in validation, e.g. NA-rate vs human NA-rate per check.
