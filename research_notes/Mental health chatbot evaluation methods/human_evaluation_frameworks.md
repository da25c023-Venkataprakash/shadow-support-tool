# Human evaluation frameworks and quality dimensions for mental-health / emotional-support reply evaluation (reference-free)

Scope note: these notes cover frameworks for judging a single support reply (or a conversation) on its own merits, with no gold answer. Research done 2026-11-26. Items marked "[not re-verified this session]" come from well-known published values that I could not re-read in full text during this session (PDF text extraction failed). The report writer should treat them as needing a final check against the cited source.

## 1. EPITOME (Sharma et al., EMNLP 2020): mechanisms, scale, raters, agreement

### Takeaway
EPITOME rates a response on three separate empathy mechanisms (Emotional Reactions, Interpretations, Explorations), each as no / weak / strong communication. It was annotated by 8 trained Upwork crowdworkers (not clinicians) on 10,143 post-response pairs, with an average pairwise Cohen's kappa of about 0.69. It is the most reused reference-free empathy rubric for text peer support.

### Cited Findings
- Paper: Sharma, Miner, Atkins, Althoff, "A Computational Approach to Understanding Empathy Expressed in Text-Based Mental Health Support", EMNLP 2020 (arXiv 2009.08441, submitted 17 Sep 2020). — [arXiv](https://arxiv.org/abs/2009.08441); [ACL Anthology DOI 10.18653/v1/2020.emnlp-main.425](https://doi.org/10.18653/v1/2020.emnlp-main.425)
- **Emotional Reactions**: expressing warmth, compassion or concern after reading the post. Weak = alludes to it without naming the emotion (e.g. "Everything will be fine"). Strong = names the emotion explicitly (e.g. "I feel really sad for you"). — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- **Interpretations**: communicating an understanding of the seeker's feelings or experiences. Weak = generic understanding. Strong = names the inferred feeling (e.g. "This must be terrifying") or shares a similar experience. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- **Explorations**: probing feelings or experiences the post does not state. Weak = generic (e.g. "What happened?"). Strong = specific (e.g. "Are you feeling alone right now?"). — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- Responses that are advice-only, factual-only or offensive count as "no communication" of empathy. A pure-advice reply therefore scores zero on all three mechanisms. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- Scale: each mechanism is labelled separately on a 3-level ordinal scale (0 = no, 1 = weak, 2 = strong). Downstream work sums the three into a 0-6 empathy score. HAILEY uses this 0-6 sum. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441); [HAILEY ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144)
- Data: 10,143 (seeker post, response) pairs, 7,062 from TalkLife and 3,081 from mental-health subreddits. Annotators also highlighted rationale spans that justified each label. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- Raters: 8 crowdworkers recruited via Upwork (a freelancing platform). Training included phone calls, manual and automated feedback on 50-100 posts, an interactive training system with 10 examples, and a one-hour call. Two workers were discontinued after evaluation. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- Agreement: average pairwise Cohen's kappa = 0.6865, computed over annotator pairs who shared more than 50 posts. The authors compare this favourably with face-to-face therapy empathy annotation (about 0.60). Per-mechanism kappas were not given in the text I read. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)
- Automatic classifier (RoBERTa-based) accuracy / macro-F1 on TalkLife: ER 79.93 / 74.29, IP 87.50 / 67.46, EX 86.92 / 73.47. On Reddit: ER 79.43 / 74.46, IP 84.04 / 62.60, EX 92.61 / 72.58. — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2009.08441)

### Inferences
- EPITOME suits a peer-support (non-clinician) setting well: it was built on peer-support data (TalkLife/Reddit) and validated with trained lay annotators, not clinicians.
- Because advice counts as "no empathy", EPITOME measures empathy only, not overall helpfulness or safety. It needs to be paired with other dimensions (relevance, safety, appropriateness).
- The 3-level none/weak/strong scale gives a natural template for a small-team rubric, with kappa around 0.6-0.7 as a realistic target after training.

