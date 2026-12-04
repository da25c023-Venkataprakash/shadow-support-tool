# Evaluating LLM peer-support replies against a gold reply: reference metrics, pairwise LLM judging, biases, and reporting

Scope note (written 27 Nov 2026): this covers the planned design, where a local Gemma 4 12B drafts a reply, a human-vetted gold reply written by Claude sessions sits beside it, and a third-family judge compares the two in both orders and returns win/tie/loss. Evidence strength is marked as **[strong]** (several independent papers or a large, well-replicated study), **[moderate]** (one solid peer-reviewed paper) or **[single/preprint]** (one paper, often not peer-reviewed). Older findings (2016–2023) are flagged with their year.

---

## Q1. Why do reference-overlap metrics (BLEU, ROUGE, METEOR, BERTScore, embedding similarity) correlate poorly with human judgement for open-ended dialogue and emotional-support replies?

### Takeaway
Word-overlap and embedding-similarity metrics against a single reference correlate weakly with human ratings on chit-chat (Spearman about 0.1 to 0.36 on Twitter) and not at all on Ubuntu. The core reason is the one-to-many problem: many different replies are valid, so one gold reply cannot serve as an answer key. Emotional-support (ESC) papers repeat the claim qualitatively, but I found no ESC-specific correlation coefficients. **[strong for open-domain dialogue (2016 finding, widely replicated); qualitative-only for ESC]**

