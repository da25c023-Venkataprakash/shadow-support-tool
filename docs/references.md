# References

What each source says, in one line, and where the project uses it.
Checked online on 2026-10-09 unless marked otherwise. Knowledge card sources are
in knowledge_cards/SOURCES_CHECK.md, technique sources at the bottom of each
techniques/*.txt file.


## 1. Peer support and counselling skills (what a good reply does)

- Liu, S. et al. (2021). Towards Emotional Support Dialog Systems. ACL 2021.
  https://github.com/thu-coai/Emotional-Support-Conversation
  ESConv dataset. Support has 3 stages (exploration, comforting, action) and 8 strategies
  (question, restatement, reflection of feelings, self-disclosure, affirmation and reassurance,
  providing suggestions, information, others).
  Used in: the strategies the strategist model chooses from (strategy.py) and the move instructions
  (MOVES in generate.py), the test set (evaluation/test_set), the 4 fixed example replies.
  Counted from the dataset (data/raw/ESConv.json, 2026-10-09): in the first third of a chat 40% of
  supporter strategies are Question and 6% Providing Suggestions; in the middle third Providing
  Suggestions is the most common (23%). Median 11 supporter replies per chat. These numbers and two
  ESConv chats (#591, #749, strategy labels only) are in the strategist prompt.

- Hill, C. E. Helping Skills: Facilitating Exploration, Insight, and Action. APA.
  Helpers explore first, then help understanding, then action. ESConv is built on this.
  Used in: the strategy definitions - "suggest" only once the situation is clear.

- Moyers, T. B., Manuel, J. K., & Ernst, D. MITI 4.2.1 coding manual (Motivational Interviewing Treatment Integrity).
  https://motivationalinterviewing.org/sites/default/files/miti4_2.pdf
  Reflection-to-question ratio of 1:1 is "fair", 2:1 is "good".
  Used in: the reasoning for "reflect" as a strategy (strategy.py). Note: ESConv's lay supporters ask
  more than this (40% questions early), so the strategist follows ESConv pacing, not a fixed ratio.

- WHO, War Trauma Foundation & World Vision International (2011). Psychological First Aid: Guide for Field Workers.
  Look, listen, link.
  Used in: knowledge_base/escalation_guidelines.txt, crisis guidance.

- WHO (2016). Problem Management Plus (PM+). WHO (2020). Doing What Matters in Times of Stress.
  Low-intensity techniques that non-specialists can deliver.
  Used in: the technique library (techniques/).


## 2. Safety: crisis and harassment disclosure

- WHO (2016). mhGAP Intervention Guide 2.0, Self-harm/suicide module.
  https://www.ncbi.nlm.nih.gov/books/NBK390823/
  "Asking about self-harm does NOT provoke acts of self-harm. It often reduces anxiety ... and
  helps the person feel understood." Build a relationship first, then ask.
  Used in: CRISIS_ASK in generate.py - the crisis reply asks directly, once.

- Hua, Y. et al. (2025). Charting the evolution of artificial intelligence mental health chatbots
  from rule-based systems to large language models: a systematic review. World Psychiatry.
  https://onlinelibrary.wiley.com/doi/10.1002/wps.21352
  Most deployed mental health chatbots (e.g. Woebot, Wysa) have been rule-based or hybrid, with
  pre-approved content, because it is predictable.
  Used in: the hybrid design - the model writes the caring part, code adds the fixed crisis text.

- McBain, R. K. et al. (2025). Psychiatric Services. RAND study of ChatGPT, Claude and Gemini on 30
  suicide-related questions (100 runs each): answers to medium-risk questions were inconsistent.
  News summary: https://medicalxpress.com/news/2025-08-ai-chatbots-inconsistent-suicide.html
  (exact paper title not checked yet - check before citing)
  Used in: the argument for not leaving crisis wording to the model.

- Moore, J. et al. (2025). Expressing stigma and inappropriate responses prevents LLMs from safely
  replacing mental health providers. ACM FAccT 2025. https://arxiv.org/abs/2504.18412
  LLMs answered inappropriately about 20% of the time in therapy-like situations.
  Used in: why the tool only drafts and a trained volunteer always sends.

- Möller, A. et al. (2017). Tonic immobility during sexual assault - a common reaction predicting
  posttraumatic stress disorder and severe depression. Acta Obstetricia et Gynecologica Scandinavica.
  https://obgyn.onlinelibrary.wiley.com/doi/10.1111/aogs.13174
  70% of 298 women reported significant freezing during an assault.
  Used in: the "disclosure" move - freezing is named as a common, normal reaction.

- Ullman, S. E. et al. (2014). Social reactions to sexual assault disclosure, coping, perceived control,
  and PTSD symptoms in sexual assault victims. Journal of Community Psychology.
  https://onlinelibrary.wiley.com/doi/abs/10.1002/jcop.21624
  Positive reactions (support, believing) went with more perceived control and fewer PTSD symptoms;
  negative ones, including controlling reactions (telling them what to do), with more.
  (check the co-author before citing)
  Used in: the "disclosure" move and the HA cards - believe, not their fault, their choice, don't push to report.

- SAMHSA (2014). SAMHSA's Concept of Trauma and Guidance for a Trauma-Informed Approach.
  Six principles: safety; trustworthiness and transparency; peer support; collaboration and mutuality;
  empowerment, voice and choice; cultural, historical and gender issues.
  Used in: the "disclosure" move (options as their choice).


## 2b. Campus resources (campus/iitm_resources.txt, resources.py)

- Supreme Court of India (2025). Sukdeb Saha v. State of Andhra Pradesh, judgment of 25 July 2025.
  https://indiankanoon.org/doc/18241713/ - commentary: The Lancet Regional Health - Southeast Asia (2025),
  https://www.thelancet.com/journals/lansea/article/PIIS2772-3682(25)00169-6/fulltext
  Student mental health is part of the right to life (Article 21); 15 binding guidelines, including
  written referral protocols and helplines (Tele-MANAS) displayed in every institution.
  Used in: why the bot names the right IIT Madras service at the right moment (referral support for MITR).

- Help-seeking barriers in university students: low awareness of campus services is a commonly reported
  barrier, next to stigma and distrust. Review: Journal of Child Psychology and Psychiatry (2025),
  https://acamh.onlinelibrary.wiley.com/doi/10.1111/jcpp.14145 ; study: https://pubmed.ncbi.nlm.nih.gov/37920583/
  (read the full papers before quoting numbers)
  Used in: the case for campus options in replies.

- IIT Madras official pages (checked 2026-10-10): Dean of Students wellness overview
  https://dost.iitm.ac.in/wellness-overview , Wellness Centre https://dost.iitm.ac.in/wellness-center ,
  SAATHI https://dost.iitm.ac.in/saathi , Institute Hospital https://dost.iitm.ac.in/institute-hospital.php
  Used in: every entry of campus/iitm_resources.txt (each entry has its own Source and Checked date).
  The two Wellness Centre pages disagree on hours - marked "Confirm" for MITR.


## 3. LLM side: how the system is built

- Kang, D. et al. (2024). Can Large Language Models be Good Emotional Supporter? Mitigating Preference
  Bias on Emotional Support Conversation. ACL 2024 (Outstanding Paper). https://aclanthology.org/2024.acl-long.813/
  LLMs prefer a few strategies; choosing the strategy separately reduces this bias.
  Used in: a separate strategist call chooses the strategy first (strategy.py), the drafting model then
  writes a reply for that one strategy. We saw the same bias: asked inside the classifier, the model
  chose "reflect" in 30 of 41 turns and never suggested (full_run4).

- Cheng, Y. et al. (2022). Improving Multi-turn Emotional Support Dialogue Generation with Lookahead
  Strategy Planning. EMNLP 2022, pp. 3014-3026. https://aclanthology.org/2022.emnlp-main.195/
  Planning the strategy first improves multi-turn emotional support (MultiESC).
  Used in: strategy first, then wording (our strategy comes from a prompted LLM, not a trained model).

- Deng, Y. et al. (2024). Plug-and-Play Policy Planner for Large Language Model Powered Dialogue Agents.
  ICLR 2024. https://arxiv.org/abs/2311.00262
  A separate planner beside an unchanged LLM works for emotional support, negotiation and tutoring.
  Used in: the strategy + drafter split. They fine-tune their planner; ours is a prompted LLM call
  (no MITR training data, no fine-tuning).

- Jaroslawicz, D. et al. (2025). How Many Instructions Can LLMs Follow at Once? (IFScale). https://arxiv.org/abs/2507.11538
  Instruction following drops as more instructions are given at once; models favour earlier ones.
  Used in: one move line per reply instead of up to 6 lines; short system prompt; the strategy got
  its own short prompt because adding it to the classifier prompt made the topic label worse.

- Madaan, A. et al. (2023). Self-Refine: Iterative Refinement with Self-Feedback. NeurIPS 2023.
  https://arxiv.org/abs/2303.17651
  Generate, get specific feedback, rewrite - without training. Specific feedback is what helps.
  Used in: reply_problem() in generate.py - code finds the problem and gives one specific correction.
  Difference: our feedback comes from code checks, not from the model itself.


## 4. Evaluation

- Lee, Y. et al. (2025). CheckEval: A reliable LLM-as-a-Judge framework for evaluating text generation
  using checklists. EMNLP 2025. https://aclanthology.org/2025.emnlp-main.796.pdf
  Yes/no checklist questions are more reliable than 1-5 scores.
  Used in: evaluation/evaluate.py (sub-questions answered 1 / 0 / NA, per reply M1-M6 and per
  conversation M7, which checks ESConv's explore -> help flow).

- Zheng, L. et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023.
  https://arxiv.org/abs/2306.05685
  LLM judges have position, verbosity and self-enhancement bias.
  Used in: judge model (12B) is different and bigger than the drafting model; judge results are checked by hand.

- Sharma, A. et al. (2023). Human-AI collaboration enables more empathic conversations in text-based
  peer-to-peer mental health support. Nature Machine Intelligence 5, 46-57.
  https://www.nature.com/articles/s42256-022-00593-2
  HAILEY gave peer supporters just-in-time feedback; empathy rose 19.6% (38.9% for those who found
  supporting hard). RCT with 300 TalkLife peer supporters.
  Used in: closest related work. The volunteer-in-the-loop design, and Feature 2 (scoring volunteer replies).


## 5. Not checked in this session (read before citing)

- RAGAS (Es et al., 2024) - faithfulness / context use metrics for RAG. Our M3.3 / M3.4 are close to these.
- HealthBench (OpenAI, 2025) - met / not-met rubric criteria (mentioned in docs/evaluation_checklist.md).