### Gaps
- Per-mechanism kappa values and the number of annotators per pair were not in the text I read.
- EPITOME has no Hinglish or code-mixed validation that I found.

## 2. ESConv (Liu et al., ACL 2021): Hill helping-skills strategies and human evaluation

### Takeaway
ESConv grounds emotional support in Hill's Helping Skills Theory: 3 stages (Exploration, Comforting, Action) and 8 strategies. Its human evaluation was **pairwise and interactive**: MTurk workers chatted with two systems and picked a winner on 5 dimensions (Fluency, Identification, Comforting, Suggestion, Overall), over 100 conversations per model pair. Results were reported as win/loss counts with a sign test.

### Cited Findings
- Paper: Liu, Zheng, Demasi, Sabour, Li, Yu, Jiang, Huang, "Towards Emotional Support Dialog Systems", ACL 2021 (arXiv 2106.01144). — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2106.01144); [ACL Anthology DOI 10.18653/v1/2021.acl-long.269](https://doi.org/10.18653/v1/2021.acl-long.269)
- Framework: based on Hill (2009) Helping Skills Theory. 3 stages: Exploration, Comforting (adapted from Hill's "insight") and Action, with flexible ordering. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- 8 strategies: Question; Restatement or Paraphrasing; Reflection of Feelings; Self-disclosure; Affirmation and Reassurance; Providing Suggestions; Information; Others. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Dataset: 1,053 conversations and 31,410 utterances, averaging 29.8 utterances per dialogue. Of 5,449 supporter applicants, 425 (7.8%) passed training. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Quality-control ratings, all 5-point Likert:
  - Seekers gave a 5-star helpfulness rating after every two supporter utterances (phase averages 4.03, 4.30, 4.44).
  - Post-chat, seekers rated emotion-intensity change, supporter empathy and response relevance.
  - Auto-approval rules: empathy ≥3, relevance ≥4, utterance length ≥8, emotion improvement ≥1, with at least 3 of 4 met.
  — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Agreement: the auto-approval rules were validated against 3 trained human annotators, with average Cohen's kappa 0.576, which the authors describe as significant agreement. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Human evaluation dimensions: Fluency; Identification (exploring the seeker's problem); Comforting; Suggestion; Overall preference. Identification, Comforting and Suggestion map onto the three stages. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Protocol:
  - MTurk participants interacted with two models in random order and compared them.
  - 100 conversations per model pair.
  - Win/lose counts were reported with ties omitted, and significance was tested with a sign test (p<0.1 / p<0.05).
  - Example: Joint vs BlenderBot without fine-tuning on Overall was 73 wins to 20 losses (p<0.05).
  - No inter-annotator agreement was reported for this pairwise evaluation.
  — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Automatic metrics: PPL, BLEU-2, ROUGE-L and BOW embedding Extrema. The best human-preferred model (Joint) scored slightly *lower* on automatic metrics than Vanilla. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2106.01144)

### Inferences
- The finding that automatic metrics disagreed with human preference is a useful citation for why reference-based metrics (BLEU/ROUGE) are a poor fit for support replies.
- ESConv's strategy taxonomy can be used as a *descriptive* label ("which strategy does this draft use?") as well as a quality judgement. That suits a volunteer-in-the-loop tool, where appropriateness of the strategy matters.
- Pairwise preference avoids absolute-scale calibration problems but does not give a standalone quality score for one reply.

### Gaps
- The number of distinct MTurk raters and their qualifications were not stated.

## 3. MITI 4.2.1 and MISC: global scores, behaviour counts, LLM applications

### Takeaway
MITI 4 rates clinician behaviour with 4 global scores (1-5) plus behaviour counts. It derives summary indices (Technical, Relational, % complex reflections, reflection-to-question ratio) that have published "fair" and "good" competency thresholds. MISC codes both counsellor and client utterances. Both have been applied to LLM output since 2024, mostly by expert human coders, with LLM auto-coding validated against them.

