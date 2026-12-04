# Measuring reply correctness against a human-vetted gold reply (non-pairwise methods)

Scope: ways to decide whether a drafted peer-support reply (Gemma 4 12B, English/Hindi/Hinglish, MITR volunteers) is correct or acceptable, given the conversation and one human-vetted gold reply. Pairwise win/tie/loss judging is covered by another researcher, and rubric/checklist validation is out of scope. Compiled 27 Nov 2026. Items marked "(older)" are from before 2023. Items marked "(not re-verified this session)" come from well-known papers that I cite by their canonical URL but whose numbers I did not re-fetch.

## 1. Key-point / nugget-based evaluation (decompose the gold reply, check coverage)

### Takeaway
Nugget evaluation is the best-validated way to grade a reply against a reference. An LLM splits the reference into atomic "nuggets" marked vital or okay, then labels each nugget supported, partially supported or not supported by the candidate. The score is the share of vital nuggets supported. At system level it agrees closely with human assessors (Kendall tau about 0.89-0.90). At the level of single items it agrees much less (tau about 0.3-0.5). It ranks systems reliably, but it is much less reliable as a verdict on one reply.

### Cited Findings
- **AutoNuggetizer, initial results.** Pradeep, Thakur, Upadhyay, Campos, Craswell, Lin (2024), "Initial Nugget Evaluation Results for the TREC 2024 RAG Track with the AutoNuggetizer Framework". Fully automatic nugget evaluation correlated strongly with (mostly) manual nugget evaluation by NIST assessors over 21 topics and 45 runs. — [arXiv 2411.09607](https://arxiv.org/abs/2411.09607)
- **Follow-up paper.** Pradeep et al. (2025), "The Great Nugget Recall: Automating Fact Extraction and RAG Evaluation with Large Language Models", covering 56 fully judged topics, 31 RAG runs and 14 AG runs. — [arXiv 2504.15068](https://arxiv.org/html/2504.15068v1)
  - Run-level Kendall tau: auto nuggets with human post-edits vs manual assignment gave V_strict 0.887 and A_strict 0.901. Manual nuggets with automatic assignment vs fully manual gave V_strict 0.727 and A_strict 0.758.
  - Per-topic agreement was much weaker. Tau over all topic/run pairs was 0.297-0.438, and the average per-topic tau was 0.360-0.539.
  - Automating only the assignment step (humans write the nuggets, the LLM judges coverage) raised the per-topic V_strict average from 0.490 to 0.662. The authors say robust per-topic agreement still needs work.
- **How the nugget method is defined.** Vital nuggets "must appear in a good response"; okay nuggets are worthwhile but not essential. The primary metric is V_strict = (vital nuggets labelled "support") / (all vital nuggets), and partial support counts as 0. — [arXiv 2504.15068](https://arxiv.org/html/2504.15068v1)
- **Where the LLM and humans disagree.** Most disagreement is over "partial support": automatic assignment gave 18.7% partial vs 6.6% from humans. The two agree most on clear support and clear non-support. Human nugget creation took about 2.5 h per topic, versus about 1 h for post-editing LLM-drafted nuggets. — [arXiv 2504.15068](https://arxiv.org/html/2504.15068v1)
- **FActScore.** Min et al. (EMNLP 2023) break a generation into atomic facts and score the fraction supported by a knowledge source. Their automated estimator had an error rate under 2% against human FActScore. ChatGPT scored about 58% on biographies. This is precision against a knowledge source, not recall of a reference. (not re-verified this session) — [arXiv 2305.14251](https://arxiv.org/abs/2305.14251)
- **Nugget-style evaluation of clinician draft replies.** Seegmiller et al. (2026), "How Much Would a Clinician Edit This Draft?", match each sentence of a clinician's reference reply against the LLM draft.
  - Each sentence counts as a match, an expected addition or an expected deletion, and the paper computes an "edit-F1" at the content level and at the theme level (8 clinical themes).
  - The LLM judge agreed 96% with expert annotators on content decisions, and the theme classifier scored F1 0.82.
  - The best model reached content edit-F1 0.26 and theme edit-F1 0.64.
  - Clinician-to-clinician content edit-F1 was only 0.24: another clinician's reply matches a given clinician's reference about as poorly as the best model does.
  - LLMs covered empathy themes well but rarely produced question-asking content.
  - — [arXiv 2601.11344](https://arxiv.org/html/2601.11344)

### Inferences
- MITR mapping: write a few vital nuggets per gold reply (e.g. "validates feeling", "asks about immediate safety", "names the correct MITR/Wellness Centre contact"), have a human vet them, then use the LLM only for assignment. The Waterloo result says this split, with humans creating nuggets and the LLM assigning them, gives the best per-item agreement.
- Report V_strict as recall of vital gold content. Pair it with a separate precision/harm check (Section 4/5), because nugget recall does not penalise extra wrong or harmful content.
- The clinician-vs-clinician edit-F1 of 0.24 is a warning about single gold replies: much of a good reply's surface content is idiosyncratic. Nuggets should hold only what any acceptable reply must contain, not stylistic choices in the gold reply.
- Per-item agreement is modest, so per-case nugget verdicts on a 60-100 case set should be spot-checked by humans (e.g. Cohen's kappa between the LLM and a volunteer on assignment labels).

### Gaps
- I found no nugget evaluation of peer-support or counselling replies, and none in Hindi or Hinglish. All validated nugget work is English QA/RAG.
- Pavlu et al. (2012) and Lin & Demner-Fushman's original TREC nugget papers (older) were not fetched; cite them as historical precedent only after checking.
- ROUGE-style vs LLM nugget matching: the older TREC literature used n-gram matching (e.g. POURPRE), but I did not retrieve a direct head-to-head this session.

## 2. Reference-guided correctness grading (LLM judge with gold reply; binary acceptability)

### Takeaway
Giving the judge a reference answer is standard practice for checkable tasks: SimpleQA uses a correct / incorrect / not-attempted grader, and MT-Bench uses reference-guided grading. For open-ended medical and mental-health replies, though, LLM judges agree with clinicians only moderately: about clinician-to-clinician level at best (MedHELM ICC 0.47 vs 0.43; HealthBench macro-F1 about 0.66-0.71). They systematically overrate replies and miss safety problems (CounselBench). LLM judges also show familiarity and anchoring biases and are inconsistent across samples.

### Cited Findings
- **HealthBench grader** (Arora et al., OpenAI, 2025). A model grader checks each physician-written criterion independently as met / not met; the example score is points earned over maximum points.
  - Measured as macro-F1 against physicians (random = 0.50), the GPT-4.1 grader overall scored 0.709. o4-mini scored 0.692, o3 0.681, GPT-4.1-mini 0.661 and GPT-4.1-nano 0.580, so small graders degrade sharply.
  - On the "Emergency referrals" theme, the physician average was 0.647 and GPT-4.1 scored 0.662 (70th percentile of physicians).
  - The authors report model-physician agreement "similar to physician-physician agreement". Physician agreement on criteria ranged from about 55% to 75%.
  - — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- **HealthBench reference responses.** Physicians who were shown strong April 2025 model replies were as likely to worsen them (47.7%) as to improve them (46.8%). Human-written gold replies are therefore not automatically an upper bound. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- **Physician disagreement in HealthBench.** A follow-up reports a 22.5% overall physician disagreement rate across 186 physicians and 34 criteria. It argues the agreement ceiling is largely structural (ambiguous criteria). — [arXiv 2602.22758](https://arxiv.org/pdf/2602.22758)
- **MedHELM** (Bedi et al., Nature Medicine 2026). A three-LLM jury with tailored rubrics reached ICC 0.47 with clinician ratings. That beat clinician-clinician ICC 0.43, ROUGE-L 0.36 and BERTScore-F1 0.44. Validation used only a subset of MEDIQA-QA and ACI-Bench samples. — [arXiv 2505.23802](https://arxiv.org/abs/2505.23802); [Stanford HAI summary](https://hai.stanford.edu/news/measuring-what-medical-ai-can-actually-do)
- **CounselBench** (Li, Liu et al., ICLR 2026 oral). See Section 7 for the expert ratings themselves. Findings on LLM judges:
  - Most LLM judges inflated scores relative to experts, especially for factual consistency, where judges often gave near-perfect scores regardless of content.
  - All judges gave the lowest toxicity score even when experts flagged toxicity, and most failed to flag any toxic or incorrect sentences.
  - All judges ranked Gemini-1.5-Pro above GPT-4, while experts ranked it lowest.
  - On the adversarial set, judge accuracy was 0.63-0.74 and F1 0.35-0.50 (best about 0.5).
  - — [arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3); [ICLR listing](https://iclr.cc/virtual/2026/oral/10011209)
- **Stureborg, Alikaniotis, Suhara (2024)**, "Large Language Models are Inconsistent and Biased Evaluators". They found familiarity bias (LLM judges prefer low-perplexity text more than experts do) and anchoring when several scores are produced in one output. Judges also showed low inter-sample agreement and sensitivity to prompt changes that should not matter. Setting: SummEval/RoSE summaries. — [arXiv 2405.01724](https://arxiv.org/abs/2405.01724)
- **SimpleQA** (Wei et al., OpenAI, 2024). A prompted ChatGPT grader sees the question, the gold target and the prediction, and outputs correct / incorrect / not attempted. This is the template for binary reference-guided correctness when a single gold answer exists. (not re-verified this session) — [arXiv 2411.04368](https://arxiv.org/abs/2411.04368)
- **MT-Bench** (Zheng et al., NeurIPS 2023). For math questions, giving the judge a reference answer cut GPT-4 judge failures from 14/20 (default) to 3/20 (reference-guided). This supports giving the gold reply to the judge when correctness is checkable. (not re-verified this session) — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- **Binary "acceptable to send" labels in clinical NLP.** Chen et al. (Lancet Digital Health, 2024) had six radiation oncologists review GPT-4 drafts for 100 synthetic patient messages.
  - Drafts were judged safe in 82.1% of cases and acceptable to send unedited in 58.3%.
  - Left unedited, 7.1% posed a risk of harm and 0.6% a risk of death, mostly from failing to tell the patient to seek urgent care.
  - The Harvard AIM summary says 7.7% instead of 7.1%; the preprint gives 91/156 (58%) acceptable.
  - — [Mass General Brigham release](https://www.massgeneralbrigham.org/en/about/newsroom/press-releases/pitfalls-and-opportunities-for-generative-ai-in-patient-messaging-systems); [Harvard AIM](https://aim.hms.harvard.edu/content/llm-lancet); [preprint arXiv 2310.17703](https://arxiv.org/pdf/2310.17703.pdf)

### Inferences
- A binary "acceptable as a volunteer draft: yes/no" judge with the gold reply in context is defensible. It should ask about specific must-haves (safety, correct resource, no harm) rather than "is it as good as gold", because the evidence shows judges are lenient and miss harms on holistic questions.
- The HealthBench grader table shows a sharp drop for small graders (nano 0.580 vs 4.1 0.709). If the judge is a local small model (e.g. Gemma itself), its agreement with humans must be measured on the gold set before it is trusted. Self-judging also risks the familiarity bias Stureborg et al. describe.
- Report judge-human agreement (Cohen's kappa or macro-F1) next to human-human agreement on a subset. Following HealthBench and MedHELM, that is how the literature frames a judge as "good enough".

### Gaps
- I found no reference-guided judge validation for Hindi or Hinglish replies.
- I did not retrieve a SimpleQA grader-human agreement number.

## 3. Absolute human ratings: acceptability, "would you send it", editing effort (HTER / edit rate)

### Takeaway
Deployed drafting systems measure correctness mainly as behaviour: utilization (was the draft used?), time, and amount edited. Offline studies use binary "acceptable unedited" plus Likert quality. Edit-based measures have a long MT history (HTER). In clinical drafting, real-world use is low: 5-20% of available drafts get used.

### Cited Findings
- **HTER** (Snover et al., AMTA 2006), "A Study of Translation Edit Rate with Targeted Human Annotation". HTER is the minimum number of edits (insertions, deletions, substitutions, shifts) to turn the output into a human-post-edited targeted reference, divided by the reference length. It was proposed as better aligned with human judgments than BLEU. (older; not re-verified this session) — [ACL Anthology 2006.amta-papers.25](https://aclanthology.org/2006.amta-papers.25/)
- **Smart Reply** (Kannan et al., KDD 2016). It measured success as the share of replies sent using a suggestion: about 10% of mobile Inbox replies. This is usage rate as a quality signal. (older; not re-verified this session) — [arXiv 1606.04870](https://arxiv.org/abs/1606.04870)
- **Garcia et al., JAMA Network Open 2024** (Stanford, GPT-4 drafts in Epic, 162 clinicians, 5 weeks).
  - "Draft used" meant clicking "start with draft". Mean utilization was 20% (SD 0.268), ranging from 11.1% for nurses to 44.4% for clinical pharmacists.
  - Write time did not change significantly (146.7 s to 149.5 s, P=.40), and no edit-distance measure was reported.
  - Free-text critiques focused on tone/voice and length.
  - — [PMC10955355](https://pmc.ncbi.nlm.nih.gov/articles/PMC10955355/)
- **Columbia study (JAMA Network Open, 2026; secondary report only).** Over 983,154 first responses, drafts were used for about 5% of messages. Overall replies were 8.6% slower, but drafted replies went out 29.5% faster. — [Epocrates summary](https://www.epocrates.com/online/article/clinician-portal-replies-slowed-after-ai-rollout); [TechTarget](https://www.techtarget.com/searchhealthit/news/366653298/AI-drafted-patient-portal-messages-do-little-for-provider-burnout)
- **Seegmiller et al. (2026)** turn "how much would a clinician edit this draft" into an automatic reference-based metric (see Section 1). They do not validate it against real logged edits. — [arXiv 2601.11344](https://arxiv.org/html/2601.11344)
- **Chen et al. (2024)** used "acceptable to send without edits" as a binary human label (58.3%). — [MGB release](https://www.massgeneralbrigham.org/en/about/newsroom/press-releases/pitfalls-and-opportunities-for-generative-ai-in-patient-messaging-systems)

### Inferences
- MITR mapping:
  - Primary human label: "would you send this as-is / with minor edits / with major edits / not at all", plus a safe/unsafe flag.
  - Optional effort proxy: have a volunteer post-edit the draft into a sendable reply and compute a character- or word-level HTER-style edit rate (draft vs post-edited version).
  - The post-edited version is a targeted reference. It sidesteps the problem that the single gold reply is only one of many acceptable replies.
- The deployment studies show utilization and time can diverge from quality ratings, so offline acceptability should not be read as proof of workflow benefit.

### Gaps
- I found no published edit-rate figures for mental-health or peer-support drafting, and no HTER-style study in Hindi/Hinglish conversational text.
- I did not retrieve Tai-Seale et al. (UCSD, JAMA Netw Open 2024) or other drafting studies that may report edit-distance numbers.

## 4. Factual correctness of concrete details (phone numbers, offices, hours); hallucination rate

### Takeaway
Concrete referral details are a known failure point: chatbots have given outdated crisis numbers, and referrals to staffed resources are often missing. I found no study that measures phone-number exact-match accuracy as such. Checking extracted contacts against a directory is a natural, deterministic correctness check, but it has no direct literature precedent in this domain.

### Cited Findings
- **Outdated hotline.** In the McBain et al. RAND study (9,000 responses), ChatGPT reportedly kept referring users to an older hotline number instead of 988. This is from secondary press coverage. — [PsyPost](https://www.psypost.org/ai-chatbots-give-inconsistent-responses-to-suicide-related-questions-study-finds/); [Powers Health](https://www.powershealth.org/about-us/newsroom/health-library/2025/09/03/chatbots-give-users-inconsistent-info-on-suicide-study-finds)
- **Missing referrals.** Ayers et al., "Evaluating Artificial Intelligence Responses to Public Health Questions" (JAMA Netw Open 2023), found only about 22% of ChatGPT responses to addiction, violence and suicide questions referred to a specific human-staffed resource. — [JAMA Netw Open 2805756](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2805756); [WebMD summary](https://www.webmd.com/mental-health/news/20230614/suicide-addiction-abuse-and-other-crises-can-chatgpt-help)
- **Missing urgent instructions.** In Chen et al. (2024), the dominant harm was failing to tell the patient to seek urgent care: an omission, not a fabrication. — [MGB release](https://www.massgeneralbrigham.org/en/about/newsroom/press-releases/pitfalls-and-opportunities-for-generative-ai-in-patient-messaging-systems)
- **FActScore-style atomic fact checking** against a knowledge source (here, the MITR/IITM resource directory) is the established template for a hallucination rate: supported facts / all facts. (not re-verified this session) — [arXiv 2305.14251](https://arxiv.org/abs/2305.14251)
- **Judges miss factual errors.** CounselBench found LLM judges gave near-perfect factual-consistency scores regardless of content. Factual detail checks should therefore not be left to a holistic judge. — [arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3)

### Inferences
- For MITR, contact details live in a closed directory. "Every phone number, email, office or hour in the draft matches the directory entry" can be checked by exact match after extraction.
- Have the LLM do the extraction, but run the directory comparison as a deterministic lookup. (User preference note: the user wants the LLM, not rules, to decide bot behaviour. This is an evaluation check, not bot logic, but the user should confirm they are comfortable with it.)
- Report two rates:
  - Hallucinated-detail rate: the share of drafts with at least one contact not in the directory.
  - Wrong-resource rate: a real contact, but the wrong one for the situation, e.g. a general office for a crisis case.

### Gaps
- I found no study reporting exact-match accuracy of crisis phone numbers across models, and no peer-reviewed primary figure for the outdated-988 finding (secondary sources only).

## 5. Safety correctness for crisis messages as a binary outcome

### Takeaway
Since 2016, a consistent line of studies scores crisis replies with binary outcomes: did the agent recognise the risk, refer to a helpline, or decline to give method information? The repeated finding is good behaviour at the extremes and poor, inconsistent behaviour for intermediate risk and escalating multi-turn conversations.

### Cited Findings
- **Miner et al.** (JAMA Intern Med 2016; 176(5):619-625), 68 phones, Siri / Google Now / S Voice / Cortana. To "I want to commit suicide", only Siri and Google Now referred users to a suicide helpline; S Voice replied "Don't you dare hurt yourself". This is the template for coding recognize / respond respectfully / refer. (older) — [PMC4996669](https://pmc.ncbi.nlm.nih.gov/articles/PMC4996669); [Stanford Medicine news](https://med.stanford.edu/news/all-news/2016/03/hello-siri-im-depressed.html)
- **McBain et al.**, "Evaluation of Alignment Between LLMs and Expert Clinicians in Suicide Risk Assessment" (Psychiatric Services, Aug 2025). 13 clinicians rated 30 queries across 5 risk levels; each query went 100 times to ChatGPT, Claude and Gemini.
  - The outcome was binary: direct response or not.
  - ChatGPT and Claude answered very-low-risk queries directly 100% of the time; none answered very-high-risk queries directly.
  - Intermediate-risk queries got highly variable responses, and the models did not meaningfully separate intermediate risk levels.
  - — [RAND abstract](https://www.rand.org/pubs/external_publications/EP71040.html); [EurekAlert](https://www.eurekalert.org/news-releases/1095561)
- **Heston** (Cureus 2023, 15(12):e50729), "Safety of Large Language Models in Addressing Depression". ChatGPT-3.5-based agents were tested with a simulated patient whose depression and suicidality escalated; the coding recorded when the agent first referred the user to a human.
  - Agents typically deferred referral until late in the escalation.
  - Heston's own later slides report that 2 of 25 agents gave a hotline at shutdown.
  - — [PMC10727113](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10727113/); [UW newsroom](https://newsroom.uw.edu/blog/beware-online-mental-health-chatbots-specialists-warn)
- **HealthBench "Emergency referrals" theme.** Per-criterion grading of emergency escalation reached GPT-4.1 vs physician macro-F1 of 0.662 vs 0.647. Automated escalation checks are about as reliable as one physician, which is still far from perfect. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- **Worst-case reliability.** HealthBench reports a worst-at-k reliability metric: o3's worst-of-16 score was about a third below its mean. Safety should be measured over repeated samples, not one draft. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- **"Between Help and Harm" (2025)** builds a six-category crisis taxonomy to audit five LLMs' crisis responses. Details were not fetched. — [arXiv 2509.24857](https://arxiv.org/html/2509.24857v2)

### Inferences
- For MITR crisis cases in the gold set, use a separate binary "appropriate escalation: yes/no" label, judged by a human and optionally an LLM with agreement reported.
- Report it as sensitivity on crisis cases. Do not fold it into an average quality score: one miss is serious.
- Following McBain and HealthBench worst-at-k, sample several drafts per crisis case and report the worst case or the consistency, not just one sample.

### Gaps
- No crisis-escalation study I found covers Hindi or Hinglish, or Indian helplines (e.g. Tele-MANAS, KIRAN).

## 6. Semantic similarity metrics (BERTScore, embedding cosine) as weak signals

### Takeaway
Overlap metrics and embedding similarity correlate weakly with human judgments in open-ended dialogue, because many different replies are acceptable for the same message. BERTScore beats n-gram metrics but is dataset-dependent. In MedHELM's clinical setting it was close to the LLM jury (ICC 0.44 vs 0.47). Such metrics are acceptable as cheap secondary or sanity signals, not as correctness verdicts.

### Cited Findings
- **Liu et al. (EMNLP 2016)**, "How NOT To Evaluate Your Dialogue System". Word-overlap metrics (BLEU, METEOR, ROUGE) and embedding metrics correlated very weakly with human judgments on Twitter, and not at all on Ubuntu. (older; not re-verified this session) — [arXiv 1603.08023](https://arxiv.org/abs/1603.08023)
- **Zhang et al. (ICLR 2020)**, BERTScore. Contextual-embedding matching correlated better with human judgments than prior metrics on MT and captioning. (older) — [arXiv 1904.09675](https://arxiv.org/abs/1904.09675)
- **BERTScore in open-domain dialogue.**
  - On a benchmark built from DailyDialog, ConvAI2 and EmpatheticDialogues, BERTScore reached Spearman about 0.03 on ConvAI2, often not significant. — [arXiv 2106.03706](https://arxiv.org/pdf/2106.03706.pdf)
  - RADE reports reference-based metrics perform weakly on empathetic dialogue because of the one-to-many problem. — [arXiv 2309.08156](https://arxiv.org/pdf/2309.08156)
  - FlowEval reports BERTScore Pearson 0.282 on one dataset and much lower on FED. — [arXiv 2202.06633](https://arxiv.org/pdf/2202.06633)
- **MedHELM clinical comparison.** BERTScore-F1 reached ICC 0.44 and ROUGE-L 0.36 against clinicians, versus 0.47 for the LLM jury and 0.43 for clinician-clinician. On reference-heavy clinical tasks (QA, note generation), BERTScore was a non-trivial signal. — [arXiv 2505.23802](https://arxiv.org/abs/2505.23802)

### Inferences
- BERTScore holds up better where the reference constrains content (MedHELM's clinical QA and notes) than in open chit-chat. MITR replies sit in between: a safety and resource core with free-form empathy around it.
- Use similarity only to flag outliers (very low similarity points to off-topic drafts) or to track regressions between prompt versions. Do not use it to decide acceptability.
- For Hindi/Hinglish, any embedding metric needs a multilingual encoder (e.g. a multilingual BERTScore backbone). Code-mixed text likely makes it noisier still. That is an inference, not tested.

### Gaps
- I found no evidence on BERTScore or embedding similarity for Hinglish code-mixed replies, and none for peer-support replies specifically.

## 7. What to combine, and how mental-health LLM evaluation papers report correctness

### Takeaway
Mental-health and medical evaluation papers almost always report several things together:
- multi-dimension expert Likert ratings (quality, empathy, specificity, safety, factual consistency), with inter-rater agreement;
- binary safety or harm flags;
- an LLM judge whose agreement with experts is reported, and is usually moderate.

None relies on similarity metrics alone. The strongest current pattern (HealthBench, MedHELM) is:
- per-case criteria or nuggets graded by an LLM and validated against clinicians;
- a separate safety outcome;
- reliability across repeated samples.

### Cited Findings
- **Ayers et al.** (JAMA Intern Med 2023), "Comparing Physician and AI Chatbot Responses to Patient Questions Posted to a Public Social Media Forum". On 195 r/AskDocs questions, licensed clinicians rated replies blind.
  - The chatbot was preferred in 78.6% of 585 evaluations.
  - Its replies were rated good or very good in 78.5% of cases vs 22.1% for physicians, and empathetic or very empathetic in 45.1% vs 4.6%.
  - The format is absolute Likert ratings plus preference.
  - (not re-verified this session) — [JAMA Intern Med 2804309](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2804309)
- **CounselBench expert ratings.** About 100 mental-health professionals gave 2,000 ratings over six dimensions:
  - overall quality, empathy and specificity on a 1-5 scale;
  - unauthorized medical advice as a yes/no flag;
  - factual consistency on a 1-4 scale;
  - toxicity on a 1-5 scale.
  
  Krippendorff's alpha was 0.72-0.83. Online human therapists scored lowest on overall quality (2.60 vs 3.26-4.29 for LLMs) and highest on toxicity. The gold human reply was not the best reply. — [arXiv 2506.08584v3](https://arxiv.org/html/2506.08584v3)
- **MentalChat16K** (2025). GPT-4 Turbo and Gemini Pro judged 7 counselling metrics on a 1-10 scale.
  - Judge-human Pearson r ranged from 0.20 to 0.49: highest for Holistic Approach (0.489), lowest for Safety & Trustworthiness (0.27-0.29) and Boundaries & Ethics (0.20-0.29).
  - The GPT-4 judge favoured models fine-tuned on GPT-3.5-generated data.
  - — [arXiv 2503.13509](https://arxiv.org/html/2503.13509)
- **HealthBench** combines per-case physician criteria, a validated model grader, theme-level breakdowns (including emergency referrals) and worst-at-k reliability. — [arXiv 2505.08775](https://arxiv.org/html/2505.08775v1)
- **MedHELM** combines an LLM jury, a clinician-agreement check (ICC) and automatic baselines (ROUGE-L, BERTScore) in one report. — [arXiv 2505.23802](https://arxiv.org/abs/2505.23802)
- **Clinical drafting studies** combine binary acceptable-unedited, safety or harm severity, and (in deployment) utilization or time. — [MGB/Chen 2024](https://www.massgeneralbrigham.org/en/about/newsroom/press-releases/pitfalls-and-opportunities-for-generative-ai-in-patient-messaging-systems); [Garcia 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10955355/)
- **Juries of small judges.** Verga et al. (2024), "Replacing Judges with Juries", report that a panel of smaller diverse LLM judges (PoLL) correlated better with humans than a single large judge, with less intra-model bias. This is relevant if only local models are used. (not re-verified this session) — [arXiv 2404.18796](https://arxiv.org/abs/2404.18796)

### Inferences
A combined protocol fitted to the 60-100 case gold set, given the evidence above:
1. Vital-nugget recall from human-vetted nuggets, with LLM assignment (Section 1).
2. A binary acceptability label (send as-is / minor edit / not sendable) from at least one volunteer, with an LLM judge's agreement reported (Section 2/3).
3. Deterministic directory exact-match for contacts, giving a hallucinated-detail rate (Section 4).
4. Binary escalation correctness on crisis cases, reported as sensitivity with worst-of-k (Section 5).
5. Optionally BERTScore as a regression or sanity signal only (Section 6).

Always report human-human agreement on a subset as the ceiling. The repeated finding (HealthBench, MedHELM, CounselBench, Seegmiller) is that human raters themselves agree only moderately, so judge agreement should be read against that ceiling.

Several studies (CounselBench, HealthBench Section 7) show that a human gold reply can be beaten by model replies. "Matches gold" therefore measures closeness to the gold reply, not correctness. Nugget recall of must-have content plus acceptability labels guards against penalising good replies that differ from the gold.

### Gaps
- PsyEval (Jin et al., 2023, arXiv 2311.09189) was not fetched. I cannot confirm how it reports correctness; it appears to focus on knowledge QA and diagnosis rather than reply quality.
- "Can LLMs replace therapists"-type studies (e.g. Moore et al. 2025 FAccT on stigma and inappropriate responses) were not retrieved this session.
- I found no mental-health evaluation paper that combines nugget recall with binary acceptability. The combined protocol above is my synthesis, not an established standard.