### Cited Findings
- Liu, Lowe, Serban, Noseworthy, Charlin, Pineau, "How NOT To Evaluate Your Dialogue System: An Empirical Study of Unsupervised Evaluation Metrics for Dialogue Response Generation", EMNLP 2016. They found that all word-overlap and embedding metrics "show either weak or no correlation with human judgements". The correlation was slightly positive on Twitter and absent on the technical Ubuntu Dialogue Corpus. — [arXiv 1603.08023](https://arxiv.org/abs/1603.08023); [EMNLP 2016 program](https://mirror.aclweb.org/emnlp2016/program/335.html)
- Exact Spearman correlations with human ratings from that paper (Table 3). On Twitter: BLEU-2 0.358, BLEU-4 0.342, METEOR 0.189 (p=0.06), ROUGE 0.124 (p=0.22), and embedding Greedy/Average/Extrema 0.21/0.23/0.21. On Ubuntu, every metric falls between -0.14 and 0.12 with p≥0.17. Correlation between two random halves of the human raters was 0.95. — [arXiv HTML 1603.08023](https://arxiv.org/html/1603.08023)
- The same paper notes that its results assume only one ground-truth response per context. It argues the metrics rest on a weak assumption, because "there is significant diversity in the space of valid responses". — [arXiv HTML 1603.08023](https://arxiv.org/html/1603.08023)
- Human inter-annotator agreement in that study had a median Cohen's κ of about 0.55. — [arXiv HTML 1603.08023](https://arxiv.org/html/1603.08023)
- ESC literature, qualitative: one ESConv paper states that "N-gram based evaluation metrics correlate poorly with human judgments due to the diverse valid responses in ESC". — ["From Generic Empathy to Personalized Emotional Support", arXiv 2505.16610](https://arxiv.org/pdf/2505.16610)
- FEEL (LLM-based ESC evaluation) says BLEU, ROUGE, Distinct-n and METEOR "predominantly concentrate on the similarity to the golden outputs" and "exhibit a low correlation with human evaluations". It proposes LLM-based evaluation that it reports aligns better with humans. — [FEEL, arXiv 2403.15699](https://arxiv.org/pdf/2403.15699)
- Common practice in ESConv papers is to report BLEU, ROUGE-L and Distinct-n alongside a separate human A/B evaluation, because automatic metrics are not trusted alone. — [e.g. TransESC arXiv 2305.03296](https://arxiv.org/pdf/2305.03296); [ESConv original: Liu et al., "Towards Emotional Support Dialog Systems", ACL 2021](https://arxiv.org/abs/2106.01144)
- ESC-Eval (EMNLP 2024) explicitly argues that "text-based statistical metrics" cannot fully assess multi-turn ESC ability. It moves to role-play plus human annotation, with 59,654 manual ratings over 8.5K dialogues from 14 LLMs. — [ESC-Eval, ACL Anthology 2024.emnlp-main.883](https://aclanthology.org/2024.emnlp-main.883/); [arXiv 2406.14952](https://arxiv.org/abs/2406.14952)
- Dialogue-evaluation literature calls this the "one-to-many" problem. Several semantically different responses can fit a context while only one golden response exists, and reference-free methods were proposed "to circumvent the one-to-many problem". — [RADE, arXiv 2309.08156](https://arxiv.org/pdf/2309.08156)

### Inferences
- For this project, BLEU/ROUGE/BERTScore between the Gemma draft and the Claude gold reply would mostly measure stylistic closeness to Claude, not support quality. They are at most secondary, descriptive numbers, not the main metric.
- The problem is likely worse in Hindi and Hinglish. Code-mixing, spelling variation and transliteration (romanised versus Devanagari Hindi) inflate surface mismatch even when meaning is identical. This is my reasoning, not a sourced finding.

### Gaps
- I found no paper reporting a BLEU/ROUGE/BERTScore versus human correlation coefficient specifically on ESConv or another ESC dataset. The ESC claims are qualitative.
- I did not find (and did not verify) a dialogue-specific BERTScore versus human correlation study. Liu et al. 2016 cover only older embedding metrics (greedy, average, extrema). Report BERTScore's weakness for dialogue as an extrapolation unless a source is found.
- I found no study of overlap metrics for Hindi or Hinglish dialogue.

---

## Q2. Reference-guided vs reference-free LLM judging: when does giving the judge a reference help or hurt?

### Takeaway
References clearly help when a task has a verifiable correct answer, such as maths or factual QA. They also help rubric-scoring judges calibrate what a top score looks like. For open-ended replies, the evidence for references is thinner, and a single reference risks penalising valid but different replies. In MT-Bench, reference-guided grading was used only for maths, reasoning and coding, not for writing or roleplay. **[strong that references help on correctness tasks; weak/indirect evidence for open-ended support replies]**

### Cited Findings
- MT-Bench / Chatbot Arena, Zheng et al., NeurIPS 2023 Datasets & Benchmarks. They propose three judge modes: pairwise, single-answer grading, and reference-guided grading, the last only "in certain cases… if applicable". The example given is grading maths. — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- In MT-Bench, a reference-guided judge first generates its own answer independently, then shows it as the reference. This cut GPT-4's failure rate on 10 maths questions (20 judgments, with order swapped) from 14/20 (70%) by default, to 6/20 with chain-of-thought, to 3/20 (15%) with a reference. Even with chain-of-thought, the judge often "makes exactly the same mistake as the given answers". — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685) (2023)
- Krumdick, Lovering, Reddy, Ebner, Tanner, "No Free Labels: Limitations of LLM-as-a-Judge Without Human Grounding" (2025, Kensho/MIT). Without a correct reference, judges agree well with human experts mainly on questions the judge can answer correctly itself. Expert-written references "largely mitigate" this. Self-generated references help only when the model already answers correctly. Human-written references also reduce self-preference bias. They released a dataset of 1,200 human-labelled responses. — [arXiv 2503.05061](https://arxiv.org/abs/2503.05061) **[single paper; correctness-style questions, not open-ended support]**
- Prometheus, Kim et al., ICLR 2024. This is a 13B evaluator that takes an instruction, a response, a score rubric and a reference answer (a "score 5" exemplar). In its training ablation, removing the reference answer caused the largest drop: Pearson with GPT-4 scores fell from 0.860 to 0.642 on seen rubrics. Removing the rubric gave 0.837, and removing feedback distillation gave 0.668. It reports Pearson 0.897 with humans on hand-crafted rubrics, against 0.882 for GPT-4. — [arXiv 2310.08491](https://arxiv.org/abs/2310.08491); [ICLR 2024 poster](https://iclr.cc/virtual/2024/poster/19321)
- JudgeLM, Zhu, Wang, Wang, ICLR 2025. Fine-tuned judges show position, knowledge and format bias. The fixes are swap augmentation, "reference support" (training with references) and "reference drop" (randomly removing references so the judge works with or without them). The authors report agreement above 90% with the GPT-4 teacher. — [arXiv 2310.17631](https://arxiv.org/abs/2310.17631)
- Dialogue meta-evaluation finds both sides have costs. Reference-free LLM judges "may still consider a response high quality even if it contradicts the facts and semantics of dialogue history", while single-reference methods suffer the one-to-many problem. RADE proposes treating the reference "as a candidate" rather than a gold standard. — [RADE, arXiv 2309.08156](https://arxiv.org/pdf/2309.08156)
- A rubric-based benchmark found that "a single reference answer cannot capture" the range of acceptable answers and built question-specific reference rubrics instead. I saw this only as a search snippet and did not fetch it. — via search result alongside [arXiv 2503.05061](https://arxiv.org/html/2503.05061v1)

### Inferences
- The planned design is a hybrid. The gold reply is not shown to the judge as an answer key. It is one of the two contestants (Gemma vs gold). This avoids the "the reference defines correctness" failure, but it changes the question to "is Gemma as good as a vetted Claude reply?" That is a reasonable thesis question, but it should be stated as such.
- A second, separate use of the gold reply is possible: show it to the judge as a quality exemplar while scoring Gemma's reply pointwise on a rubric, in the Prometheus style. If both are run, they answer different questions. Running both would be a confound if mixed into one number.
- The "No Free Labels" result supports the human-vetting step. Gold references are worth most when a human has verified them. Unvetted LLM-written references give little over the judge's own knowledge.
- Safety-critical elements, such as crisis escalation, not giving medical advice, and not promising confidentiality, behave more like "correctness" items. A reference or checklist is most likely to help on these, while warmth and phrasing are open-ended.

### Gaps
- I found no study testing reference-guided versus reference-free LLM judging specifically on emotional-support or counselling replies.
- I found no study on whether showing a reference written by model family X biases a judge towards candidates that resemble X's style. This is a plausible risk here, because the gold replies are Claude-written.

---

## Q3. Pairwise vs absolute (pointwise) scoring: reliability and agreement with humans

### Takeaway
In MT-Bench, pairwise and single-answer GPT-4 judging agreed with humans about equally. Pairwise was slightly better and single-answer was more scalable. Newer work (2024–2025) shows pairwise judging amplifies spurious-feature bias (length, tone, distractors) much more than absolute scoring. A hybrid, scoring each reply on its own first and then comparing, is a reasonable compromise. **[moderate; the bias-amplification result rests on two papers, both preprints]**

### Cited Findings
- MT-Bench (2023). Excluding ties, GPT-4 pairwise agreed with human experts 85% of the time, versus 81% human-human. Counting ties and inconsistent votes as ties, agreement was 66% against a random baseline of 33%. GPT-4 single-answer grading agreed with pairwise GPT-4 at 97% (non-tie) and with humans at 85%. The authors say single-answer grading "may sometimes perform slightly worse than pairwise comparison and give more tie votes, [but] it is a more scalable method". — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- MT-Bench trade-offs. Pairwise comparison "may lack scalability", because pairs grow quadratically. Single-answer grading "may be unable to discern subtle differences between specific pairs", and absolute scores "are likely to fluctuate more than relative pairwise results if the judge model changes". — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- MT-Bench: agreement between GPT-4 and humans rises with the quality gap between models, "from 70% to nearly 100%". Close pairs are hardest to judge. — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Tripathi, Wadhwa, Durrett, Niekum, "Pairwise or Pointwise? Evaluating Feedback Protocols for Bias in LLM-Based Evaluation" (2025). Pairwise protocols are more prone to "distracted evaluation" by spurious features. Pairwise preferences flipped in about 35% of cases, against 9% for absolute scores. — [arXiv 2504.14716](https://arxiv.org/abs/2504.14716) **[single/preprint]**
- Jeong et al., "The Comparative Trap: Pairwise Comparisons Amplifies Biased Preferences of LLM Evaluators" (2024). Biases such as verbosity and authoritative tone are stronger in pairwise setups. They propose PRePair, which reasons about each output pointwise and then decides pairwise. This reduces bias on adversarial LLMBar while still outperforming pointwise on MT-Bench. — [arXiv 2406.12319](https://arxiv.org/abs/2406.12319) **[single/preprint]**
- Mental-health evidence for pairwise judging: ESC-Judge (Madani & Srihari, EMNLP 2025) uses pairwise preferences on skills anchored to Hill's Exploration–Insight–Action rubric. The LLM judge matched PhD-level annotators on 85% (Exploration), 83% (Insight) and 86% (Action) of decisions. — [ACL Anthology 2025.emnlp-main.811](https://aclanthology.org/2025.emnlp-main.811); [arXiv 2505.12531](https://arxiv.org/abs/2505.12531)
- Mental-health evidence for pointwise judging shows score inflation. CounselBench (ICLR 2026) and Badawi et al. 2025 both find LLM judges rate responses higher than experts do (details in Q6). — [CounselBench arXiv 2506.08584](https://arxiv.org/abs/2506.08584); [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)

### Inferences
- Pairwise suits the thesis question ("Is Gemma as good as gold?") and sidesteps inflated absolute scores. But it needs strong controls for length and style, since the gold (Claude-written) and Gemma replies will likely differ in length, formatting and tone. This is exactly the spurious-feature channel that Tripathi et al. and Jeong et al. warn about.
- A PRePair-style prompt reduces this risk: the judge first assesses each reply against a short rubric (validation, safety, appropriate language register, no advice overreach, a question that moves the conversation on), then gives the verdict. Logging the per-criterion assessments also gives interpretable failure analysis.

### Gaps
- I found no head-to-head pairwise versus pointwise reliability study on emotional-support replies specifically.
- The 35% vs 9% flip figure comes from a setting with injected distractors. How it transfers to natural length and style differences is not established.

---

## Q4. Known judge biases and mitigations: position, verbosity/length, self-preference, family bias, ties, length-controlled win rates

### Takeaway
Position bias is large and universal; swapping order is the standard fix. Length bias is well documented, and length-controlled win rates (a regression on length difference) fix much of it. Self-preference is real and linked to self-recognition and low perplexity, though its measured size is disputed. Bias towards related models (same family, or distilled from the judge) is now documented and is directly relevant here: Gemma is built from Gemini technology, so a Gemini judge scoring Gemma against Claude gold has a family-bias risk. **[strong for position and length; moderate for self-preference; emerging for family bias]**

### Cited Findings
**Position bias**
- MT-Bench Table 2 (2023). When order is swapped on near-identical answer pairs, consistency was 65.0% for GPT-4, 46.2% for GPT-3.5 and 23.8% for Claude-v1 (default prompt). Most judges favour the first position (Claude-v1 75% "biased toward first"). Claude-v1 also showed name bias toward "Assistant A". — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Few-shot examples raised GPT-4's consistency from 65.0% to 77.5%, but "high consistency may not imply high accuracy". — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Wang et al., "Large Language Models are not Fair Evaluators" (2023). By reordering alone, Vicuna-13B could beat ChatGPT on 66 of 80 queries with ChatGPT as evaluator. Proposed fixes: Multiple Evidence Calibration (rationale before score), Balanced Position Calibration (average over both orders), and Human-in-the-Loop Calibration (route to humans the cases with high "balanced position diversity entropy"). — [arXiv 2305.17926](https://arxiv.org/abs/2305.17926)
- Shi et al., "Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge" (2024–25). They introduce Position Consistency, Preference Fairness and Repetition Stability. Position bias "is not due to random chance and varies significantly across judges and tasks". Cases where many judges disagree are "more prone to position bias". — [arXiv 2406.07791](https://arxiv.org/abs/2406.07791)

**Verbosity / length bias**
- MT-Bench "repetitive list" attack (2023). Answers were padded with restated list items. Judges that preferred the padded version: Claude-v1 91.3%, GPT-3.5 91.3%, GPT-4 8.7% (23 answers). — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Dubois, Galambosi, Liang, Hashimoto, "Length-Controlled AlpacaEval: A Simple Way to Debias Automatic Evaluators" (COLM 2024). They fit a GLM predicting judge preference from length difference and other features, then report the win rate with length difference set to zero. This raised Spearman correlation with Chatbot Arena from 0.94 to 0.98 (the repo says 0.93 to 0.98) and reduced length gameability. — [arXiv 2404.04475](https://arxiv.org/abs/2404.04475); [alpaca_eval GitHub](https://github.com/tatsu-lab/alpaca_eval)

**Self-preference / self-enhancement**
- MT-Bench (2023): GPT-4 favoured itself with a 10% higher win rate and Claude-v1 with 25%, but GPT-3.5 did not. The authors call the evidence suggestive, not controlled. — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Panickssery, Bowman, Feng, "LLM Evaluators Recognize and Favor Their Own Generations" (NeurIPS 2024 oral). Out of the box, LLMs tell their own outputs from others' at above 50% accuracy (GPT-4 73.5%). Fine-tuning reveals a linear correlation between self-recognition ability and the strength of self-preference, and controlled experiments support a causal link. — [arXiv 2404.13076](https://arxiv.org/abs/2404.13076); [NeurIPS 2024](https://papers.nips.cc/paper_files/paper/2024/hash/7f1f0218e45f5414c79c0679633e47bc-Abstract-Conference.html)
- Wataoka et al., "Self-Preference Bias in LLM-as-a-Judge" (NeurIPS 2024 Safe GenAI workshop). They propose a metric under which GPT-4 shows significant self-preference. LLMs rate lower-perplexity outputs higher than humans do, *whether or not the output is self-generated*: the bias is about familiarity. — [arXiv 2410.21819](https://arxiv.org/abs/2410.21819)
- Counter-evidence: a 2026 paper argues prior self-preference measurements are confounded. With a corrected baseline it reduces measurement error by 89.6%, and "reported bias drops substantially". — [arXiv 2601.22548](https://arxiv.org/pdf/2601.22548) **[single/preprint; the size of self-preference is contested]**
- Human-written references reduce self-preference (see Q2). — [arXiv 2503.05061](https://arxiv.org/abs/2503.05061)

**Family / related-model bias**
- Li et al., "Preference Leakage: A Contamination Problem in LLM-as-a-judge" (ICLR 2026). Judges favour "related" student models, where related means the same model, an inheritance or distillation relationship, or the same model family. They call it "pervasive" and "harder to detect" than length or egocentric bias. — [arXiv 2502.01534](https://arxiv.org/abs/2502.01534); [ICLR 2026 proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6297baf3f5c98146b62dd3a1bffe068e-Abstract-Conference.html)
- "Who Judges Matters: Measuring Family-Conditioned Preference in LLM-as-Judge Panels" (2026 preprint). Judges give extra support to same-family candidates even when no judge rates its own output. Same-family responses have a mean per-token log-probability 0.69 nats higher, which fits a familiarity/perplexity mechanism. — [arXiv 2609.17857](https://arxiv.org/pdf/2609.17857) **[single/preprint; peer-review status not checked]**
- Google describes Gemma as "built from the same research and technology used to create the Gemini models", sharing "technical and infrastructure components" with Gemini. — [Google blog, Feb 2024](https://blog.google/technology/developers/gemma-open-models/)
- In CounselBench, every LLM judge ranked Gemini-1.5-Pro above GPT-4 for overall quality, even though human experts rated Gemini-1.5-Pro lowest. That judge pool included Gemini-2.0-Flash alongside GPT, Llama and Claude models. — [CounselBench arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3)

**Ties and inconsistent verdicts**
- MT-Bench's "conservative approach": call the judge twice with the order swapped, and declare a win only if the same answer is preferred in both orders. If the results disagree, it is a tie. The "more aggressive" alternative is random position assignment, which works only at large scale. — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- MT-Bench reports agreement two ways: S1 includes ties and counts inconsistent verdicts as ties (random baseline 33%), and S2 counts only non-tie votes (random baseline 50%). — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)

### Inferences
- Choice of judge family. With a Claude-written gold and a Gemma draft, a Claude judge risks self-preference toward the gold, and a Gemini judge risks family preference toward Gemma. The biases point in opposite directions, so neither is "safe" by default. Options, from strongest:
  - Use a judge from a third family, e.g. GPT-class, Llama, Qwen or Mistral, checking that model's Hindi/Hinglish ability first.
  - Use a panel of two or three judges from different families and report per-judge results plus a majority vote.
  - Run Gemini and also report a check with a non-Google judge on a subset.

  This is my synthesis from the cited papers, not a tested recommendation.
- Perplexity and familiarity (Wataoka; "Who Judges Matters") suggest the judge will prefer whichever reply "reads like" its own family's text. Logging the judge's log-probability for each reply, if the API exposes it, would allow a direct check.
- Length: record the character or token length of every gold and draft reply. Report the length difference by verdict. With 60–100 cases, a full AlpacaEval-style GLM will be noisy. A simple logistic regression of "draft wins" on length difference, or a win rate stratified by length bin, is the feasible version.
- Position: report the consistency rate (the share of cases where both orders agree) as a judge-quality statistic in its own right. MT-Bench's GPT-4 reached only 65% on hard, near-identical pairs, so a low rate means the two replies are hard to tell apart, not necessarily a broken pipeline.

### Gaps
- I found no published measurement of Gemini-judges-Gemma family bias specifically.
- I did not verify Hindi/Hinglish-specific position or length bias.
- I found no specific numeric tie-rate norms for pairwise support-reply judging.

---

## Q5. Reporting win/tie/loss with confidence intervals and handling disagreement between the two orders

### Takeaway
Standard practice: give each case a single verdict after both orders (MT-Bench conservative rule), report win, tie and loss proportions with Wilson intervals, and attach a bootstrap over cases. Also report how often the two orders agreed. Newer work (2025–26) argues for correcting the judge's bias with a human-labelled calibration subset, and for intervals that include uncertainty from that subset. With n=60–100, intervals will be wide and per-language subgroups wider still. **[moderate; best-practice consensus, few formal studies]**

### Cited Findings
- MT-Bench conservative aggregation: a win only if preferred in both orders, otherwise a tie. — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- Balanced Position Calibration averages verdicts over both orders, a softer alternative to "inconsistent equals tie". — [arXiv 2305.17926](https://arxiv.org/abs/2305.17926)
- Arena-Hard / BenchBuilder (Li, Chiang et al., 2024) resamples the prompt set with replacement and recomputes scores to get confidence intervals. It defines "separability" as the share of model pairs with non-overlapping bootstrap confidence intervals. Arena-Hard-Auto reports 87.4% separability and 89.1% agreement with Chatbot Arena on 500 prompts. — [arXiv 2406.11939](https://arxiv.org/abs/2406.11939); [LMSYS blog](https://lmsys.org/blog/2024-04-19-arena-hard)
- A 2026 paper on calibrated ties uses pair-level bootstrap intervals (2,000 resamples) for effects and order gaps, and Wilson intervals for proportions near 0% or 100%. It reports A/B/Tie as a three-way outcome with the tie rate tracked separately. — [arXiv 2609.12439](https://arxiv.org/pdf/2609.12439) **[single/preprint; only the search snippet was read]**
- Lee, Zeng, Jeong, Sohn, Lee, "How to Correctly Report LLM-as-a-Judge Evaluations" (ICML 2026). Naive judge scores are biased because the judge's sensitivity and specificity are imperfect. They propose a plug-in bias correction, with intervals that include uncertainty from both the test set and a human-labelled calibration set, and adaptive allocation of calibration labels. — [arXiv 2511.21140](https://arxiv.org/abs/2511.21140)
- Judge bias can make intervals look precise and still be wrong: confidence intervals "shrink around biased estimates", leaving rankings "more confidently wrong". — search-snippet source in results for LLM-judge uncertainty (e.g. [arXiv 2601.05420](https://arxiv.org/pdf/2601.05420)) **[not fetched; treat as indicative]**
- CounselBench used Wilcoxon signed-rank tests for paired comparisons of human ratings. — [arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3)

### Inferences
These are my synthesis and arithmetic, not sourced findings.
- Precision at this sample size, using the binomial normal approximation at p≈0.5 (95% CI half-width):
  - n=60: about ±12.7 percentage points.
  - n=100: about ±9.8 percentage points.
  - About 20 cases per language: about ±22 points.

  Per-language win-rate differences of under roughly 20 points will not be distinguishable. Present per-language results as descriptive.
- Suggested reporting bundle:
  - Per-order raw counts, for gold-first and draft-first separately.
  - The order-consistency rate.
  - Final W/T/L under the conservative rule with Wilson 95% intervals.
  - A sign test or exact binomial test on non-tie cases (H0: P(draft wins | not tie) = 0.5).
  - A case-level bootstrap interval for (wins + 0.5 × ties)/n.
  - A length-stratified breakdown.
  - Results per judge, if a panel is used.
- "Non-inferiority" framing: because the gold is a vetted ceiling, the natural thesis claim is non-inferiority, not superiority. For example: "the lower bound of P(draft ≥ gold) exceeds X". Pre-register X before looking at results.
- Human validation subset: have humans, ideally the vetters, give the same pairwise verdict on a random 20–30 cases. Report judge–human agreement (percent agreement and Cohen's κ, with and without ties) as the judge's credential. This mirrors Lee et al.'s calibration set and the human-agreement checks in MT-Bench and ESC-Judge.

### Gaps
- I found no source giving a minimum sample size for pairwise LLM-judge comparisons.
- I found no consensus on whether "inconsistent across orders" should be scored as a tie or kept as a separate fourth category. MT-Bench uses tie; keeping both counts visible is the safe choice.

---

## Q6. Pairwise / reference-based evaluation for mental-health or emotional-support responses

### Takeaway
Several 2024–2026 benchmarks evaluate support and counselling replies with LLM judges. The best-validated, ESC-Judge, is pairwise and rubric-anchored and matched PhD annotators on about 83–86% of decisions. But the largest expert-grounded studies (CounselBench, ICLR 2026; Badawi et al. 2025) find LLM judges inflate scores, miss safety problems, and are least reliable on empathy, and the problem is worse in non-English languages (Hada et al.). Judge outputs need a human-validated subset. **[strong that judges need human validation in this domain]**

### Cited Findings
- CounselBench (Li et al., ICLR 2026).
  - Setup: 100 mental-health professionals produced 2,000 evaluations (100 questions × 4 answer sources × 5 raters) on six dimensions: overall quality, empathy, specificity, medical advice, factual consistency and toxicity. The answer sources were GPT-4, LLaMA-3.3, Gemini-1.5-Pro and online human therapists.
  - Experts often rated LLM answers above online human therapists, but flagged safety issues such as unauthorised medical advice.
  - LLM judges' preferences "diverged sharply" from humans (GPT-5 was the exception), and "most LLM-based evaluations yielded inflated scores relative to human ratings".
  - "All LLM judges uniformly assigned the lowest toxicity scores" even where humans flagged content. On the adversarial set, judge accuracy was 0.63–0.74 and F1 0.35–0.50; the best F1 was 0.50 (Claude-3.7-Sonnet).

  — [arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3); [ICLR 2026 oral](https://iclr.cc/virtual/2026/oral/10011209)
- Badawi et al., "When Can We Trust LLMs in Mental Health? Large-Scale Benchmarks for Reliable LLM Evaluation" (arXiv Oct 2025, not peer-reviewed). They compare 4 LLM judges with human experts over about 70,000 ratings on 7 attributes, using ICC with confidence intervals. Reliability was strong for cognitive attributes (guidance, informativeness), precision was reduced for empathy, and safety and relevance were somewhat unreliable. Inflation by LLM judges was systematic. — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- ESC-Judge (Madani & Srihari, EMNLP 2025). It is pairwise, grounded in Hill's Exploration–Insight–Action framework, and uses synthetic help-seeker personas. Judge–PhD annotator match was 85/83/86%. Code, prompts and judgments are released. — [ACL Anthology 2025.emnlp-main.811](https://aclanthology.org/2025.emnlp-main.811); [GitHub navidmdn/ESC-Judge](https://github.com/navidmdn/ESC-Judge)
- ESC-Eval (Zhao et al., EMNLP 2024). Role-playing agents talk to ESC models, then humans rate 7 dimensions (59,654 ratings). Their trained scorer ESC-RANK reportedly beats GPT-4 by 35 points in scoring accuracy. Finding: ESC-tuned LLMs beat general assistants but are still below humans. — [ACL Anthology 2024.emnlp-main.883](https://aclanthology.org/2024.emnlp-main.883/)
- MentalChat16K (Xu, Wei, Shen, KDD 2025). Pointwise 1–7 scores on 7 metrics for 200 counselling questions, judged by GPT-4 Turbo, Gemini Pro 1.0 and human experts. The authors say human results were "consistent with" the GPT-4 and Gemini results. Their own table shows the judges sometimes rank models differently. — [arXiv 2503.13509](https://arxiv.org/abs/2503.13509)
- "When Large Language Models Are Reliable for Judging Empathic Communication" (Kumar et al., Northwestern, 2025). Experts, crowdworkers and LLMs annotated 200 real support conversations under four empathy frameworks. LLMs "consistently approach expert-level agreement and exceed crowdworker reliability". Expert agreement varies by subcomponent. — [arXiv 2506.10150](https://arxiv.org/html/2506.10150v2) **[single/preprint]**
- HEART benchmark (Iyer et al., Nov 2025): LLM-as-judge agreed with human preferences on about 80% of pairwise comparisons, roughly matching agreement between humans. I saw this only in a search summary and did not verify the source. — **[unverified; locate before citing]**
- Moore et al., "Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers" (ACM FAccT 2025). They evaluated against therapy guidelines. Models showed stigma (more for alcohol dependence and schizophrenia than depression) and responded poorly to suicidal ideation and delusions, sometimes reinforcing delusions, likely through sycophancy. Larger and newer models were no better. — [arXiv 2504.18412](https://arxiv.org/abs/2504.18412)
- Multilingual judge caution: Hada et al., "Are Large Language Model-based Evaluators the Solution to Scaling Up Multilingual Evaluation?" (Findings of EACL 2024, Microsoft Research India). Across about 20K human judgments, 8 languages, 3 tasks and 5 metrics, GPT-4 evaluators were biased towards higher scores. The authors advise calibrating against native-speaker judgments, "especially in low-resource and non-Latin script languages". — [ACL Anthology 2024.findings-eacl.71](https://aclanthology.org/2024.findings-eacl.71); [arXiv 2309.07462](https://arxiv.org/abs/2309.07462)

### Inferences
- The project's design matches the better-validated pattern in this literature: pairwise, rubric-anchored, with human checks. ESC-Judge is the closest published precedent and its released prompts could be adapted, for example by mapping Hill's stages onto the peer-support rubric. Unlike ESC-Judge, this project compares against a fixed gold reply, not another live agent.
- CounselBench's result, where judges are blind to toxicity and safety, means safety should be checked separately. Use a binary checklist per reply (crisis handling, no diagnosis or medication advice, no harmful validation), ideally human-checked on the validation subset. Do not rely on the pairwise verdict to capture safety.
- Hindi and Hinglish: per Hada et al., report judge–human agreement *per language*. The judge may be well calibrated on English and not on Hinglish.

### Gaps
- I did not locate the "PsyEval" (Jin et al., 2023) or "Psych8k / ChatCounselor" (Liu et al., 2023) evaluation protocols in this session. From memory, ChatCounselor/Psych8k used a GPT-4-judged "Counseling Bench", but this is unverified; check before citing.
- I did not identify which specific "Can LLMs replace therapists?" study the brief refers to. Moore et al. (FAccT 2025) is the most-cited one with that framing.
- Hada et al.'s list of 8 languages could not be confirmed from the abstract; check the full paper for whether Hindi is included.
- I found no published LLM-judge study on Hinglish (code-mixed) emotional-support replies.