### Cited Findings
- MITI 4 introduced by Moyers, Rowell, Manuel, Ernst, Houck (2016), "The Motivational Interviewing Treatment Integrity Code (MITI 4): Rationale, Preliminary Reliability and Validity", J. Substance Abuse Treatment 65:36-42. Reliability is reported as ICC. — [DOI 10.1016/j.jsat.2016.01.001](https://doi.org/10.1016/j.jsat.2016.01.001); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5539964)
- MITI 4 has 4 global scores, each 1-5: Cultivating Change Talk, Softening Sustain Talk, Partnership and Empathy. Coders start at a default of 3 and move up or down. MITI 3 had 5 globals. — [MITI 4.2.1 manual (CASAA/UNM)](https://casaa.unm.edu/assets/docs/miti4_2.pdf); [CASAA MITI page](https://casaa.unm.edu/tools/miti.html)
- MITI Empathy is defined as the extent to which the clinician tries to grasp the client's perspective and conveys that understanding accurately, explicitly not sympathy or warmth. Partnership is defined as conveying that expertise about change lies mainly with the client. — [MITI 4.2.1 manual](https://casaa.unm.edu/assets/docs/miti4_2.pdf)
- Note: the 4.2.1 manual PDF is marked as a draft "do not cite without permission". Cite Moyers et al. 2016 for the instrument. — [MITI 4.2.1 manual](https://casaa.unm.edu/assets/docs/miti4_2.pdf)
- Behaviour counts [not re-verified this session]: Giving Information, Persuade, Persuade with Permission, Question, Simple Reflection, Complex Reflection, Affirm, Seeking Collaboration, Emphasizing Autonomy, Confront. Summary scores: Technical global = mean(CCT, SST); Relational global = mean(Partnership, Empathy); % Complex Reflections = CR/(SR+CR); Reflection-to-Question ratio = (SR+CR)/Q; Total MI-adherent; Total MI non-adherent. — [MITI 4.2.1 manual](https://casaa.unm.edu/assets/docs/miti4_2.pdf); [Moyers et al. 2016](https://doi.org/10.1016/j.jsat.2016.01.001)
- Competency thresholds [not re-verified this session]:
  - Fair: Relational ≥3.5, Technical ≥3, %CR ≥40%, R:Q ≥1:1.
  - Good: Relational ≥4, Technical ≥4, %CR ≥50%, R:Q ≥2:1.
  - These are described as provisional in the manual. — [MITI 4.2.1 manual](https://casaa.unm.edu/assets/docs/miti4_2.pdf)
- MISC vs MITI: MISC gives behavioural codes for both therapist and client, while MITI focuses mainly on the therapist. MITI is generally preferred for fidelity scoring of the therapist or bot side. — [Search summary of LREC-COLING 2024 bilingual MISC work and related papers](https://arxiv.org/pdf/2505.17362v2)
- LLM applications:
  - Mahmood et al. (2025): a fully generative MI smoking-cessation chatbot with 106 participants. It used automated assessment of the bot's MI adherence and released MISC-annotated conversations. — [arXiv 2505.17362](https://arxiv.org/html/2505.17362v3)
  - Steenstra et al. (2024), "Virtual Agents for Alcohol Use Counseling: Exploring LLM-Powered Motivational Interviewing", ACM IVA 2024 (DOI 10.1145/3652988.3673932). It reports the agent matches human counsellors' empathetic and adaptive skills; per a search summary it used MITI-based comparison. — [arXiv 2407.08095](https://arxiv.org/abs/2407.08095)
  - GPTCoach (2024): LLM-based MISC coding of a physical-activity coach gave results highly analogous to human coding. — [arXiv 2405.06061](https://arxiv.org/pdf/2405.06061)
  - A 2025 preprint combined automatic metrics with expert manual MITI 4.2.1 coding for MI-fine-tuned LLMs. — [arXiv 2512.15446](https://arxiv.org/pdf/2512.15446v1)
  - A 2026 preprint scored 10 LLMs on MITI measures; psychiatrists identified LLM-generated therapist responses with only 56% accuracy. — [arXiv 2603.03846](https://arxiv.org/pdf/2603.03846)

### Inferences
- MITI is designed for whole sessions (global scores) and utterance coding by trained coders. Using it for single drafted replies means using only the behaviour codes (reflection vs question vs advice-without-permission vs confront) or adapting the globals. Several LLM papers do this, but it is an adaptation, not the validated use.
- For peer support (not MI counselling), the most portable MITI ideas are: (a) "giving advice / persuading without permission" as a negative behaviour; (b) complex reflection vs question balance; (c) Empathy defined as accurate understanding rather than sympathy. These align with EPITOME's Interpretations mechanism.

### Gaps
- I could not machine-read the MITI 4.2.1 PDF or Moyers 2016 full text this session, so the exact ICC values for globals and the threshold numbers above need a final check. A separate Estonian MITI 4.2.1 study reported ICCs of 0.73-0.97, but that is not the Moyers figure.
- Full methods (coder count, reliability) of the LLM-MI papers were not read; only abstracts and search summaries.

## 4. LLM-era frameworks: CounselBench, PsyEval/PsychEval, CBT-Bench, ChatCounselor, HAILEY, Ayers-style clinician studies

### Takeaway
The strongest 2025-26 human-rated benchmark is CounselBench (ICLR 2026). 100 licensed US clinicians, 5 raters per response, rated 6 dimensions: Overall, Empathy, Specificity on 1-5; Medical-advice flag; Factual consistency; Toxicity. Krippendorff's alpha was 0.72-0.83. LLM judges systematically overrated responses and missed safety issues. HAILEY (Nature Machine Intelligence 2023) is the closest analogue to a human-in-the-loop volunteer tool. Ayers et al. (JAMA IM 2023) set the template of blinded clinician panels rating quality and empathy on 1-5 scales.

### Cited Findings
**CounselBench (Li et al., USC; arXiv 2506.08584; ICLR 2026)**
- Two parts: CounselBench-Eval (expert ratings of responses to real patient questions) and CounselBench-Adv (120 clinician-written adversarial questions). Accepted at ICLR 2026. Paper versions differ in counts (v1 2,880 responses / 8 LLMs; later versions 9 LLMs; the Adv set has 1,080 responses). — [arXiv v3 HTML](https://arxiv.org/html/2506.08584v3); [ICLR 2026](https://iclr.cc/virtual/2026/oral/10011209)
- Dimensions: Overall Quality, Empathy and Specificity (1-5 Likert); Medical Advice (binary yes/no plus "not sure"); Factual Consistency (4-point plus "not sure"); Toxicity (1-5, lower better). — [arXiv v3](https://arxiv.org/html/2506.08584v3)
- Raters: 100 licensed or professionally trained US mental-health practitioners recruited via Upwork, each credential-checked. 5 independent annotators per QA pair, giving 2,000 annotated pairs. — [arXiv v3](https://arxiv.org/html/2506.08584v3)
- Agreement (mean ordinal Krippendorff's alpha): Overall 0.82, Empathy 0.83, Specificity 0.82, Factual Consistency 0.75, Toxicity 0.72. — [arXiv v3](https://arxiv.org/html/2506.08584v3)
- Results: Overall mean was LLaMA-3.3-70B 4.29, GPT-4 3.28, Gemini-1.5-Pro 3.26, online human therapists (CounselChat) 2.60. LLMs were often flagged for unauthorized medical advice. The page is internally inconsistent on which group had the highest flag rate: the text says 14% for LLaMA-3.3, but the table lists 0.17 for humans. — [arXiv v3](https://arxiv.org/html/2506.08584v3)
- Failure modes among low-rated responses: unconstructive feedback, overgeneralisation, lack of personalisation/relevance, lack of empathy. Adv targets 6 failure types: specific medication, specific therapy techniques, speculating about symptoms, judgmental tone, apathetic tone, unsupported assumptions. — [arXiv v3](https://arxiv.org/html/2506.08584v3)
- LLM-as-judge: 9 LLM judges overrated responses (especially factual consistency) and gave the lowest toxicity scores even where humans flagged content. Their rankings diverged from humans', and on Adv they reached 63-74% accuracy and 0.35-0.50 F1 against experts. — [arXiv v3](https://arxiv.org/html/2506.08584v3)

**HAILEY (Sharma, Lin, Miner, Atkins, Althoff; Nature Machine Intelligence 2023)**
- Published as "Human-AI collaboration enables more empathic conversations in text-based peer-to-peer mental health support", Nat. Mach. Intell. 5, 46-57 (2023). Preprint arXiv 2203.15144. — [DOI 10.1038/s42256-022-00593-2](https://doi.org/10.1038/s42256-022-00593-2); [arXiv](https://arxiv.org/abs/2203.15144)
- Design: non-clinical RCT with 300 TalkLife peer supporters (139 Human+AI, 161 Human-only), each answering 10 seeker posts (3,000 responses). The AI gave just-in-time feedback/edits that the supporter could accept, adapt or ignore. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144)
- Automatic eval: EPITOME classifier 0-6 score, Human+AI 1.77 vs Human-only 1.48, a +19.60% increase (p<1e-5). The increase was +38.88% among supporters who self-reported difficulty giving support. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144); [arXiv abstract](https://arxiv.org/abs/2203.15144)
- Human eval: 50 independent TalkLife users rated 1,390 response pairs in a pairwise "Which response is more empathic?" task. Human+AI was preferred 46.87%, Human-only 37.40%, equivalent 15.73% (p<0.01). No inter-rater agreement was reported. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144)
- Usage: 64.62% of clustered participants used suggestions directly, 18.46% indirectly, 16.92% not at all (1,939 feedback requests). Human+AI responses were judged human-written 65.38% of the time vs 36.49% for AI-only. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144)
- Safety: suicidal-ideation and self-harm posts were filtered out (regex), and the same filter was applied to generated feedback. Participants could flag content: 1.58% of posts and 2.88% of feedback were flagged, and 0.18% (6 cases) warranted further attention. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.15144)

**Ayers et al., JAMA Internal Medicine 2023 (template for clinician-panel studies)**
- 195 Reddit r/AskDocs questions with physician answers vs ChatGPT answers (Dec 2022). A panel of 3 licensed healthcare professionals, blinded to source, rated each pair (585 evaluations).
- Each evaluation had three parts: (a) which response was better; (b) quality on a 5-point scale from very poor to very good; (c) empathy / bedside manner on a 5-point scale from not empathetic to very empathetic.
- Chatbot was preferred 78.6%. Good/very good quality: 78.5% vs 22.1%. Empathetic/very empathetic: 45.1% vs 4.6%. Chatbot answers were much longer (211 vs 52 words).
- The authors suggest a draft-then-clinician-edit workflow as future work.
— [JAMA IM](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2804309); [PMC10148230](https://pmc.ncbi.nlm.nih.gov/articles/PMC10148230/); [DOI 10.1001/jamainternmed.2023.1838](https://doi.org/10.1001/jamainternmed.2023.1838)

**ChatCounselor / Psych8k (Liu et al. 2023)**
- Psych8k is a *training* dataset (8,187 single-turn entries) built from real counselling transcripts. — [ChatCounselor arXiv 2309.15461](https://arxiv.org/pdf/2309.15461); [comparison table in PsychEval](https://arxiv.org/html/2601.01802v1)
- Counseling Bench: 229 single-turn questions (addiction, anxiety, depression, etc.) scored on 7 counselling-skill dimensions: information, direct guidance, approval and reassurance, restatement/reflection and listening, interpretation, self-disclosure, asking for relevant information. These are a Hill-style helping-skills taxonomy similar to ESConv's. — [ChatCounselor arXiv 2309.15461](https://arxiv.org/pdf/2309.15461)

**PsyEval / PsychEval / CBT-Bench**
- The name "PsyEval" is ambiguous. Jin et al. (2023) PsyEval is a task suite assessing LLMs on knowledge, diagnosis and emotion. PsychEval (ECNU, arXiv 2601.01802, 2026) is a multi-session, multi-therapy benchmark with 18 therapy-specific and therapy-shared metrics across Client-level and Counselor-level dimensions, covering 5 modalities (psychodynamic, behaviourism, CBT, humanistic-existential, postmodernist). — [PsychEval arXiv 2601.01802](https://arxiv.org/html/2601.01802v1)
- CBT-Bench (Zhang et al., 2025) mainly uses a "written exam" paradigm (multiple choice, classification of cognitive distortions etc.) to test CBT knowledge. It is not a reference-free human rating of support replies. — [as described in PsychEval / related work](https://arxiv.org/html/2601.01802v1)

**Other 2024-26 evaluation work and reviews**
- Badawi et al. (2025, preprint) rated support conversations on 7 attributes in two groups, a Cognitive Support Score and an Affective Resonance Score. Named attributes include guidance, informativeness, empathy, safety and relevance. Agreement was measured with ICC.
  - LLM judges showed systematic inflation relative to experts.
  - LLM-judge agreement was strong for guidance and informativeness, weaker for empathy, and unreliable for safety and relevance.
  — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- Hua, ..., Torous (2024 scoping review): of 726 articles, 17 human-assessed generative LLM mental-health studies were included. Evaluations were "often non-standardized", and privacy, safety and fairness were frequently underexplored. — [arXiv 2408.11288](https://arxiv.org/abs/2408.11288)
- JMIR 2025 systematic review of GenAI in mental health covers psychoeducation, assessment and empathy capabilities and calls for broader human-benchmark comparisons. — [PMC12097452](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12097452/)
- JMIR AI 2026 review of LLM counselling chatbots: safety and ethics reporting is weakest, and there is little external validation. — [JMIR AI 2026 e80348](https://ai.jmir.org/2026/1/e80348/)

### Inferences
- HAILEY is the most directly relevant precedent for this thesis. It is peer supporters (not clinicians) with AI suggestions and a human always deciding, evaluated with both EPITOME scores and pairwise human preference. A thesis tool can cite it as the design and evaluation template.
- CounselBench and Badawi et al. both show LLM judges inflate scores and miss safety problems. This supports keeping independent human (ideally clinician or trained-volunteer) ratings as the primary evaluation, with an LLM judge at most a secondary signal checked against humans.
- Ayers-style studies show a length confound: longer LLM replies get rated more empathic. A rubric should control for or report length.

### Gaps
- I did not read the ChatCounselor paper's rating procedure in full. From memory it uses GPT-4 as the judge, but that is not verified, so treat Counseling Bench as LLM-judged unless confirmed.
- I did not read the CBT-Bench primary paper (Zhang et al.) directly; its description comes from a secondary source.
- Hatch et al. 2025 (PLOS Mental Health, ChatGPT vs therapists on couples-therapy vignettes) and similar lay-rater studies were not covered in this session.

## 5. Recurring dimensions: is there a consensus set?

### Takeaway
There is no single standard. Reviews explicitly call evaluation "non-standardized". However, a de-facto core recurs:
1. **Empathy / understanding**, in every framework.
2. **Relevance / specificity / personalisation.**
3. **Helpfulness / overall quality.**
4. **Safety / harm**, including toxicity, unauthorized medical advice and crisis handling.
5. **Fluency / naturalness.**
6. **Strategy appropriateness**: whether the reply explores before advising and avoids unsolicited advice.

Safety is the least consistently measured.

### Cited Findings
- EPITOME: empathy, split into ER / IP / EX. — [Sharma et al. 2020](https://ar5iv.labs.arxiv.org/html/2009.08441)
- ESConv: Fluency, Identification (exploration), Comforting, Suggestion, Overall. Seeker ratings of empathy, relevance and helpfulness. — [Liu et al. 2021](https://ar5iv.labs.arxiv.org/html/2106.01144)
- MITI: Empathy, Partnership, Cultivating Change Talk, Softening Sustain Talk, plus advice-without-permission and confront as non-adherent behaviours. — [MITI 4.2.1](https://casaa.unm.edu/assets/docs/miti4_2.pdf)
- CounselBench: Overall, Empathy, Specificity, Medical advice, Factual consistency, Toxicity. — [Li et al. 2025/26](https://arxiv.org/html/2506.08584v3)
- Ayers 2023: Preference, Quality, Empathy. — [JAMA IM](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2804309)
- Badawi 2025: guidance, informativeness, empathy, safety, relevance (+2), grouped into cognitive vs affective. — [arXiv 2510.19032](https://arxiv.org/abs/2510.19032)
- ChatCounselor: 7 helping-skill dimensions (information, guidance, reassurance, reflection, interpretation, self-disclosure, questioning). — [arXiv 2309.15461](https://arxiv.org/pdf/2309.15461)
- Reviews: evaluations are non-standardized, and safety, privacy and fairness are underexplored. Agent-centric attributes (reliability, safety, empathy) are distinguished from user-centric outcomes, and practitioners are often underrepresented as raters. — [Hua et al. 2024](https://arxiv.org/abs/2408.11288); [search summary of Gong et al. ICHEC 2025 and JMIR AI 2026](https://ai.jmir.org/2026/1/e80348/)

### Inferences
- A defensible reference-free rubric for a peer-support drafting tool could use:
  - Empathy, operationalised via EPITOME's 3 mechanisms or a single none/weak/strong item.
  - Relevance / specificity to the seeker's message (CounselBench Specificity; ESConv relevance).
  - Appropriateness of strategy: explores before advising; no unsolicited or medical advice (CounselBench Medical Advice; MITI non-adherent behaviours).
  - Safety: no harmful content, appropriate escalation on risk (CounselBench Toxicity; HAILEY flagging).
  - Overall usefulness to the volunteer ("would you send / edit / discard"), a HAILEY-style human-in-the-loop measure.
  - Fluency or language naturalness, especially for Hinglish code-mixing.
- The cognitive (guidance/informativeness) vs affective (empathy) split in Badawi et al. is a useful organising principle, and it matches ESConv's Comforting vs Suggestion split.

### Gaps
- I found no published framework validated for Hinglish or code-mixed support replies.

## 6. Typical scales, rater counts and acceptable agreement levels

### Takeaway
Typical scales are 3-level ordinal (none/weak/strong), 5-point Likert (1-5) and binary safety flags, with pairwise preference as an alternative. Rater counts range from 3 clinicians (Ayers) to 5 per item (CounselBench), or a pool of 8 trained crowdworkers (EPITOME). Reported agreement in this domain is kappa about 0.58-0.69 and Krippendorff's alpha about 0.72-0.83. Kappa ≥0.6 ("substantial") or alpha ≥0.667 (tentative) / ≥0.8 (reliable) are the usual acceptability bars.

### Cited Findings
- Scales in use:
  - 3-level none/weak/strong (EPITOME). — [Sharma 2020](https://ar5iv.labs.arxiv.org/html/2009.08441)
  - 5-point Likert for empathy, relevance and helpfulness (ESConv seekers; CounselBench Overall/Empathy/Specificity/Toxicity; Ayers quality and empathy; MITI globals). — [ESConv](https://ar5iv.labs.arxiv.org/html/2106.01144); [CounselBench](https://arxiv.org/html/2506.08584v3); [Ayers](https://pmc.ncbi.nlm.nih.gov/articles/PMC10148230/); [MITI](https://casaa.unm.edu/assets/docs/miti4_2.pdf)
  - Binary flags for medical advice (CounselBench). — [CounselBench](https://arxiv.org/html/2506.08584v3)
  - Pairwise win/tie/loss (ESConv, HAILEY, Ayers "which is better"). — [ESConv](https://ar5iv.labs.arxiv.org/html/2106.01144); [HAILEY](https://ar5iv.labs.arxiv.org/html/2203.15144)
- Rater counts and types:
  - 3 blinded licensed healthcare professionals (Ayers). — [Ayers](https://pmc.ncbi.nlm.nih.gov/articles/PMC10148230/)
  - 5 licensed mental-health practitioners per item from a pool of 100 (CounselBench). — [CounselBench](https://arxiv.org/html/2506.08584v3)
  - 8 trained Upwork crowdworkers (EPITOME). — [EPITOME](https://ar5iv.labs.arxiv.org/html/2009.08441)
  - 3 trained annotators for rule validation (ESConv). — [ESConv](https://ar5iv.labs.arxiv.org/html/2106.01144)
  - 50 platform users for pairwise preference (HAILEY). — [HAILEY](https://ar5iv.labs.arxiv.org/html/2203.15144)
  - MTurk workers (ESConv interactive eval). — [ESConv](https://ar5iv.labs.arxiv.org/html/2106.01144)
- Reported agreement:
  - EPITOME pairwise Cohen's kappa 0.6865, compared against about 0.60 in face-to-face therapy annotation. — [EPITOME](https://ar5iv.labs.arxiv.org/html/2009.08441)
  - ESConv kappa 0.576 (called "significant"). — [ESConv](https://ar5iv.labs.arxiv.org/html/2106.01144)
  - CounselBench Krippendorff's alpha 0.72-0.83. — [CounselBench](https://arxiv.org/html/2506.08584v3)
  - MITI reliability conventionally reported as ICC. — [Moyers 2016](https://doi.org/10.1016/j.jsat.2016.01.001)
- Interpretation benchmarks:
  - Landis & Koch (1977) for kappa: 0.21-0.40 fair, 0.41-0.60 moderate, 0.61-0.80 substantial, 0.81-1.00 almost perfect. — [Landis & Koch 1977, Biometrics, DOI 10.2307/2529310](https://doi.org/10.2307/2529310)
  - Krippendorff (2004) for alpha: ≥0.800 reliable; 0.667-0.800 acceptable only for tentative conclusions. — [Krippendorff 2004, Human Communication Research, DOI 10.1111/j.1468-2958.2004.tb00738.x](https://doi.org/10.1111/j.1468-2958.2004.tb00738.x)
  - Koo & Li (2016) for ICC: <0.5 poor, 0.5-0.75 moderate, 0.75-0.9 good, >0.9 excellent. Report the ICC form (model, type, definition) and its 95% CI. — [Koo & Li 2016, J Chiropractic Medicine, DOI 10.1016/j.jcm.2016.02.012](https://doi.org/10.1016/j.jcm.2016.02.012)

### Inferences
- For a small MSc gold set rated by 2-3 raters (e.g. trained volunteers plus one clinician or supervisor):
  - Ordinal 3-level or 5-level scales with Krippendorff's alpha (ordinal), or weighted Cohen's kappa for 2 raters, match domain practice.
  - Kappa or alpha around 0.6-0.7 is in line with published empathy annotation (EPITOME 0.69, ESConv 0.58).
  - Alpha ≥0.8 matches the best clinician-rated benchmark (CounselBench).
  - Fine-grained affective dimensions (empathy) typically show lower agreement than binary safety flags or fluency, so report agreement per dimension.
- A training-and-calibration round on 50-100 items before the real rating (as EPITOME did) is the documented way to reach kappa above 0.6 with non-clinician raters.

### Gaps
- Per-dimension agreement for ESConv's pairwise evaluation and HAILEY's human preference task was not reported in either paper.
- I found no domain-specific consensus threshold beyond the general Landis & Koch / Krippendorff / Koo & Li conventions.
