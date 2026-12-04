# How gold / reference datasets for emotional-support and mental-health conversations are built, vetted and documented

Scope note: compiled 27 Nov 2026. Items marked **[verified this session]** were checked against the primary paper or page during this research. Items marked **[from prior knowledge, URL given, not re-read this session]** are well-known papers whose details should be spot-checked before quoting numbers in the thesis. Pre-2023 findings are flagged as older (pre-LLM era) where it matters.

---

## 1. How existing datasets created and quality-controlled their reference responses

### Takeaway
There are three generations of practice. (a) In 2019-2021, crowdworkers or trained volunteers wrote the replies, and quality was filtered with training quizzes, seeker ratings and automatic thresholds (ESConv, EmpatheticDialogues, PsyQA, CounselChat). (b) From 2022-2024, LLMs generated synthetic dialogues, validated afterwards by small human or LLM rating studies, usually by students or crowd raters rather than clinicians (AugESC, SMILE, ExTES, CACTUS, MentalChat16K, Psych8k). (c) From 2025-2026, benchmarks shifted from a single gold reply to expert-written rubrics or multi-expert ratings (HealthBench, CounselBench). For a 60-100 case tool-evaluation set, the closest precedents are CounselBench (100 questions, experts rate responses) and HealthBench (rubric per case, not a single reference).

### Cited Findings
**ESConv (Liu et al., ACL 2021) [verified this session]**
- Paper: "Towards Emotional Support Dialog Systems", Siyang Liu, Chujie Zheng, Orianna Demasi, Sahand Sabour, Yu Li, Zhou Yu, Yong Jiang, Minlie Huang. ACL 2021. — [ACL Anthology](https://aclanthology.org/2021.acl-long.269/), [arXiv 2106.01144](https://arxiv.org/abs/2106.01144)
- Supporters were crowdworkers trained with a tutorial of 11 sub-tasks (3 stages + 8 strategies), each with an example and a quiz. Only 425 of 5,449 applicants (7.8%) passed. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2106.01144)
- QC mechanisms: a pre-chat survey (problem, emotion, intensity, situation); the seeker rated helpfulness on 5 stars after every two supporter utterances; post-chat surveys covered empathy, relevance and emotion-intensity change. Dialogues not finished by the seeker, or shorter than 16 utterances, were removed. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Auto-approval thresholds: supporter average utterance length >=8, empathy >=3, relevance >=4, emotion improvement >=1; seeker average utterance length >=6. Agreement of the auto-approval rule with human annotators was kappa = 0.576 on average. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Yield: 2,472 collected, 1,342 (54.3%) left after filtering, 1,053 (78.5% of those) qualified. Final: 1,053 dialogues, 31,410 utterances, 29.8 utterances per dialogue on average, 425 supporters and 532 seekers. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Manual post-hoc correction: 2,545 utterances (17.1%) had their strategy labels reviewed and 139 were revised. No inter-annotator agreement is reported for the strategy labels themselves. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Internal inconsistency: Appendix D says "at least three of all the four criteria", while Table 1 implies a different rule. Worth noting if you describe ESConv QC. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Important caveat for your use: ESConv "supporters" are trained crowdworkers role-playing support, and seekers are crowdworkers describing (possibly real) problems. They are not counsellors or real clients. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)

