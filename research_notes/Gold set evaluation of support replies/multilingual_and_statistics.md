# Evaluating Hindi / Hinglish LLM outputs with LLM judges, and statistics for small evaluation sets

Notes compiled 27 Nov 2026. Items marked **[bg]** come from background knowledge (well-known papers) and their URLs/details were NOT re-fetched in this session; check them before citing. Items marked **[unreviewed]** are preprints or GitHub projects without peer review.

---

## A1. How reliable are LLM judges for non-English and Indic text?

### Takeaway
LLM judges agree with humans reasonably well in **pairwise** comparison for Hindi. Agreement drops a lot for **direct/absolute scoring**, for culturally loaded prompts, and for lower-resource languages. Known biases include score inflation, self-preference, over-decisiveness (few ties) and drift toward middling scores in low-resource languages. All major papers recommend calibrating against native-speaker judgments.

### Cited Findings
- **Hada et al., "Are Large Language Model-based Evaluators the Solution to Scaling Up Multilingual Evaluation?"** (Hada, Gumma, de Wynter, Diddee, Ahmed, Choudhury, Bali, Sitaram; Findings of EACL 2024). The authors calibrated GPT-4 evaluators against about 20K human judgments covering 3 generation tasks, 5 metrics and 8 languages. GPT-4 evaluators were biased toward higher scores. The authors recommend calibrating with native-speaker judgments, especially for low-resource and non-Latin-script languages. — [arXiv 2309.07462](https://arxiv.org/abs/2309.07462); [ACL Anthology 2024.findings-eacl.71](https://aclanthology.org/2024.findings-eacl.71)
- **METAL: Towards Multilingual Meta-Evaluation** (Hada, Gumma, Ahmed, Bali, Sitaram; Findings of NAACL 2024). This is a native-speaker-judged summarization dataset in 10 languages, built to test LLM evaluators. GPT-4 evaluators did best and GPT-3.5-Turbo did poorly. The reasoning LLM evaluators gave often did not match the reasoning human judges gave. — [arXiv 2404.01667](https://arxiv.org/abs/2404.01667); [ACL Anthology 2024.findings-naacl.148](https://aclanthology.org/2024.findings-naacl.148)
- **PARIKSHA** (Watts et al., EMNLP 2024): about 90K human evaluations across 10 Indic languages including Hindi, covering about 30 models, with both pairwise and direct assessment. Human evaluators were Karya workers, and GPT-4 served as the LLM judge. — [ACL Anthology 2024.emnlp-main.451](https://aclanthology.org/2024.emnlp-main.451/); [arXiv 2406.15053](https://arxiv.org/html/2406.15053v2)
  - Fleiss κ: pairwise human-human 0.54 vs human-LLM 0.49; direct assessment human-human 0.49 vs human-LLM 0.31. On cultural prompts, direct-assessment human-LLM κ falls to 0.24. — [arXiv 2406.15053v2](https://arxiv.org/html/2406.15053v2)
  - Hindi had the most data (20 models; 4,180 pairwise and 1,200 direct datapoints). Hindi was one of two languages, with Kannada, where pairwise LLM-human agreement was not lower than human-human agreement. — [same](https://arxiv.org/html/2406.15053v2)
  - Kendall τ between the human and LLM Elo leaderboards was 0.80 for pairwise and 0.67 for direct. — [same](https://arxiv.org/html/2406.15053v2)
  - The LLM judge called fewer ties than humans. When both responses were hallucinated, the LLM still picked one 87% of the time, against 53% for humans. — [same](https://arxiv.org/html/2406.15053v2)
  - Position consistency under option flip was above 90% for both humans and the LLM. Both showed a slight preference for longer responses, with humans slightly more biased. Self-bias: GPT-4's average Elo rank rose 1.4 places under the GPT judge. — [same](https://arxiv.org/html/2406.15053v2)
  - The authors recommend hybrid or human-in-the-loop evaluation for multicultural settings, and suggest pairwise is the more promising format for LLM judges. — [same](https://arxiv.org/html/2406.15053v2)
- **Hercule / CIA Suite, "Cross-Lingual Auto Evaluation for Assessing Multilingual LLMs"** (Doddapaneni, Khan, Venkatesh, Dabre, Kunchukuttan, Khapra; arXiv Oct 2024, ACL 2025). Hercule is an evaluator LLM that scores target-language responses using **English reference answers**. The Recon test set has 500 human-annotated instructions with human scores in 6 languages. The authors report that Hercule aligns with humans better than proprietary judges and works zero-shot on unseen languages. — [arXiv 2410.13394](https://arxiv.org/abs/2410.13394); [ACL Anthology 2025.acl-long.1419](https://aclanthology.org/2025.acl-long.1419)
- **MM-Eval** (Son et al.; arXiv Oct 2024, v2 Mar 2025; listed at ICLR 2026). It is a meta-evaluation benchmark for LLM judges and reward models. It has 5 core subsets (Chat, Reasoning, Safety, Language Hallucination, Linguistics) in 18 languages, plus a Language Resource subset in 122 languages. The authors tested 12 evaluators and found that judges give middle-ground scores to low-resource languages and are unfair and inconsistent on them. The v2 version reports R² = 0.848 against Best-of-N rankings. — [arXiv 2410.17578](https://arxiv.org/abs/2410.17578); [ICLR 2026 listing](https://iclr.cc/virtual/2026/10012639)
- **BabelJudge** (arXiv 2606.22329, 2026) **[unreviewed]** covers English, Hindi, Arabic and Swahili. It reports that raw accuracy overstates judge reliability, and that verbosity susceptibility rose from 0.075 in English to 0.250 in Hindi for Qwen2.5-7B. — [arXiv 2606.22329](https://arxiv.org/html/2606.22329v1)
- **PolyJudge-Uncertain** (ACL 2026 Student Research Workshop) has 5,120 factual QA items in English, Hindi, Hinglish and Bengali. Judges accepted assertively phrased answers at very high rates in every language, so they reward confident tone over correctness. — [ACL Anthology 2026.acl-srw.33](https://aclanthology.org/2026.acl-srw.33.pdf)
- A 2026 preprint on safety judges reports that raw agreement overstates consistency when one label dominates. It recommends chance-corrected metrics such as Cohen's κ or Krippendorff's α. — [arXiv 2605.31381](https://arxiv.org/pdf/2605.31381) **[unreviewed]**

### Inferences
- For this thesis, the **pairwise win/tie/loss vs gold** format is the better-supported judge setup for Hindi. The **18-check rubric** (absolute or binary judgments) is the format where the literature shows weaker judge-human agreement. Validate it per check against human labels on a subset.
- The PARIKSHA tie finding matters here. A judge that rarely says "tie" will inflate win and loss counts, so report the tie rate and consider a judge prompt that explicitly allows ties.
- Run every pairwise judgment twice with A/B order swapped, and report position consistency. PARIKSHA's figure of over 90% is a benchmark to compare against.
- Report judge-human agreement with κ, not raw percent agreement, especially for rubric checks that almost always pass.
- Self-preference bias: if the judge belongs to the same family as the drafting model (Gemma), state it as a threat to validity.

### Gaps
- No found paper measures LLM-judge reliability specifically for **empathetic or peer-support replies** in Hindi or Hinglish.
- I could not get Hindi-only κ values from PARIKSHA (they are only in a figure), and I could not confirm which 8 languages the EACL 2024 study used.
- I found no 2025-2026 follow-up from the Microsoft MSR India group that supersedes PARIKSHA. A targeted search may still find one.

---

## A2. Code-mixed (Hinglish) evaluation, transliteration, and script/language matching

### Takeaway
Judges and metrics get measurably worse when moving from English to Devanagari Hindi to Hinglish to **Romanized Hindi**. Romanized Hindi is the hardest condition in the one controlled judge study found. Automatic similarity metrics can completely hide script and language failures. Recent work treats **script compliance and language matching as explicit evaluation criteria**, scoring a failure as zero rather than leaving it to a quality metric.

### Cited Findings
- **hindi-judge-invariance** (GitHub project, 2026) **[unreviewed]**: 387 LLMBar pairwise items were translated into English, Devanagari Hindi, Romanized Hindi and Hinglish (Gemini 2.5 Pro translation, checked by Claude Sonnet 4.5 and two bilingual humans). Six judges were tested: GPT-OSS-120B, Llama-3.3-70B, Llama-3.1-8B, Qwen3-30B, **Gemma-4-26B** and Claude Haiku 4.5, for 18,576 judgments in total. Pooled judge accuracy was English 78.9%, Devanagari Hindi 74.1%, Hinglish 73.3% and Romanized Hindi 70.3%. All 18 judge-by-language drops were reported significant after Holm correction. — [github.com/kartiksaste123/hindi-judge-invariance](https://github.com/kartiksaste123/hindi-judge-invariance)
- **"The Invisible Gap: Romanized Indic Generation Fails Where Automatic Metrics Succeed"** (Beesetty, Sharma, Maheshwari, Meesala; arXiv, 6 Nov 2026) **[unreviewed]** covers romanized Hindi, Telugu and Kannada, using 142 OpenAssistant pairs and 4 LLMs.
  - On a 72-response subset, native speakers rated GPT-5.5 1.43 points higher than Claude Opus 4.8 on a 12-point rubric, while BGE-M3 means differed by only 0.004.
  - Script spillage: Gemini 2.5-flash leaked native script in 16.9% of Telugu responses. English collapse: Qwen3.5-35B answered only in English in 16.2% of Kannada responses.
  - The authors score empty, script-corrupted and instruction-collapsed outputs as zero. They recommend combining semantic similarity, script compliance, failure coverage and native-speaker acceptability.
  - Hindi was the best-performing of the three, which the authors attribute to more romanized Hindi in training data.
  - — [arXiv 2611.09085](https://arxiv.org/abs/2611.09085)
- **COMI-LINGUA** (LingoIITGN, IIT Gandhinagar; arXiv 2503.21670, revised Sept 2025) has 376K expert-annotated Hindi-English code-mixed instances in **both Roman and Devanagari scripts**, under a CC-BY-4.0 license. Tasks include matrix-language identification, language identification, POS tagging, NER and translation. Closed LLMs beat traditional tools and open models. Fine-tuned open models reach 95.25 F1 on NER and 98.77 F1 on matrix-language ID. — [arXiv 2503.21670](https://arxiv.org/html/2503.21670v3)
- **CodeMixBench** (arXiv 2505.05063, May 2025) covers Hinglish and other code-mixed prompts for code generation. Code-mixed prompts lower Pass@1 compared with English, and smaller models drop more as the degree of code-mixing rises. — [arXiv 2505.05063](https://arxiv.org/abs/2505.05063)
- **GLUECoS** (Khanuja et al., ACL 2020) and **LinCE** (Aguilar, Kar, Solorio, LREC 2020) are the older code-switching benchmarks. They focus on NLU tasks (LID, POS, NER, sentiment, QA, NLI) and predate LLM-judge evaluation. **[bg]** — [ACL Anthology 2020.acl-main.329](https://aclanthology.org/2020.acl-main.329/); [ACL Anthology 2020.lrec-1.223](https://aclanthology.org/2020.lrec-1.223/)
- A search summary noted that standard LLM benchmarks for Hinglish *generation* quality, such as acceptability and fidelity, are still limited. — (search summary over [arXiv 2503.21670](https://arxiv.org/html/2503.21670v3); treat as weak evidence)
- Several unreviewed GitHub projects (2025-2026) address Hinglish judges: "hinglish-judge" (agreement with humans, position and length bias across English, Hindi and Hinglish) and "HinglishEval" (a multi-dimensional benchmark for code-mixed generation). — [hinglish-judge](https://github.com/sanskardot404/hinglish-judge); [HinglishEval](https://github.com/kancharla-vyshnavi/HinglishEval-A-Multi-Dimensional-Benchmark-for-Hindi-English-Code-Mixed-Generation) (contents not inspected)

### Inferences
- Stratify all results by **input language and script** (English / Devanagari Hindi / Roman Hindi / Hinglish), even though each cell will be small. Judge accuracy plausibly varies by about 5-9 points across these conditions, so a pooled number hides where the judge is weakest.
- **Language and script match** should be a separate, explicit check, such as "reply is in the same language and script mix as the user". It should be a gate: a mismatch counts as a failure, not as a small deduction folded into an overall quality score. This follows the "Invisible Gap" failure-aware policy.
- When the gold reply is in Roman Hindi, a judge reading the candidate and the gold may be at its least reliable. Prioritise these cases for human double-checking.
- **Tie vs language mismatch**: ask the judge to report language-match as its own field, so a fluent but wrong-script reply cannot "tie" with the gold.

### Gaps
- **MIPE**: I found no source matching this name for Hinglish evaluation. The name may be wrong or very obscure. Search again with the full title.
- I found no peer-reviewed study of LLM-judge accuracy on Hinglish *open-ended generation*. The only controlled judge study found (hindi-judge-invariance) is an unreviewed GitHub project using translated LLMBar data.

---

## A3. Gemma / small open models' Hindi quality; gendered verb agreement

### Takeaway
Small open models still show a clear English-to-Indic performance gap. Within the small-model class, Gemma models are among the stronger Hindi performers. **Grammatical gender agreement in Hindi** (verb, adjective and participle endings that mark the speaker's or addressee's gender) is a documented weak spot: models make agreement errors and default to the masculine form.

### Cited Findings
- **IndicGenBench** (Singh et al., ACL 2024) tested GPT-3.5, GPT-4, PaLM-2, mT5, Gemma, BLOOM and LLaMA on generation across Indic languages. It found a significant gap between English and Indic performance. — [arXiv 2404.16816](https://www.arxiv.org/pdf/2404.16816)
- The **Gemma 3 Technical Report** (Mar 2025) reports multilingual results including IndicGenBench and Flores-Indic in its multilingual table. I could not reliably extract the numbers. — [arXiv 2503.19786](https://arxiv.org/pdf/2503.19786)
- "Benchmarking Hindi LLMs: A New Suite of Datasets and a Comparative Analysis" (arXiv 2508.19831, 2025) found that **Gemma-2-9b-it** was the most capable general-purpose model in the small-model class, and GPT-OSS-120B in the large class. — [arXiv 2508.19831](https://arxiv.org/html/2508.19831v2)
- **MILU** (arXiv 2411.02538) covers 11 Indic languages, 8 domains and 42 subjects. GPT-4o scored the highest average, 72%. Gemma-2 variants were evaluated. — [arXiv 2411.02538](https://arxiv.org/pdf/2411.02538v2)
- **"Don't Overlook the Grammatical Gender: Bias Evaluation for Hindi-English Machine Translation"** (Singh, 2023) builds the OTSC-Hindi and WinoMT-Hindi test sets, because Hindi marks gender on verbs, adjectives and pronouns. Most models were heavily biased against the female gender and defaulted to masculine forms. — [arXiv 2312.03710](https://arxiv.org/pdf/2312.03710)
- **MORPHOGEN** (ACL 2026 main) is a benchmark for grammatical gender agreement in French, Arabic and Hindi. Its GENFORM task asks a model to rewrite a first-person sentence as if spoken by the opposite gender, which directly tests verb inflection. It cites Hada et al. (2024) for models' errors on gender-inflected verbs and occupational noun morphology in Hindi. — [ACL Anthology 2026.acl-long.105](https://aclanthology.org/2026.acl-long.105.pdf)
- A 2026 preprint on Hindi translation describes **gender erasure**: a fluent but gender-neutral verb choice loses the feminine cue, as in translating "She worked as a nurse". Prompting reduces some failures, but how well depends on the failure type. — [arXiv 2604.18914](https://arxiv.org/html/2604.18914) **[unreviewed]**
- Also returned by search, not inspected: [arXiv 2605.27654](https://arxiv.org/pdf/2605.27654.pdf) and [MRL 2026 paper 2026.mrl-1.9](https://aclanthology.org/2026.mrl-1.9.pdf).

### Inferences
- For a peer-support tool, the most relevant gender error is **addressing the student or self-referring with the wrong gender**: "tum thak gaye ho" vs "thak gayi ho", or "main samajh sakta/sakti hoon". The literature predicts a masculine default when the user's gender is unknown or only marked in their own verb forms. This is worth a dedicated rubric check: does the reply agree with the gender the user marked, or avoid gendered forms when it is unknown? Whether the judge model itself detects these errors reliably should be verified on hand-labelled cases.
- Gemma-family models are among the stronger small models for Hindi, but every benchmark found is from Gemma 2 or 3. Claims about Gemma 4 12B Hindi quality need the thesis's own evidence.

### Gaps
- I found **no published Hindi or Hinglish benchmark numbers for Gemma 4 (any size)**. The only Gemma 4 appearance was as a 26B *judge* in the unreviewed hindi-judge-invariance repo.
- I could not get the exact Gemma 3 IndicGenBench numbers from the tech report.

---

## A4. Mental-health or empathy evaluation in Indian languages

### Takeaway
Resources are very thin. The main code-mixed mental-health dataset (IndieMH) is annotated for **emotion recognition**, not response empathy or quality. I found no benchmark or LLM-judge validation study for empathetic or supportive *response generation* in Hindi or Hinglish.

### Cited Findings
- **IndieMH** (IIIT-Delhi; Tiwari, Kushagra, advised by Md. Shad Akhtar; B.Tech project 2023) is a dataset of code-mixed Hindi-English mental-health counselling dialogues, annotated for emotion and compared against 11 emotion-classification benchmarks. — [IIIT-Delhi repository 1460](https://repository.iiitd.edu.in/xmlui/handle/123456789/1460)
- A 2024 follow-up project combined the ATOMIC and HEAL knowledge graphs for emotion classification on the same data. — [IIIT-Delhi repository 1748](https://repository.iiitd.edu.in/xmlui/handle/123456789/1748)
- **"Knowledge-Infused Hierarchy-Aware Emotion Recognition in Code-mixed Mental Health Counseling Conversations"** (Srivastava et al., LREC 2026) builds on IndieMH. — [ACL Anthology 2026.lrec-1.226](https://aclanthology.org/2026.lrec-1.226/)

### Inferences
- The thesis gold set may be one of very few evaluation resources for Hinglish peer-support *reply quality*. That is a contribution claim, and it also means there is no external benchmark to calibrate the judge against. Human validation on the thesis's own data is unavoidable.

### Gaps
- My search effort here was limited (one query). Akhtar's and Chakraborty's groups at IIIT-Delhi and IIT Delhi have earlier work on code-mixed counselling and dialogue (for example, counselling-summarization datasets). A further search for "Akhtar counseling Hinglish dialogue generation" and "empathetic response Hindi benchmark" is recommended.

---

## B1. Confidence intervals and tests for small n (30-100)

### Takeaway
With n = 30-50 test cases, any single win rate has a 95% interval about ±13-17 points wide. Normal-approximation (CLT/Wald) intervals are too narrow at this scale. Use **Wilson or Clopper-Pearson** intervals (or Bayesian Beta posteriors) for proportions. Use **paired** analyses for before/after comparisons: sign test or exact McNemar on discordant cases, or a paired bootstrap. Only differences of roughly 20+ points will be detectable.

### Cited Findings
- **Miller, "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations"** (Evan Miller, Anthropic; arXiv 2411.00640, Nov 2024). The paper recommends reporting a standard error with each score, using **clustered** standard errors when questions are grouped (for example, several cases from one scenario), and analysing **paired differences** when two models answer the same questions, which reduces variance. It also covers power analysis for planning an eval. — [arXiv 2411.00640](https://arxiv.org/abs/2411.00640); [Anthropic engineering post](https://www.anthropic.com/engineering/statistical-approach-to-model-evals)
- **Bowyer, Aitchison, Ivanova, "Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints"** (ICML 2025, spotlight position paper). CLT-based error bars are typically **too narrow** for benchmarks smaller than a few hundred items. In simple settings, non-CLT frequentist methods (such as Wilson/Clopper-Pearson-style intervals) perform comparably to Bayesian ones. In more complex settings, such as paired comparisons or clustered data, Bayesian methods hold up better. The authors provide the `bayes_evals` Python library. — [arXiv 2503.01747](https://arxiv.org/pdf/2503.01747); [PMLR v267](https://proceedings.mlr.press/v267/bowyer25a.html). (I could not parse the PDF this session; the method details come from search-result summaries and should be confirmed against the paper.)
- **HiBayES** (UK AI Security Institute) is a hierarchical Bayesian framework for small, nested LLM evaluation data. — [AISI blog](https://www.aisi.gov.uk/work/hibayes-improving-llm-evaluation-with-hierarchical-bayesian-modelling)
- **Card et al., "With Little Power Comes Great Responsibility"** (Card, Henderson, Khandelwal, Jia, Mahowald, Jurafsky; EMNLP 2020). Underpowered experiments are common in NLP. A typical 2,000-sentence MT test set has about 75% power to detect a 1-BLEU difference, and typical human-rating study designs are too weak to detect small model differences. The authors release power-analysis notebooks. — [ACL Anthology 2020.emnlp-main.745](https://aclanthology.org/2020.emnlp-main.745); [arXiv 2010.06595](https://arxiv.org/pdf/2010.06595); code: github.com/dallascard/NLP-power-analysis
- **Dror, Baumer, Shlomov, Reichart, "The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing"** (ACL 2018). It is a guide to choosing significance tests in NLP: parametric vs non-parametric, sign test, McNemar, bootstrap and permutation tests, chosen by metric and data. **[bg]** — [ACL Anthology P18-1128](https://aclanthology.org/P18-1128/)
- **Wilson / Clopper-Pearson background**: Brown, Cai & DasGupta (2001), "Interval Estimation for a Binomial Proportion", *Statistical Science* 16(2). They show the Wald interval has erratic, poor coverage even at moderate n, and recommend Wilson or Agresti-Coull for small n. **[bg]** — [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-16/issue-2/Interval-Estimation-for-a-Binomial-Proportion/10.1214/ss/1009213286.full)
- **Worked numbers** (computed for these notes with the Wilson formula and scipy `binomtest`; not from a paper):
  - Wilson 95% CI, observed 50%: n=30 → [0.33, 0.67]; n=50 → [0.37, 0.63]; n=100 → [0.40, 0.60].
  - Wilson 95% CI, observed 70%: n=30 → [0.52, 0.83]; n=50 → [0.56, 0.81]; n=100 → [0.60, 0.78].
  - **Sign test / exact McNemar** (two-sided, α=0.05) on discordant pairs, the cases where before/after differ: with 10 discordant you need ≥9 in one direction; with 15, ≥12; with 20, ≥15; with 30, ≥21.

### Inferences
- **Ties in win/tie/loss**: the usual choices are to (a) report all three proportions with CIs, (b) compute win rate as (wins + 0.5·ties)/n, or (c) run a sign test on wins vs losses with ties dropped. Say up front which is primary. Dropping ties shrinks the effective n further.
- **Before/after prompt changes on the same cases**: use a paired test. Compare per-case outcomes (sign test, exact McNemar on pass/fail per rubric check, or a paired bootstrap over cases), not two separate intervals. The case-level pairing is what gives any power at n ≈ 30-50 (Miller).
- **Clustering**: if several gold cases share a scenario or a source student message, cluster or resample by scenario in the bootstrap (Miller; Bowyer et al.).
- **Multiple comparisons**: 18 rubric checks × 4 language groups × several prompt versions creates many tests. Use Holm (or Benjamini-Hochberg) correction, or pre-declare one or two primary metrics and treat the rest as descriptive. The hindi-judge-invariance project used Holm.
- **Minimum detectable difference**: with about 50 test cases, a paired comparison where about 15-20 cases flip can only reach significance if roughly 75%+ of the flips go one way. Small prompt tweaks will usually come out "not significant", and that should be reported as "inconclusive at this n", not "no effect" (Card et al.).
- Judge noise adds variance on top of sampling variance. Re-running the judge (and swapping A/B order) and reporting the agreement rate makes this visible.

### Gaps
- I could not verify the exact coverage numbers in Bowyer et al. because the PDF did not parse.
- I found no paper giving a ready-made power table for *paired win/tie/loss* at n=30-100. The thesis would need to simulate it, for example with Card et al.'s notebooks.

---

## B2. Practical guidance: reporting honestly with small n; dev/test split

### Takeaway
State n with every number, give exact or Wilson intervals (not ±SE from the CLT), use paired tests for comparisons, pre-register the primary metric, correct for multiple tests, and never tune on the test half. Frame small-n results as **estimates with wide uncertainty and as evidence about large effects only**.

### Cited Findings
- Report a standard error or CI with every eval score, analyse paired differences, and do power analysis before running the eval. — [Miller 2024, arXiv 2411.00640](https://arxiv.org/abs/2411.00640)
- Avoid CLT intervals below a few hundred items. Bayesian or exact intervals are preferred. — [Bowyer et al., ICML 2025](https://proceedings.mlr.press/v267/bowyer25a.html)
- Run a power analysis, and treat non-significant results from underpowered experiments as inconclusive. Underpowered designs also inflate effect sizes among the results that do reach significance. — [Card et al., EMNLP 2020](https://aclanthology.org/2020.emnlp-main.745)
- Check the test's assumptions against the metric and data, and report which test was used. **[bg]** — [Dror et al., ACL 2018](https://aclanthology.org/P18-1128/)
- Calibrate LLM judges against native-speaker judgments, and use hybrid human+LLM evaluation for multicultural data. — [Hada et al. EACL 2024](https://arxiv.org/abs/2309.07462); [PARIKSHA](https://aclanthology.org/2024.emnlp-main.451/)
- Use chance-corrected agreement (κ, α), not raw agreement, when labels are imbalanced. — [arXiv 2605.31381](https://arxiv.org/pdf/2605.31381) **[unreviewed]**

### Inferences
- **Dev/test discipline at roughly 50/50**: iterate on prompts and the judge rubric using dev only. Freeze the prompt, the judge prompt and the analysis plan (primary metric, tie handling, test, correction) before the single test run, and report how many dev iterations were made. Repeated peeking at test turns it into a second dev set.
- **Stratify the split** by language/script and by risk category (for example, any crisis cases), so both halves cover each condition. Report per-stratum counts, since some cells may hold only 5-10 cases. Those should be shown as counts ("4/7"), not percentages with intervals.
- Suggested reporting template per metric: "k/n (p%, 95% Wilson CI [a, b])". For comparisons: "Δ = x points; discordant cases d, of which m favour the new version; exact sign-test p = …".
- Include a **judge-validation table**: judge vs human (the thesis author or a second annotator) on a subset, with κ per rubric check and for the pairwise verdict, broken down by language/script. Without it, the A1-A2 literature suggests judge accuracy cannot be assumed for Roman Hindi and Hinglish.
- Be explicit about **limitations**: single annotator for gold, judge-family overlap with the generator, a small n, and few Roman-Hindi cases.

### Gaps
- I found no source specific to dev/test split practice for prompt-engineering on tiny gold sets. The guidance above is standard ML practice (holdout discipline) inferred from the general literature, not a cited recommendation.