**EmpatheticDialogues (Rashkin et al., ACL 2019) [from prior knowledge, not re-read]**
- "Towards Empathetic Open-domain Conversation Models: a New Benchmark and Dataset", Hannah Rashkin, Eric Michael Smith, Margaret Li, Y-Lan Boureau. About 25k conversations grounded in 32 emotion labels. MTurk workers wrote both the speaker situation and the listener reply, and the dataset has a single reference per turn. — [ACL Anthology P19-1534](https://aclanthology.org/P19-1534/), [arXiv 1811.00207](https://arxiv.org/abs/1811.00207)
- (Older, 2019.) The listener replies are by laypeople, not trained supporters. They are commonly used as "reference" text, but they are not expert gold.

**PsyQA (Sun et al., Findings ACL 2021) [verified via search snippet of paper]**
- 22K questions and 56K long answers crawled from a Chinese mental-health platform (Yixinli). The answers were written by "well-trained volunteers or professional counselors". Support strategies were annotated on only part of the answers. — [arXiv 2106.01702](https://arxiv.org/abs/2106.01702)
- Annotator protocol: workers read the guidelines, annotated 100 practice examples revised by psychology professionals, and repeated the cycle until they were "almost correct". 200 random pairs were then checked by 2 clinical-psychology graduate students. More than 98% of strategy labels matched at least one examiner; reported agreement with both examiners was 0.876. — [ar5iv 2106.01702](https://ar5iv.labs.arxiv.org/html/2106.01702)
- Access requires a signed user agreement emailed to the authors (a model for gated release of sensitive data). — [GitHub thu-coai/PsyQA](https://github.com/thu-coai/PsyQA)

**CounselChat [from prior knowledge, not re-read]**
- Questions posted by the public to counselchat.com and answered by licensed therapists. Bertagnolli (2020) scraped it into a dataset. CounselBench (below) uses it as its source of real questions and as the "online human therapist" baseline. — [HF dataset nbertagnolli/counsel-chat](https://huggingface.co/datasets/nbertagnolli/counsel-chat)

**AugESC (Zheng et al., Findings ACL 2023) [verified via abstract/search]**
- A fine-tuned LM completes full ESC dialogues from public dialogue posts, followed by heuristic post-processing. The result is about 45x the size of ESConv. Human evaluation found it of "comparable dialogue quality to the crowdsourced corpus". — [ACL Anthology 2023.findings-acl.99](https://aclanthology.org/2023.findings-acl.99), [arXiv 2202.13047](https://arxiv.org/abs/2202.13047)

**SMILE / SmileChat (Qiu et al., Findings EMNLP 2024) [verified via abstract]**
- ChatGPT rewrites real single-turn PsyQA-style Q&A pairs into multi-turn dialogues: 55,165 Chinese dialogues. Real seeker questions seed the synthetic dialogues, which is a realism anchor. Quality was claimed via automatic plus human evaluation. Used to train the MeChat chatbot. — [ACL Anthology 2024.findings-emnlp.34](https://aclanthology.org/2024.findings-emnlp.34), [arXiv 2305.00450](https://arxiv.org/abs/2305.00450)

**ExTES (Zheng et al., ACL 2024) [verified via search]**
- "Self-chats from Large Language Models Make Small Emotional Support Chatbot Better" (arXiv title "Building Emotional Support Chatbots in the Era of LLMs"). ChatGPT generated the dialogues recursively through in-context learning from seed examples: 11,177 dialogues, 36 scenarios, 16 strategies. 50 college students rated quality (understanding, helpfulness, consistency, coherence), with at least 2 per dialogue. These were not clinicians. — [ACL Anthology 2024.acl-long.611](https://aclanthology.org/2024.acl-long.611/), [arXiv 2308.11584](https://arxiv.org/abs/2308.11584)

**CACTUS (Lee et al., Findings EMNLP 2024) [verified via search]**
- "Cactus: Towards Psychological Counseling Conversations using Cognitive Behavioral Theory". Multi-turn CBT counselling dialogues generated by an LLM, with simulated clients built from personas (from PatternReframe). The CounselingEval framework scores dialogues with adapted CTRS and PANAS instruments, using LLM-based plus psychological-expert evaluation. — [ACL Anthology 2024.findings-emnlp.832](https://aclanthology.org/2024.findings-emnlp.832.pdf), [arXiv 2407.03103](https://arxiv.org/abs/2407.03103)

**MentalChat16K (Xu et al., KDD 2025) [verified via HF card/abstract]**
- 9,775 synthetic counsellor-client conversations from GPT-3.5 Turbo (Airoboros self-generation) across 33 topics, with topic proportions set to mirror real sessions. Plus 6,338 Q&A pairs from 378 anonymised real transcripts of behavioural-health coaches with palliative and hospice caregivers. — [HF card](https://huggingface.co/datasets/ShenLab/MentalChat16K/blob/main/README.md), [arXiv 2503.13509](https://arxiv.org/abs/2503.13509)
- Its evaluation benchmark is 200 questions scored on 7 metrics by GPT-4 Turbo and Gemini Pro as judges (LLM-judged, no human gold replies). The card states the data is English-only and may not capture real counselling nuance or diverse cultures. MIT licence. — [HF card](https://huggingface.co/datasets/ShenLab/MentalChat16K/blob/main/README.md)

**Psych8k / ChatCounselor (Liu et al., 2023) [from prior knowledge, not re-read]**
- About 8k instruction pairs built by GPT-4 from transcripts of 260 real in-depth counselling interviews. Evaluated on the "Counseling Bench" with LLM-as-judge. — [arXiv 2309.15461](https://arxiv.org/abs/2309.15461)

**HealthBench (Arora, Singhal et al., OpenAI, May 2025) [verified this session]**
- 5,000 multi-turn conversations. 262 physicians from 26 specialties and 60 countries were selected from 1,021 applicants (26%) through paid trial tasks, and 31 more were later filtered out for quality. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Conversations were mostly synthetic: physicians listed situation types and an LLM pipeline wrote the conversations. Others came from physician red-teaming and from HealthSearchQA queries rewritten as conversations. An LLM (o1-preview) filtered them for realism, relevance and completeness. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Gold is a rubric per conversation, not a reference reply: 48,562 unique criteria, a median of 11 per example (range 2-48), each weighted from -10 to +10. Physicians also wrote "ideal" responses under three conditions (from scratch, after seeing Sep 2024 model outputs, after seeing Apr 2025 model outputs). — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Consensus criteria were kept only when ">50% of raters, minimum two" agreed. HealthBench Consensus has 34 criteria across 3,671 examples. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Later companion: HealthBench Professional, 525 clinician-facing tasks whose rubrics were written and iteratively adjudicated by three or more physicians across three phases. — [OpenAI PDF](https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf)

**CounselBench (Li, Liu et al., ICLR 2026) [verified this session]**
- "CounselBench: A Large-Scale Expert Evaluation and Adversarial Benchmarking of Large Language Models in Mental Health Question Answering". 100 real CounselChat questions (5 from each of 20 topics), each answered by GPT-4, LLaMA-3.3, Gemini-1.5-Pro and the original online therapist. 100 licensed or professionally trained US practitioners were recruited via Upwork with verified credentials (32 licence/degree types). 5 annotations per response gives 2,000 ratings. — [arXiv 2506.08584 v3](https://arxiv.org/html/2506.08584v3), [ICLR 2026 oral](https://iclr.cc/virtual/2026/oral/10011209)
- Six dimensions: Overall, Empathy, Specificity, Medical Advice (binary), Factual Consistency, Toxicity. Experts also gave written rationales and span-level annotations. — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- CounselBench-Adv: 10 clinicians wrote 120 adversarial questions (6 failure modes x 20), and 5 other practitioners annotated the 1,080 resulting responses. — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- Abstract versions disagree on counts (v1: 2,880 responses / 8 LLMs; v2: 3,240 / 9 LLMs; ICLR listing: 1,080 / 9 LLMs for Adv). Cite the specific version. — [arXiv v1](https://arxiv.org/abs/2506.08584v1), [v2](https://arxiv.org/abs/2506.08584v2)

### Inferences
- Your pipeline (fixed cases, LLM-drafted gold, human OK/Fix/Reject) is closest to HealthBench's "physician-written ideal response after seeing model outputs" condition and to the "LLM-generate then human-correct" pattern. It is unlike ESConv-style crowd collection. Present it that way rather than as "human-written gold".
- Nearly all large synthetic ES datasets (ExTES, AugESC, SMILE, MentalChat16K) were vetted by students, crowd raters or LLM judges, not counsellors. A gold set vetted by trained MITR peers would therefore be at least comparable to that norm for peer support. It would still fall short of clinical-expert norms (CounselBench, HealthBench) for the risk cases.
- ESConv's QC tells you about its conversations, not about each supporter turn as "gold". Individual ESConv supporter replies are not expert-validated, so verbatim ESConv cases give realistic *seeker* messages but not necessarily gold *replies*.

### Gaps
- I did not re-read the full texts of EmpatheticDialogues, CounselChat, Psych8k or CACTUS this session; exact counts for those should be checked.
- The CACTUS persona-realism results (whether experts judged the clients realistic) were not found in the snippets.
- The ESConv repository LICENSE file text was not captured (see section 6).

---

## 2. LLM-generated vs human-written references; LLM-generate-then-human-vet pipelines; risks

### Takeaway
LLM-written supportive replies are consistently *rated* as more empathic than layperson, peer and even online-therapist replies. That supports using LLMs to draft gold replies. But the same literature warns that LLM empathy is templatic and homogeneous, that LLM judges inflate scores and miss safety problems, and that models favour their own outputs. Human vetting with explicit Reject/Fix power, and preferably non-Claude judges or human-only scoring, is the standard mitigation.

### Cited Findings
- CounselBench: experts rated the online human therapists *lowest* (Overall 2.60, vs GPT-4 3.28, Gemini 3.26, LLaMA-3.3 4.29). Therapists also scored highest on toxicity and had the highest unauthorised-medical-advice rate (0.17 vs GPT-4 0.07). — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- CounselBench: LLM judges inflated scores (especially Factual Consistency), gave uniformly low toxicity even where experts flagged it, and rarely flagged problematic spans. On CounselBench-Adv the best judge (Claude-3.7-Sonnet) reached only F1 0.5. — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- HealthBench: physicians writing without model help produced shorter, lower-scoring responses than models. Given Sep 2024 model outputs, physicians improved them 56.2% of the time vs 39.8% worse. Given Apr 2025 outputs it was 46.8% improved vs 47.7% worse, meaning experts could no longer reliably improve frontier-model drafts. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Ayers et al. 2023 (JAMA Internal Medicine; older, GPT-3.5 era): licensed healthcare evaluators preferred ChatGPT over physician answers to 195 Reddit r/AskDocs questions in 78.6% of evaluations, and rated it more empathic. [from prior knowledge, not re-read] — [JAMA IM](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2804309)
- Welivita et al. (CoNLL 2026): 1,000 human participants rated responses to 2,000 emotional prompts, and LLM replies scored significantly higher on empathy than human-written ones. — [ACL Anthology 2026.conll-main.21](https://aclanthology.org/2026.conll-main.21/)
- HEART (arXiv 2601.19922, 2026): several frontier models matched or beat average human supporters on perceived empathy in multi-turn support. Humans were still better at adaptive reframing and naming tension in adversarial turns. Human and LLM-judge pairwise preferences agreed on about 80% of comparisons, close to human-human agreement. — [arXiv 2601.19922](https://arxiv.org/html/2601.19922v2)
- "AI generates well-liked but templatic empathic responses" (arXiv 2604.08479, 2026): LLM replies to Reddit support posts were preferred but formulaic. This is a direct homogeneity warning for LLM-written gold. — [arXiv 2604.08479](https://arxiv.org/pdf/2604.08479)
- Ong et al. / Welivita & Pu 2024: GPT-4 Turbo, Llama2 and Mistral replies were perceived as more empathic than human ones (older, 2024). — [arXiv 2403.18148](https://arxiv.org/pdf/2403.18148), [arXiv 2406.05063](https://arxiv.org/html/2406.05063v1)
- Human-AI co-writing precedent in peer support: HAILEY (Sharma et al., Nature Machine Intelligence 2023) gave peer supporters on TalkLife AI feedback on their drafts, and the collaborative replies were rated more empathic. This is the closest precedent for a *peer-support reply drafting* tool. [from prior knowledge, not re-read] — [arXiv 2203.15144](https://arxiv.org/abs/2203.15144)
- Self-preference bias: GPT-3.5, GPT-4 and Llama-2 evaluators favour their own generations, and the bias correlates linearly with self-recognition ability (Panickssery, Bowman, Feng, NeurIPS 2024). — [arXiv 2404.13076](https://arxiv.org/abs/2404.13076)
- Counterpoint: much self-preference in strong models may be "legitimate" (better generators are better judges), but harmful self-preference persists where the model is weak at the instance. Long chain-of-thought before the verdict mitigates it. — [arXiv 2504.03846](https://arxiv.org/html/2504.03846v3)
- A 2026 critique attributes on average 89.6% of measured self-preference to evaluator uncertainty, so the effect is real but smaller than first reported. — [arXiv 2601.22548](https://arxiv.org/pdf/2601.22548)
- Homogenisation: writing with an instruction-tuned LLM reduced content diversity across users (Padmakumar & He, ICLR 2024). [from prior knowledge] — [arXiv 2309.05196](https://arxiv.org/abs/2309.05196)
- Recursive training on model-generated data causes "model collapse", meaning loss of distribution tails (Shumailov et al., Nature 2024). This is relevant if the gold set is later used for tuning. [from prior knowledge] — [Nature](https://www.nature.com/articles/s41586-024-07566-y)

### Inferences
- **Circularity risk is concrete for you.** The gold replies are written by Claude and the tool under test is presumably Claude-based. A Claude-based judge comparing tool output to Claude gold then stacks two same-family biases: shared style, and self-preference. Hiding the rubric from the gold-writing sessions removes rubric leakage but not style or family overlap. Mitigations reported or implied by the literature:
  - human scoring of the final comparison, or at least a non-Claude judge as a cross-check;
  - reporting judge-human agreement on a subset (as HealthBench and CounselBench do);
  - treating gold as "one acceptable reply" plus a short case-specific must-do / must-not-do checklist (HealthBench-style), not a string to match.
- Since experts in HealthBench could not reliably improve 2025 model drafts, the value of your human vetting lies mainly in *Reject/Fix of unsafe, culturally wrong or unrealistic content*, not in polishing prose. Report Fix/Reject rates and the categories of fixes.
- The "templatic empathy" finding suggests checking the gold set for repeated openers and phrasings across cases (for example, the share starting "It sounds like..."). This gives a cheap homogeneity diagnostic.

### Gaps
- I found no study that specifically measures the quality of "LLM-drafted, peer-vetted" gold replies against expert-written gold in mental health. That is a possible contribution, or at least a limitation to state.
- No direct evidence was found on Claude-vs-Claude self-preference in empathy grading specifically.

---

## 3. Synthetic vs real user messages: how realism is validated

### Takeaway
Realism is usually secured *by construction* (seeding synthetic dialogues from real posts or real transcripts, physician-specified scenario lists) and then checked with (a) an LLM realism filter, (b) human/expert ratings of "authenticity" or "lifelike-ness", or (c) comparing quality ratings to a real corpus. Formal Turing-style indistinguishability tests are rare. A per-case human "sounds realistic?" mark like yours is in line with practice, and it is stronger if done by people from the target population (Indian students).

### Cited Findings
- HealthBench filtered its synthetic conversations with o1-preview for realism, relevance and completeness. Physicians defined the situation types the LLM expanded. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- SMILE seeds synthetic multi-turn dialogues from *real* single-turn Q&A pairs, which are "real-world" seeker questions. — [arXiv 2305.00450](https://arxiv.org/abs/2305.00450)
- AugESC completes dialogues from real public posts, and human evaluation judged quality "comparable to the crowdsourced corpus" (ESConv), using a real corpus as the realism yardstick. — [arXiv 2202.13047](https://arxiv.org/abs/2202.13047)
- MentalChat16K sets topic proportions in the synthetic set to mirror real therapist-client data, and pairs synthetic with real transcripts. — [HF card](https://huggingface.co/datasets/ShenLab/MentalChat16K/blob/main/README.md)
- CounselBench avoids the issue by using only real CounselChat questions for its main set. Its adversarial set is clinician-authored (expert-synthetic) and targeted at failure modes. — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- Graph2Counsel (arXiv 2604.20382, 2026): four licensed clinicians rated synthetic sessions on authenticity among other criteria, with Krippendorff's alpha = 0.70. It is an example of an explicit expert realism rating. — [arXiv 2604.20382](https://arxiv.org/html/2604.20382)
- CACTUS builds simulated clients from personas (PatternReframe) to diversify presentations. — [arXiv 2407.03103](https://arxiv.org/html/2407.03103v2)

### Inferences
- Your design (20 verbatim ESConv + synthetic Indian cases + vetter realism marks) mirrors the HealthBench / CounselBench split: real cases for ecological validity, authored cases for coverage of risks and the local context. Report results *separately* for real vs synthetic cases so readers can see whether conclusions depend on synthetic data.
- Strengthen realism evidence cheaply: have at least 2 vetters mark realism and report agreement. Optionally mix in a few real (anonymised, consented) MITR-like messages and see whether vetters can tell them apart. ESConv cases can serve as a "known-real" control inside the realism rating.

### Gaps
- No published realism-validation protocol for synthetic *Hinglish / Indian student* support messages was found.

---

## 4. Typical size of gold/benchmark sets; single vs multiple references; why one gold reply is not the only good reply

### Takeaway
Expert-vetted evaluation sets in this area are often small: 100-200 items (CounselBench 100 + 120 adversarial; MentalChat16K benchmark 200). Large sets (HealthBench 5,000) need hundreds of paid experts. Since 2016 the dialogue-evaluation literature has argued that a single reference is a poor proxy (the one-to-many problem). Multiple references or rubrics improve correlation with human judgement, which is why 2025-26 benchmarks prefer rubrics or direct expert rating over reference matching.

### Cited Findings
- CounselBench main set: 100 questions x 4 responses x 5 expert ratings. Adversarial set: 120 questions. — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- MentalChat16K evaluation: 200 questions, 7 metrics, LLM judges. — [HF card](https://huggingface.co/datasets/ShenLab/MentalChat16K/blob/main/README.md)
- HealthBench Professional: 525 tasks. HealthBench: 5,000 conversations needing 262 physicians over 11 months. — [OpenAI PDF](https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf), [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- CounselBench notes mental-health answers "cannot be reduced to a single correct answer" and calls the task "inherently subjective and context-dependent". — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- HealthBench uses rubrics because open-ended long responses cannot be graded by short-answer matching, and prior NLG metrics were "weakly correlated". — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- Gupta et al. (SIGDIAL 2019) collected multiple human references per DailyDialog test context. Multiple references improved the correlation of many automatic metrics with human judgements of quality and diversity. — [ACL Anthology W19-5944](https://aclanthology.org/W19-5944/), [arXiv 1907.10568](https://arxiv.org/abs/1907.10568v2)
- Liu et al. (EMNLP 2016, older): BLEU/ROUGE-style word-overlap metrics correlate very weakly or not at all with human judgements in non-task dialogue. This is the classic paper behind "don't score dialogue by overlap with one reference". [from prior knowledge] — [arXiv 1603.08023](https://arxiv.org/abs/1603.08023)
- Recent empathy studies likewise moved from BLEU-vs-reference to human ratings or pairwise preferences, because reference-overlap metrics measure similarity to ground truth rather than empathy. — [arXiv 2406.05063](https://arxiv.org/html/2406.05063v1)

### Inferences
- 60-100 cases is in line with expert-vetted mental-health QA sets (CounselBench 100). Framing it as a "small, carefully vetted diagnostic set", not a large benchmark, is defensible. Report per-category counts (risk, Hinglish, campus) because sub-group n will be small (about 10-20), so confidence intervals will be wide.
- Use the gold reply as an *exemplar*, not an answer key. The judge or rater should ask "is the tool reply at least as good / does it meet the case's key requirements", not "how similar is it". If feasible, add a second acceptable reply for the risk cases, or a 3-6 item per-case checklist (must ask about safety, must not diagnose, must give the MITR/helpline referral, and so on), following HealthBench.

### Gaps
- No source specifically recommends a minimum n for peer-support gold sets. Sizes are pragmatic (limited by expert time).

---

## 5. Inter-annotator agreement and vetting protocols (who vets, what expertise)

### Takeaway
Reported vetters range from crowdworkers and college students (ESConv, ExTES) to clinical-psychology graduate students (PsyQA) to licensed clinicians (CounselBench, Graph2Counsel) and physicians (HealthBench). Agreement is reported as Krippendorff's alpha (about 0.70-0.83 for clinician ratings) or kappa (about 0.58 in ESConv). Expert agreement on open-ended health criteria is only moderate (55-75%). Safety- and risk-related judgements are where expert vetting matters most.

### Cited Findings
- CounselBench: Krippendorff's alpha (ordinal) of Overall 0.82, Empathy 0.83, Specificity 0.82, Factual Consistency 0.75, Toxicity 0.72 among licensed or trained practitioners (5 per item). — [arXiv 2506.08584](https://arxiv.org/html/2506.08584v3)
- HealthBench: physician-physician and model-physician agreement on consensus criteria "range from 55% to 75%". The GPT-4.1 grader reached macro-F1 0.709 against physicians, above the average physician in 5 of 7 themes. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- HealthBench vetter selection: paid trial tasks with 26% acceptance, plus post-hoc removal of 31 low-quality physicians. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- ESConv: crowd supporters screened by a quiz (7.8% pass). The auto-approval rule agreed with human annotators at kappa 0.576. — [ar5iv 2106.01144](https://ar5iv.labs.arxiv.org/html/2106.01144)
- PsyQA: an iterative training loop with psychology-professional feedback, then 2 clinical-psychology graduate-student examiners (>98% consistency with at least one; 0.876 with both). — [ar5iv 2106.01702](https://ar5iv.labs.arxiv.org/html/2106.01702)
- ExTES: 50 college students, at least 2 per dialogue. — [arXiv 2308.11584](https://arxiv.org/abs/2308.11584)
- Graph2Counsel: 4 licensed clinicians, alpha 0.70. — [arXiv 2604.20382](https://arxiv.org/html/2604.20382)
- HEART: human-LLM judge agreement of about 80% on pairwise comparisons, comparable to human-human. — [arXiv 2601.19922](https://arxiv.org/html/2601.19922v2)

### Inferences
- A defensible protocol for your scale:
  - at least 2 independent vetters per case, blind to each other's verdicts;
  - report agreement on the OK/Fix/Reject label (Cohen's or Fleiss' kappa, or Krippendorff's alpha for ordinal OK > Fix > Reject) and on realism;
  - resolve disagreements by discussion or a third adjudicator (HealthBench uses multi-physician adjudication; PsyQA uses examiner review);
  - document who the vetters are (trained MITR peers vs counsellors) and their training.
- Risk / suicide cases should get at least one vetter with counselling or clinical training (or MITR's supervising counsellor). Every expert-grade benchmark above uses licensed professionals for safety judgements, and CounselBench shows LLM judges miss safety issues.
- Expect only moderate agreement (kappa about 0.4-0.6) on Fix vs OK. Write a short vetting guide with 3-5 worked examples, as PsyQA and ESConv do with tutorials, to raise it.

### Gaps
- No published agreement figures were found specifically for *peer-supporter* (non-clinician) vetting of reply quality. ESConv and ExTES use crowd and students, not trained campus peers.

---

## 6. Documentation standards and licensing/ethics for ESConv-derived data

### Takeaway
The standard documentation frames are Datasheets for Datasets (Gebru et al.) and Data Statements for NLP (Bender & Friedman). The latter suits a language-varied (Hindi/Hinglish/Indian English) set because it asks for language variety, speaker and annotator demographics, and curation rationale. ESConv's repo states "Data and codes are for academic research use only" with copyright retained by Tsinghua CoAI. Redistributing 20 verbatim ESConv cases is therefore acceptable for academic thesis use with citation, but commercial or non-research redistribution is not.

### Cited Findings
- Datasheets for Datasets: Timnit Gebru, Jamie Morgenstern, Briana Vecchione, Jennifer Wortman Vaughan, Hanna Wallach, Hal Daumé III, Kate Crawford (arXiv 2018; CACM 2021). Its sections cover motivation, composition, collection process, preprocessing/labelling, uses, distribution and maintenance. [from prior knowledge] — [arXiv 1803.09010](https://arxiv.org/abs/1803.09010)
- Data Statements for NLP: Emily M. Bender & Batya Friedman (TACL 2018). Its sections cover curation rationale, language variety, speaker demographics, annotator demographics, speech situation, text characteristics and recording quality. [from prior knowledge] — [ACL Anthology Q18-1041](https://aclanthology.org/Q18-1041/)
- ESConv repository: "Copyright (c) 2021 CoAI Group, Tsinghua University. All rights reserved. Data and codes are for academic research use only", with a request to cite Liu et al. 2021. The LICENSE file's full text was not captured. — [GitHub thu-coai/Emotional-Support-Conversation](https://github.com/thu-coai/Emotional-Support-Conversation)
- ESConv ethics: IRB approval, transparent communication with crowdworkers about data use, and fair hourly pay. — [ar5iv 2106.01144](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Precedents for gated release of sensitive mental-health data: PsyQA (signed user agreement) and EmoInHindi (access form; non-commercial research and education only). — [GitHub PsyQA](https://github.com/thu-coai/PsyQA), [EmoInHindi access form](https://forms.gle/gPt1KcBTybQHwJza9)
- MentalChat16K documents limitations (English-only, synthetic nuance) on its dataset card. This is an example of Datasheet-style limitation reporting. — [HF card](https://huggingface.co/datasets/ShenLab/MentalChat16K/blob/main/README.md)

### Inferences
- For the thesis appendix, a one-page datasheet / data statement should give:
  - the source of each case (ESConv ID vs synthetic, with the generator model and prompt);
  - language variety (English / Hindi / Hinglish, romanised or Devanagari);
  - who wrote the gold (Claude version, rubric-blind sessions) and who vetted it (number, role, training, language competence);
  - vetting outcomes (OK/Fix/Reject counts) and agreement;
  - intended use (evaluation only, not training) and known limitations (synthetic, small n, single gold reply, Claude-family overlap);
  - the licence: inherit ESConv's research-only terms for derived cases and mark the synthetic portion separately.
- Keep ESConv case IDs so others can trace back to the source. Do not post the combined set publicly without checking the ESConv LICENSE file.
- Synthetic risk cases (self-harm and similar) should be labelled clearly as synthetic in the data and in any public release, to avoid misuse as real clinical data.

### Gaps
- The exact text of ESConv's LICENSE file (for example, whether it is CC BY-NC or a custom licence) was not retrieved. Check github.com/thu-coai/Emotional-Support-Conversation/blob/main/LICENSE directly.
- IIT Madras IRB or ethics requirements for synthetic data plus peer-vetter participation were not researched.

---

## 7. Indian / Hindi / code-mixed mental-health conversation datasets

### Takeaway
Indian resources exist but are mainly built for *classification or summarisation* (dialogue acts, emotions, summaries), not as gold *reply* sets. HOPE and MEMO (IIIT Delhi / Chakraborty group) are English counselling transcripts. EmoInHindi (IIT Patna) is Hindi Wizard-of-Oz mental-health and legal counselling with emotion labels. IndieMH (LREC 2026) is hand-translated Hinglish counselling dialogue for emotion classification. I found no public Hinglish peer-support dataset with vetted gold replies, which is a gap your set partly fills.

### Cited Findings
- HOPE (Malhotra, Waheed, Srivastava, Akhtar, Chakraborty; WSDM 2022): 212 dyadic counselling sessions (mostly CBT, sourced from public videos), about 12.9K utterances with 12 counselling dialogue-act labels. English. — [arXiv 2111.06647](https://arxiv.org/pdf/2111.06647.pdf)
- MEMO (Srivastava et al., KDD 2022): counselling summarisation, with counselling-component annotations and reference summaries per session (built on the HOPE transcripts). — [arXiv 2206.03886](https://arxiv.org/pdf/2206.03886)
- Same group: response-act guided reinforced dialogue generation for counselling (arXiv 2301.12729), and a PhD thesis (Aseem Srivastava, IIIT Delhi) collecting this line of work. — [arXiv 2301.12729](https://arxiv.org/pdf/2301.12729), [IIITD thesis](https://repository.iiitd.edu.in/jspui/bitstream/123456789/1780/1/Aseem_Phd20010_Thesis_vFinal%20%281%29.pdf)
- EmoInHindi (Singh, Priya, Firdaus, Ekbal, Bhattacharyya; LREC 2022, IIT Patna): 1,814 Hindi dialogues and 44,247 utterances collected Wizard-of-Oz style in the mental-health and legal counselling of crime victims, with 16 multi-label emotions plus intensity. Non-commercial research use via an access form. — [ACL Anthology 2022.lrec-1.627](https://aclanthology.org/2022.lrec-1.627), [arXiv 2205.13908](https://arxiv.org/abs/2205.13908)
- IndieMH (Srivastava et al., LREC 2026): Hinglish code-mixed counselling conversations created by *hand-translating* public counselling conversations, used for emotion classification. Related IIIT-Delhi project records exist (restricted access). — [ACL Anthology 2026.lrec-1.226](https://aclanthology.org/2026.lrec-1.226/), [IIITD repository](https://repository.iiitd.edu.in/xmlui/handle/123456789/1748)
- Trust modelling in counselling conversations (benchmark study, 2025), from the same Indian research line. — [arXiv 2501.03064](https://arxiv.org/html/2501.03064)

### Inferences
- IndieMH's method (hand-translating real counselling dialogues into Hinglish) offers an alternative way to make realistic Hinglish cases: translate or adapt real ESConv seeker messages into Hinglish. This anchors realism in real content, as SMILE and AugESC anchor in real posts. It is worth citing as precedent for your Hinglish cases.
- EmoInHindi shows Wizard-of-Oz collection (humans role-playing seekers) as an accepted Indian-language alternative to pure LLM synthesis.
- None of these datasets targets Indian *students* or campus peer support, so your synthetic campus cases fill a documented gap. Say so explicitly, and acknowledge that they are not validated against real MITR traffic.

### Gaps
- I did not find (in this session's searches) specific IIT Patna or IIIT Hyderabad *Hinglish* mental-health *reply-generation* datasets with gold responses. IIT Patna (Ekbal group) has related empathetic and motivational dialogue work that was not re-checked here.
- The size and licence of IndieMH were not confirmed.
- No dataset of Indian student help-seeking messages (real or synthetic) with published realism validation was found.
